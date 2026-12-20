"""Command line entry points for Phase 1."""

import argparse
from datetime import date
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import laspy
import numpy as np

from corridorlens.ingestion import IngestionError, inspect_lidar


def synthetic_demo(chunk_size: int) -> dict:
    """Generate a small, deterministic local-coordinate point cloud and ingest it."""
    with TemporaryDirectory(prefix="corridorlens-demo-") as directory:
        path = Path(directory) / "synthetic.las"
        header = laspy.LasHeader(point_format=3, version="1.2")
        header.scales = np.full(3, 0.001)
        header.creation_date = date(2026, 1, 1)
        points = laspy.LasData(header)
        positions = np.arange(32, dtype=float) * 0.5
        points.x = np.repeat(positions, 2)
        points.y = np.tile([-0.75, 0.75], len(positions))
        points.z = np.repeat(positions * 0.01, 2)
        points.write(path)
        report = inspect_lidar(path, chunk_size=chunk_size)
    report["data_origin"] = "synthetic local coordinates in metres"
    return report


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="corridorlens")
    commands = parser.add_subparsers(dest="command", required=True)
    ingest = commands.add_parser("ingest", help="Decode and validate a LAS or LAZ file")
    ingest.add_argument("path", type=Path)
    demo = commands.add_parser("demo", help="Run the deterministic synthetic example")
    for command in (ingest, demo):
        command.add_argument("--chunk-size", type=int, default=1_000_000)
    args = parser.parse_args(argv)

    try:
        if args.command == "ingest":
            report = inspect_lidar(args.path, chunk_size=args.chunk_size)
        else:
            report = synthetic_demo(args.chunk_size)
        print(json.dumps(report, indent=2, allow_nan=False))
    except (IngestionError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2
    return 0
