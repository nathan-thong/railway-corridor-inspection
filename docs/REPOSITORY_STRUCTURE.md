# Repository structure

Preserve the imported starter's source/package structure and tests. The layout below is a target for organising responsibilities as the project evolves; it is not a requirement to create empty directories or replace working starter code.

| Path | Purpose |
| --- | --- |
| AGENTS.md | Repository-wide instructions and routing |
| README.md | Public project summary, setup and quick-start demonstration |
| docs/PROJECT.md | Original starter technical specification; retain and reconcile |
| docs/DATASETS.md | Dataset sources, access instructions, licence and provenance |
| docs/PROJECT_CHARTER.md | Shared goals, responsibilities, roadmap and decision log |
| docs/AGENT_SETUP.md | Delegation and agent responsibilities |
| docs/PHASE_1_ACCEPTANCE.md | Current milestone review criteria |
| docs/REPOSITORY_STRUCTURE.md | Repository conventions |
| docs/REVIEW_HANDOFF.md | Repeatable milestone review template |
| src/ or existing Python package | Core processing, ingestion, geometry and CLI |
| tests/ | Automated unit and integration tests |
| configs/ | Demonstration processing/envelope configuration, when required |
| dashboard/ | Original review UI, starting in Phase 4 |
| data/ | Local data area, with raw survey data ignored |
| outputs/ | Local generated results, ignored unless intentionally curated |
| scripts/ | Reproducibility and evaluation helpers when necessary |
| .github/workflows/ | CI once a repeatable test command exists |

Use the starter's existing dependency management and packaging approach unless a specific need justifies changing it.

## Data management

- Store source data outside version control or under an ignored local data path.
- Track code, small synthetic fixtures that are safe to distribute, configuration and provenance documentation.
- Keep generated results out of Git by default. Curate small, licensed sample outputs for the public demonstration only where justified.
- Document source URLs, acquisition steps, data version, licence, attribution, CRS and actual file metadata.
- Avoid embedding local absolute paths or credentials in committed files.

## Integration with the starter

1. Inspect the starter archive and its internal paths before extracting.
2. Preserve existing code and tests; reconcile the starter AGENTS.md with the project-wide instructions.
3. Retain the starter's original docs/PROJECT.md and docs/DATASETS.md.
4. Run the existing test suite and synthetic demonstration.
5. Adjust this layout if the existing package structure is already suitable. Record any material architecture changes.

This document does not imply that any of the suggested implementation directories or starter files are currently present.
