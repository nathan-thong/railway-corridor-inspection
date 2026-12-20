"""Decode LAS/LAZ data in bounded chunks and audit its spatial metadata."""

from contextlib import contextmanager
from pathlib import Path
import struct

import laspy
import lazrs
import numpy as np
from pyproj.exceptions import CRSError


class IngestionError(ValueError):
    """An unreadable or invalid point cloud."""


def _bounds(minimum, maximum):
    return {"min": minimum.tolist(), "max": maximum.tolist()}


def _crs_metadata(header, warnings):
    try:
        crs = header.parse_crs()
    except (CRSError, ValueError):
        warnings.append("invalid_crs")
        return None
    if crs is None:
        warnings.append("missing_crs")
        return None
    return {
        "wkt": crs.to_wkt(),
        "authority": list(crs.to_authority()) if crs.to_authority() else None,
        "axis_units": [axis.unit_name for axis in crs.axis_info],
    }


@contextmanager
def _open_lidar(path, chunk_size):
    if not isinstance(chunk_size, int) or chunk_size <= 0:
        raise ValueError("chunk_size must be a positive integer")
    path = Path(path)
    if path.suffix.lower() not in {".las", ".laz"}:
        raise IngestionError("Expected a .las or .laz file")

    try:
        with laspy.open(path, read_evlrs=False) as reader:
            header = reader.header
            if not np.all(np.isfinite(header.scales)) or np.any(header.scales <= 0):
                raise IngestionError("Coordinate scales must be finite and positive")
            if not np.all(np.isfinite(header.offsets)):
                raise IngestionError("Coordinate offsets must be finite")
            yield reader
    except IngestionError:
        raise
    except (OSError, ValueError, laspy.errors.LaspyException, lazrs.LazrsError, EOFError) as exc:
        raise IngestionError(f"Could not ingest {path.name}: {exc}") from exc


def _xyz_chunks(reader, chunk_size):
    for points in reader.chunk_iterator(chunk_size):
        if len(points) == 0:
            continue
        xyz = np.column_stack((points.x, points.y, points.z))
        if not np.all(np.isfinite(xyz)):
            raise IngestionError("Decoded coordinates contain non-finite values")
        yield xyz


def iter_lidar_xyz(path: str | Path, *, chunk_size: int = 1_000_000):
    """Yield decoded source XYZ arrays; geometry must first check eligibility."""
    with _open_lidar(path, chunk_size) as reader:
        yield from _xyz_chunks(reader, chunk_size)


def _evlr_starts(path, start, count, file_size):
    """Check extended-record headers and payload extents without reading payloads."""
    if count < 1 or start < 1 or count > (file_size - start) // 60:
        return None
    starts = []
    with Path(path).open("rb") as file:
        for _ in range(count):
            if start + 60 > file_size:
                return None
            starts.append(start)
            file.seek(start)
            record_header = file.read(60)
            if len(record_header) != 60:
                return None
            payload_length = struct.unpack_from("<Q", record_header, 20)[0]
            start += 60 + payload_length
            if start > file_size:
                return None
    return starts


def _following_section_boundary(path, header, warnings):
    """Use only consistent, structurally bounded following sections as point boundaries."""
    file_size = Path(path).stat().st_size
    declared_end = header.offset_to_point_data + header.point_count * header.point_format.size
    minimum_offset = header.offset_to_point_data if header.are_points_compressed else declared_end
    evlr_offset = header.start_of_first_evlr
    evlr_count = header.number_of_evlrs
    waveform_offset = header.start_of_waveform_data_packet_record
    sections = [file_size]
    starts = []
    valid = bool(evlr_offset) == bool(evlr_count)
    if evlr_count and valid:
        starts = _evlr_starts(path, evlr_offset, evlr_count, file_size)
        valid = evlr_offset >= minimum_offset and starts is not None
        if valid:
            sections.append(evlr_offset)

    if waveform_offset or header.global_encoding.waveform_data_packets_internal:
        waveform_valid = (
            header.global_encoding.waveform_data_packets_internal
            and header.point_format.id in {4, 5, 9, 10}
            and waveform_offset >= minimum_offset
            and waveform_offset > 0
        )
        if waveform_valid and header.version.minor >= 4:
            waveform_valid = starts is not None and waveform_offset in starts
        elif waveform_valid:
            waveform_valid = _evlr_starts(path, waveform_offset, 1, file_size) is not None
        if waveform_valid:
            sections.append(waveform_offset)
        valid = valid and waveform_valid

    if not valid:
        warnings.append("invalid_following_section_metadata")
        return file_size, False
    return min(sections), True


def inspect_lidar(path: str | Path, *, chunk_size: int = 1_000_000) -> dict:
    """Read every point and return metadata, observed bounds and quality warnings.

    XYZ coordinates stay in their source units and frame. Only a chunk at a time
    is decoded, and no source CRS is inferred from the magnitude of coordinates.
    """
    with _open_lidar(path, chunk_size) as reader:
        header = reader.header

        warnings = []
        boundary, valid_sections = _following_section_boundary(path, header, warnings)
        if valid_sections and header.number_of_evlrs:
            reader.read_evlrs()
        crs = _crs_metadata(header, warnings)
        minimum = np.full(3, np.inf)
        maximum = np.full(3, -np.inf)
        count = 0
        for xyz in _xyz_chunks(reader, chunk_size):
            minimum = np.minimum(minimum, xyz.min(axis=0))
            maximum = np.maximum(maximum, xyz.max(axis=0))
            count += len(xyz)

        if count != header.point_count:
            warnings.append("point_count_mismatch")
        if count == 0:
            warnings.append("empty_point_cloud")
        if not header.are_points_compressed:
            # A LAS header can underdeclare its count; laspy then stops early.
            # Compare the declared point-data extent with the next known section
            # or EOF. Unexpected padding is also unresolved and worth warning on.
            declared_end = header.offset_to_point_data + header.point_count * header.point_format.size
            if declared_end < boundary:
                warnings.append("unexpected_trailing_point_data")
        header_bounds_valid = np.all(np.isfinite(header.mins)) and np.all(np.isfinite(header.maxs))
        if not header_bounds_valid or np.any(header.mins > header.maxs):
            warnings.append("invalid_header_bounds")
        elif count and not (
            np.allclose(minimum, header.mins, rtol=0, atol=header.scales / 2)
            and np.allclose(maximum, header.maxs, rtol=0, atol=header.scales / 2)
        ):
            warnings.append("header_bounds_mismatch")

        return {
            "source": Path(path).name,
            "las_version": str(header.version),
            "point_format": header.point_format.id,
            "compressed": header.are_points_compressed,
            "point_count": header.point_count,
            "decoded_point_count": count,
            "header_bounds": _bounds(header.mins, header.maxs) if header_bounds_valid else None,
            "bounds": _bounds(minimum, maximum) if count else None,
            "scales": header.scales.tolist(),
            "offsets": header.offsets.tolist(),
            "dimensions": list(header.point_format.dimension_names),
            "crs": crs,
            "warnings": warnings,
        }
