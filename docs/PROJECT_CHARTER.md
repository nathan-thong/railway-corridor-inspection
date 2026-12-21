# Project charter

## Identity

| Field | Value |
| --- | --- |
| Repository | railway-corridor-inspection |
| Working name | CorridorLens |
| Owner | Nathan Thong |
| Visibility | Public from inception |
| Repository URL | https://github.com/nathan-thong/railway-corridor-inspection |
| Status | Phases 1–4 independently accepted within demonstration scope, including the Phase 4 desktop release. Cross-platform performance remains open for Phase 5. |

## Mission

Build an independent, end-to-end railway LiDAR inspection demonstration capable of ingesting real survey point clouds, estimating a track-relative frame, evaluating points against a configurable demonstration envelope and presenting reviewable observations with evidence and quality warnings.

The intended audience is a technical hiring manager or engineer. A strong result lets Nathan reproduce the demonstration, explain technical decisions, discuss numerical limitations and defend the evaluation methodology.

## Responsibilities

| Responsibility | Owner |
| --- | --- |
| Objective, priorities, publication | Nathan |
| Architecture, research, learning, independent review | Oversight chat |
| Implementation, integration, tests, documentation | Local Codex implementation lead |
| Bounded tasks | Delegated agents under the implementation lead |

The repository is the durable record of technical decisions and accepted implementation. Chat is used to discuss changes and return milestone evidence. If the two disagree, reconcile and record the decision; do not silently rewrite history.

## Architecture direction

1. Ingest LAS/LAZ and produce validated metadata and point data.
2. Estimate track geometry and define a local, metre-based coordinate frame while preserving georeferencing.
3. Calculate track-relative observations against a configurable demonstration envelope.
4. Surface candidates and uncertainty in an original 3D review interface.
5. Evaluate correctness, repeatability, memory use and runtime with measured data.
6. Add CI and deployment as useful. Consider machine learning, video fusion and cloud services once the baseline is validated.

### Key data boundaries

| Boundary | Minimum information |
| --- | --- |
| Ingestion | Dataset identity, provenance, CRS/units if known, bounds, point count, dimensions, warnings |
| Geometry | Frame definition, geometry assumptions, coverage and quality indicators |
| Clearance | Envelope/config version, observations, location, measurement units, quality state |
| Review | Source and run identifiers, evidence location, readable warnings and results |

These are conceptual contracts. The implementation lead may select the simplest concrete types and serialization after inspecting the starter.

## Milestones

| Phase | Outcome | Main evidence |
| --- | --- | --- |
| 1. Ingestion | Reproducible baseline and real LAS/LAZ ingestion if accessible | CLI output, metadata, tests, provenance |
| 2. Geometry | Track-relative coordinate estimation | Synthetic truth, real examples, error/coverage analysis |
| 3. Clearance | Configurable envelope evaluation | Known intrusions, edge cases, uncertainty states |
| 4. Review interface | Interactive 3D inspection and linked findings | Demonstrable workflow and usability checks |
| 5. Evaluation | Measured quality and performance | Reproducible benchmark protocol and results |
| 6. Delivery | Repeatable build, CI and useful deployment | Fresh setup verification, CI evidence and demo |
| 7. Extensions | Evidence-driven ML or multimodal processing | Comparison against the deterministic baseline |

Phase 1 criteria are in [PHASE_1_ACCEPTANCE.md](PHASE_1_ACCEPTANCE.md). The [oversight decision](reviews/PHASE_1_OVERSIGHT.md) records acceptance and prerequisite findings. The [project plan](PROJECT_PLAN.md) records the council's recommended whole-project sequence and candidate acceptance criteria.

## Decision record

| Date | Decision | Status and rationale |
| --- | --- | --- |
| 2026-12-20 | Keep the GitHub repository public from inception | Agreed with Nathan |
| 2026-12-20 | Split implementation and independent oversight across the two chats | Agreed with Nathan |
| 2026-12-20 | Prefer SNCF railway LAZ, with SemanticRail3D-V2 as fallback | Agreed in handoff; individual file availability still unverified |
| 2026-12-20 | Prioritise deterministic, testable processing and a vertical slice | Agreed in handoff |
| 2026-12-20 | Use a configurable demonstration envelope and explicit unknown states | Agreed in handoff |
| 2026-12-20 | Use Python for core processing; defer ML/cloud expansion | Architecture direction, subject to starter compatibility |
| 2026-12-20 | Use phase-specific agents with exclusive writing scopes and independent review | Initial coordination decision; adjustable by implementation lead |
| 2026-12-20 | Accept the verified fresh ingestion baseline | Oversight approved; original starter tests and demo remain blocked, without delaying later work |
| 2026-12-20 | Require a geometry data-quality gate and distinguish coordinate provenance | Oversight prerequisite based on malformed input findings and missing SNCF embedded CRS |
| 2026-12-20 | Start with a supplied, directed single-track alignment and deterministic geometric projection | Council recommended and Nathan approved; automatic rail identification deferred until a credible baseline and evidence are available |

For major new decisions, add the date, alternatives considered, choice, rationale and consequences. Record any change to a prior decision with the reason and evidence.

## Boundaries and career positioning

- No operational safety claims or production clearance certifications.
- No proprietary Cordel interface, product assets or claims of affiliation.
- No fabricated results. A failed attempt or accurately characterised limitation is useful engineering evidence.
- No raw survey archives or restricted data in Git. Document licensing and attribution for any redistribution.
- Nathan should be able to explain each major algorithm, test design, failure mode and benchmark. Keep short learning notes alongside milestone reports where helpful.
- The CV or interview story must accurately distinguish Nathan's own decisions, AI-assisted implementation and verified project results.
