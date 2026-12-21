# Post-acceptance usability refinement

Nathan approved a workflow-led refinement of the existing Swiss-minimalist inspection interface after two independent current GPT-6 Luna medium assessments. The baseline heuristic score was 28/40, with two major, four minor and one polish finding. The current implementation lead integrated the controls and responsive layout; a Luna medium worker implemented the section legend and retry state.

## Decisions and outcomes

| Finding | Change and rationale |
| --- | --- |
| Cross-section interpretation | Four chart legend entries distinguish observations, the demonstration envelope, tolerance and exact selected evidence. The inspector explains unsigned boundary distance and candidate/uncertainty status using the Phase 3 contract. |
| Camera and workflow control | Overview remains stable when evidence changes. Explicit Focus in 3D, overview/side/top presets, viewport-focused arrow-key orbit, Shift-arrow pan and +/- zoom support mouse, keyboard and touch workflows. Previous/next navigation follows the filtered findings. |
| Provenance | The selected source filename and missing embedded CRS warning are visible near the inspector heading. Source coordinate and reference provenance, envelope provenance and hash are disclosed next to this context. |
| Readability and responsive layout | Enlarged and darkened evidence labels, added larger touch targets, fitted overview camera to narrow aspect ratios and made the chainage strip horizontally scrollable on phones. The mobile inspector follows the viewer. Short desktop windows can scroll to preserve readable section dimensions. |
| Recovery | An invalid cross-section buffer is explicitly reported and can be retried. Retry reloads the binary from the server to avoid reusing a cached invalid response. |

## Verification

- `npm run build` passed after the final changes; the existing Vite chunk-size advisory remains.
- In the live desktop viewer, next and previous updated the finding count, the side view was visually confirmed, camera keyboard actions and overview/top/focus controls were exercised, and selection of the 10.65 m finding loaded 21,728 section points. Selecting the 6–8 m interval with the keyboard loaded 26,098 points. Source provenance expanded and collapsed. No browser warnings or errors were observed during these normal interaction checks.
- Impeccable rendered 1440×900 and 390×844 screenshots. The mobile capture exposed horizontal overflow which was corrected; subsequent capture showed the complete viewport and controls fitting the 390 px width, including the aspect-fitted corridor. The rendered 390×844 detector returned 9 entries (4 warnings, 5 advisory), down from 49 before this refinement. Physical touch-device interaction has not been tested, and the heuristic score has not been independently reassessed.
- An isolated production build served on port 5176 was used to validate recovery. The first finding section was deliberately replaced by an empty file in the isolated copy, and the viewer reported an unexpected buffer size. Restoring the original suffered a cached 304 response on the first test. After implementing cache reload on retry, the same failure and recovery sequence succeeded and the viewer displayed 17,509 section points without a page reload. The original live bundle was untouched and the temporary server was stopped.

This is a frontend-only refinement. The Python inspection engine and report contract are unchanged; the established Phase 4 release tests and performance evidence remain documented separately. Cross-device performance remains a Phase 5 evaluation task.
