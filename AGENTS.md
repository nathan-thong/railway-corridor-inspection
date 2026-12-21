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

Phase 1's fresh baseline passed eight criteria and was accepted by oversight. The original starter tests and demonstration remain blocked by the unavailable archive. See [Phase 1 oversight](docs/reviews/PHASE_1_OVERSIGHT.md). Phase 2 is independently accepted for the supplied-alignment demonstration scope. See [Phase 2 evidence](docs/reviews/PHASE_2.md) and [oversight acceptance](docs/reviews/PHASE_2_OVERSIGHT.md). Phase 3 is independently accepted and Nathan completed his hands-on test; see [Phase 3 acceptance](docs/reviews/PHASE_3_OVERSIGHT.md). Phase 4 is independently accepted for the desktop release. See [Phase 4 acceptance](docs/reviews/PHASE_4_OVERSIGHT.md), [viewer reproduction](docs/PHASE_4_PROTOTYPE.md) and the [approved UI direction](docs/UI_DIRECTION.md). Phase 5 evaluation is the next milestone, subject to Nathan's direction. M1 MacBook Air performance remains unverified. Work from the [project plan](docs/PROJECT_PLAN.md) and the [domain glossary](GLOSSARY.md).

Keep clearance analysis, dashboard, machine learning and cloud expansion in their appropriate later phases unless a small interface or test dependency is needed now.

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

Explicitly select the assigned model when spawning an agent. Use `gpt-6-luna` for routine research, fixture and test work, documentation and tooling maintenance when available. Reserve Sol for core engineering and independent correctness review, and Astra for difficult unresolved problems. Record any required model escalation or availability fallback in the milestone handoff.

Do not assume multiple agents improve a small task. Activate only the roles needed for the current milestone.

Keep token spend deliberate using the [efficiency and pacing rules](docs/AGENT_SETUP.md#efficiency-and-pacing). Batch related checks, use short fresh-context briefs and concise evidence, and wait for meaningful milestone or review updates. If shared usage is near its limit, finish the current bounded task safely before starting optional work.

## Definition of done

A milestone is ready for oversight when the agreed acceptance criteria are mapped to evidence or explicit gaps, tests and reproduction commands are recorded, dataset provenance is traceable, limitations are stated, and the implementation lead has reviewed the integrated changes.

Report using docs/REVIEW_HANDOFF.md.
