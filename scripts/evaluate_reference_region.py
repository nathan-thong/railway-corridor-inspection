"""Fit the supplied reference using training annotations and evaluate withheld ridges.

Source survey: SNCF Réseau, Nuage de points 3D des infrastructures ferroviaires,
ODbL 1.0. See docs/DATASETS_PHASE1.md. All derived outputs remain local.
"""

import argparse
import json
from pathlib import Path

import numpy as np

from corridorlens.geometry import TrackAlignment, project_points, summarize_coverage
from extract_reference_region import END, SHA256, START, plot


# Independently hand-selected from stations excluded from reference construction.
# These are inspection windows for this sample, not general rail-detection rules.
WITHHELD_WINDOWS = (
    (2, -3.14, -1.61), (6, -3.24, -1.72), (10, -3.35, -1.83),
    (14, -3.44, -1.93), (18, -3.54, -2.03),
)
MIDPOINT_LATERAL_LIMIT_M = 0.10
MIDPOINT_HEIGHT_LIMIT_M = 0.05
PAIR_SEPARATION_SPREAD_LIMIT_M = 0.10


def _training_midpoints(records):
    midpoints = []
    for station in (0, 4, 8, 12, 16, 20):
        pair = [record for record in records if record["training_station"] == station]
        if len(pair) != 2:
            raise ValueError(f"Expected exactly two training annotations at station {station}")
        midpoints.append(np.mean([
            [record["median_station"], record["median_offset"], record["median_z"]]
            for record in pair
        ], axis=0))
    return np.asarray(midpoints)


def _fit_reference(midpoints, direction, left):
    # Regress offset and elevation independently on along-guide station. Use only
    # training midpoint stations, limiting the reference to their observed extent.
    design = np.column_stack((np.ones(len(midpoints)), midpoints[:, 0]))
    coefficients = np.linalg.lstsq(design, midpoints[:, 1:], rcond=None)[0]
    stations = midpoints[[0, -1], 0]
    offsets, heights = (np.column_stack((np.ones(2), stations)) @ coefficients).T
    xy = START + stations[:, None] * direction + offsets[:, None] * left
    return np.column_stack((xy, heights))


def _withheld_pairs(data, output):
    xyz = data["xyz"]
    station = data["station"]
    offset = data["offset"]
    records = []
    for nominal, *centres in WITHHELD_WINDOWS:
        pair = []
        for centre in centres:
            mask = (
                (np.abs(station - nominal) <= 0.5) & (np.abs(offset - centre) <= 0.06)
                & (xyz[:, 2] >= 7.72) & (xyz[:, 2] <= 7.80)
            )
            indexes = np.flatnonzero(mask)
            if not len(indexes):
                raise ValueError(f"No withheld ridge observations at {nominal}, {centre}")
            candidates = xyz[indexes]
            median = np.median(candidates, axis=0)
            selected = indexes[np.argmin(np.sum((candidates - median) ** 2, axis=1))]
            pair.append({
                "window_offset_m": centre, "source_xyz_m": xyz[selected].tolist(),
                "station_m": float(station[selected]), "offset_m": float(offset[selected]),
                "ridge_points": len(indexes),
            })
        records.append({"nominal_station_m": nominal, "ridges": pair})
        mask = ((np.abs(station - nominal) <= 0.5) & (offset >= -4) & (offset <= -1)
                & (xyz[:, 2] >= 7.3) & (xyz[:, 2] <= 8.1))
        plot(output / f"zoom_withheld_{nominal:02}.svg", offset[mask], xyz[mask, 2],
             station[mask] - nominal + 0.5, (-4, -1, 7.3, 8.1),
             f"Withheld station {nominal} m", "Left offset (m)", "Source Z (m)",
             [(ridge["offset_m"], ridge["source_xyz_m"][2], f"Candidate {i}")
              for i, ridge in enumerate(pair, 1)])
    return records


