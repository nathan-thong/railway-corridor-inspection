"""Extract a bounded SNCF reference region. Outputs are local, not survey truth."""
import argparse
import base64
import hashlib
import json
import struct
import zlib
from pathlib import Path

import laspy
import numpy as np

START = np.array([1701642.47, 3111693.92])
END = np.array([1701654.41, 3111709.97])
SHA256 = "611ac42161dbf5fcac9552465be13484e857a9409fc1a3041416a09158b24f8d"


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def png_uri(rgb):
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xffffffff)
    height, width, _ = rgb.shape
    raw = b"".join(b"\0" + row.tobytes() for row in rgb)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b"")
    return "data:image/png;base64," + base64.b64encode(png).decode("ascii")


def plot(path, x, y, color, bounds, title, xlabel, ylabel, markers=()):
    width, height = 900, 420
    xmin, xmax, ymin, ymax = bounds
    image = np.full((height, width, 3), 248, dtype=np.uint8)
    ix = np.clip(((x-xmin)/(xmax-xmin)*(width-1)).astype(int), 0, width-1)
    iy = np.clip(((ymax-y)/(ymax-ymin)*(height-1)).astype(int), 0, height-1)
    shade = np.clip(color * 200 + 30, 0, 230).astype(np.uint8)
    image[iy, ix, 0] = shade
    image[iy, ix, 1] = shade
    image[iy, ix, 2] = shade
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="1040" height="535" viewBox="0 0 1040 535">',
             '<rect width="1040" height="535" fill="white"/>',
             f'<image x="85" y="35" width="900" height="420" href="{png_uri(image)}"/>',
             f'<text x="85" y="24" font-size="16">{title}</text>']
    for i in range(11):
        px = 85 + i*90
        value = xmin + (xmax-xmin)*i/10
        parts.append(f'<text x="{px}" y="474" font-size="12" text-anchor="middle">{value:.2f}</text>')
    for i in range(6):
        py = 35 + i*84
        value = ymax - (ymax-ymin)*i/5
        parts.append(f'<text x="78" y="{py+4}" font-size="12" text-anchor="end">{value:.2f}</text>')
    for mx, my, label in markers:
        px = 85 + (mx - xmin) / (xmax - xmin) * (width - 1)
        py = 35 + (ymax - my) / (ymax - ymin) * (height - 1)
        parts.append(f'<circle cx="{px:.2f}" cy="{py:.2f}" r="7" fill="none" stroke="#b91c1c" stroke-width="2"/>')
        parts.append(f'<text x="{px+12:.2f}" y="{py-12:.2f}" font-size="13" fill="#991b1b">{label}</text>')
    parts.extend([f'<text x="530" y="500" text-anchor="middle">{xlabel}</text>',
                  f'<text transform="translate(16 245) rotate(-90)" text-anchor="middle">{ylabel}</text>',
                  '<text x="85" y="523" font-size="11" fill="#555">Source: SNCF Réseau, Nuage de points 3D des infrastructures ferroviaires (ODbL 1.0). Candidate annotations only.</text>',
                  '</svg>'])
    path.write_text("\n".join(parts), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("--output", type=Path, default=Path("outputs/real_region"))
    args = parser.parse_args()
    if digest(args.source) != SHA256:
        raise ValueError("Source checksum does not match documented SNCF file")
    args.output.mkdir(parents=True, exist_ok=True)
    direction = END - START
    length = float(np.linalg.norm(direction))
    direction /= length
    left = np.array([-direction[1], direction[0]])
    batches = {}
    dimensions = ["intensity", "classification", "return_number", "number_of_returns", "gps_time",
                  "scan_angle_rank", "point_source_id", "red", "green", "blue"]
    with laspy.open(args.source) as reader:
        for points in reader.chunk_iterator(500_000):
            xyz = np.column_stack((points.x, points.y, points.z))
            relative = xyz[:, :2] - START
            station = relative @ direction
            offset = relative @ left
            mask = (station >= 0) & (station <= length) & (np.abs(offset) <= 5)
            if not mask.any():
                continue
            values = dict(xyz=xyz[mask], station=station[mask], offset=offset[mask])
            for dim in dimensions:
                values[dim] = np.asarray(points[dim])[mask].copy()
            for key, value in values.items():
                batches.setdefault(key, []).append(value)
    data = {key: np.concatenate(values) for key, values in batches.items()}
    if not data:
        raise ValueError("No points in region")
    if digest(args.source) != SHA256:
        raise ValueError("Source changed during extraction")
    np.savez_compressed(args.output / "region.npz", **data)
    z = data["xyz"][:, 2]
    zmin, zmax = float(z.min()), float(z.max())
    color = (z-zmin)/max(zmax-zmin, 1e-9)
    plot(args.output / "plan.svg", data["station"], data["offset"], color,
         (0, length, -5, 5), "Plan, grayscale by source Z", "Station (m)", "Left offset (m)")
    for station in range(0, 21, 2):
        mask = np.abs(data["station"] - station) <= 0.5
        if not mask.any():
            continue
        zz = z[mask]
        plot(args.output / f"profile_{station:02}.svg", data["offset"][mask], zz,
             (data["station"][mask]-station+0.5), (-5, 5, float(zz.min())-0.02, float(zz.max())+0.02),
             f"Station {station} m, +/- 0.5 m, grayscale by station", "Left offset (m)", "Source Z (m)")
    summary = dict(source_sha256=SHA256, start=START.tolist(), end=END.tolist(), length_m=length,
                   width_each_side_m=5, count=len(z), z_range=[zmin,zmax],
                   station_range=[float(data["station"].min()),float(data["station"].max())],
                   offset_range=[float(data["offset"].min()),float(data["offset"].max())],
                   dimensions=list(data), coordinate_provenance="Catalogue EPSG:3944+5720; embedded CRS absent",
                   attribution="SNCF Réseau, Nuage de points 3D des infrastructures ferroviaires, ODbL 1.0",
                   guide_only=True, profile_half_width_m=0.5,
                   training_stations=[0,4,8,12,16,20], withheld_stations=[2,6,10,14,18])
    (args.output / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))
    annotate_training(data, args.output)



