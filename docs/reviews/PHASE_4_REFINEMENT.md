# Phase 4 rendering and design refinement

Nathan approved the Swiss-minimalist prototype and requested Impeccable maintenance, hardware rendering measurements and research-informed refinements without a visual redesign.

## Impeccable maintenance

Doctor initially reported an oversized design context, missing explicit normative sections and an unwired design hook. The project-specific Codex skill and hook were installed. Nathan approved the compact design map; the full guidance is preserved in `.impeccable/design-full.md`, and the 584-byte `DESIGN.md` contains the map and concise colors, typography and components sections. The project install is ignored by Git; reinstallation on a new device can use the official `impeccable install --providers=codex --project --yes` command. Hook trust may require `/hooks` in Codex after reloading the project.

The final `impeccable doctor --json` reported zero findings. The explicit detector pass over `dashboard/src/main.tsx`, `styles.css`, `Viewport.tsx` and `CrossSection.tsx` returned an empty finding list. This records the mechanical scan, not a claim that the product is finished.

## Hardware rendering benchmark

Reproduce: start the existing Vite viewer with the verified SNCF bundle, open `http://127.0.0.1:5175/?benchmark=1`, and click **Measure rendering**. Keep the benchmark tab visible and avoid interacting while it runs. The diagnostic rotates the same rendered scene around its current target for roughly 2.2 seconds per density, excludes five initial frames, uses actual `requestAnimationFrame` timestamp intervals and reports median and p95 cadence plus CPU render submission. This diagnostic is only exposed in benchmark mode. The regular viewer is still on-demand and retains its point-density control.

Environment observed: Windows, AMD Ryzen 7 5800X3D, WebGL renderer confirmed `ANGLE (AMD, AMD Radeon RX 6950 XT ... Direct3D11 ... D3D11)`, Chrome 159-based in-app browser, 712 × 573 viewport and drawing buffer, device pixel ratio 1. The source display buffer contains 643,203 point observations and the scene issues seven draw calls. Other desktop applications were open, so this was an ordinary-use sample rather than a controlled idle-machine benchmark.

| Density | Submitted display points | Run 1 mean cadence (frames/s) | Run 1 p95 interval (ms) | Run 2 mean cadence (frames/s) | Run 2 p95 interval (ms) |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 25% | 160,800 | 115.78 | 8.40 | 120.00 | 8.40 |
| 45% | 289,441 | 80.04 | 17.00 | 120.00 | 8.40 |
| 100% | 643,203 | 113.97 | 12.30 | 120.00 | 8.40 |

Median callback intervals (run 1) were 8.3, 13.2 and 8.3 ms respectively; all three run 2 medians were 8.3 ms. Median CPU render submission was 0.1 ms in all six samples. Frame counts were 252/171/247 and 260/260/260. Callback cadence measures renderer-loop scheduling in this browser, not independently measured GPU completion or display presentation. The first run's variation does not establish that denser clouds are faster. The second run reached the approximate browser refresh cadence at all tested density levels. The desktop prototype meets the proposed 60 frames/s interactive target in this measured workload; the M1 Air, larger viewports and substantially larger point clouds remain unverified. Retain the adjustable 45% default to accommodate other hardware.

Measurement references: [Three.js WebGLRenderer documentation](https://threejs.org/docs/pages/WebGLRenderer), [MDN requestAnimationFrame](https://developer.mozilla.org/en-US/docs/Web/API/Window/requestAnimationFrame).

## Research-informed design decisions

The research identifies patterns that can make AI-assisted interfaces feel generic or unfinished. No individual design convention establishes authorship. For this product, the strongest design evidence is the real railway scan and its linked, traceable findings, supported by a consistent engineering workspace.

| Source and observation | CorridorLens application |
| --- | --- |
| [Nielsen Norman Group, Prompt to Design Interfaces](https://www.nngroup.com/articles/vague-prototyping/) identifies repetitive information, excessive visual elements and poor hierarchy in AI prototypes. | Keep the spatial viewport dominant; remove performance/debug metrics from the ordinary status bar and use purposeful counts. |
| [InterfaceKit, What makes a website look AI-generated?](https://blog.interfacekit.io/what-makes-a-website-look-ai-generated) evaluates interchangeable information, decorations, consistency, real content and unhappy-path states. | Preserve the domain-specific 3D and section workflow; add a practical Focus in 3D control and contextual empty/quality states. |
| [Paralect, Signs of AI slop in design](https://www.paralect.com/blog/signs-of-ai-slop-in-design) highlights unnecessary surfaces, ornamental effects, low contrast and unsupported proof. | Preserve the flat Swiss instrument-panel treatment, improve label contrast and use the verified survey as the visual. Keep status colours reserved for meaningful evidence. |
| [Nielsen Norman Group, Consistency and standards](https://www.nngroup.com/articles/consistency-and-standards/) emphasizes repeatable interaction conventions and coherent tone. | Maintain standard controls and existing grid and use consistent task-specific language for finding selection, source CRS and interval uncertainty. |

Refinements made: practical `Focus in 3D` camera action, clearer finding guidance, specific empty filter text and observation-quality explanations, explicit projected-in-scope count, a quieter ordinary status bar and more legible small labels. The layout, neutral palette, tabular measurements, point-cloud and cross-section interaction remain in the approved visual language. Diagnostic benchmark output is kept out of the normal workspace. No metric cards, ornamental gradients, fabricated proof, additional navigation or unrelated decoration were introduced.

## Verification

The TypeScript/Vite build passed after the changes. The benchmark ran on the actual Radeon hardware through ANGLE. Final browser checks passed: selecting the 10.65 m finding and activating Focus in 3D centered the red evidence marker and displayed the linked 21,728-point section. Selecting the 6–8 m interval displayed the 7.00 m section (26,098 points) with the observation-quality message. The uncertainty filter displayed its specific empty state, reset worked, and the final console contained no errors or warnings. Screenshot inspection confirmed that the approved desktop grid and evidence relationships remain intact. A post-refinement diagnostic run measured approximately 120 frames/s and 8.4 ms p95 callback intervals at all three densities (260 frames each, seven draw calls). Generated screenshots and benchmark output remain local. No new publication authorization was inferred.
