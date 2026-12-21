# Phase 4 linked inspection prototype

Scope: one local SNCF inspection run, immutable report and typed display buffers, interactive Three.js viewport, linked cross-section, evidence list and chainage navigation. A prototype for Nathan to inspect before full UI polish. Phase 3's conditional findings have been corrected, regression-tested and independently accepted. Nathan completed the synthetic hands-on test.

Mode: Operate. Audience: Nathan and engineering reviewers investigating candidate evidence. The Python engine remains the source of inspection results.

## Direction contract

**THESIS:** A working spatial inspection surface inspired by Swiss instrument panels, with the actual point cloud and linked evidence leading the workspace.

**OWN-WORLD:** Warm-paper work surface, charcoal type, precise compact rules, a dark graphite spatial viewport and vermilion candidate signal. Amber indicates unresolved evidence with a text label. Typography is a legible grotesk with tabular measurement numerals.

**STORY:** Load the local run, choose a finding, inspect its three-dimensional location and cross-section, and verify its exact measurements and source record. Navigate the chainage strip to explore observation status.

**FIRST VIEWPORT:** A compact application bar over a three-column grid. Findings list left, dominant interactive 3D viewport and linked section centre, measurements and provenance right. Chainage navigation spans the lower workspace. The active finding is visible across all views. Signature interaction is selecting a finding or interval and seeing the linked section and evidence update.

**FORM:** seed: none (pinned), following Nathan's approved “modern, simple, slick, professional ... Swiss minimalism” and the exact workspace structure in `UI_DIRECTION.md`. Code-led Operate prototype.

**FINISH:** "unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance"

## Prototype acceptance

- Export a bounded typed buffer from the verified local SNCF source/region, keeping analysis counts and exact selected evidence separate from display data.
- Inspect the real run in an orbitable 3D renderer. Selecting an evidence row or chainage interval updates the linked cross-section, position marker and inspector.
- Provide a point-density control, reset view, keyboard-accessible finding and interval navigation, and unambiguous sampled/observation semantics.
- Build the Vite application, capture the working desktop view and record a local performance observation. M1 performance and final design review remain open.

## Running the prototype

From the repository root with the verified SNCF file and Python environment available:

```powershell
.\.venv\Scripts\python.exe scripts/extract_reference_region.py data/raw/railway_000035.laz
.\.venv\Scripts\python.exe -m corridorlens inspect data/raw/railway_000035.laz docs/evidence/sncf_reference/reference.json configs/demonstration_envelope.json --max-lateral-distance 2 --interval-length 2 --minimum-points 10 --output outputs/sncf-inspection-release.json
.\.venv\Scripts\python.exe scripts/export_viewer_bundle.py
cd dashboard
npm ci
npm run dev -- --port 5175
```

Open `http://127.0.0.1:5175/`. The exporter replays and verifies the local extraction against the source LAZ, verifies the inspection identities and writes ignored typed buffers. Manifest point count is 643,203 valid display positions from 657,738 extracted region points, with 20 full-window section buffers and the unchanged backend report. Default display density is 45% (289,441 points), with deterministic display ordering across the region. Source-record evidence is retained at full resolution and selected separately from display points. The 12 m visual lateral cutoff applies only to display and the backend inspection retains its 2 m cutoff and original counts.

## Initial review

- `npm run build` passed TypeScript and Vite compilation. The initial JavaScript bundle was about 758 kB minified (205 kB gzip), with Vite's chunk size advisory; optimization is a future measured decision.
- Verified in the in-app browser with real data: selecting record 2,183,121 at 10.65 m updated the cross-section to 21,728 points and inspector; selecting 6–8 m loaded the 7.00 m section with 26,098 points; uncertainty filter showed its empty state; the keyboard density slider changed 45% to 50% (321,601 display points); reset worked. No browser errors/warnings were reported in that interaction check.
- Impeccable captured 1440×900 desktop and 390×844 narrow layouts. The 3D viewport was inside the first viewport at both sizes and the desktop layout now fits one viewport. The automated primary-action heuristic reported no click change for the active finding/slider; the distinct-selection, interval and keyboard checks above verified functional changes.
- In the local screenshot/browser checks, the display bundle loaded in approximately 25–39 ms and observed render submission times ranged from approximately 38 to 139 ms in the test browser, depending on viewport/software rendering context. These are browser-reported load and CPU render submission observations, not GPU completion timings or measured interaction FPS. Performance on the actual desktop GPU and M1 Air is unverified. Rendering is buffered, drawn on demand and coalesced per animation frame; use density control to adjust display load.
- Prototype verdict: working vertical slice suitable for Nathan's design feedback. No frontend recalculation of clearance, no operational claims, no full product polish or deployment yet.

See [Phase 4 rendering and design refinement](reviews/PHASE_4_REFINEMENT.md) for subsequent hardware measurements, interaction verification and design maintenance.

The final desktop release has been [accepted by oversight](reviews/PHASE_4_OVERSIGHT.md). The production build was reproduced with the committed lockfile. Open `http://127.0.0.1:5175/?benchmark=1` to measure browser rendering cadence on another device.
