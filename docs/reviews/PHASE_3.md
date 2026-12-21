# Phase 3 inspection milestone

## Milestone summary

The implementation extends the independently accepted supplied-reference geometry with a versioned illustrative polygon, finite-edge boundary distance, explicit quality and coverage semantics, stable run/evidence identity, and a bounded evidence report. Base commit is `d416689` on main. The implementation lead owns `src/corridorlens/clearance.py`, the CLI and demonstration configuration. One independent current `gpt-6-luna` medium worker owned `tests/test_clearance.py` and reported its tests and review findings. No additional dependencies or frontend changes were introduced.

## Acceptance evidence

| Criterion | State | Evidence |
| --- | --- | --- |
| P3-01 | PASS | Envelope validation covers units, version/provenance, finite vertices, area, duplicate/self-intersecting vertices, tolerance and full lateral cutoff. |
| P3-02 | PASS | Independent analytic polygon/edge/vertex, concavity, tolerance, slope and bent-reference tests. |
| P3-03 | PASS | Invalid projections, sparse and empty intervals, boundary-only uncertainty, mixed candidates and missing observations; no clearance guarantee. |
| P3-04 | PASS | Chunk-invariant synthetic and real reports, stable exact source-record evidence IDs and unchanged prior regression suite. |
| P3-05 | PASS, hands-on feedback pending | Deterministic 13-point CLI demo, exact expected counts and configurable tolerance; Nathan notified with runnable commands. |
| P3-06 | PASS | Verified SNCF input and supplied reference, reproducible real counts and bounded full-resolution evidence. |
| P3-07 | PASS locally, oversight review pending | 92 integrated tests, no broken requirements, exact reproducibility below; raw data and generated outputs ignored. |

## Reproduction and results

Environment: project Python 3.12 virtual environment on Windows, existing pinned dependencies. No new packages. Focused independent test command `python -m pytest tests/test_clearance.py -q --basetemp outputs/pytest-p3-agent` passed 20 in 2.66 seconds. Final integration command:

```powershell
.\.venv\Scripts\python.exe -m pytest -q --basetemp outputs/pytest-phase3-integrated --tb=short
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m corridorlens inspect-demo --output outputs/inspection-demo.json
.\.venv\Scripts\python.exe -m corridorlens inspect-demo --boundary-tolerance 0.10 --output outputs/inspection-demo-tolerance.json
```

Integrated result: **92 tests passed in 7.06 seconds** (72 prior, 20 new), no broken requirements. The default synthetic demo was also run with chunk size 3. Expected and observed counts at 0.05 m tolerance were 3 candidate, 4 boundary, 4 outside envelope, 1 outside alignment, 1 outside lateral cutoff, 0 ambiguous. At 0.10 m tolerance there were 3 candidate, 5 boundary and 3 outside envelope, with projection exclusions unchanged. The default demo exported all seven relevant observations, including record 6 (candidate at chainage 4.5 m in a sparse interval) and record 10 (boundary at final endpoint 12 m).

## Real survey evidence

The verified SNCF `railway_000035.laz` input and manually corroborated Phase 2 reference were used with the [illustrative envelope](../../configs/demonstration_envelope.json), 2 m lateral cutoff, 2 m interval length and 10-point demonstration minimum. Source checksum was `611ac42161dbf5fcac9552465be13484e857a9409fc1a3041416a09158b24f8d`; missing embedded CRS retained, external catalogue CRS used through the Phase 2 gate.

```powershell
.\.venv\Scripts\python.exe -m corridorlens inspect data/raw/railway_000035.laz docs/evidence/sncf_reference/reference.json configs/demonstration_envelope.json --max-lateral-distance 2 --interval-length 2 --minimum-points 10 --evidence-limit 100 --chunk-size 333333 --output outputs/sncf-inspection.json
.\.venv\Scripts\python.exe -m corridorlens inspect data/raw/railway_000035.laz docs/evidence/sncf_reference/reference.json configs/demonstration_envelope.json --max-lateral-distance 2 --interval-length 2 --minimum-points 10 --evidence-limit 100 --chunk-size 1000000 --output outputs/sncf-inspection-alt.json
```

The two JSON files were byte-identical. Source total 9,861,655 points, of which 246,222 valid projections. Results:

| Point state | Count |
| --- | ---: |
| Candidate | 10 |
| Boundary uncertainty | 0 |
| Outside envelope | 246,212 |
| Outside alignment | 7,964,985 |
| Outside lateral cutoff | 1,650,448 |
| Ambiguous projection | 0 |

All ten candidate evidence records were exported, no truncation. Seven intervals contain candidates and three have no candidate observed; all ten meet the demonstration count minimum. Examples of actual exported source-record IDs are 2,183,121 (chainage 10.65 m, lateral 1.31 m, height 2.36 m), 4,742,985 (5.18 m, -1.33 m, 1.24 m) and 4,753,015 (0.61 m, 1.10 m, 2.28 m), rounded for this report. These are geometric observations with no identified object or confirmed intrusion truth. Run ID `909058705ceb7eac263fc05a1c3c780f4eafcefea63a05ae0feee999913d38ae` is recorded in the report.

The source and generated JSON remain local and ignored. Contains information from SNCF Réseau's [Nuage de points 3D des infrastructures ferroviaires](https://ressources.data.sncf.com/explore/dataset/nuage-points-3d/information/), available under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). See [dataset provenance](../DATASETS_PHASE1.md) for licence and acquisition.

## Technical decisions and review

The implementation uses ray crossing for containment and Euclidean finite-segment distance with inclusive boundary tolerance. Interval precedence retains a candidate even in sparse coverage, otherwise marks sparse or boundary-uncertain intervals insufficient. The independent Luna worker identified a boundary-only status ambiguity and a run ID risk when a direct API caller supplied different actual alignment vertices with the same reference declaration. The lead fixed both, documented the precedence and bound the hash to the effective alignment and coordinate frame. The final independent targeted suite passed. See [inspection contract](../PHASE_3_INSPECTION.md) for semantics, identities and limitations.

Request independent oversight review of polygon validation, projection and interval quality semantics, identity and evidence, tests and actual SNCF results. Nathan has been given tested hands-on commands and expected outputs. Full Phase 4 UI work remains paused until Nathan's feedback and oversight acceptance. No new publication authorization was inferred.

## Oversight corrective review and hands-on checkpoint

Oversight independently reproduced 92 passing tests, both synthetic counts and the full SNCF result, then returned three reproducible corrections. Nathan confirmed the synthetic command worked personally. The lead replaced chunk-dependent matrix-vector reductions with explicit component arithmetic and shared numerical boundary snapping for coverage; the core inspection API now enforces a supplied source checksum; the CLI rejects output paths that resolve to or alias source, reference or envelope files (including hardlinks).

One current `gpt-6-luna` medium worker added targeted regressions, including the diagonal source point `(-0.404, 1.553, 2.0)` at 1 m chainage and input alias preservation. The clearance test file passed 25 tests. The full release suite `python -m pytest -q --basetemp outputs/pytest-phase3-release --tb=short` passed **97 tests in 14.64 seconds**; `pip check` was clean. The corrected real SNCF reports were byte-identical for chunks 333,333 and 1,000,000 and retained all prior point counts. Final oversight acceptance requested before the Phase 4 renderer prototype.
