# Phase 1 implementation review

## Milestone summary

- Objective: reproducible LAS/LAZ ingestion and quality reporting.
- Branch: `main`. This report accompanies the tested implementation commit.
- Implementation lead: local Codex, with delegated dataset research, test engineering and read-only review.
- Changes: `src/corridorlens/`, `tests/test_ingestion.py`, `pyproject.toml`, `.gitignore`, `README.md`, and dataset and review documentation.
- The original starter ZIP was not available in the local workspace. Its Library link returned an unauthenticated Not Found page and a request to the oversight chat did not recover the file. The implementation here establishes a fresh baseline. Original starter tests and demo remain pending, and this work must be reconciled with the starter if it is recovered.

## Acceptance criteria

| ID | State | Evidence or gap |
| --- | --- | --- |
| P1-01 | BLOCKED | Original four tests unavailable, fresh suite passed. |
| P1-02 | BLOCKED | Original demonstration unavailable. Replacement deterministic 64-point demo passed and produced identical JSON across chunk sizes. |
| P1-03 | PASS | SNCF Réseau source and ODbL provenance verified in [dataset notes](../DATASETS_PHASE1.md). |
| P1-04 | PASS | Successfully downloaded and decoded 9,861,655 points from `railway_000035.laz`. |
| P1-05 | PASS | Source header, decoded bounds, scales, offsets and dimensions verified. No embedded CRS, with catalogue CRS documented separately. |
| P1-06 | PASS | Editable package setup, `python -m corridorlens` CLI, and reproducible download instructions. |
| P1-07 | PASS | Missing CRS, empty clouds, invalid scales and bounds, unreadable and truncated compressed inputs are covered by errors or warnings and tests. |
| P1-08 | PASS | Verified `git check-ignore` for raw LAZ, outputs and virtual environment. |
| P1-09 | PASS | This report and dataset notes record observed results and limitations. |
| P1-10 | PASS | 16 automated cases passed, including LAS, LAZ, regression and deterministic demo cases. |

## Reproduction and actual outcomes

Environment: Windows, Python 3.12.10; laspy 2.7.0, lazrs 0.8.2, NumPy 2.5.5, pyproj 3.8.0, and pytest 9.2.0.

Commands run from the repository root:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e '.[test]'
.\.venv\Scripts\python.exe -m pytest -q --basetemp outputs/pytest-final2 --tb=short
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m corridorlens demo --chunk-size 7
.\.venv\Scripts\python.exe -m corridorlens ingest data/raw/railway_000035.laz
```

Results: 16 passed in 3.13 seconds, and `pip check` reported no broken requirements. The first default pytest run failed during setup because Windows denied access to the default `pytest-of-Nathan` temporary directory. The rerun with an explicit disposable base directory succeeded. An attempted install without build isolation failed because setuptools was not installed in the virtual environment. The documented default isolated install succeeded.

The replacement synthetic demo decoded 64 points with bounds `[0.0, -0.75, 0.0]` to `[15.5, 0.75, 0.155]`. It uses fixed coordinates, no randomness, and no embedded CRS. Running with chunk sizes 7 and 100 produced identical JSON reports.

The real sample report included:

```json
{
  "source": "railway_000035.laz",
  "las_version": "1.2",
  "point_format": 3,
  "compressed": true,
  "point_count": 9861655,
  "decoded_point_count": 9861655,
  "bounds": {
    "min": [1701602.066, 3111656.026, 3.894],
    "max": [1701730.598, 3111782.571, 31.997]
  },
  "crs": null,
  "warnings": ["missing_crs"]
}
```

This excerpt omits the dimension list, coordinate scale and offset, and separate matching header bounds. The complete CLI reports at chunk sizes 1,000,000 and 333,333 were identical. No performance benchmark was conducted.

## Data and licensing

See [dataset provenance](../DATASETS_PHASE1.md) for the exact source, acquisition command, checksum, declared dimensions and licensing obligations. The 72,108,924-byte LAZ is stored under ignored `data/raw/`. The CLI's independently computed bounds agree with the header. Source catalogue coordinates are described as RGF93-CC44 / NGF-IGN69, while the file contains no embedded CRS. The output retains the original coordinates and units without transformation or a guessed CRS.

Contains information from SNCF Réseau's [Nuage de points 3D des infrastructures ferroviaires](https://ressources.data.sncf.com/explore/dataset/nuage-points-3d/information/), available under the [Open Database Licence 1.0](https://opendatacommons.org/licenses/odbl/1-0/).

## Technical explanation and review

The reader decodes bounded chunks using laspy and lazrs. LAS integer coordinates are converted using the header scale and offset. NumPy reductions accumulate observed XYZ bounds and decoded counts without holding the entire point cloud in memory. The absolute tolerance for comparison to declared bounds is half of the coordinate quantisation step, with zero relative tolerance. CRS comes from file records only and is represented as unknown if absent or invalid. Warning states communicate the quality of the metadata, and the CLI returns code 2 on an unreadable input.

The internal independent review identified a truncated LAZ exception that escaped the CLI's error handling and a Python version declaration incompatible with pinned dependencies. Both were fixed before the final run, and a truncated-file test now checks the structured CLI failure. The test agent confirmed valid LAS and LAZ ingestion, deterministic reports, and invalid-input coverage.

Limitations:

- The reader uses declared LAS point count to drive iteration. Agreement with decoded count cannot prove extra undeclared points are absent.
- Header extent values with inverted finite bounds are retained as evidence alongside the invalid-header warning. Observed bounds describe the decoded coordinates.
- The format's available dimensions do not establish whether their values are useful or correctly classified.
- There is no track geometry, surface coverage evaluation, clearance classification or operational safety validation in Phase 1.
- The original starter baseline remains unavailable and the two original-baseline criteria remain blocked.

Request independent oversight review of ingestion semantics, evidence, provenance, and the fresh baseline decision. Phase 2 will require an agreed track-relative coordinate contract and measurable synthetic ground truth before analysing real track geometry. Nathan should be able to explain LAS quantisation, LAZ decoding, chunked reductions, CRS provenance, and why quality warnings are distinct from clearance conclusions.
