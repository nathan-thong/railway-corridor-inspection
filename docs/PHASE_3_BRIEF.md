# Phase 3 — Demonstration envelope and inspection evidence

Owner: local Codex implementation lead. Oversight approved Phase 2 on 21 December
2026. Nathan requested continuation, a personal hands-on test, and planning for a
modern, simple, slick, professional Swiss-minimalist UI. Read the independent
[Phase 2 acceptance](reviews/PHASE_2_OVERSIGHT.md) and [UI direction](UI_DIRECTION.md).

## Proposed bounded implementation contract

- Retain the established preparation, source integrity and projection gates. Work
  with the directed single-track supplied reference; no new rail detection.
- Use a versioned, finite, simple polygon of `(lateral_m, height_m)` coordinates,
  swept in chainage under the existing positive-left, global-vertical convention.
  Validate finite coordinates, nonzero area, non-self-intersection, valid units,
  explicit tolerances and lateral cutoff sufficient to evaluate the entire polygon
  plus boundary band. No cant, switch/turnout or railway-standard profile claims.
- Declare point-level semantics before testing: strictly inside beyond a documented
  metric boundary tolerance = candidate; within that tolerance on either side =
  boundary uncertainty; outside beyond tolerance = outside demonstration envelope.
  Do not evaluate ambiguous or otherwise invalid geometry as if it were outside.
  Distinguish out-of-scope points from unresolved evidence. Use a finite-segment
  distance to the polygon boundary and explicit inclusive tolerance convention.
- Avoid silently suppressing ground, rail or classified points. Choose a labelled
  demonstration polygon above the reference rail-head level for the first fixture;
  no implicit class semantics or operational obstacle labels.
- Report candidate counts, boundary uncertainty, interval coverage and reasons for
  invalid projections. Keep observed candidates visible even in sparse intervals;
  do not infer that an empty or sparsely sampled interval is clear. Use explicit
  `candidate observed`, `no candidate observed`, `insufficient observations` and
  unresolved/boundary quality indicators with documented precedence. Never claim
  absence of risk from sampled returns or count thresholds.
- Preserve reproducibility: versioned run/report identity, source SHA-256, reference
  identity/hash and provenance, coordinate frame, envelope/config identity and
  algorithm/schema version. Evidence IDs based on source record index plus source
  identity and run identity must survive chunking, filtering and rendering selection.
  Export bounded or streamed findings; do not put all 9.86M points in JSON or keep
  all points in memory. Separate full-analysis inputs from display sampling.

## Acceptance gates

| ID | Evidence required |
| --- | --- |
| P3-01 | Invalid envelopes/configurations rejected; version, units and provenance explicit. |
| P3-02 | Independently constructed labelled synthetic points produce correct inside/outside/boundary results, including vertices, edges, just inside/outside tolerance, and slope/curve geometry. |
| P3-03 | Projection invalidity, insufficient coverage, boundary-only and mixed candidate/unknown intervals tested; no observed-clear guarantee. |
| P3-04 | Chunk sizes yield identical semantic results and stable source-record evidence IDs; prior Phase 1/2 regression suite preserved. |
| P3-05 | A deterministic local synthetic demo with known expected results, configurable envelope, human-readable summary, full-resolution evidence for selected findings and exact runnable Windows commands. No real data required to try it. |
| P3-06 | Verified SNCF supplied-reference run, explicit illustrative envelope and counts/provenance; inspect examples and record limitations, without claiming real obstacle truth or compliance. |
| P3-07 | Independent test results, dependency check, reproduction and milestone handoff; raw data and bulky outputs ignored. |

## Nathan's hands-on checkpoint

As soon as P3-05 is usable (before full frontend work), tell Nathan directly. Give
him the actual one-command synthetic demo, its exact expected results, how to change
one envelope parameter and repeat, where to inspect output/evidence, and optionally
the real SNCF command if available. Ensure commands were executed successfully before
presenting them. Ask him to run it himself and report what he sees; wait for his
feedback before proceeding to implementation of the review UI. A static diagram or
simple generated cross-section is acceptable for this checkpoint, not a dashboard.

## Resource pacing and publication

Use GPT-6.2 Sol for lead implementation and one explicitly selected current
`gpt-6-luna` medium worker for independent fixtures/tests if useful. No large council,
Astra or parallel frontend build. Bring major contract ambiguities to oversight.
Record actual tests and limits. Nathan controls publication; do not infer a new
blanket push authorization from this brief. The UI stack/direction are proposed,
subject to a measured Phase 4 prototype.
