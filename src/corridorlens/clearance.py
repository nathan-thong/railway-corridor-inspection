"""Evaluate a demonstration polygon against supplied-reference geometry."""

from dataclasses import dataclass, asdict
from hashlib import sha256
import json
from numbers import Real

import numpy as np

from corridorlens.geometry import ProjectionResult, chainage_histogram, project_points, summarize_coverage


ALGORITHM_VERSION = "polygon-clearance-1"
SCHEMA_VERSION = 1
_POINT_STATES = ("candidate", "boundary_uncertainty", "outside_envelope")
_PROJECTION_STATES = ("outside_alignment", "outside_lateral_limit", "ambiguous_projection")


def _identity(value):
    return sha256(json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()).hexdigest()


def _cross(a, b):
    return a[0] * b[1] - a[1] * b[0]


def _segments_intersect(a, b, c, d):
    if np.any(np.maximum(a, b) < np.minimum(c, d)) or np.any(np.maximum(c, d) < np.minimum(a, b)):
        return False
    orientations = (_cross(b-a, c-a), _cross(b-a, d-a), _cross(d-c, a-c), _cross(d-c, b-c))
    return (min(orientations[:2]) <= 0 <= max(orientations[:2])
            and min(orientations[2:]) <= 0 <= max(orientations[2:]))


@dataclass(frozen=True)
class Envelope:
    version: str
    units: str
    provenance: str
    vertices: tuple[tuple[float, float], ...]
    boundary_tolerance_m: float

    @classmethod
    def from_dict(cls, config):
        if not isinstance(config, dict):
            raise ValueError("Envelope must be a JSON object")
        for key in ("version", "provenance"):
            if not isinstance(config.get(key), str) or not config[key].strip():
                raise ValueError(f"Envelope {key} must be a nonempty string")
        if config.get("units") != "m":
            raise ValueError("Envelope units must be m")
        tolerance = config.get("boundary_tolerance_m")
        if isinstance(tolerance, bool) or not isinstance(tolerance, Real) or not np.isfinite(tolerance) or tolerance < 0:
            raise ValueError("Boundary tolerance must be finite and nonnegative")
        try:
            vertices = np.asarray(config.get("vertices"), dtype=float)
        except (TypeError, ValueError) as exc:
            raise ValueError("Envelope vertices must be finite lateral/height pairs") from exc
        if vertices.ndim != 2 or vertices.shape[1] != 2 or len(vertices) < 3 or not np.all(np.isfinite(vertices)):
            raise ValueError("Envelope requires at least three finite lateral/height pairs")
        if len(np.unique(vertices, axis=0)) != len(vertices):
            raise ValueError("Envelope vertices must be distinct; closure is implicit")
        # Translate for the shoelace formula to reduce cancellation at large offsets.
        centred = vertices - vertices[0]
        area_twice = np.sum(centred[:, 0] * np.roll(centred[:, 1], -1) - centred[:, 1] * np.roll(centred[:, 0], -1))
        if not np.isfinite(area_twice) or area_twice == 0:
            raise ValueError("Envelope must have nonzero finite area")
        count = len(vertices)
        for i in range(count):
            a, b, c = vertices[i - 1], vertices[i], vertices[(i + 1) % count]
            if _cross(b-a, c-b) == 0 and np.dot(b-a, c-b) < 0:
                raise ValueError("Envelope boundary backtracks along an edge")
            for j in range(i + 2, count):
                if i == 0 and j == count - 1:
                    continue
                if _segments_intersect(vertices[i], vertices[(i+1) % count], vertices[j], vertices[(j+1) % count]):
                    raise ValueError("Envelope must be a simple polygon without self-intersections")
        return cls(config["version"], "m", config["provenance"], tuple(map(tuple, vertices.tolist())), float(tolerance))

    def classify(self, points):
        """Return point classifications and unsigned distance to finite polygon edges."""
        points = np.asarray(points, dtype=float)
        if points.ndim != 2 or points.shape[1] != 2 or not np.all(np.isfinite(points)):
            raise ValueError("Expected finite N-by-2 lateral/height points")
        inside = np.zeros(len(points), dtype=bool)
        distance = np.full(len(points), np.inf)
        vertices = np.asarray(self.vertices)
        x, y = points.T
        for a, b in zip(vertices, np.roll(vertices, -1, axis=0)):
            edge = b - a
            delta = points - a
            along = delta[:, 0] * edge[0] + delta[:, 1] * edge[1]
            fraction = np.clip(along / np.dot(edge, edge), 0, 1)
            distance = np.minimum(distance, np.linalg.norm(delta - fraction[:, None] * edge, axis=1))
            if edge[1] != 0:
                crossing = ((a[1] > y) != (b[1] > y)) & (x < a[0] + (y-a[1]) * edge[0] / edge[1])
                inside ^= crossing
        boundary = (distance <= self.boundary_tolerance_m) | np.isclose(distance, self.boundary_tolerance_m, rtol=0, atol=1e-12)
        status = np.where(boundary, "boundary_uncertainty", np.where(inside, "candidate", "outside_envelope"))
        return status, distance


