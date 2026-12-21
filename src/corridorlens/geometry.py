"""Track-relative projection against an explicitly supplied reference alignment."""

from dataclasses import dataclass
import math

import numpy as np


def _points(values, name):
    array = np.asarray(values, dtype=float)
    if array.ndim != 2 or array.shape[1] != 3 or not np.all(np.isfinite(array)):
        raise ValueError(f"{name} must be a finite N-by-3 array")
    return array


class TrackAlignment:
    """Directed piecewise-linear reference in local east/north/up metres."""

    def __init__(self, vertices):
        self.vertices = _points(vertices, "Alignment vertices").copy()
        if len(self.vertices) < 2:
            raise ValueError("Alignment requires at least two vertices")
        horizontal = np.diff(self.vertices[:, :2], axis=0)
        self.segment_lengths = np.linalg.norm(horizontal, axis=1)
        if not np.all(np.isfinite(self.segment_lengths)) or np.any(self.segment_lengths <= 0):
            raise ValueError("Alignment segments must have positive finite horizontal lengths")
        self.chainages = np.concatenate(([0.0], np.cumsum(self.segment_lengths)))
        if not np.all(np.isfinite(self.chainages)):
            raise ValueError("Alignment chainage must be finite")
        self.vertices.setflags(write=False)
        self.segment_lengths.setflags(write=False)
        self.chainages.setflags(write=False)

    @property
    def length(self) -> float:
        return float(self.chainages[-1])


@dataclass(frozen=True)
class ProjectionResult:
    chainage: np.ndarray
    lateral: np.ndarray
    height: np.ndarray
    status: np.ndarray


def project_points(points, alignment: TrackAlignment, *, max_lateral_distance, tie_tolerance=1e-8):
    """Project onto the closest horizontal segment; report ambiguous/unsupported points.

    Chainage is horizontal length. Positive lateral means left when facing increasing
    chainage. Height is source vertical Z above the linear reference elevation.
    """
    points = _points(points, "Points")
    if not np.isfinite(max_lateral_distance) or max_lateral_distance <= 0:
        raise ValueError("Maximum lateral distance must be positive and finite")
    if not np.isfinite(tie_tolerance) or tie_tolerance <= 0:
        raise ValueError("Tie tolerance must be positive and finite")

    count = len(points)
    nearest = np.full(count, np.inf)
    chainage = np.full(count, np.nan)
    lateral = np.full(count, np.nan)
    height = np.full(count, np.nan)
    best_direction = np.zeros((count, 2))
    ambiguous = np.zeros(count, dtype=bool)
    beyond = np.zeros(count, dtype=bool)

    for index, length in enumerate(alignment.segment_lengths):
        start, end = alignment.vertices[index:index + 2]
        direction = (end[:2] - start[:2]) / length
        displacement = points[:, :2] - start[:2]
        along = displacement[:, 0] * direction[0] + displacement[:, 1] * direction[1]
        clamped = np.clip(along, 0.0, length)
        fraction = clamped / length
        residual = displacement - clamped[:, None] * direction
        distance = np.linalg.norm(residual, axis=1)
        candidate_chainage = alignment.chainages[index] + clamped
        candidate_lateral = direction[0] * residual[:, 1] - direction[1] * residual[:, 0]
        candidate_height = points[:, 2] - (start[2] + fraction * (end[2] - start[2]))
        candidate_beyond = (
            ((index == 0) & (along < -tie_tolerance))
            | ((index == len(alignment.segment_lengths) - 1) & (along > length + tie_tolerance))
        )

        better = distance < nearest - tie_tolerance
        tied = np.abs(distance - nearest) <= tie_tolerance
        # Adjacent segments agree at a vertex on the centreline or on a collinear
        # continuation. A non-collinear off-centre tie has no unique lateral frame.
        direction_dot = best_direction[:, 0] * direction[0] + best_direction[:, 1] * direction[1]
        same_direction = np.abs(direction_dot - 1.0) <= 1e-12
        shared_vertex = (
            (np.abs(candidate_chainage - chainage) <= tie_tolerance)
            & (np.abs(candidate_height - height) <= tie_tolerance)
            & (((distance <= tie_tolerance) & (nearest <= tie_tolerance)) | same_direction)
        )
        ambiguous |= tied & ~shared_vertex
        nearest[better] = distance[better]
        chainage[better] = candidate_chainage[better]
        lateral[better] = candidate_lateral[better]
        height[better] = candidate_height[better]
        best_direction[better] = direction
        beyond[better] = candidate_beyond[better]
        ambiguous[better] = False

    status = np.full(count, "valid", dtype="<U24")
    status[nearest > max_lateral_distance] = "outside_lateral_limit"
    status[beyond] = "outside_alignment"
    status[ambiguous] = "ambiguous_projection"
    invalid = status != "valid"
    chainage[invalid] = np.nan
    lateral[invalid] = np.nan
    height[invalid] = np.nan
    return ProjectionResult(chainage, lateral, height, status)


