"""Command line entry points for ingestion and supplied-reference geometry."""

import argparse
from dataclasses import asdict
from datetime import date
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import laspy
import numpy as np

from corridorlens.ingestion import IngestionError, inspect_lidar
from corridorlens.geometry import TrackAlignment, evaluate_reference, project_points
from corridorlens.pointcloud import prepare_point_cloud


def _write_demo_cloud(path):
    header = laspy.LasHeader(point_format=3, version="1.2")
    header.scales = np.full(3, 0.001)
    header.creation_date = date(2026, 1, 1)
    points = laspy.LasData(header)
    positions = np.arange(32, dtype=float) * 0.5
    points.x = np.repeat(positions, 2)
    points.y = np.tile([-0.75, 0.75], len(positions))
    points.z = np.repeat(positions * 0.01, 2)
    points.write(path)


def synthetic_demo(chunk_size: int) -> dict:
    """Generate a small, deterministic local-coordinate point cloud and ingest it."""
    with TemporaryDirectory(prefix="corridorlens-demo-") as directory:
        path = Path(directory) / "synthetic.las"
        _write_demo_cloud(path)
        report = inspect_lidar(path, chunk_size=chunk_size)
    report["data_origin"] = "synthetic local coordinates in metres"
    return report


def geometry_report(path, reference, *, chunk_size, max_lateral_distance, interval_length, minimum_points):
    """Apply a supplied source-coordinate reference, never infer rail identification."""
    if not isinstance(reference, dict):
        raise ValueError("Reference JSON must be an object")
    required = {"vertices_source", "origin_source", "reference_provenance"}
    missing = required - reference.keys()
    if missing:
        raise ValueError("Missing reference fields: " + ", ".join(sorted(missing)))
    if not isinstance(reference["reference_provenance"], str) or not reference["reference_provenance"].strip():
        raise ValueError("Reference alignment provenance is required")
    local_metric = reference.get("local_metric", False)
    if not isinstance(local_metric, bool):
        raise ValueError("local_metric must be a JSON boolean")
    cloud = prepare_point_cloud(
        path, origin=reference["origin_source"], external_crs=reference.get("external_crs"),
        provenance=reference.get("coordinate_provenance"), local_metric=local_metric,
        chunk_size=chunk_size,
    )
    expected_sha256 = reference.get("source_sha256")
    if expected_sha256 is not None and expected_sha256 != cloud.source_sha256:
        raise ValueError("Reference source SHA-256 does not match the supplied point cloud")
    alignment = TrackAlignment(cloud.frame.to_local(reference["vertices_source"]))
    report = evaluate_reference(
        cloud, alignment, max_lateral_distance=max_lateral_distance,
        interval_length=interval_length, minimum_points=minimum_points,
    )
    return {
        "source": cloud.report["source"],
        "source_sha256": cloud.source_sha256,
        "decoded_point_count": cloud.report["decoded_point_count"],
        "ingestion_warnings": cloud.report["warnings"],
        "coordinate_frame": asdict(cloud.frame),
        "reference_kind": "supplied_alignment",
        "reference_provenance": reference["reference_provenance"],
        "vertices_source": reference["vertices_source"],
        **report,
    }


def geometry_demo(chunk_size):
    """Run the quality gate and a supplied sloped alignment against known points."""
    reference = {
        "vertices_source": [[0.0, 0.0, 0.0], [15.5, 0.0, 0.155]],
        "origin_source": [0.0, 0.0, 0.0],
        "local_metric": True,
        "coordinate_provenance": "Deterministic synthetic fixture in metres",
        "reference_provenance": "Analytic centreline z = 0.01*x, rail offsets +/-0.75 m",
    }
    with TemporaryDirectory(prefix="corridorlens-geometry-") as root:
        path = Path(root) / "synthetic.las"
        _write_demo_cloud(path)
        report = geometry_report(
            path, reference, chunk_size=chunk_size,
            max_lateral_distance=2.0, interval_length=4.0, minimum_points=2,
        )
        cloud = prepare_point_cloud(
            path, origin=reference["origin_source"], local_metric=True,
            provenance=reference["coordinate_provenance"], chunk_size=chunk_size,
        )
        points = np.concatenate(list(cloud.iter_local_xyz()))
        alignment = TrackAlignment(reference["vertices_source"])
        result = project_points(points, alignment, max_lateral_distance=2.0)
        expected_chainage = np.repeat(np.arange(32) * 0.5, 2)
        expected_lateral = np.tile([-0.75, 0.75], 32)
        report["synthetic_ground_truth"] = {
            "max_chainage_error_m": float(np.max(np.abs(result.chainage - expected_chainage))),
            "max_lateral_error_m": float(np.max(np.abs(result.lateral - expected_lateral))),
            "max_height_error_m": float(np.max(np.abs(result.height))),
        }
    return report


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="corridorlens")
    commands = parser.add_subparsers(dest="command", required=True)
    ingest = commands.add_parser("ingest", help="Decode and validate a LAS or LAZ file")
    ingest.add_argument("path", type=Path)
    demo = commands.add_parser("demo", help="Run the deterministic synthetic example")
    geometry = commands.add_parser("geometry", help="Project onto a supplied metric reference alignment")
    geometry.add_argument("path", type=Path)
    geometry.add_argument("reference", type=Path, help="JSON file with supplied reference and provenance")
    geometry.add_argument("--max-lateral-distance", type=float, required=True)
    geometry.add_argument("--interval-length", type=float, required=True)
    geometry.add_argument("--minimum-points", type=int, default=1)
    geometry_demo_parser = commands.add_parser("geometry-demo", help="Evaluate the synthetic sloped alignment")
    for command in (ingest, demo, geometry, geometry_demo_parser):
        command.add_argument("--chunk-size", type=int, default=1_000_000)
    args = parser.parse_args(argv)

    try:
        if args.command == "ingest":
            report = inspect_lidar(args.path, chunk_size=args.chunk_size)
        elif args.command == "demo":
            report = synthetic_demo(args.chunk_size)
        elif args.command == "geometry-demo":
            report = geometry_demo(args.chunk_size)
        else:
            reference = json.loads(args.reference.read_text(encoding="utf-8"))
            report = geometry_report(
                args.path, reference, chunk_size=args.chunk_size,
                max_lateral_distance=args.max_lateral_distance,
                interval_length=args.interval_length, minimum_points=args.minimum_points,
            )
        print(json.dumps(report, indent=2, allow_nan=False))
    except (IngestionError, ValueError, OSError, TypeError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2
    return 0
