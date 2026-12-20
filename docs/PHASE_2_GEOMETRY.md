# Phase 2 geometry contract and reproduction

Phase 2 starts with an explicitly supplied single reference alignment. This is a geometry and projection baseline, with automatic rail identification and clearance evaluation reserved for later work.

## Eligible input and local frame

`prepare_point_cloud()` first decodes and inspects the whole input. Empty clouds, mismatched counts, invalid or mismatched bounds, unexpected trailing uncompressed LAS point data, and invalid CRS block geometry processing. The original ingestion command continues to report metadata warnings. Missing embedded CRS is eligible only when explicit, traceable coordinate evidence resolves the horizontal and vertical units.

The geometry reader requires projected east/north/up axes in metres, an external compound/projection CRS with documented provenance if needed, or an explicitly declared local metric frame and provenance for genuinely local data. Embedded and external CRS must agree where their definitions overlap. A two-dimensional projected CRS cannot alone establish vertical units. The coordinate frame preserves both CRS sources and a local origin; translation subtracts the origin in source metres, and adding it back returns source coordinates. The source SHA-256 is checked before and after the audit and processing to detect changes. Point data is decoded in bounded chunks.

For uncompressed LAS, the reader also compares the declared point extent with EOF or a structurally consistent following data section. Inconsistent offset/count declarations, invalid extended-record extents, and unexpected bytes are quality warnings, even when the bytes could be padding. The checks follow the [ASPRS LAS 1.4 specification](https://www.asprs.org/wp-content/uploads/2019/07/LAS_1_4_r15.pdf). They cannot prove absence of extra undeclared compressed records in LAZ or detect all conceivable file corruption. No transformation, geoid conversion or geodetic inference from coordinate magnitude is performed.

## Supplied reference alignment

Reference JSON is a declared source-coordinate polyline, together with its provenance and the origin and coordinate provenance used for geometry. Source-specific references can include `source_sha256`, which must match the input file before processing. For example, the following is an illustrative synthetic local metric reference, not a surveyed railway alignment:

```json
{
  "vertices_source": [[0.0, 0.0, 0.0], [15.5, 0.0, 0.155]],
  "origin_source": [0.0, 0.0, 0.0],
  "local_metric": true,
  "coordinate_provenance": "Analytic synthetic coordinates in metres",
  "reference_provenance": "Explicit synthetic sloped centreline"
}
```

For a real survey with missing embedded CRS, use documented `external_crs` instead of `local_metric`. The SNCF catalogue describes `EPSG:3944+5720` based on RGF93-CC44 / NGF-IGN69; retain the external provenance and the missing embedded CRS warning. See the [manually corroborated SNCF reference evidence](evidence/sncf_reference/README.md) for the source-specific demonstration alignment.

```powershell
.\.venv\Scripts\python.exe -m corridorlens geometry-demo --chunk-size 7
.\.venv\Scripts\python.exe -m corridorlens geometry data/raw/railway_000035.laz docs/evidence/sncf_reference/reference.json --max-lateral-distance 2 --interval-length 2 --minimum-points 10
```

The second command projects the verified real survey against our manually corroborated reference for one region. The lateral cutoff, interval length and minimum count are selected demonstration parameters. They do not establish railway standards or coverage adequacy for operational purposes.

## Coordinate semantics

- **Chainage** is cumulative horizontal segment length from the first vertex in metres. Direction follows the listed vertex order.
- **Lateral** is the signed perpendicular horizontal displacement from the closest valid segment. Left is positive when looking in increasing chainage.
- **Height** is vertical Z minus the segment's linearly interpolated reference Z. The frame does not rotate to accommodate cant.
- **Reference alignment** is supplied, piecewise linear and directed. Curves are represented by consecutive straight segments; chord chainage approximates the continuous curve. A vertical-only or zero-length segment is invalid.
- **Unsupported projection** is an explicit status for off-extent, out-of-lateral-limit, or equidistant ambiguous cases. Coordinates are absent (NaN internally). Ties at an identical shared centreline vertex, or collinear continuing segments, may be resolved because the reference is equivalent. Other ties yield unknown.
- **Coverage** counts valid projected observations in intervals of stated metres. Bins are left-closed, right-open, with the final endpoint included in the last bin. Below the configured observation count is `unknown`. This is an observation-presence measure, not evidence of rail detection, actual clearance or absence of obstacles.

Projection uses nearest horizontal segment and signed displacement, with an absolute numerical tie tolerance of 1e-8 metres. No relative tolerance based on coordinate magnitude is used. The implementation processes each input chunk against reference segments, avoiding a full point-by-segment distance matrix. Runtime grows with both point count and segment count; scalability is a later measured evaluation task.

## Validation status

The synthetic sloped track passes analytic truth and deterministic output checks. Tests exercise straight and diagonal tracks, direction reversal, gradients, curved or cornered polylines, near-tie and ambiguous geometry, endpoint behavior, sparse intervals, and malformed/incomplete input eligibility. Five independently annotated withheld sections of the real sample passed the predeclared annotation-consistency criteria for the supplied 19.505 m reference. These are tests of geometry relative to the supplied reference, separate from rail identification or independently measured accuracy on a real survey. See [Phase 2 milestone evidence](reviews/PHASE_2.md) for the actual results and limitations.