def summarize_coverage(result, alignment: TrackAlignment, *, interval_length, minimum_points=1):
    """Count valid observations per chainage interval; sparse intervals are unknown.

    Observation presence alone cannot establish track identification or clearance.
    """
    if not np.isfinite(interval_length) or interval_length <= 0:
        raise ValueError("Coverage interval length must be positive and finite")
    if not isinstance(minimum_points, int) or minimum_points < 1:
        raise ValueError("minimum_points must be a positive integer")
    quotient = alignment.length / interval_length
    if not math.isfinite(quotient):
        raise ValueError("Coverage interval count is not finite")
    rounded = round(quotient)
    # Avoid a spurious final bin when decimal intervals are exactly divisible
    # mathematically but the floating-point quotient is just above an integer.
    if rounded > 0 and math.isclose(quotient, rounded, rel_tol=0, abs_tol=4 * math.ulp(quotient)):
        interval_count = rounded
    else:
        interval_count = max(1, math.ceil(quotient))
    edges = np.arange(interval_count, dtype=float) * interval_length
    edges = np.unique(np.append(edges[edges < alignment.length], alignment.length))
    counts = chainage_histogram(result.chainage[result.status == "valid"], edges)
    return [
        {
            "start": float(edges[index]),
            "end": float(edges[index + 1]),
            "point_count": int(count),
            "status": "observed" if count >= minimum_points else "unknown",
        }
        for index, count in enumerate(counts)
    ]


def chainage_histogram(stations, edges):
    """Assign boundary-roundoff consistently, including the final inclusive edge."""
    stations = np.asarray(stations, dtype=float)
    right = np.minimum(np.searchsorted(edges, stations, side="left"), len(edges) - 1)
    boundary = edges[right]
    tolerance = np.maximum(1e-12, 4 * np.abs(np.spacing(boundary)))
    snapped = np.where(np.abs(stations - boundary) <= tolerance, boundary, stations)
    return np.histogram(snapped, bins=edges)[0]


def evaluate_reference(cloud, alignment: TrackAlignment, *, max_lateral_distance, interval_length, minimum_points=1):
    """Summarize projections and observation coverage without retaining the full cloud."""
    totals = {status: 0 for status in (
        "valid", "outside_alignment", "outside_lateral_limit", "ambiguous_projection"
    )}
    empty = ProjectionResult(np.array([]), np.array([]), np.array([]), np.array([], dtype=str))
    coverage = summarize_coverage(
        empty, alignment, interval_length=interval_length, minimum_points=minimum_points,
    )
    for xyz in cloud.iter_local_xyz():
        projected = project_points(xyz, alignment, max_lateral_distance=max_lateral_distance)
        statuses, counts = np.unique(projected.status, return_counts=True)
        for status, count in zip(statuses, counts):
            totals[status] += int(count)
        observed = summarize_coverage(
            projected, alignment, interval_length=interval_length, minimum_points=minimum_points,
        )
        for total, interval in zip(coverage, observed):
            total["point_count"] += interval["point_count"]
    for interval in coverage:
        interval["status"] = "observed" if interval["point_count"] >= minimum_points else "unknown"
    return {
        "reference_length_m": alignment.length,
        "max_lateral_distance_m": max_lateral_distance,
        "coverage_interval_m": interval_length,
        "minimum_points_per_interval": minimum_points,
        "projection_counts": totals,
        "coverage": coverage,
    }
