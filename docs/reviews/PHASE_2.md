# Phase 2 supplied-reference geometry milestone

## Summary

Nathan approved the whole-project council plan and Phase 2. The Phase 1 oversight review authorized geometry work after a data-quality gate and coordinate provenance boundary. This milestone implements those prerequisites, a working supplied-reference geometry projection with synthetic accuracy evidence, and a manually corroborated real-data reference with held-out annotation-consistency evaluation.

Base commit: `33243ab` (Phase 1). Local implementation and documentation changes are ready for oversight review.

Modules: `ingestion.py` now shares bounded XYZ decoding; `pointcloud.py` enforces eligibility and records a reversible metric origin and SHA-256 identity; `geometry.py` provides directed segment projection and coverage; `cli.py` provides `geometry` and `geometry-demo`. Tests are in `tests/test_pointcloud.py` and `tests/test_geometry.py`.

## Acceptance evidence

| Work package | State | Evidence |
| --- | --- | --- |
| P2-A Geometry data gate | PASS | Reject empty/count mismatch, undeclared trailing LAS data, invalid or inconsistent following-section declarations, invalid or mismatched bounds and unresolved CRS/units; regression cases include record truncation and restored-mtime edits. |
| P2-B Reusable reader and metric provenance | PASS | Strict Boolean local metric declaration, validated explicit coordinate provenance, unchanged Phase 1 ingest report. All 9,861,655 real source points decoded through the local-frame reader. |
| P2-C Independently defined synthetic fixtures | PASS | Straight, diagonal, sloped, reversed, piecewise curve, seeded noisy/gap and ambiguity tests, analytic expected coordinates. |
| P2-D Supplied reference geometry | PASS for supplied-alignment baseline | Endpoint/tie rules, lateral and vertical conventions, strictly increasing coverage interval boundaries, and chunk-invariant CLI. Automatic rail estimation remains a later extension. |
| P2-E Geometry evaluation | PASS for manually corroborated supplied reference | Analytic synthetic accuracy, real source verification, and five independently withheld paired-cap sections projected against the training-only reference. All predeclared annotation-consistency criteria passed. |
| P2-F Independent review | LOCAL CORRECTIONS COMPLETE; oversight final verification requested | Initial read-only review and subsequent independent oversight review identified six defects total. Targeted corrections and regression tests passed. |

## Reproduction

Environment: Windows, Python 3.12.10, NumPy 2.5.5, laspy 2.7.0, lazrs 0.8.2, pyproj 3.8.0, pytest 9.2.0. No new dependencies.

```powershell
.\.venv\Scripts\python.exe -m pytest -q --basetemp outputs/pytest-p2-final --tb=short
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m corridorlens geometry-demo --chunk-size 7
.\.venv\Scripts\python.exe -m corridorlens geometry-demo --chunk-size 100
.\.venv\Scripts\python.exe -m corridorlens ingest data/raw/railway_000035.laz
```

Actual results: **64 tests passed in 9.52 seconds** (16 existing ingestion, 22 point-cloud, 26 geometry); pip check reported no broken requirements. The two synthetic geometry reports were byte-identical after serializing to JSON. The Phase 1 real ingestion report was byte-identical to the previous saved report. A default pytest temporary-directory access failure was reproduced during local review; using `--basetemp` in a disposable outputs directory succeeded.

The 64-point analytic demo uses a 15.5 m horizontal straight reference, slope 0.01, and rail offsets of ±0.75 m. It reported 64 valid projections and four observed coverage intervals (16 points each). Measured errors were 0.0 m chainage, 0.0 m lateral and 2.7755575615628914e-17 m maximum vertical height error. The last is floating-point rounding on this constructed fixture, not real-world accuracy. The sampled quarter-circle test independently calculates chord-based truth, adds deterministic seeded noise and checks within 1e-8 m absolute numerical tolerance. This tests the supplied polyline model, not smooth-curve rail detection.

## Real-data preparation and provenance

The 72,108,924-byte SNCF `railway_000035.laz` sample was prepared with origin `(1701600, 3111650, 0)`, external CRS `EPSG:3944+5720`, provenance `SNCF dataset catalogue`, and chunk size 333,333. All 9,861,655 points decoded. Reported SHA-256 `611ac42161dbf5fcac9552465be13484e857a9409fc1a3041416a09158b24f8d` matches Phase 1. The missing embedded CRS warning remains present; the external source is documented separately.

