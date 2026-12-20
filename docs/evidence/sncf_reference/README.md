# SNCF supplied reference evidence

This directory contains a small, manually annotated and derived demonstration sample from `railway_000035.laz`. The source file's SHA-256 is `611ac42161dbf5fcac9552465be13484e857a9409fc1a3041416a09158b24f8d`. Raw data and full region extractions remain local. The original source, acquisition and licensing are documented in [Phase 1 dataset provenance](../../DATASETS_PHASE1.md).

The two independent annotation workers examined disjoint cross-sections of an approximately 20 m guide and selected corresponding raised cap-like ridges. The supplied reference is fitted to the training midpoints only; five withheld sections are used for annotation-consistency evaluation. These observations are consistent with a single track-like region. There is no independently surveyed rail truth or measured operational gauge.

![Training cross-section at nominal station 8 m](zoom_train_08.svg)

![Withheld cross-section at nominal station 10 m](zoom_withheld_10.svg)

## Evidence and reproducibility

| File | Purpose |
| --- | --- |
| `training_annotations.json` | Original training selection windows, median coordinates and observation counts. |
| `withheld_observations.json` | Original independent withheld selection windows and representative source points. |
| `reference.json` | Straight reference fitted to the six training midpoints in source coordinates, with provenance. |
| `reference_evaluation.json` | Regenerated withheld annotations, individual residuals, descriptive ridge separation, consistency criteria and regional projection counts. |
| `zoom_train_08.svg`, `zoom_withheld_10.svg` | Rasterized full-window point observations and the two selected cap annotations, with source attribution. |

Reproduction from the verified local source file:

```powershell
.\.venv\Scripts\python.exe scripts/extract_reference_region.py data/raw/railway_000035.laz
.\.venv\Scripts\python.exe scripts/evaluate_reference_region.py
.\.venv\Scripts\python.exe -m corridorlens geometry data/raw/railway_000035.laz outputs/real_region/reference.json --max-lateral-distance 2 --interval-length 2 --minimum-points 10
```

The two scripts preserve the manually selected windows and fitting procedure, without training on the withheld observations. They reproduce the source reference and the independently recorded withheld points and write full local artifacts under `outputs/real_region/`.

## Licence and attribution

Contains information from SNCF Réseau's [Nuage de points 3D des infrastructures ferroviaires](https://ressources.data.sncf.com/explore/dataset/nuage-points-3d/information/), available under the [Open Database Licence 1.0](https://opendatacommons.org/licenses/odbl/1-0/).

The small annotation/reference datasets distributed in this directory are made available under ODbL 1.0. The plots are derived visualizations with attribution. The verified source acquisition instructions and selection/fit scripts provide the documented alterations for reproducing the derived sample. This data licence applies to the data-derived evidence here; it does not assert any licence over the project's independent code.
