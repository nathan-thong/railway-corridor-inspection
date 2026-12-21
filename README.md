# CorridorLens

CorridorLens is an independent railway corridor inspection portfolio project. The Phase 1 implementation reads real railway LAS/LAZ point clouds, checks their declared metadata against decoded observations, and reports data-quality warnings.

This is a non-operational demonstration for learning spatial-data engineering. No railway clearance certification or affiliation with a railway technology provider is implied.

## Quick start

Install Python 3.12 or newer. From the repository root in PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e '.[test]'
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m corridorlens demo
```

If the default pytest temporary directory is inaccessible on Windows, run `python -m pytest -q --basetemp outputs/pytest` from the activated virtual environment. Use a dedicated disposable path because pytest recreates its base directory.

The demo generates a deterministic 64-point cloud in local metre-based coordinates, writes a temporary LAS file, then decodes it using the same ingestion path as real input. Its embedded CRS is intentionally absent.

## Real railway LiDAR

Follow the [dataset acquisition and verification instructions](docs/DATASETS_PHASE1.md) to obtain the SNCF Réseau `railway_000035.laz` sample in `data/raw/`.

```powershell
.\.venv\Scripts\python.exe -m corridorlens ingest data/raw/railway_000035.laz
```

The tested sample has 9,861,655 decoded points. Its observed XYZ bounds agree with the header, but its embedded CRS is absent. The catalogue provides separate georeferencing information. See the [Phase 1 evidence report](docs/reviews/PHASE_1.md) for the actual run and limitations.

The CLI emits JSON with LAS version, format, compression, dimensions, count, scales, offsets, header bounds, decoded bounds, embedded CRS (if known) and warnings. It exits with code 2 for unreadable or invalid input. Warning-only reports exit successfully. Use `--chunk-size` to control the maximum number of points decoded at a time.

No coordinate transformations are applied. Bounds use the file's source coordinate values and units. Header-driven iteration cannot establish whether an otherwise valid file contains extra undeclared point records. Point dimensions indicate fields available in the format, independent of the quality of their values.

Raw surveys and generated artifacts are excluded from version control. Contains information from SNCF Réseau's [Nuage de points 3D des infrastructures ferroviaires](https://ressources.data.sncf.com/explore/dataset/nuage-points-3d/information/), available under the [Open Database Licence 1.0](https://opendatacommons.org/licenses/odbl/1-0/).

## Roadmap

See the [project charter](docs/PROJECT_CHARTER.md) for geometry estimation, configurable clearance analysis, original review interface and future evaluation. Those milestones depend on a verified ingestion baseline. The original starter archive was unavailable during this implementation, so the original four tests remain unverified.

## Phase 2 — reference geometry

```powershell
.\.venv\Scripts\python.exe -m corridorlens geometry-demo --chunk-size 7
```

The synthetic geometry demonstration validates the input and projects the 64 known points onto an explicitly supplied, sloped centreline. It reports horizontal chainage, left-positive lateral offset and vertical-height error against analytic truth, together with projection counts and observation coverage. No rail identification or operational clearance conclusion is inferred from these results.

The `geometry` command accepts a LAS/LAZ file and an explicit JSON reference in source coordinates. See [Phase 2 geometry and validation](docs/PHASE_2_GEOMETRY.md) for the reference format, provenance requirements, reproducible commands and coordinate definitions. The [SNCF reference evaluation](docs/evidence/sncf_reference/README.md) uses a manually corroborated 19.505 m supplied alignment with independent withheld annotations. Five withheld sections pass the demonstration consistency criteria. Independently surveyed track accuracy and automatic rail identification remain unverified.

## Phase 3 — hands-on inspection demo

From the repository root, run the synthetic inspection without downloading any real data:

```powershell
.\.venv\Scripts\python.exe -m corridorlens inspect-demo --output outputs/inspection-demo.json
.\.venv\Scripts\python.exe -m corridorlens inspect-demo --boundary-tolerance 0.10 --output outputs/inspection-demo-tolerance.json
```

The default 0.05 m boundary tolerance produces 3 candidates, 4 boundary uncertainties, 4 outside-envelope points and 2 out-of-scope projections from 13 synthetic source points. Widening the tolerance to 0.10 m changes one outside point to boundary uncertainty. Both JSON reports retain full-resolution selected evidence and chainage interval status.

With the verified SNCF file, run the illustrative envelope against the supplied reference:

```powershell
.\.venv\Scripts\python.exe -m corridorlens inspect data/raw/railway_000035.laz docs/evidence/sncf_reference/reference.json configs/demonstration_envelope.json --max-lateral-distance 2 --interval-length 2 --minimum-points 10 --output outputs/sncf-inspection.json
```

See [Phase 3 inspection contract and demonstration](docs/PHASE_3_INSPECTION.md) for the polygon format, report semantics and reproduction details. The results identify geometric candidates for review, with unresolved geometry and sparse coverage reported explicitly. The envelope is illustrative and carries no operational railway clearance authority.

## Phase 4 — inspection viewer

Generate the local [viewer bundle](docs/PHASE_4_PROTOTYPE.md) from the verified source and run the React/Three.js prototype:

```powershell
.\.venv\Scripts\python.exe scripts/export_viewer_bundle.py
cd dashboard
npm ci
npm run dev -- --port 5175
```

The exporter expects the previously generated real region and `outputs/sncf-inspection-release.json`; the linked viewer instructions include complete reproduction commands. Browse `http://127.0.0.1:5175/` to explore the linked 3D view, cross-section, findings and evidence inspector. Display buffers are generated locally and ignored by Git. The desktop release has passed [independent oversight acceptance](docs/reviews/PHASE_4_OVERSIGHT.md). The [rendering review](docs/reviews/PHASE_4_REFINEMENT.md) documents measured desktop performance and the diagnostic benchmark; MacBook performance remains unverified.
