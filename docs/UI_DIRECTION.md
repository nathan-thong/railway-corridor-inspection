# CorridorLens UI direction — Phase 4 planning

Status: proposed, not implemented. Nathan's brief: modern, simple, slick,
professional, distinctive rather than bland; Swiss minimalism. Design for a
desktop engineering review workflow, not a consumer landing page or imitation
of any existing commercial interface.

## Product concept: Swiss Instrument Panel

Light warm-paper workspace, ink typography, a deliberate asymmetric grid, compact
spacing, restrained rules rather than nested cards, and one high-contrast signal
accent (e.g. vermilion for candidates only). Keep the main spatial viewport dark
graphite or neutral for high point contrast. Distinct uncertainty amber plus
text/icon labels, never colour alone. Use a legible grotesk sans, tabular numerals
for measurements and understated monospace for IDs; prefer flat, crisp controls
without ubiquitous pills, shadows or gradients. Use generous negative space where
it helps reading, dense evidence where it helps the task. Motion only for useful
feedback, respect reduced motion. No decorative badges or redundant headings.

### One coherent inspection workspace

- Top bar: CorridorLens wordmark, selected run/data source, run status, open/run
  action and inspect provenance. Clearly mark demonstration, synthetic vs SNCF.
- Left: compact sortable/filterable candidate/uncertainty list by chainage; severity
  is geometric evidence status, not safety risk. Include explicit empty states.
- Centre: large interactive 3D cloud, alignment and envelope overlay; orbit/pan/zoom,
  reset view, height/class colouring as supported, display point budget indicator.
- Bottom: linked cross-section at selected chainage; metric axes, polygon boundary,
  observed points, candidate highlight and boundary band. A slim chainage strip
  provides navigation and shows observation/unknown status by interval.
- Right (collapsible): selected evidence detail, exact source XYZ, chainage,
  lateral offset, reference-relative height, boundary distance, point ID, input
  provenance and quality reasons. Selection must agree across all views.

Design one coherent first screen around spatial evidence, no decorative KPI
dashboard. On narrow displays keep inspection functional with tabs/collapsible
panels. Keyboard navigation, labelled controls and adequate contrast are required.

## Technology shortlist (research, 21 December 2026)

| Area | Recommendation / alternative | Rationale |
| --- | --- | --- |
| Design-agent workflow | [Impeccable](https://impeccable.style/) | Design guidance and critique/audit, not runtime. Evaluate/install from official source when Phase 4 begins, pin version and keep reviewed project-specific design context. |
| Application | [React](https://react.dev/) + TypeScript + Vite | Familiar to Nathan, typed view contract, straightforward client UI, local-first static builds, no SSR requirement. Svelte or Vue are viable; unnecessary switching cost unless prototype exposes a reason. |
| Controls | [Radix primitives](https://www.radix-ui.com/primitives/docs/overview/accessibility) or selectively imported [shadcn/ui](https://ui.shadcn.com/docs) | Accessible interaction foundations with owned/customised styles. No default shadcn dashboard aesthetic. |
| 3D rendering | Three.js / [React Three Fiber](https://r3f.docs.pmnd.rs/next/advanced/scaling-performance) | Thin, custom linked viewport with batched GPU point buffers, overlays and on-demand rendering. Start here; use plain Three.js if integration simpler. |
| Alternative large-cloud rendering | [Potree](https://github.com/potree/potree/) | Dedicated large point-cloud rendering and octree workflows. Evaluate if current single-region prototype cannot meet performance goals or whole-corridor streaming becomes necessary. |
| Alternative scientific rendering | [vtk.js](https://kitware.github.io/vtk-js/docs/) | Mature scientific visualisation primitives; credible if research features outweigh added integration. |

Backend remains existing Python geometry engine, with CLI as independent runnable
entry point. Start with immutable file-backed inspection bundles and thin typed
local adapter/API only if needed. No database, cloud, authentication, Electron or
microservices for baseline. Backend is authoritative for all findings; front end
never recalculates clearance or substitutes sampled data for analysis.

## Performance and acceptance (proposals, not measured results)

Use local-coordinate Float32 GPU buffers/typed binaries, not one React component
per point or large JSON point arrays. Bound/stream display subsets; preserve pinned
selected evidence at full resolution. Decouple camera state/render loop from React
list redraws. Use an on-demand renderer, cancel stale section loads, virtualise long
lists, and keep all point classification on the backend. Test on Nathan's M1 Air
(16 GB) and Windows desktop with the same 657,738-point region; record renderer,
browser, data volume, sample budget, cold start, interaction FPS/frame time, peak
memory, and selection latency. Initial target: responsive 30+ FPS during ordinary
interaction, preferably 60 FPS; no promise until measured. Assess using a bounded
point budget and increase only as measured. Record browser/hardware methodology.

Phase 4 starts after Phase 3 acceptance and Nathan's hands-on checkpoint. First
make a renderer/linked-cross-section spike using a real run, then agree the visual
direction with Nathan before investing in polish. Include design critique, keyboard
checks and repeatable interaction tests in the milestone. No UI framework installed
or renderer performance claimed as of this planning document.