# Manual cap windows selected from unsmoothed training profiles only.
TRAIN_WINDOWS = [(0, -3.10, -1.60), (4, -3.18, -1.67), (8, -3.28, -1.77),
                 (12, -3.40, -1.88), (16, -3.48, -1.98), (20, -3.60, -2.08)]


def annotate_training(data, output):
    direction = END - START
    direction /= np.linalg.norm(direction)
    left = np.array([-direction[1], direction[0]])
    records = []
    z = data["xyz"][:, 2]
    station = data["station"]
    offset = data["offset"]
    for s, first, second in TRAIN_WINDOWS:
        for centre in (first, second):
            mask = ((np.abs(station-s) <= 0.5) & (np.abs(offset-centre) <= 0.1)
                    & (z >= 7.72) & (z <= 7.80))
            if not mask.any():
                raise ValueError(f"Empty training cap at {s}, {centre}")
            st, off, height = (float(np.median(v[mask])) for v in (station, offset, z))
            xy = START + st * direction + off * left
            records.append(dict(training_station=s, window_centre_offset=centre,
                                count=int(mask.sum()), median_station=st, median_offset=off,
                                median_z=height, source_xyz=[float(xy[0]), float(xy[1]), height]))
        mask = ((np.abs(station-s) <= 0.5) & (offset >= -4) & (offset <= -1)
                & (z >= 7.3) & (z <= 8.1))
        plot(output / f"zoom_train_{s:02}.svg", offset[mask], z[mask],
             station[mask]-s+0.5, (-4,-1,7.3,8.1), f"Training station {s}",
             "Offset (m)", "Source Z (m)",
             [(record["median_offset"], record["median_z"], f"Candidate {i}")
              for i, record in enumerate(records[-2:], 1)])
    result = dict(rule="Manually selected ridge windows from unsmoothed training profiles; "
                  "within station +/-0.5 m and offset centre +/-0.1 m, retain Z in [7.72,7.80] m. "
                  "Report independent coordinate medians; reconstruct source XY from median station and offset.",
                  limitations="Candidate rail-head-like caps only. Window choices and elevation gate are "
                  "manual and dataset-specific. Medians are not surveyed rail centres. Endpoint windows "
                  "are truncated by extraction limits. No withheld stations used.", records=records)
    (output / "training_annotations.json").write_text(json.dumps(result, indent=2), encoding="utf-8")



if __name__ == "__main__":
    main()
