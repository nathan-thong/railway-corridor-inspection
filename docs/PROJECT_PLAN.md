# CorridorLens project plan

## Council recommendation

Build one reproducible, end-to-end inspection demonstration around a directed, manually supplied or candidate-assisted single-track alignment first. Establish geometry against synthetic ground truth, demonstrate a suitable real SNCF region with explicit reference provenance, then implement a configurable demonstration envelope and an original 3D evidence-review interface. Quantify the results and deliver a fresh-install demo with automated tests. Investigate automatic rail identification after the baseline exposes a measurable need.

The council considers this sequencing achievable within a solo portfolio project's scope. Confidence is high in the sequence and moderate in the feasibility of extracting a usable track reference from the real SNCF sample. The real geometry claim depends on evidence that is still pending.

Nathan approved the council's recommendation. It incorporates the [Phase 1 oversight decision](reviews/PHASE_1_OVERSIGHT.md), the [project charter](PROJECT_CHARTER.md) and the [domain glossary](../GLOSSARY.md). The data-quality and coordinate prerequisites have oversight approval.

## Product objective and scope

The intended demonstration lets an engineer open an inspection run, examine candidates and quality warnings along one track, locate evidence in a 3D point cloud and cross-section, and reproduce the calculation from documented inputs. Nathan should be able to explain the algorithms, error bounds, data provenance, limitations and engineering trade-offs in an interview.

A supplied or manually annotated track reference is an acceptable starting point. Record gaps, ambiguous geometry and unknown states explicitly. Evaluate automatic rail detection as a later enhancement using independently annotated evidence. Preserve the original source coordinates and distinguish the reference alignment and geometry estimates.

## Roadmap and acceptance evidence

| Milestone | Required deliverables | Review gate |
| --- | --- | --- |
| 1. Ingestion | LAS/LAZ CLI, metadata and quality warnings, deterministic demo, SNCF provenance | Verified fresh baseline accepted. Original starter files remain unavailable. |
| 2A. Quality and point access | Reject empty/incomplete/invalid point input for geometry; reusable bounded chunk reader; explicit metric/CRS/local origin provenance | Existing ingestion behavior preserved, malformed inputs rejected for geometry, suitable coordinate options documented and tested. |
| 2B. Geometry ground truth | Analytic straight, sloped and curved fixtures, noise, missing observations and competing tracks; configurable quality thresholds | Truth derived independently of estimator; seed, units, tolerance and direction stated. |
| 2C. Geometry baseline | Explicitly directed single alignment; project points into track-relative coordinates; report coverage, residuals and ambiguous cases | Straight-first synthetic accuracy, then curves/grade within tested conditions. Real single-track region evidence with manually supplied reference and limitations if suitable. |
| 3. Demonstration clearance | Versioned cross-sectional envelope swept along the alignment; geometric candidates, quality reason and traceable evidence | Known synthetic intrusions, boundary ± tolerance, missing coverage, invalid inputs and ambiguous candidates tested. |
| 4. Review interface | Select an inspection run, filter findings/unknowns, navigate to a linked 3D view and cross-section; show source, envelope, location and evidence | UI selections remain consistent with processing output. Clearly label synthetic/real and sampled views. |
| 5. Evaluation | Quantitative error on truth-labelled synthetic data, real-data coverage/plausibility, measured runtime and peak memory | Fixed workload, versions, hardware and methodology recorded. No unverifiable real-data accuracy or performance claims. |
| 6. Portfolio delivery | Reproducible setup, tests and CI, runnable local demonstration, screenshots and concise walkthrough | Test from a clean installation; evidence and limitations understandable to a technical hiring manager. A public hosted demo is optional if practical and licensed. |
| 7. Extensions | Automatic rail detection, ML, video fusion and cloud infrastructure, only when supported by an identified gap and evaluation data | Compare against measured baseline and justify added complexity. |

The minimum viable portfolio ends at milestone 6. Optional extensions can strengthen the evidence after the baseline works. Operational certification, network-wide processing, user accounts, full sensor fusion and production-grade deployment are beyond the initial scope.

## Geometry and coordinate decisions

The recommendation is to use a known metric source frame, an explicitly chosen origin, reversible transformation from source coordinates and a directed reference alignment. Maintain separately the embedded CRS, externally documented CRS and provenance, horizontal/vertical units and transforms. A missing embedded CRS may be resolved using reliable external evidence for the particular file, while retaining the source metadata warning. Unknown or conflicting units and invalid or incomplete point data prevent geometry from being reported as valid.

Start with a straight single-track alignment and explicit direction. Use horizontal chainage measured along the centreline, positive-left lateral offset and global vertical height relative to the specified rail-midpoint or track reference. Define how curved alignments, grades, ties, endpoints and missing support affect each observation. Treat cant as a separately documented geometry feature and model it only when validated. Exclude switch and crossing-track ambiguity initially. Do not infer an alignment from the presence of a classification code without validating its meaning.

