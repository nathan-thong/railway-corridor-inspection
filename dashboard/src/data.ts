import type { Manifest, Report, RunData } from './types'

const base = '/runs/sncf/'

export async function loadRun(signal: AbortSignal): Promise<RunData> {
  const start = performance.now()
  const manifest = await fetchJSON<Manifest>(`${base}manifest.json`, signal)
  if (manifest.schema_version !== 1) throw new Error('Unsupported display bundle version.')
  const [report, buffer, colors] = await Promise.all([
    fetchJSON<Report>(`${base}${manifest.report}`, signal),
    fetchBinary(manifest.positions, signal),
    manifest.colors ? fetchBinary(manifest.colors, signal) : Promise.resolve(null),
  ])
  if (report.run_id !== manifest.run_id || report.source_sha256 !== manifest.source_sha256) {
    throw new Error('The display bundle does not match the inspection report.')
  }
  const positions = new Float32Array(buffer)
  if (positions.length !== manifest.point_count * 3 || (colors && colors.byteLength !== positions.length)) {
    throw new Error('Point buffer length does not match the manifest.')
  }
  return { manifest, report, positions, colors: colors ? new Uint8Array(colors) : null, loadMs: performance.now() - start }
}

async function fetchJSON<T>(path: string, signal: AbortSignal): Promise<T> {
  const response = await fetch(path, { signal, cache: 'no-store' })
  if (!response.ok) throw new Error(`Could not load ${path}. Generate the local viewer bundle first.`)
  return await response.json() as T
}

export async function fetchBinary(path: string, signal: AbortSignal, cache: RequestCache = 'default'): Promise<ArrayBuffer> {
  const response = await fetch(`${base}${path}`, { signal, cache })
  if (!response.ok) throw new Error(`Could not load ${path}.`)
  return response.arrayBuffer()
}
