export interface Finding {
  evidence_id: string
  source_record_index: number
  status: 'candidate' | 'boundary_uncertainty'
  source_xyz: [number, number, number]
  chainage_m: number
  lateral_m: number
  height_m: number
  boundary_distance_m: number
}

export interface CoverageInterval {
  start: number
  end: number
  point_count: number
  candidate_count: number
  boundary_count: number
  coverage_sufficient: boolean
  boundary_uncertainty: boolean
  status: 'candidate_observed' | 'no_candidate_observed' | 'insufficient_observations'
}

export interface Report {
  run_id: string
  source: string
  source_sha256: string
  decoded_point_count: number
  ingestion_warnings: string[]
  algorithm_version: string
  schema_version: number
  reference: { reference_provenance: string; coordinate_provenance: string }
  envelope: { version: string; units: string; provenance: string; vertices: [number, number][]; boundary_tolerance_m: number }
  point_counts: Record<string, number>
  coverage: CoverageInterval[]
  evidence: Finding[]
  evidence_total: number
  evidence_exported: number
  evidence_truncated: boolean
}

export interface Section {
  path: string
  point_count: number
  centre_m: number
  half_width_m: number
}

export interface Manifest {
  schema_version: number
  point_count: number
  region_point_count: number
  positions: string
  colors?: string
  report: string
  sections: Record<string, Section>
  source_sha256: string
  run_id: string
}

export interface RunData {
  manifest: Manifest
  report: Report
  positions: Float32Array
  colors: Uint8Array | null
  loadMs: number
}

export const formatNumber = (value: number, digits = 2) => value.toFixed(digits)
export const formatCount = (value: number) => value.toLocaleString('en-AU')
export const statusLabel = (status: Finding['status']) => status === 'candidate' ? 'Candidate' : 'Boundary uncertainty'
