# Phase 1 independent oversight decision

On the review of [commit 33243ab](https://github.com/nathan-thong/railway-corridor-inspection/commit/33243abc99b6ff8b9eb809eac0faf1be0dfe2a26), Railway Project Oversight accepted the fresh ingestion baseline and approved progressing to Phase 2 subject to a data-quality gate before geometry processing. P1-01 and P1-02 remain blocked because the original starter archive is unavailable. P1-03 through P1-10 pass. Archive recovery may continue if the original becomes accessible, without delaying the fresh baseline.

Oversight reported that it independently inspected the code and reran 16 passing tests, dependency checks, the synthetic demo and actual SNCF file. It confirmed 72,108,924 bytes, the published checksum, 9,861,655 decoded points, matching observed and declared bounds, chunk-size invariance and absent embedded CRS. Oversight did not independently redownload the LAZ. A local readiness check by a `gpt-6-luna` test worker also confirmed 16 passing tests in 3.22 seconds, the local SHA-256 and the same real data CLI results.

## Findings and prerequisites

| Priority | Finding | Follow-up |
| --- | --- | --- |
| High | Whole-record truncated LAS or no point records can return successful inspection with point-count mismatch/empty warnings | Geometry quality gate must reject these before estimation, with regression tests |
| Medium | Source file lacks embedded CRS; catalogue reference is separate evidence | Record embedded, external and local frame provenance and horizontal/vertical units; never infer CRS from magnitude |
| Medium | Ingestion returns aggregate metadata only | Provide reusable chunked point access and preserve existing CLI and tests |
| Medium | SNCF classifications are unverified for rail identification | Investigate usefulness before relying on labels; prefer selected single-track region and independent reference evidence |

The first approved Phase 2 packages are quality gating, reusable point access/coordinate provenance and independently defined synthetic fixtures. Rail/centreline estimation follows these prerequisites. See the [project plan](../PROJECT_PLAN.md) for the council's recommended sequencing.