The Luna real-data worker scanned in 200,000-point chunks and observed classification values 1 (83,749), 2 (1,272,628), 3 (2,210,622), 4 (1,735,849), 5 (4,557,479), and 17 (1,328). Meaning of these values for rail identification remains unverified. An ignored 0.5 m mean-height raster showed continuous parallel linear features in a broad central corridor around source XY `(1701636.5, 3111685.9)` to `(1701690.9, 3111759.0)`. This guide was used only for region selection, never as the fitted reference. The source data remains local and excluded from Git. See [Phase 1 provenance](../DATASETS_PHASE1.md) for acquisition and licence details.

## Final real-region validation

The independent oversight review recommended a 20 m region guided by source XY `(1701642.47, 3111693.92)` to `(1701654.41, 3111709.97)`, extending ±5 m perpendicular to the guide, with cross-sections at 2 m intervals. Extraction of the verified LAZ recovered 657,738 full-resolution points. Original annotations and small attributed evidence are preserved in [the SNCF reference evidence directory](../evidence/sncf_reference/README.md).

Two separate current Luna workers selected pairs of narrow elevated, rail-head-like profiles from disjoint cross-sections. Fit stations were 0, 4, 8, 12, 16, 20 m along the guide; withheld stations 2, 6, 10, 14 and 18 m. Each training ridge was represented by the componentwise median of points in a manually chosen ±0.10 m lateral window, ±0.5 m station window and 7.72–7.80 m source-height band. The six pair midpoints were used to fit a straight local metric reference by least squares for lateral offset and height versus station. The fitted endpoints span the actual first and last training midpoint stations (19.505 m horizontal reference length). The withheld observations were selected independently in manually chosen ±0.06 m lateral windows, using an actual source point nearest the componentwise XYZ median. The guide itself is separate from the fitted reference. Lead visual review confirmed coherent raised cap/web-like forms in the training profiles. No classification labels were assumed.

The withheld coordinates were reproduced exactly using the independent worker's preserved selection windows. Production projection was applied to both ridge points and their midpoint in all five withheld sections. No withheld observations were used to fit or refit the reference. Before evaluation, the lead declared demonstration criteria and oversight approved the approach. The thresholds are based on manual selection window resolution and are annotation-consistency checks only.

| Metric | Observed | Predeclared limit | Result |
| --- | ---: | ---: | --- |
| Valid withheld pair and midpoint projections | 5 / 5 | 5 / 5 | PASS |
| Max absolute midpoint lateral residual | 0.007511 m | 0.10 m | PASS |
| Max absolute midpoint height residual | 0.008500 m | 0.05 m | PASS |
| Candidate ridge-centre separation spread | 0.049453 m | 0.10 m | PASS |
| RMS midpoint lateral residual | 0.004692 m | Descriptive | — |
| RMS midpoint height residual | 0.005385 m | Descriptive | — |

Observed lateral separation of the candidate ridge centres ranged from 1.475354 to 1.524807 m. This is separation between selected point representatives, not measured rail gauge. Residuals measure agreement with independently selected observations in the same scan, not independently surveyed track accuracy.

Actual reproduction commands from repository root:

```powershell
.\.venv\Scripts\python.exe scripts/extract_reference_region.py data/raw/railway_000035.laz
.\.venv\Scripts\python.exe scripts/evaluate_reference_region.py
.\.venv\Scripts\python.exe -m corridorlens geometry data/raw/railway_000035.laz outputs/real_region/reference.json --max-lateral-distance 2 --interval-length 2 --minimum-points 10 --chunk-size 333333
.\.venv\Scripts\python.exe -m corridorlens geometry data/raw/railway_000035.laz outputs/real_region/reference.json --max-lateral-distance 2 --interval-length 2 --minimum-points 10 --chunk-size 1000000
```

The last two production CLI reports were byte-identical. Of the 9,861,655 source points, 246,222 had valid projections within the finite reference and lateral cutoff, 7,964,985 were outside the alignment extent, 1,650,448 were outside the lateral cutoff and zero were ambiguous. All ten chainage coverage intervals (2 m, final 1.505 m) exceeded the illustrative 10-point threshold. These are observation counts, not clearance findings. The extraction and evaluation scripts reproduce the fit, the withheld annotations and the report. Raw source and extracted arrays remain ignored; the small distributed annotations and reference data in `docs/evidence/sncf_reference/` carry ODbL attribution and licensing.

