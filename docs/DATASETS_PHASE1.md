# Phase 1 dataset provenance

## Selected railway LiDAR dataset

[Nuage de points 3D des infrastructures ferroviaires](https://ressources.data.sncf.com/explore/dataset/nuage-points-3d/information/) is published by SNCF Réseau on the SNCF Open Data portal. Its catalogue identifies a roughly 2 km sample of rail-borne LiDAR survey data in France, distributed as compressed LAZ files. The catalogue describes the horizontal reference system as RGF93-CC44 and the vertical system as NGF-IGN69. The historical RGF93 / CC44 reference (EPSG:3944) and NGF-IGN69 height (EPSG:5720) both use metres. See [horizontal CRS](https://epsg.io/3944) and [vertical CRS](https://epsg.io/5720).

The catalogue lists the Open Database License (ODbL) and dates its data update to 1 April 2017. On 20 December 2026, the [records API](https://ressources.data.sncf.com/api/explore/v2.1/catalog/datasets/nuage-points-3d/records?limit=100) returned 16 individually identified LAZ files. The acquisition below used one file from this list, avoiding a bulk download.

## Acquired file

| Field | Observed value |
| --- | --- |
| Filename | `railway_000035.laz` |
| Dataset identifier | `nuage-points-3d` |
| File identifier | `45a148e3d3814e5a6e4b0bb68d2a0372` |
| Direct acquisition | [SNCF dataset file API](https://ressources.data.sncf.com/api/explore/v2.1/catalog/datasets/nuage-points-3d/files/45a148e3d3814e5a6e4b0bb68d2a0372) |
| Successful acquisition date | 20 December 2026 |
| Downloaded bytes | 72,108,924 (approximately 68.77 MiB) |
| SHA-256 | `611ac42161dbf5fcac9552465be13484e857a9409fc1a3041416a09158b24f8d` |

The API returned HTTP 200 with an attachment filename of `railway_000035.laz`. A GET request completed successfully, yielding the file size and checksum above. The initial copy was downloaded into a temporary local directory outside the repository.

### Reproduction (PowerShell)

From the repository root, download into the local ignored data area. The command limits the acquisition to 200 million bytes and three minutes. The checksum identifies the version actually tested. Investigate any future mismatch before using or documenting that copy as this exact input. The project keeps raw data and generated output out of Git.

```powershell
$dataDir = Join-Path (Get-Location) 'data\raw'
New-Item -ItemType Directory -Force -Path $dataDir | Out-Null
$file = Join-Path $dataDir 'railway_000035.laz'
$url = 'https://ressources.data.sncf.com/api/explore/v2.1/catalog/datasets/nuage-points-3d/files/45a148e3d3814e5a6e4b0bb68d2a0372'
curl.exe --fail --location --max-filesize 200000000 --max-time 180 --output $file $url
if ($LASTEXITCODE -ne 0) { throw "SNCF download failed (curl exit $LASTEXITCODE)" }
if ((Get-Item -LiteralPath $file).Length -ne 72108924) { throw 'Unexpected LAZ byte count' }
$expected = '611AC42161DBF5FCAC9552465BE13484E857A9409FC1A3041416A09158B24F8D'
if ((Get-FileHash -Algorithm SHA256 -LiteralPath $file).Hash -ne $expected) { throw 'Unexpected LAZ checksum' }
```

The download and hash were verified during the original acquisition using `curl.exe -fL --max-filesize 200000000 --max-time 180 --output $file $url` and `Get-FileHash -Algorithm SHA256 -LiteralPath $file`. The reproduction snippet adds explicit checks and a repository-relative storage path.

## Verified file header

Independent inspection with Python's `struct` module and laspy 2.7.0 yielded the following metadata from the downloaded file. These values are header declarations. The ingestion run must independently verify the decodable points and their observed spatial bounds.

| Field | Value |
| --- | --- |
| File signature | `LASF` |
| LAS version | 1.2 |
| Point format | 3 (LAZ-compressed; raw format byte 131) |
| Point record length | 34 bytes in uncompressed LAS representation |
| Declared point count | 9,861,655 |
| X minimum / maximum | 1701602.066 / 1701730.598 |
| Y minimum / maximum | 3111656.026 / 3111782.571 |
| Z minimum / maximum | 3.894 / 31.997 |
| XYZ scale | (0.001, 0.001, 0.001) |
| XYZ offset | (0.0, 5000000.0, 0.0) |
| Variable length records | One LASzip compression record |
| Embedded CRS | Absent (`laspy.header.parse_crs()` returned `None`) |

The declared point dimensions are `X`, `Y`, `Z`, `intensity`, `return_number`, `number_of_returns`, `scan_direction_flag`, `edge_of_flight_line`, `classification`, `synthetic`, `key_point`, `withheld`, `scan_angle_rank`, `user_data`, `point_source_id`, `gps_time`, `red`, `green`, and `blue`. Presence in the point format establishes storage capacity for those attributes. It does not establish that every value is meaningful, populated, correctly classified, or measured independently.

The CRS has to remain explicitly unknown at file-header level. The catalogue provides the metre-based reference system described above. That external provenance can accompany the input, with its source clearly identified. The 0.001 scales describe coordinate quantisation in source units and do not establish centimetre or millimetre survey accuracy. No operational clearance or survey accuracy validation has been performed.

## Licence and attribution

The SNCF catalogue specifies [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Its sections 4.2–4.6 set conditions for public database redistribution, derivative databases and works produced from them. Include a clear attribution and licence reference for public results derived from this input. A suitable notice is:

> Contains information from SNCF Réseau's [Nuage de points 3D des infrastructures ferroviaires](https://ressources.data.sncf.com/explore/dataset/nuage-points-3d/information/), available under the [Open Database License (ODbL 1.0)](https://opendatacommons.org/licenses/odbl/1-0/).

Redistributed source or derivative databases must preserve applicable notices and provide the licence or its link. Public use of an adapted database triggers the ODbL share-alike and access provisions, including making the derivative database or documented alterations available as required by the licence. Keep raw surveys and generated large datasets local. The proposed portfolio publishes source code, provenance, aggregate evidence and reproducible acquisition instructions with appropriate attribution.

## Alternative source

The preferred SNCF source was accessible, so no fallback download was needed. If availability changes, [SemanticRail3D-V2](https://zenodo.org/records/15641832) is a potential source under CC BY 4.0. Its [research description](https://www.nature.com/articles/s41597-025-06392-9) describes labelled, compressed LAS 1.4 segments with anonymised metre-based spatial coordinates. Verify the individual file or archive size, catalogue licence and actual file header before substituting an input; an anonymised coordinate frame has different georeferencing implications from the SNCF sample. Do not download the whole multi-gigabyte dataset for a single ingestion demonstration.
