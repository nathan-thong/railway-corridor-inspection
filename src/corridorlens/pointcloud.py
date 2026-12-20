"""Prepare an eligible point cloud for geometry in a traceable local metric frame."""

from dataclasses import dataclass
from hashlib import file_digest
from pathlib import Path

import numpy as np
from pyproj import CRS
from pyproj.exceptions import CRSError

from corridorlens.ingestion import inspect_lidar, iter_lidar_xyz


class GeometryInputError(ValueError):
    """The source or coordinate provenance cannot support geometry processing."""


def _finite_xyz(values):
    xyz = np.asarray(values, dtype=float)
    if xyz.ndim == 0 or xyz.shape[-1] != 3 or not np.all(np.isfinite(xyz)):
        raise GeometryInputError("Expected finite XYZ coordinates")
    return xyz


@dataclass(frozen=True)
class CoordinateFrame:
    """A translation only, retaining source CRS and its separate provenance."""

    origin: tuple[float, float, float]
    embedded_crs: str | None
    external_crs: str | None
    provenance: str | None
    horizontal_unit: str = "metre"
    vertical_unit: str = "metre"

    def to_local(self, source_xyz):
        return _finite_xyz(source_xyz) - self.origin

    def to_source(self, local_xyz):
        return _finite_xyz(local_xyz) + self.origin


def _metric_crs(crs):
    axes = crs.axis_info
    if (
        not crs.is_projected
        or len(axes) != 3
        or [axis.direction.lower() for axis in axes] != ["east", "north", "up"]
        or any(axis.unit_conversion_factor != 1.0 for axis in axes)
    ):
        raise GeometryInputError("Geometry requires verified east, north and up axes in metres")


def _coordinate_frame(report, origin, external_crs, provenance, local_metric):
    origin = _finite_xyz(origin)
    if origin.shape != (3,):
        raise GeometryInputError("Origin must contain three finite coordinates")
    supplied = external_crs is not None or local_metric
    if supplied and (not isinstance(provenance, str) or not provenance.strip()):
        raise GeometryInputError("Explicit coordinate provenance is required")
    if local_metric and (report["crs"] is not None or external_crs is not None):
        raise GeometryInputError("A local metric declaration cannot replace a CRS")

    try:
        embedded = CRS.from_wkt(report["crs"]["wkt"]) if report["crs"] else None
        external = CRS.from_user_input(external_crs) if external_crs is not None else None
    except (CRSError, ValueError) as exc:
        raise GeometryInputError(f"Invalid coordinate reference system: {exc}") from exc

    if embedded is not None and external is not None:
        same_horizontal = embedded.to_2d().equals(external.to_2d())
        same_full = len(embedded.axis_info) == 2 or embedded.equals(external)
        if not same_horizontal or not same_full:
            raise GeometryInputError("Embedded and external CRS conflict")
    effective_crs = external if external is not None else embedded
    if effective_crs is not None:
        _metric_crs(effective_crs)
    elif not local_metric:
        raise GeometryInputError("Metric coordinate provenance is unknown")

    return CoordinateFrame(
        origin=tuple(float(value) for value in origin),
        embedded_crs=embedded.to_wkt() if embedded is not None else None,
        external_crs=external.to_wkt() if external is not None else None,
        provenance=provenance,
    )


def _fingerprint(path):
    try:
        before = path.stat()
        with path.open("rb") as file:
            digest = file_digest(file, "sha256").hexdigest()
        after = path.stat()
    except OSError as exc:
        raise GeometryInputError(f"Cannot access point cloud: {exc}") from exc
    if (before.st_size, before.st_mtime_ns) != (after.st_size, after.st_mtime_ns):
        raise GeometryInputError("Source changed while checking its identity")
    return after.st_size, after.st_mtime_ns, digest


@dataclass(frozen=True)
class PreparedPointCloud:
    path: Path
    report: dict
    frame: CoordinateFrame
    chunk_size: int
    _source_fingerprint: tuple[int, int, str]

    @property
    def source_sha256(self) -> str:
        return self._source_fingerprint[2]

    def iter_local_xyz(self):
        if _fingerprint(self.path) != self._source_fingerprint:
            raise GeometryInputError("Source changed after geometry eligibility check")
        for source_xyz in iter_lidar_xyz(self.path, chunk_size=self.chunk_size):
            yield self.frame.to_local(source_xyz)
        if _fingerprint(self.path) != self._source_fingerprint:
            raise GeometryInputError("Source changed during geometry processing")


def prepare_point_cloud(
    path: str | Path, *, origin, external_crs=None, provenance=None,
    local_metric=False, chunk_size=1_000_000,
) -> PreparedPointCloud:
    """Audit before geometry; retain original warnings and explicit coordinate evidence."""
    if not isinstance(local_metric, bool):
        raise GeometryInputError("local_metric must be a Boolean declaration")
    path = Path(path).resolve()
    source_fingerprint = _fingerprint(path)
    report = inspect_lidar(path, chunk_size=chunk_size)
    if _fingerprint(path) != source_fingerprint:
        raise GeometryInputError("Source changed during geometry eligibility check")

    blocking_warnings = set(report["warnings"]) - {"missing_crs"}
    if blocking_warnings:
        raise GeometryInputError("Ineligible point cloud: " + ", ".join(sorted(blocking_warnings)))
    frame = _coordinate_frame(report, origin, external_crs, provenance, local_metric)
    return PreparedPointCloud(path, report, frame, chunk_size, source_fingerprint)
