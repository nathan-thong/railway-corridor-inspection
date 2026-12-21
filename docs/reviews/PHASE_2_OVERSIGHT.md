# Phase 2 independent oversight acceptance

Date: 21 December 2026. Reviewed local checkout at published commit
`d416689b2b261baf9688d7bfe8ff4ee22b5f9ac7` (clean at time of review).

**Decision: PASS for the supplied-alignment demonstration scope; proceed to Phase 3.**

- Independently reran the full suite in the project virtual environment with
  `python -m pytest -q --basetemp outputs/oversight-p2-published-<unique-id> --tb=short`:
  72 passed in 13.22 seconds. `python -m pip check` found no broken requirements.
- Reviewed final fixes for EVLR/point-record boundaries, coverage interval edge
  rounding, strict Boolean local-metric declaration, and reference source SHA-256
  binding. No blocking findings remain.
- Verified the local LAZ SHA-256 independently: `611ac42161dbf5fcac9552465be13484e857a9409fc1a3041416a09158b24f8d`.
- Compared the separately regenerated region-stage outputs retained from the
  preceding review (`outputs/oversight-p2-final-region-f7b9c9d08aac43b7a1e184130bc5441f`)
  against committed reference, training annotations and evaluation JSON. All three
  parsed identically. Region count 657,738; all ten original withheld ridge records
  matched regenerated values exactly.

| Held-out consistency criterion | Result | Limit |
| --- | --- | --- |
| Valid pairs and midpoints | 5/5 | 5/5 |
| Maximum absolute lateral residual | 0.007510865 m | 0.10 m |
| Maximum absolute height residual | 0.008500491 m | 0.05 m |
| Candidate ridge-centre separation spread | 0.049452708 m | 0.10 m |

The real result is annotation consistency within the same scan, not surveyed
accuracy, rail-gauge measurement or operational clearance. Phase 1 original
starter criteria P1-01 and P1-02 remain blocked; fresh-baseline acceptance stands.
This oversight review does not independently re-run the full-source chunk-size
comparison; the implementation's documented comparison remains evidence of that check.

Next: [Phase 3 brief](../PHASE_3_BRIEF.md). Nathan has requested a hands-on test
checkpoint as soon as Phase 3 has a usable local demo. Do not move into full UI
implementation until that checkpoint and Phase 3 review are resolved.
