"""Decode LAS/LAZ data in bounded chunks and audit its spatial metadata."""

from pathlib import Path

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


def inspect_lidar(path: str | Path, *, chunk_size: int = 1_000_000) -> dict:
    """Read every point and return metadata, observed bounds and quality warnings.

    XYZ coordinates stay in their source units and frame. Only a chunk at a time
    is decoded, and no source CRS is inferred from the magnitude of coordinates.
    """
    if not isinstance(chunk_size, int) or chunk_size <= 0:
        raise ValueError("chunk_size must be a positive integer")
    path = Path(path)
    if path.suffix.lower() not in {".las", ".laz"}:
        raise IngestionError("Expected a .las or .laz file")

    try:
        with laspy.open(path) as reader:
            header = reader.header
            if not np.all(np.isfinite(header.scales)) or np.any(header.scales <= 0):
                raise IngestionError("Coordinate scales must be finite and positive")
            if not np.all(np.isfinite(header.offsets)):
                raise IngestionError("Coordinate offsets must be finite")

            warnings = []
            crs = _crs_metadata(header, warnings)
            minimum = np.full(3, np.inf)
            maximum = np.full(3, -np.inf)
            count = 0
            for points in reader.chunk_iterator(chunk_size):
                if len(points) == 0:
                    continue
                for axis, values in enumerate((points.x, points.y, points.z)):
                    coordinates = np.asarray(values)
                    if not np.all(np.isfinite(coordinates)):
                        raise IngestionError("Decoded coordinates contain non-finite values")
                    minimum[axis] = min(minimum[axis], coordinates.min())
                    maximum[axis] = max(maximum[axis], coordinates.max())
                count += len(points)

            if count != header.point_count:
                warnings.append("point_count_mismatch")
            if count == 0:
                warnings.append("empty_point_cloud")
            header_bounds_valid = np.all(np.isfinite(header.mins)) and np.all(np.isfinite(header.maxs))
            if not header_bounds_valid or np.any(header.mins > header.maxs):
                warnings.append("invalid_header_bounds")
            elif count and not (
                np.allclose(minimum, header.mins, rtol=0, atol=header.scales / 2)
                and np.allclose(maximum, header.maxs, rtol=0, atol=header.scales / 2)
            ):
                warnings.append("header_bounds_mismatch")

            return {
                "source": path.name,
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
    except IngestionError:
        raise
    except (OSError, ValueError, laspy.errors.LaspyException, lazrs.LazrsError, EOFError) as exc:
        raise IngestionError(f"Could not ingest {path.name}: {exc}") from exc
