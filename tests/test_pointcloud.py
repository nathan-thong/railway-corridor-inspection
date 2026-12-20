import os
import struct

import laspy
import numpy as np
import pytest
from laspy.vlrs.vlrlist import VLRList
from pyproj import CRS

from corridorlens.ingestion import inspect_lidar
from corridorlens.pointcloud import prepare_point_cloud


XYZ = np.array([
    [1700000.001, 3100000.003, 10.002],
    [1700000.007, 3100000.002, 11.001],
    [1700000.004, 3100000.008, 9.997],
])
ORIGIN = (1700000.0, 3100000.0, 10.0)
PROVENANCE = "Synthetic fixture coordinates specified by this test."


def write_cloud(path, *, crs=None, xyz=XYZ):
    header = laspy.LasHeader(point_format=6, version="1.4")
    header.scales = np.full(3, 0.001)
    header.offsets = np.array([1700000.0, 3100000.0, 0.0])
    if crs is not None:
        header.add_crs(CRS.from_user_input(crs))
    cloud = laspy.LasData(header)
    cloud.x, cloud.y, cloud.z = xyz.T
    cloud.write(path)
    return path


@pytest.mark.parametrize("suffix", [".las", ".laz"])
def test_local_chunks_and_inverse(tmp_path, suffix):
    path = write_cloud(tmp_path / ("cloud" + suffix))
    reports = []
    for size in (1, 2, 100):
        prepared = prepare_point_cloud(
            path, origin=ORIGIN, local_metric=True, provenance=PROVENANCE, chunk_size=size
        )
        reports.append(prepared.report)
        assert prepared.frame.origin == ORIGIN
        assert prepared.frame.provenance == PROVENANCE
        assert prepared.frame.horizontal_unit == prepared.frame.vertical_unit == "metre"
        chunks = list(prepared.iter_local_xyz())
        assert all(0 < len(chunk) <= size for chunk in chunks)
        local = np.concatenate(chunks)
        np.testing.assert_allclose(local, XYZ - ORIGIN, rtol=0, atol=1e-8)
        np.testing.assert_allclose(prepared.frame.to_source(local), XYZ, rtol=0, atol=1e-8)
        np.testing.assert_array_equal(np.concatenate(list(prepared.iter_local_xyz())), local)
    assert reports[0] == reports[1] == reports[2] == inspect_lidar(path)


def test_external_compound_crs_resolves_missing_metadata(tmp_path):
    path = write_cloud(tmp_path / "cloud.las")
    prepared = prepare_point_cloud(
        path, origin=ORIGIN, external_crs="EPSG:3944+5720", provenance=PROVENANCE
    )
    assert prepared.frame.embedded_crs is None
    assert prepared.frame.external_crs is not None
    assert prepared.frame.provenance == PROVENANCE
    assert "missing_crs" in prepared.report["warnings"]


def test_embedded_compound_crs_is_sufficient(tmp_path):
    path = write_cloud(tmp_path / "cloud.las", crs="EPSG:3944+5720")
    prepared = prepare_point_cloud(path, origin=ORIGIN)
    assert prepared.frame.embedded_crs is not None
    assert prepared.frame.external_crs is None


def test_source_change_after_audit_is_rejected(tmp_path):
    path = write_cloud(tmp_path / "cloud.las")
    prepared = prepare_point_cloud(path, origin=ORIGIN, local_metric=True, provenance=PROVENANCE)
    with path.open("ab") as handle:
        handle.write(b"changed")
    with pytest.raises(ValueError, match="changed"):
        list(prepared.iter_local_xyz())


def test_same_size_source_edit_with_restored_timestamp_is_rejected(tmp_path):
    path = write_cloud(tmp_path / "cloud.las")
    prepared = prepare_point_cloud(path, origin=ORIGIN, local_metric=True, provenance=PROVENANCE)
    stat = path.stat()
    # Change a point's intensity without changing the file length or timestamp.
    with laspy.open(path) as reader:
        point_offset = reader.header.offset_to_point_data
    with path.open("r+b") as handle:
        handle.seek(point_offset + 12)
        handle.write(b"\x7f\x00")
    os.utime(path, ns=(stat.st_atime_ns, stat.st_mtime_ns))
    assert path.stat().st_size == stat.st_size
    assert path.stat().st_mtime_ns == stat.st_mtime_ns
    with pytest.raises(ValueError, match="changed"):
        next(prepared.iter_local_xyz())


def test_underdeclared_las_count_with_matching_bounds_is_rejected(tmp_path):
    # Repeating the first record preserves bounds when the last record is omitted.
    xyz = np.concatenate([XYZ, XYZ[:1]])
    path = write_cloud(tmp_path / "underdeclared.las", xyz=xyz)
    with path.open("r+b") as handle:
        # LAS 1.4 extended number of point records.
        handle.seek(247)
        handle.write(struct.pack("<Q", len(xyz) - 1))
    report = inspect_lidar(path)
    assert report["header_bounds"] == report["bounds"]
    assert "unexpected_trailing_point_data" in report["warnings"]
    with pytest.raises(ValueError):
        prepare_point_cloud(path, origin=ORIGIN, local_metric=True, provenance=PROVENANCE)


