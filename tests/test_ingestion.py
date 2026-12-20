import json
import struct
import subprocess
import sys

import laspy
import numpy as np
import pytest
from pyproj import CRS

from corridorlens.ingestion import IngestionError, inspect_lidar


COORDINATES = np.array([
    [1700000.001, 3100000.003, 10.002],
    [1700000.007, 3100000.002, 11.001],
    [1700000.004, 3100000.008, 9.997],
])


def write_cloud(path, *, with_crs=True, coordinates=COORDINATES):
    header = laspy.LasHeader(point_format=3, version="1.2")
    header.scales = np.array([0.001, 0.001, 0.001])
    header.offsets = np.array([1700000.0, 3100000.0, 0.0])
    if with_crs:
        header.add_crs(CRS.from_epsg(3944))
    cloud = laspy.LasData(header)
    cloud.x, cloud.y, cloud.z = coordinates.T
    cloud.intensity = np.arange(len(coordinates), dtype=np.uint16)
    cloud.write(path)
    return path


@pytest.mark.parametrize("suffix", [".las", ".laz"])
def test_reads_coordinates_and_metadata(tmp_path, suffix):
    source = write_cloud(tmp_path / f"railway{suffix}")

    result = inspect_lidar(source, chunk_size=2)

    assert result["point_count"] == result["decoded_point_count"] == 3
    assert result["bounds"]["min"] == pytest.approx(COORDINATES.min(axis=0), rel=0, abs=1e-8)
    assert result["bounds"]["max"] == pytest.approx(COORDINATES.max(axis=0), rel=0, abs=1e-8)
    assert result["header_bounds"] == result["bounds"]
    assert result["scales"] == pytest.approx([0.001, 0.001, 0.001])
    assert result["offsets"] == [1700000.0, 3100000.0, 0.0]
    assert result["las_version"] == "1.2"
    assert result["point_format"] == 3
    assert result["compressed"] is (suffix == ".laz")
    assert set(["X", "Y", "Z", "intensity", "classification", "gps_time", "red", "green", "blue"]) <= set(result["dimensions"])
    assert CRS.from_wkt(result["crs"]["wkt"]).equals(CRS.from_epsg(3944))
    assert result["crs"]["axis_units"]
    assert "missing_crs" not in result["warnings"]
    assert json.loads(json.dumps(result, allow_nan=False)) == result


def test_unknown_crs_is_reported_and_coordinates_preserved(tmp_path):
    source = write_cloud(tmp_path / "unknown_crs.las", with_crs=False)

    result = inspect_lidar(source, chunk_size=1)

    assert result["crs"] is None
    assert "missing_crs" in result["warnings"]
    assert result["bounds"]["min"] == pytest.approx(COORDINATES.min(axis=0), rel=0, abs=1e-8)


def test_empty_file_has_explicit_warning(tmp_path):
    source = write_cloud(tmp_path / "empty.las", coordinates=np.empty((0, 3)))

    result = inspect_lidar(source)

    assert result["point_count"] == result["decoded_point_count"] == 0
    assert "empty_point_cloud" in result["warnings"]
    assert result["bounds"] is None
    assert json.loads(json.dumps(result, allow_nan=False)) == result


def test_detects_header_bounds_inconsistent_with_decoded_points(tmp_path):
    source = write_cloud(tmp_path / "incorrect_header.las")
    # LAS 1.2 stores the maximum X extent as an eight-byte float at byte 179.
    with source.open("r+b") as handle:
        handle.seek(179)
        handle.write(struct.pack("<d", 1800000.0))

    result = inspect_lidar(source)

    assert "header_bounds_mismatch" in result["warnings"]
    assert result["header_bounds"]["max"][0] == 1800000.0
    assert result["bounds"]["max"][0] == pytest.approx(1700000.007, rel=0, abs=1e-8)


def test_nonfinite_header_bounds_are_unknown(tmp_path):
    source = write_cloud(tmp_path / "invalid_bounds.las")
    with source.open("r+b") as handle:
        handle.seek(179)
        handle.write(struct.pack("<d", float("nan")))

    result = inspect_lidar(source)

    assert "invalid_header_bounds" in result["warnings"]
    assert result["header_bounds"] is None
    assert result["bounds"]["max"] == pytest.approx(COORDINATES.max(axis=0), rel=0, abs=1e-8)


def test_invalid_coordinate_scale_rejected(tmp_path):
    source = write_cloud(tmp_path / "invalid_scale.las")
    # LAS 1.2 stores the X scale factor at byte 131.
    with source.open("r+b") as handle:
        handle.seek(131)
        handle.write(struct.pack("<d", 0.0))

    with pytest.raises(IngestionError):
        inspect_lidar(source)


@pytest.mark.parametrize("filename, payload", [("missing.las", None), ("invalid.las", b"not a LAS file")])
def test_invalid_file_raises_ingestion_error(tmp_path, filename, payload):
    source = tmp_path / filename
    if payload is not None:
        source.write_bytes(payload)

    with pytest.raises(IngestionError):
        inspect_lidar(source)


def test_truncated_laz_returns_clear_error(tmp_path):
    coordinates = np.tile(COORDINATES, (100, 1))
    source = write_cloud(tmp_path / "truncated.laz", coordinates=coordinates)
    source.write_bytes(source.read_bytes()[:-1])

    with pytest.raises(IngestionError):
        inspect_lidar(source)

    run = subprocess.run(
        [sys.executable, "-m", "corridorlens", "ingest", str(source)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert run.returncode == 2
    assert "Error:" in run.stderr
    assert "Traceback" not in run.stderr


@pytest.mark.parametrize("chunk_size", [0, -1])
def test_chunk_size_must_be_positive(tmp_path, chunk_size):
    source = write_cloud(tmp_path / "valid.las")

    with pytest.raises(ValueError):
        inspect_lidar(source, chunk_size=chunk_size)


def test_chunking_does_not_change_report(tmp_path):
    source = write_cloud(tmp_path / "railway.laz")

    single = inspect_lidar(source, chunk_size=1)
    partial = inspect_lidar(source, chunk_size=2)
    complete = inspect_lidar(source, chunk_size=100)

    assert single == partial == complete


def test_cli_ingest_reports_metadata_as_json(tmp_path):
    source = write_cloud(tmp_path / "railway.las")

    run = subprocess.run(
        [sys.executable, "-m", "corridorlens", "ingest", str(source)],
        capture_output=True,
        text=True,
        check=True,
    )

    result = json.loads(run.stdout)
    assert result["decoded_point_count"] == 3
    assert result["crs"] is not None


def test_cli_invalid_input_returns_error(tmp_path):
    run = subprocess.run(
        [sys.executable, "-m", "corridorlens", "ingest", str(tmp_path / "missing.las")],
        capture_output=True,
        text=True,
        check=False,
    )

    assert run.returncode == 2
    assert run.stderr.strip()


def test_cli_synthetic_demo_is_deterministic():
    reports = []
    for chunk_size in (1, 100):
        run = subprocess.run(
            [sys.executable, "-m", "corridorlens", "demo", "--chunk-size", str(chunk_size)],
            capture_output=True,
            text=True,
            check=True,
        )
        reports.append(json.loads(run.stdout))

    assert reports[0] == reports[1]
    assert reports[0]["decoded_point_count"] == 64
    assert reports[0]["bounds"]["min"] == [0.0, -0.75, 0.0]
    assert reports[0]["bounds"]["max"] == pytest.approx([15.5, 0.75, 0.155])
    assert reports[0]["crs"] is None
    assert "missing_crs" in reports[0]["warnings"]
