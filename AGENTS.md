# Railway Corridor Inspection

## Project purpose

Build CorridorLens, an independent portfolio project for railway corridor inspection using public LiDAR data. Demonstrate reproducible spatial-data processing, geometry, reliable software engineering and an original inspection interface relevant to Newcastle railway technology employers, including Cordel.

This is a non-operational demonstration. Do not claim railway safety certification, validated operational clearances, or affiliation with Cordel.

## Coordination

- Nathan is the project owner. The local Codex implementation chat owns implementation, integration and test execution.
- The architecture and oversight chat owns independent milestone review, technical research, learning and career positioning.
- The public repository is https://github.com/nathan-thong/railway-corridor-inspection.
- Keep version history honest. Nathan controls publication of commits and pushes. Do not forge authorship, suppress attribution required by tooling, or publish on Nathan's behalf without his direction.
- Read [the charter](docs/PROJECT_CHARTER.md), [agent setup](docs/AGENT_SETUP.md), [Phase 1 criteria](docs/PHASE_1_ACCEPTANCE.md) and [repository layout](docs/REPOSITORY_STRUCTURE.md). Use [the review template](docs/REVIEW_HANDOFF.md) at milestones.
- The original starter archive includes its own AGENTS.md, docs/PROJECT.md and docs/DATASETS.md. When importing it, merge its useful technical instructions into this setup and preserve existing source and tests. Do not replace either set blindly. Nathan's current instructions and this charter resolve the earlier private-repository recommendation.

## Current priority

Phase 1 is the reproducible ingestion baseline. Run the starter's four tests and deterministic synthetic demo before changing the pipeline. Verify the availability, metadata and licence of a small railway LAZ/LAS file from SNCF; try SemanticRail3D-V2 if necessary. Complete whatever can be validated without external data and clearly mark unvalidated work.

Keep geometry, clearance analysis, dashboard, machine learning and cloud expansion in their appropriate later phases unless a small interface or test dependency is needed now.

## Engineering practices

- Preserve source coordinate reference system, units and relevant metadata; document transformations and assumptions.
- Use deterministic, testable algorithms as the baseline. Record random seeds where applicable.
- Treat missing, invalid, sparse or ambiguous inputs as explicit errors or unknown/quality-warning states.
- Use a configurable demonstration envelope with documented units. No operational compliance claims.
- Do not invent download success, benchmark numbers, labels, metadata, screenshots or review outcomes.
- Keep raw datasets, generated large artifacts, secrets and local credentials out of Git. Include attribution and licence information for any distributed data-derived samples.
- Keep the API and CLI simple. Prefer small, tested changes and a repeatable command over speculative infrastructure.
- Preserve the existing starter implementation and package layout where practical. Record changes to major interfaces or architectural decisions.
- Run relevant tests after edits, record exact commands and actual outcomes, and disclose tests that could not run.

## Delegation

Use the role map in docs/AGENT_SETUP.md. Delegate bounded tasks when parallel work is useful and the runtime supports it. Give each writing agent an exclusive scope; keep unrelated writers off the same files. Return findings and tests to the implementation lead, who integrates and resolves conflicts. A reviewer works read-only until findings have been discussed.

Do not assume multiple agents improve a small task. Activate only the roles needed for the current milestone.

## Definition of done

A milestone is ready for oversight when the agreed acceptance criteria are mapped to evidence or explicit gaps, tests and reproduction commands are recorded, dataset provenance is traceable, limitations are stated, and the implementation lead has reviewed the integrated changes.

Report using docs/REVIEW_HANDOFF.md.