def _residuals(observations, alignment, origin):
    pairs = np.asarray([[ridge["source_xyz_m"] for ridge in row["ridges"]] for row in observations])
    midpoints = pairs.mean(axis=1)
    mid_projection = project_points(midpoints - origin, alignment, max_lateral_distance=2)
    ridge_projection = project_points(pairs.reshape(-1, 3) - origin, alignment, max_lateral_distance=2)
    if not (np.all(mid_projection.status == "valid") and np.all(ridge_projection.status == "valid")):
        raise ValueError("A withheld observation could not be projected onto the supplied reference")
    separations = np.abs(np.diff(ridge_projection.lateral.reshape(-1, 2), axis=1)).ravel()
    rows = []
    for index, annotation in enumerate(observations):
        rows.append({
            "station_m": annotation["nominal_station_m"],
            "chainage_m": float(mid_projection.chainage[index]),
            "midpoint_lateral_residual_m": float(mid_projection.lateral[index]),
            "midpoint_height_residual_m": float(mid_projection.height[index]),
            "ridge_centre_separation_m": float(separations[index]),
            "ridge_laterals_m": ridge_projection.lateral.reshape(-1, 2)[index].tolist(),
            "ridge_heights_m": ridge_projection.height.reshape(-1, 2)[index].tolist(),
        })
    metrics = {
        "withheld_pairs": len(rows),
        "max_abs_midpoint_lateral_m": float(np.max(np.abs(mid_projection.lateral))),
        "rms_midpoint_lateral_m": float(np.sqrt(np.mean(mid_projection.lateral ** 2))),
        "max_abs_midpoint_height_m": float(np.max(np.abs(mid_projection.height))),
        "rms_midpoint_height_m": float(np.sqrt(np.mean(mid_projection.height ** 2))),
        "min_ridge_centre_separation_m": float(separations.min()),
        "max_ridge_centre_separation_m": float(separations.max()),
        "separation_spread_m": float(np.ptp(separations)),
    }
    return rows, metrics


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--region", default=Path("outputs/real_region"), type=Path)
    args = parser.parse_args()
    summary = json.loads((args.region / "summary.json").read_text(encoding="utf-8"))
    if summary["source_sha256"] != SHA256 or summary["start"] != START.tolist() or summary["end"] != END.tolist():
        raise ValueError("Region provenance does not match the documented extraction")
    training = json.loads((args.region / "training_annotations.json").read_text(encoding="utf-8"))
    midpoints = _training_midpoints(training["records"])
    direction = (END - START) / np.linalg.norm(END - START)
    left = np.array([-direction[1], direction[0]])
    origin = np.array([*START, 7.75])
    vertices = _fit_reference(midpoints, direction, left)
    alignment = TrackAlignment(vertices - origin)
    reference = {
        "vertices_source": vertices.tolist(),
        "origin_source": origin.tolist(),
        "external_crs": "EPSG:3944+5720",
        "coordinate_provenance": "SNCF catalogue RGF93-CC44 / NGF-IGN69; source has no embedded CRS",
        "reference_provenance": "Supplied straight fit to six manually selected paired cap midpoints from stations 0,4,8,12,16,20 m; no holdout used. Not surveyed track truth.",
        "source_sha256": SHA256,
    }
    (args.region / "reference.json").write_text(json.dumps(reference, indent=2), encoding="utf-8")
    with np.load(args.region / "region.npz") as data:
        if len(data["xyz"]) != summary["count"]:
            raise ValueError("Region point count does not match extraction summary")
        observations = _withheld_pairs(data, args.region)
        rows, metrics = _residuals(observations, alignment, origin)
        projected = project_points(data["xyz"] - origin, alignment, max_lateral_distance=2)
        statuses, counts = np.unique(projected.status, return_counts=True)
        coverage = summarize_coverage(projected, alignment, interval_length=2, minimum_points=10)
    accepted = (
        metrics["withheld_pairs"] == len(WITHHELD_WINDOWS)
        and metrics["max_abs_midpoint_lateral_m"] <= MIDPOINT_LATERAL_LIMIT_M
        and metrics["max_abs_midpoint_height_m"] <= MIDPOINT_HEIGHT_LIMIT_M
        and metrics["separation_spread_m"] <= PAIR_SEPARATION_SPREAD_LIMIT_M
    )
    report = {
        "source_sha256": SHA256,
        "reference_length_m": alignment.length,
        "source_reference": reference,
        "training_midpoints_guide_m": midpoints.tolist(),
        "withheld_annotations": observations,
        "withheld_residuals": rows,
        "metrics": metrics,
        "annotation_consistency_limits_m": {
            "max_abs_midpoint_lateral": MIDPOINT_LATERAL_LIMIT_M,
            "max_abs_midpoint_height": MIDPOINT_HEIGHT_LIMIT_M,
            "separation_spread": PAIR_SEPARATION_SPREAD_LIMIT_M,
        },
        "annotation_consistency_pass": bool(accepted),
        "region_projection_counts": dict(zip(statuses.tolist(), counts.tolist())),
        "region_coverage": coverage,
        "limitations": "Observed paired elevated cap-like ridges support a candidate alignment only. Withheld sections are independently annotated from the same scan, not surveyed ground truth. Ridge-centre separation is not operational gauge. Coverage counts are observation presence only.",
        "attribution": "SNCF Réseau, Nuage de points 3D des infrastructures ferroviaires, ODbL 1.0",
    }
    (args.region / "reference_evaluation.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps({"metrics": metrics, "annotation_consistency_pass": bool(accepted), "region_projection_counts": report["region_projection_counts"]}, indent=2))
    return 0 if accepted else 2


if __name__ == "__main__":
    raise SystemExit(main())