## Review and fixes

The read-only latest Luna reviewer discovered three reproducible issues in the initial implementation. The lead fixed them and added regressions:

- An uncompressed LAS with a header count smaller than its actual record area could pass a count-only gate. An unexpected trailing point-data warning now blocks geometry for those files. Compressed LAZ cannot always reveal undeclared trailing records through this method.
- A collinear segmented path could report false ambiguity at its shared internal vertex for off-axis points. Matching reference point and tangent now resolve the equivalent result; non-collinear off-vertex ties remain ambiguous.
- A same-size source edit with restored modification time could bypass a stat-only check. Preparation and geometry iteration now verify source SHA-256 as well as file metadata.

Oversight independently reran the 64-test baseline, accepted synthetic fixtures and identified three further issues. The lead corrected each and a new latest Luna test worker added regression cases:

- An inconsistent LAS 1.4 first EVLR offset and zero count could conceal an undeclared point record. The reader now validates offset/count consistency, extended-record extents and waveform section metadata before a following-section offset is accepted as a point boundary; valid EVLR input is covered.
- Floating-point quotient rounding could create a zero-width final coverage interval on a mathematically exact decimal boundary. Interval construction now reconciles values within a small machine-precision tolerance and preserves strictly increasing edges with intentional final-endpoint inclusion.
- The Python API could treat a nonempty string as an affirmative local-metric declaration. It now requires an actual Boolean value.

After those fixes, the latest Luna regression worker ran the full suite (72 passed in 9.33 seconds). The final implementation-lead run `python -m pytest -q --basetemp outputs/pytest-phase2-release --tb=short` using the project virtual environment passed **72 tests in 7.81 seconds**. `pip check` found no broken requirements. The real Phase 1 report and the synthetic geometry report both remained byte-identical to their earlier saved results.

Before publication, the source-specific reference SHA-256 was enforced at the geometry CLI boundary, with both matching and deliberately mismatched identities exercised in the existing integration test. The final publication run (`python -m pytest -q --basetemp outputs/pytest-phase2-publication --tb=short`) passed **72 tests in 8.87 seconds**, `pip check` was clean, and the full-source reference geometry report remained byte-identical. A delegated follow-up hit the shared usage limit, so the implementation lead completed this focused regression directly. Nathan's updated efficiency and checkpoint guidance is recorded in [agent setup](../AGENT_SETUP.md#efficiency-and-pacing).

## Agent allocation

The implementation lead handled core code and integration. All task-specific workers were the latest `gpt-6-luna`, medium reasoning effort, with fresh bounded briefs and exclusive writing scope where applicable:

| Role | Work |
| --- | --- |
| Test/evaluation | 22 point-cloud quality, coordinate and integrity cases |
| Data researcher | Bounded real-data scan and exploratory region evidence |
| Geometry test/evaluation | 26 analytic, CLI and regression tests |
| Independent reviewer | Read-only targeted probes and integrated review |

Oversight approved the P2-A/B direction during implementation and requested supplied-alignment projection with independent synthetic fixtures. Following its initial independent review, three additional explicitly configured `gpt-6-luna` medium workers performed targeted regression tests, full-resolution region extraction/training annotations, and independent withheld annotations. The lead integrated the source corrections, manually inspected the cross-section evidence and ran the fit and production projection. The integrated milestone was returned to oversight for final verification.

## Limitations and remaining work

Geometry is evaluated relative to a supplied alignment and uses global vertical Z, with no cant-rotated plane. A polyline represents curves by chords, and perpendicular projection near corners can be ambiguous. Coverage counts use valid projected observations only and establish no operational clearance. The real reference is manually corroborated from matching rail-head-like cap observations and independent withheld sections of the same scan. The annotation consistency checks establish a defensible local demonstration reference, while definitive rail identity, automatic rail detection, gauge and independent surveyed accuracy remain unverified. The original starter tests/demo remain blocked as recorded in Phase 1.

Next: obtain final oversight acceptance of the tested geometry and real reference before progressing to configurable demonstration envelope logic.

Contains information from SNCF Réseau's [Nuage de points 3D des infrastructures ferroviaires](https://ressources.data.sncf.com/explore/dataset/nuage-points-3d/information/), available under the [Open Database Licence 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