def test_embedded_2d_requires_vertical_evidence(tmp_path):
    path = write_cloud(tmp_path / "cloud.las", crs="EPSG:3944")
    with pytest.raises(ValueError):
        prepare_point_cloud(path, origin=ORIGIN)
    with pytest.raises(ValueError):
        prepare_point_cloud(path, origin=ORIGIN, local_metric=True, provenance=PROVENANCE)
    prepared = prepare_point_cloud(
        path, origin=ORIGIN, external_crs="EPSG:3944+5720", provenance=PROVENANCE
    )
    assert prepared.frame.embedded_crs is not None


@pytest.mark.parametrize("external_crs", ["EPSG:2154+5720", "EPSG:4326", "EPSG:2263", "not a CRS"])
def test_conflicting_or_nonmetric_crs_rejected(tmp_path, external_crs):
    path = write_cloud(tmp_path / "cloud.las", crs="EPSG:3944")
    with pytest.raises(ValueError):
        prepare_point_cloud(path, origin=ORIGIN, external_crs=external_crs, provenance=PROVENANCE)


def test_unknown_units_and_missing_provenance_rejected(tmp_path):
    path = write_cloud(tmp_path / "cloud.las")
    for options in ({}, {"local_metric": True}, {"external_crs": "EPSG:3944+5720"}):
        with pytest.raises(ValueError):
            prepare_point_cloud(path, origin=ORIGIN, **options)


@pytest.mark.parametrize("external_crs", ["EPSG:4326", "EPSG:2263", "EPSG:26918+6360"])
def test_external_crs_requires_metric_projected_and_vertical_axes(tmp_path, external_crs):
    path = write_cloud(tmp_path / "cloud.las")
    with pytest.raises(ValueError):
        prepare_point_cloud(path, origin=ORIGIN, external_crs=external_crs, provenance=PROVENANCE)


@pytest.mark.parametrize("origin", [(0, 0), (0, 0, float("nan")), (0, float("inf"), 0)])
def test_invalid_origin_rejected(tmp_path, origin):
    path = write_cloud(tmp_path / "cloud.las")
    with pytest.raises(ValueError):
        prepare_point_cloud(path, origin=origin, local_metric=True, provenance=PROVENANCE)


def test_empty_and_truncated_records_rejected(tmp_path):
    empty = write_cloud(tmp_path / "empty.las", xyz=np.empty((0, 3)))
    truncated = write_cloud(tmp_path / "truncated.las")
    with truncated.open("r+b") as handle:
        handle.truncate(truncated.stat().st_size - laspy.PointFormat(6).size)
    for path in (empty, truncated):
        with pytest.raises(ValueError):
            prepare_point_cloud(path, origin=ORIGIN, local_metric=True, provenance=PROVENANCE)


@pytest.mark.parametrize("bound", [float("nan"), 1800000.0])
def test_bad_header_bounds_rejected(tmp_path, bound):
    path = write_cloud(tmp_path / "bad_bounds.las")
    with path.open("r+b") as handle:
        handle.seek(179)
        handle.write(struct.pack("<d", bound))
    with pytest.raises(ValueError):
        prepare_point_cloud(path, origin=ORIGIN, local_metric=True, provenance=PROVENANCE)


@pytest.mark.parametrize("declaration", ["false", "true", 1, 0, None])
def test_local_metric_requires_boolean(tmp_path, declaration):
    path = write_cloud(tmp_path / "cloud.las")
    with pytest.raises(ValueError):
        prepare_point_cloud(path, origin=ORIGIN, local_metric=declaration, provenance=PROVENANCE)


def test_zero_evlr_count_cannot_hide_undeclared_point(tmp_path):
    path = write_cloud(tmp_path / "hidden.las", xyz=np.concatenate([XYZ[:2], XYZ[:1]]))
    with laspy.open(path) as reader:
        declared_end = reader.header.offset_to_point_data + 2 * reader.header.point_format.size
    with path.open("r+b") as handle:
        handle.seek(235)  # First EVLR offset, followed by EVLR count.
        handle.write(struct.pack("<QI", declared_end, 0))
        handle.seek(247)
        handle.write(struct.pack("<Q", 2))
    with pytest.raises(ValueError):
        prepare_point_cloud(path, origin=ORIGIN, local_metric=True, provenance=PROVENANCE)


def test_valid_evlr_after_points_is_accepted(tmp_path):
    path = write_cloud(tmp_path / "with_evlr.las")
    cloud = laspy.read(path)
    cloud.evlrs = VLRList([laspy.VLR("test", 42, record_data=b"metadata")])
    cloud.write(path)
    prepared = prepare_point_cloud(path, origin=ORIGIN, local_metric=True, provenance=PROVENANCE)
    assert sum(len(chunk) for chunk in prepared.iter_local_xyz()) == len(XYZ)