Use a manually selected real-data region and a traceable supplied reference alignment before attempting extraction. Distinguish error relative to supplied geometry from independently measured rail-estimation accuracy. Timebox the real-data inspection and preserve a successful synthetic-only geometry outcome if the sample cannot support a credible reference. Only independently annotated or surveyed geometry can substantiate real-data accuracy.

## Testing and quality contract

- Geometry input quality: malformed/truncated input, zero records, declared/decoded mismatch, invalid bounds, unknown units and conflicting provenance. Ingestion remains a metadata inspection command; geometry applies its own strict eligibility checks.
- Coordinate conventions: source offsets, rotation, reversal of declared direction, scale, vertical reference, straight and curved analytic path, gradient and endpoint behavior. Ground truth is calculated from the fixture, separately from the implementation.
- Track evidence: single rail, competing pairs, gaps, insufficient coverage, perturbation of seeds, equidistant projection and sparse observations. Return an explicit unknown or unsupported state when geometry is ambiguous.
- Envelope: independently generated known points inside, outside and at the threshold; test tolerance in documented metres. Distinguish point-level candidate results from corridor-level coverage. Missing observations cannot establish clearance.
- Reproduction: stable outputs at different chunk sizes, input-order invariance where required by the contract, documented random seeds, independent validation of report units and identifiers, reusable small fixtures in CI. Large licensed raw survey data stays local.
- Review UI: candidate selection agrees between 3D and cross-section, quality reasons visible, source/run identity shown, display sampling labelled and full-resolution evidence accessible for selected findings.
- Evaluation: measured synthetic errors versus declared tolerances, real-data coverage and plausibility until independent reference exists, runtime and memory on a documented workload with repetitions. No performance target should be chosen after evaluating the result to make it pass.

Geometry tolerances and coverage thresholds will be established at the start of each fixture/estimation task from input quantisation, expected numerical precision and synthetic ground truth. They will be documented before a test is scored. Real data and illustrative demonstration envelope values do not establish operational clearance standards.

## Development sequence and ownership

1. Implement Phase 2 quality eligibility independently of geometry. Preserve Phase 1 CLI output and add regression tests for incomplete record sets.
2. Define a point-reading and coordinate provenance boundary. Then agree the geometry data contract and fixtures.
3. Prove the simplest reference alignment geometry and projection against analytic truth. Expand to curves, slope and explicit quality states before evaluating the real sample.
4. Agree envelope semantics with oversight, then implement clearance candidates and evidence. Integrate the UI only after these outputs are deterministic and reviewable.
5. Evaluate, package and demonstrate the complete workflow from a fresh checkout. Decide later extensions according to the documented evidence and time available.

The implementation lead owns integration, tests and the milestone handoff. Geometry and numerical engineering may warrant Sol high. Routine data investigation, fixtures, basic tests, documentation, UI assembly and council work use `gpt-6-luna` with medium effort. The independent correctness reviewer uses Sol when the risk warrants it. Model choices and escalations are recorded in each milestone. Use [the agent structure](AGENT_SETUP.md) for exclusive writing scopes and [the handoff template](REVIEW_HANDOFF.md) for oversight.

## Trade-offs considered by the council

| Option | Assessment |
| --- | --- |
| Manually seeded alignment, incremental verified geometry | Recommended. Lower dependency on uncertain labels, measurable geometric work, supports one vertical slice and allows future automated estimation. Manual input must be disclosed with residuals, perturbation tests and coverage evidence. |
| Fully automatic rail detection first | Defers the end-to-end demonstration while requiring labelled or annotated geometry, multi-track disambiguation and occlusion handling. Reconsider after the baseline and test data. |
| Dashboard or ML first | Increases effort before there are deterministic findings and evidence to review. ML requires labelled examples, appropriate evaluation splits and a measurable baseline. |
| Multiple corridors and cloud deployment first | Higher infrastructure and test cost without improving the initial evidence. Optional after a locally reproducible demonstration. |

## Council record and owner decision

The lead used Matt Pocock's grilling and domain-modeling skills with a read-only council of explicitly selected current `gpt-6-luna` workers at medium effort. The perspectives covered phase geometry and evidence, tests and validation, whole-project architecture, portfolio delivery, and a contrarian scope challenge. The previously attempted `gpt-5.6-luna` council assignment was stopped after Nathan requested the latest model and replaced with `gpt-6-luna`. All accepted findings in this plan are from current Luna workers and the oversight review.

The council agreed on a single-track, supplied/candidate-assisted alignment as the starting scope, deterministic synthetic evidence before real accuracy claims, and a reproducible end-to-end local demonstration ahead of optional expansion. Nathan approved the recommendation and authorized Phase 2 to begin. A future phase-level review can refine the contract once its prerequisites are concrete; hosting and further automation remain later decisions.
