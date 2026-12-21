# Phase 3 demonstration inspection

CorridorLens evaluates a configurable cross-sectional polygon against points projected onto the directed supplied alignment. The polygon is in lateral/height metres, positive left and vertical height from the reference. The demonstration uses no automatic rail detection, obscuration inference or operational profile.

## Configuration and point semantics

The [illustrative configuration](../configs/demonstration_envelope.json) defines a simple unclosed polygon, version, metre units, provenance and nonnegative boundary tolerance. Consecutive vertices are joined and the last connects to the first. Finite distinct vertices, nonzero area, no backtracking and no self-intersection are required. The lateral cutoff must encompass the polygon and its boundary band.

For a valid projection, ray crossing establishes polygon containment. The shortest distance to finite edge segments determines boundary uncertainty. A point strictly inside and farther than the tolerance is `candidate`; a point within the inclusive tolerance on either side is `boundary_uncertainty`; an outside point farther than the tolerance is `outside_envelope`. An absolute numerical allowance of 1e-12 m covers rounding at the tolerance. Points with invalid geometry remain `ambiguous_projection` (unresolved) or `outside_alignment` / `outside_lateral_limit` (out of scope). Ambiguous projections have no trusted chainage and are counted separately rather than assigned to an interval. No classification, ground or rail points are silently filtered.

Intervals use the existing chainage boundaries. `coverage_sufficient` means the count of valid projections meets the configured minimum; `boundary_uncertainty` indicates observed boundary returns. Status precedence is:

1. `candidate_observed` if one or more candidates exist, even when the interval is sparse or contains boundary uncertainty.
2. `insufficient_observations` if no candidate exists and the count is below the minimum or boundary uncertainty remains.
3. `no_candidate_observed` if the count meets the minimum and no candidate or boundary uncertainty exists.

No status establishes a clear corridor, safe condition or adequate physical scan coverage. Count thresholds are demonstration parameters. In particular, an empty interval produces insufficient observations.

## Reproducibility and evidence

The report carries schema and algorithm versions, source SHA-256, reference hash including effective alignment and coordinate frame, envelope hash and configuration, and a deterministic run ID. The evidence ID is the run ID plus the zero-based source record index. Each selected record includes original source XYZ (via the reversible metric translation), chainage, lateral, height, class and unsigned boundary distance. IDs are stable across chunk sizes and different evidence limits for the same run.

The complete source is inspected in bounded chunks. `--evidence-limit` selects the first N candidate/boundary records in source order (default 100); total relevant count, exported count and truncation are explicit. The limit affects the evidence list only, not point counts or interval results. These selected records retain full coordinate precision; display sampling is a separate later concern. All full run JSON files remain under ignored outputs.

## Hands-on test

```powershell
.\.venv\Scripts\python.exe -m corridorlens inspect-demo --output outputs/inspection-demo.json
.\.venv\Scripts\python.exe -m corridorlens inspect-demo --boundary-tolerance 0.10 --output outputs/inspection-demo-tolerance.json
```

| Class | Default tolerance 0.05 m | Wider tolerance 0.10 m |
| --- | ---: | ---: |
| Candidate | 3 | 3 |
| Boundary uncertainty | 4 | 5 |
| Outside envelope | 4 | 3 |
| Outside alignment | 1 | 1 |
| Outside lateral cutoff | 1 | 1 |
| Ambiguous projection | 0 | 0 |

The default demo contains 13 synthetic points and a 12 m sloped reference. It includes a sparse interval with a candidate, a boundary-only uncertainty interval, an empty interval, and a boundary point at the final alignment endpoint. The wider tolerance moves the point at source-record index 7 from outside to boundary uncertainty. Inspect `point_counts`, `coverage` and `evidence` in the saved JSON. Both commands were exercised successfully; the default counts and alternate results are also covered by an automated CLI test.

## Real-data demonstration

Download the verified data using [the dataset instructions](DATASETS_PHASE1.md). Use the [manually corroborated reference](evidence/sncf_reference/README.md) and illustrative configuration:

```powershell
.\.venv\Scripts\python.exe -m corridorlens inspect data/raw/railway_000035.laz docs/evidence/sncf_reference/reference.json configs/demonstration_envelope.json --max-lateral-distance 2 --interval-length 2 --minimum-points 10 --evidence-limit 100 --output outputs/sncf-inspection.json
```

The run uses the documented source CRS evidence and retains the missing embedded CRS warning. Candidate points are geometric observations only. Their physical cause, operational significance and unobserved surfaces are not established. See [Phase 3 milestone evidence](reviews/PHASE_3.md) for recorded counts and commands.
