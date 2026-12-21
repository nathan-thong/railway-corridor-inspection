# Phase 4 desktop release acceptance

Railway Project Oversight accepted the desktop release with no blocking implementation findings. Its review reported 97 Python tests passed and three environment-dependent hardlink tests skipped, dependency integrity and production build passed, 643,203 display points, all 20 cross-section buffers and all ten candidate records verified. The backend report remained unchanged. Nathan approved the Swiss-minimalist direction and authorised publication.

## Final acceptance

| Criterion | State | Evidence |
| --- | --- | --- |
| Reproducible SNCF viewer bundle | PASS | Local extraction, inspection and export succeeded in an isolated ignored output directory; every generated file SHA-256 matched the live viewer bundle. |
| Linked review | PASS | Selected finding 2,183,121 at 10.65 m, focused the camera and observed its 21,728-point section and inspector. Keyboard-selected 6–8 m and observed the 26,098-point section and explicit unknown-area guidance. |
| Filter and controls | PASS | Uncertainty empty state, keyboard density change to 50% (321,601 display points), reset, no browser console warnings or errors. |
| Final polish | PASS | Impeccable refinement preserved the approved grid and palette. Section transitions now discard stale buffers and the final closed interval uses the same selection rule for initial and subsequent findings. Missing sections show an explicit unavailable status. |
| Regression and dependencies | PASS | Local suite 100 passed; pip check clean. Lockfile-based clean npm install and production build passed. |
| Desktop rendering | PASS | See [refinement evidence](PHASE_4_REFINEMENT.md), approximately 120 browser animation-frame callbacks per second at full density in the measured viewport. Oversight did not independently repeat the GPU benchmark. |
| M1 MacBook Air performance | NOT RUN | Cross-platform performance is deferred to Phase 5. |

## Reproduction and publication

Use the [complete local viewer instructions](../PHASE_4_PROTOTYPE.md) and the source acquisition and [SNCF reference evidence](../evidence/sncf_reference/README.md). The source is SNCF Réseau railway_000035.laz under ODbL 1.0; generated bundles and raw data are excluded from Git. The display uses 643,203 valid positions out of 657,738 extracted region points with unchanged inspection evidence.

Local release verification used Windows: `python -m pytest --basetemp outputs/pytest-release-<unique-id> --tb=short -q` returned 100 passed in 10.24 s. The first attempt with the default pytest temporary directory encountered an access-denied error during fixture setup; an isolated alternate base directory resolved it. `python -m pip check` reported no broken requirements. The Luna worker independently reproduced extraction, inspection and export. The implementation lead ran `npm ci` and `npm run build` in a fresh isolated directory copied from the dashboard source and lockfile; 30 packages installed with zero reported vulnerabilities, TypeScript and Vite exited successfully. The build emitted a 762.38 kB JavaScript bundle (206.91 kB gzip) and a non-blocking Vite chunk-size advisory. The package manager also reported an esbuild install-script approval advisory, but the build succeeded.

No operational clearance or independently surveyed track accuracy is claimed. The next phase can quantify synthetic accuracy, real-data plausibility, runtime, peak memory and cross-platform performance. Phase 4 review scope is the single local supplied-alignment demonstration.

Model allocation: implementation lead handled integration and final browser checks, a current `gpt-6-luna` medium worker performed bounded release verification, and the independent Railway Project Oversight chat supplied the acceptance verdict (requested with current Luna, low effort).
