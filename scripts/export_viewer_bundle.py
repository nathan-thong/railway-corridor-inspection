"""Export the verified SNCF region as display-only track coordinates.

Run from the repository root with the project environment installed.
The report remains authoritative. No clearance classification is performed here.
"""
import argparse
from hashlib import sha256
import json
from pathlib import Path

import laspy
import numpy as np

from corridorlens.geometry import TrackAlignment, project_points
from extract_reference_region import START, END, SHA256


def identity(value):
    return sha256(json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()).hexdigest()


def digest(path):
    h = sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def verify_region(source, data):
    """Replay the extraction mask to bind the local region to the verified source."""
    direction = (END - START) / np.linalg.norm(END - START)
    left = np.array([-direction[1], direction[0]])
    length = float(np.linalg.norm(END - START))
    offset = 0
    with laspy.open(source) as reader:
        for points in reader.chunk_iterator(500_000):
            xyz = np.column_stack((points.x, points.y, points.z))
            relative = xyz[:, :2] - START
            station = relative @ direction
            lateral = relative @ left
            mask = (station >= 0) & (station <= length) & (np.abs(lateral) <= 5)
            selected = xyz[mask]
            end = offset + len(selected)
            if not np.array_equal(data["xyz"][offset:end], selected):
                raise ValueError("Region XYZ does not match source extraction")
            for dim in ("red", "green", "blue"):
                if not np.array_equal(data[dim][offset:end], np.asarray(points[dim])[mask]):
                    raise ValueError(f"Region {dim} does not match source extraction")
            offset = end
    if offset != len(data["xyz"]):
        raise ValueError("Region length does not match source extraction")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=Path("data/raw/railway_000035.laz"))
    parser.add_argument("--region", type=Path, default=Path("outputs/real_region"))
    parser.add_argument("--report", type=Path, default=Path("outputs/sncf-inspection-release.json"))
    parser.add_argument("--output", type=Path, default=Path("dashboard/public/runs/sncf"))
    args = parser.parse_args()
    report = json.loads(args.report.read_text(encoding="utf-8"))
    summary = json.loads((args.region / "summary.json").read_text(encoding="utf-8"))
    source_hash = digest(args.source)
    if not (source_hash == SHA256 == summary["source_sha256"] == report["source_sha256"]
            == report["reference"]["source_sha256"] and args.source.name == report["source"]):
        raise ValueError("Source identity mismatch")
    frame = report["coordinate_frame"]
    reference_hash = identity({"declaration": report["reference"],
                               "vertices_local": report["reference_vertices_local"],
                               "coordinate_frame": frame})
    if reference_hash != report["reference_sha256"]:
        raise ValueError("Reference identity mismatch")
    if identity(report["envelope"]) != report["envelope_sha256"]:
        raise ValueError("Envelope identity mismatch")
    keys = ("schema_version", "algorithm_version", "source_sha256", "reference_sha256",
            "envelope_sha256", "max_lateral_distance_m", "interval_length_m", "minimum_points")
    if identity({key: report[key] for key in keys}) != report["run_id"]:
        raise ValueError("Run identity mismatch")
    with np.load(args.region / "region.npz", allow_pickle=False) as region:
        data = {key: region[key] for key in ("xyz", "red", "green", "blue")}
    if len(data["xyz"]) != summary["count"]:
        raise ValueError("Region count mismatch")
    verify_region(args.source, data)
    alignment = TrackAlignment(report["reference_vertices_local"])
    projected = project_points(data["xyz"] - np.asarray(frame["origin"]), alignment,
                               max_lateral_distance=12)
    valid = projected.status == "valid"
    positions = np.column_stack((projected.chainage, projected.lateral, projected.height))[valid]
    rgb = np.column_stack([data[dim] for dim in ("red", "green", "blue")])[valid]
    # LAS colour channels are 16-bit. Scale consistently to byte display values.
    colors = np.rint(rgb.astype(float) / 257).clip(0, 255).astype("u1")
    args.output.mkdir(parents=True, exist_ok=True)
    positions.astype("<f4").tofile(args.output / "points.f32")
    colors.tofile(args.output / "colors.u8")
    sections = {}

    def section(key, centre):
        half_width = 0.35
        mask = np.abs(positions[:, 0] - centre) <= half_width
        path = key.replace(":", "-") + ".f32"
        positions[mask, 1:3].astype("<f4").tofile(args.output / path)
        sections[key] = dict(path=path, point_count=int(mask.sum()),
                             centre_m=centre, half_width_m=half_width)

    for finding in report["evidence"]:
        section(f"finding:{finding['source_record_index']}", finding["chainage_m"])
    for index, interval in enumerate(report["coverage"]):
        section(f"interval:{index}", (interval["start"] + interval["end"]) / 2)
    (args.output / "report.json").write_bytes(args.report.read_bytes())
    manifest = dict(schema_version=1, point_count=len(positions), region_point_count=summary["count"],
                    positions="points.f32", colors="colors.u8", report="report.json",
                    sections=sections, source_sha256=source_hash, run_id=report["run_id"])
    (args.output / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"Exported {len(positions)} valid points and {len(sections)} sections to {args.output}")


if __name__ == "__main__":
    main()
