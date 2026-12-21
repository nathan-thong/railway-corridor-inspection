# CorridorLens inspection workspace

Implemented prototype direction: Swiss Instrument Panel. See `docs/UI_DIRECTION.md` and `docs/PHASE_4_PROTOTYPE.md` for the approved concept and prototype scope.

The reference scene is a desktop engineering analyst inspecting real survey observations. The dominant dark spatial viewport contrasts with a restrained, light evidence workspace. The visual vocabulary is deliberately precise and compact.

## Colors

- Workspace neutrals: paper `#f7f6f2`, canvas `#eeeee8`, rule `#d6d8d1`, foreground `#242a29`, muted `#69716e`.
- Graphite renderer background `#20272a`; survey colours remain sourced from the LiDAR data. Envelope wireframe and section use subdued green/teal; geometric candidates use vermilion `#c13b2b` with an explicit text label, boundary uncertainty uses amber `#a66a1b`.

## Typography

Workhorse grotesk using Segoe UI, Helvetica Neue or Arial, compact fixed sizes and tabular numerals. Monospace is reserved for precise coordinates and source record IDs. Titles, measurement values and row labels have distinct hierarchy; supporting text uses legible contrast rather than pale gray.

## Components

Fine rectangular separators, crisp two-pixel corner controls, flat buttons and a single active selection tint. Use consistent action labels, keyboard focus, meaningful empty states and plain-language quality indicators. Keep the survey canvas and selected evidence central.

## Layout and interaction

Desktop: 64 px application bar, 242 px findings panel, flexible central viewport and linked cross-section, 288 px evidence inspector, chainage strip and bottom operational status. At smaller viewports the inspector moves below the main workspace; narrow layouts include a finding selector above the viewport. The viewport is on-demand WebGL with orbit, pan, zoom, density and reset controls. Evidence selection changes marker, section, interval and inspector together. Full source-precision evidence comes from the backend report.

## Verification and boundaries

The current implementation is under `dashboard/`. Desktop and narrow screenshots were inspected in the local browser and the linked state controls were tested. Initial design direction is demonstrated; full accessibility, hardware performance on Nathan's two devices, final browser coverage and visual polish remain Phase 4 work. No stock images are used. The real survey viewport and cross-sections are generated from local licensed SNCF data, with attribution in the interface and dataset evidence docs.
