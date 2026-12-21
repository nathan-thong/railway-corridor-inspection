# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Stack

Local-first React + TypeScript + Vite with Three.js for the initial renderer prototype, as agreed in `docs/UI_DIRECTION.md`. The Python analysis engine is authoritative. The renderer choice is subject to measured performance on Windows and M1 MacBook Air.

## Users

Nathan creates and demonstrates the portfolio project. Engineers and technical hiring managers explore the evidence and assess the underlying work. The intended interaction is an inspection reviewer navigating one labelled demonstration run.

## Product Purpose

Turn railway LiDAR observations into traceable geometric candidate findings and uncertainty evidence. Let the user examine a finding in a linked spatial viewport, cross-section and evidence inspector, and reproduce the source analysis.

## Operating Context

Desktop engineering workflow, on a Windows desktop and M1 MacBook Air. Local immutable inspection bundles contain report metadata, selected evidence and bounded display data. Candidate selection and chainage interval navigation connect the inspection views.

## Capabilities and Constraints

- Source and reference provenance, reproducibility, metric measurements and explicit unknown states remain visible.
- Python calculates the inspection. Display sampling never alters analysis results. Candidate identity remains linked to full-resolution source evidence.
- This is an independent demonstration. It does not certify railway safety, establish operational clearances or claim affiliation with Cordel.
- Initial scope is a supplied single-track reference, one demonstration envelope and real/synthetic inspection runs. No backend service, accounts, cloud deployment or automated rail detection is required for the initial prototype.

## Brand Commitments

CorridorLens. Nathan approved a modern, simple, slick, professional and distinctive Swiss-minimalist engineering workspace, as documented in `docs/UI_DIRECTION.md`.

## Evidence on Hand

- Phase 1/2 accepted source ingestion and supplied-reference geometry with verified SNCF data and held-out annotation consistency.
- Phase 3 accepted after synthetic/real results and corrective review; source-record evidence is available.
- Real source data is local and ignored; small attributed reference evidence is in `docs/evidence/sncf_reference/`.

## Product Principles

- Spatial evidence leads; run lineage and measurement precision support interpretation.
- Keep uncertainty explicit and the interaction consistent across views.
- Prefer responsive, fast, reproducible local use over speculative infrastructure.
- Preserve full resolution for selected findings and a bounded display budget.

## Accessibility & Inclusion

Keyboard-accessible controls, meaningful labels and focus states, contrast, uncertainty indicators distinguishable beyond colour and functional layouts on narrower screens.
