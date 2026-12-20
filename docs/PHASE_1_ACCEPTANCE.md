# Phase 1 acceptance criteria

## Objective

Establish a reproducible railway point-cloud ingestion baseline. Run the existing synthetic implementation and extend it to handle a real LAS/LAZ input when a suitable licensed file is accessible.

| ID | Criterion | Required evidence |
| --- | --- | --- |
| P1-01 | Original four unit tests pass | Exact command and observed results before pipeline changes |
| P1-02 | Deterministic synthetic demonstration works | Reproduction command and observed output |
| P1-03 | A real railway LiDAR dataset is identified and verified for use | Source URL, attribution, licence and catalogue information; availability findings |
| P1-04 | A suitably sized LAS/LAZ file is ingested if accessible | Exact file identity, CLI command and observed output; downloaded byte count and checksum where practical |
| P1-05 | Metadata is accurate and limitations explicit | Point count, bounds, CRS and relevant dimensions; distinguish absent fields and source metadata from verified header metadata |
| P1-06 | Processing is reproducible | Documented setup, dependencies and CLI invocation |
| P1-07 | Invalid or incomplete inputs are represented explicitly | Clear errors or warnings and corresponding tests, including unknown CRS or insufficient usable observations where relevant |
| P1-08 | Raw survey data stays out of Git | Appropriate ignore patterns, repository inventory and provenance instructions |
| P1-09 | Results and limitations documented | Evidence summary, data origin, unresolved issues and next steps |
| P1-10 | New code covered by automated tests | Tests for valid ingestion, representative failures and reproducibility; actual run results |

Use PASS, FAIL, BLOCKED or NOT RUN against each criterion and link the evidence. If a real dataset is inaccessible, P1-04 remains BLOCKED; any real-file portion of P1-05 remains unverified. The synthetic and metadata-validation work can continue independently. Do not describe the real-data milestone as complete in that case.

## Preferred sources

- SNCF: https://ressources.data.sncf.com/explore/dataset/nuage-points-3d/
- Fallback: SemanticRail3D-V2, as documented in the original starter's docs/DATASETS.md.

SNCF's catalogue identifies approximately 2 km of railway LiDAR in LAZ, an RGF93-CC44 / NGF-IGN69 reference system and Open Database Licence (ODbL). These are catalogue-level findings; individual file availability and header claims must be checked. Record the precise attribution and applicable redistribution obligations. Avoid downloading multi-gigabyte archives when a smaller representative file suffices.

## Out of scope for this milestone

Full track identification, operational clearance, deep learning, video fusion, polished dashboard, network-wide processing, cloud infrastructure and production deployment. A small interface boundary or minimal preview may be added if useful for verifying ingestion.

## Completion report

Use [REVIEW_HANDOFF.md](REVIEW_HANDOFF.md) and include the exact state of all ten criteria.