def inspect_clearance(cloud, alignment, reference, envelope, *, max_lateral_distance, interval_length,
                      minimum_points=1, evidence_limit=100):
    """Stream the full cloud, retaining bounded full-resolution evidence in source order."""
    required_cutoff = max(abs(vertex[0]) for vertex in envelope.vertices) + envelope.boundary_tolerance_m
    if not np.isfinite(max_lateral_distance) or max_lateral_distance <= 0 or max_lateral_distance < required_cutoff:
        raise ValueError("Lateral cutoff must cover the entire envelope and boundary band")
    if isinstance(evidence_limit, bool) or not isinstance(evidence_limit, int) or evidence_limit < 0:
        raise ValueError("Evidence limit must be a nonnegative integer")
    expected_sha256 = reference.get("source_sha256")
    if expected_sha256 is not None and expected_sha256 != cloud.source_sha256:
        raise ValueError("Reference source SHA-256 does not match the supplied point cloud")
    empty = ProjectionResult(np.array([]), np.array([]), np.array([]), np.array([], dtype=str))
    coverage = summarize_coverage(empty, alignment, interval_length=interval_length, minimum_points=minimum_points)
    edges = np.array([coverage[0]["start"], *[row["end"] for row in coverage]])
    totals = {state: 0 for state in (*_POINT_STATES, *_PROJECTION_STATES)}
    interval_counts = np.zeros((3, len(coverage)), dtype=np.int64)
    envelope_config = asdict(envelope)
    frame = asdict(cloud.frame)
    alignment_vertices = alignment.vertices.tolist()
    identity = {
        "schema_version": SCHEMA_VERSION, "algorithm_version": ALGORITHM_VERSION,
        "source_sha256": cloud.source_sha256,
        "reference_sha256": _identity({"declaration": reference, "vertices_local": alignment_vertices, "coordinate_frame": frame}),
        "envelope_sha256": _identity(envelope_config), "max_lateral_distance_m": max_lateral_distance,
        "interval_length_m": interval_length, "minimum_points": minimum_points,
    }
    run_id = _identity(identity)
    evidence = []
    record_offset = 0
    for xyz in cloud.iter_local_xyz():
        projected = project_points(xyz, alignment, max_lateral_distance=max_lateral_distance)
        valid = projected.status == "valid"
        indexes = np.flatnonzero(valid)
        values = np.column_stack((projected.lateral[valid], projected.height[valid]))
        classes, distances = envelope.classify(values)
        for state in _PROJECTION_STATES:
            totals[state] += int(np.count_nonzero(projected.status == state))
        for state in _POINT_STATES:
            totals[state] += int(np.count_nonzero(classes == state))
        stations = projected.chainage[valid]
        interval_counts[0] += chainage_histogram(stations, edges)
        interval_counts[1] += chainage_histogram(stations[classes == "candidate"], edges)
        interval_counts[2] += chainage_histogram(stations[classes == "boundary_uncertainty"], edges)
        remaining = evidence_limit - len(evidence)
        if remaining > 0:
            for position in np.flatnonzero(classes != "outside_envelope")[:remaining]:
                index = indexes[position]
                record_index = record_offset + int(index)
                evidence.append({
                    "evidence_id": f"{run_id}:{record_index}", "source_record_index": record_index,
                    "status": str(classes[position]), "source_xyz": cloud.frame.to_source(xyz[index]).tolist(),
                    "chainage_m": float(projected.chainage[index]), "lateral_m": float(projected.lateral[index]),
                    "height_m": float(projected.height[index]), "boundary_distance_m": float(distances[position]),
                })
        record_offset += len(xyz)
    for row, (count, candidates, boundary) in zip(coverage, interval_counts.T):
        sufficient = count >= minimum_points
        if candidates:
            status = "candidate_observed"
        elif not sufficient or boundary:
            status = "insufficient_observations"
        else:
            status = "no_candidate_observed"
        row.update(point_count=int(count), candidate_count=int(candidates), boundary_count=int(boundary),
                   coverage_sufficient=bool(sufficient), boundary_uncertainty=bool(boundary), status=status)
    relevant = totals["candidate"] + totals["boundary_uncertainty"]
    return {
        **identity, "run_id": run_id, "source": cloud.report["source"],
        "decoded_point_count": record_offset, "ingestion_warnings": cloud.report["warnings"],
        "coordinate_frame": frame, "reference": reference, "reference_vertices_local": alignment_vertices,
        "envelope": envelope_config,
        "point_counts": totals, "coverage": coverage,
        "unassigned_unresolved_projection_count": totals["ambiguous_projection"],
        "evidence": evidence, "evidence_total": relevant, "evidence_exported": len(evidence),
        "evidence_truncated": len(evidence) < relevant,
        "limitations": "Demonstration geometry only. Observation counts and no candidate observed do not establish clearance. Ambiguous projections are unresolved and have no trusted chainage.",
    }
