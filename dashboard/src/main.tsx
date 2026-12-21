import { useCallback, useEffect, useMemo, useRef, useState } from 'react'
import { createRoot } from 'react-dom/client'
import { loadRun } from './data'
import { Viewport } from './Viewport'
import { CrossSection } from './CrossSection'
import { formatCount, formatNumber, statusLabel } from './types'
import type { CoverageInterval, Finding, RunData } from './types'
import './styles.css'

function intervalForFinding(coverage: CoverageInterval[], finding: Finding) {
  return Math.max(0, coverage.findIndex((row, index) =>
    finding.chainage_m >= row.start &&
    (finding.chainage_m < row.end || (index === coverage.length - 1 && finding.chainage_m === row.end))))
}

function App() {
  const [run, setRun] = useState<RunData | null>(null)
  const [error, setError] = useState('')
  const [reload, setReload] = useState(0)
  const [finding, setFinding] = useState<Finding | null>(null)
  const [interval, setInterval] = useState(0)
  const [filter, setFilter] = useState<'all' | 'candidate' | 'boundary_uncertainty'>('all')
  const [density, setDensity] = useState(45)
  const [reset, setReset] = useState(0)
  const [focus, setFocus] = useState(0)
  const [renderMs, setRenderMs] = useState(0)
  const [sourceExpanded, setSourceExpanded] = useState(false)
  const [copyStatus, setCopyStatus] = useState('')
  const lastMetric = useRef(0)
  const updateRender = useCallback((ms: number) => {
    const now = performance.now()
    if (now - lastMetric.current < 500 && lastMetric.current !== 0) return
    lastMetric.current = now
    setRenderMs(previous => previous === 0 ? ms : 0.9 * previous + 0.1 * ms)
  }, [])

  useEffect(() => {
    const controller = new AbortController()
    setError(''); setRun(null); setFinding(null); setInterval(0); setFilter('all'); setFocus(0)
    loadRun(controller.signal).then(data => {
      setRun(data)
      const first = [...data.report.evidence].sort((a, b) => a.chainage_m - b.chainage_m)[0]
      if (first) {
        setFinding(first)
        setInterval(intervalForFinding(data.report.coverage, first))
      }
    }).catch(error => { if (!controller.signal.aborted) setError(error.message) })
    return () => controller.abort()
  }, [reload])

  const findings = useMemo(() => run ? [...run.report.evidence].filter(item => filter === 'all' || item.status === filter).sort((a, b) => a.chainage_m - b.chainage_m) : [], [run, filter])
  const chooseFinding = (record: Finding) => {
    setFinding(record)
    setCopyStatus('')
    if (run) setInterval(intervalForFinding(run.report.coverage, record))
  }
  const findingIndex = findings.findIndex(item => item.evidence_id === finding?.evidence_id)
  const previousFinding = () => {
    if (findingIndex > 0) chooseFinding(findings[findingIndex - 1])
  }
  const nextFinding = () => {
    if (findingIndex < findings.length - 1) chooseFinding(findings[findingIndex + 1])
  }

  async function copyEvidence() {
    if (!finding) return
    try {
      await navigator.clipboard.writeText(finding.evidence_id)
      setCopyStatus('Copied evidence ID')
    } catch {
      setCopyStatus('Could not copy evidence ID')
    }
  }

  if (!run) return <main className="loading-shell"><div className="wordmark">CorridorLens<span>.</span></div><h1>{error ? 'Inspection unavailable' : 'Loading inspection'}</h1><p>{error || 'Reading the local survey display bundle and inspection evidence.'}</p>{error && <button onClick={() => setReload(x => x + 1)}>Retry</button>}</main>
  const { report, manifest } = run
  const missingCrs = report.ingestion_warnings.includes('missing_crs')
  const currentInterval = report.coverage[interval]
  const chainage = finding?.chainage_m ?? (currentInterval.start + currentInterval.end) / 2
  const section = manifest.sections[finding ? `finding:${finding.source_record_index}` : `interval:${interval}`]
  const projectedCount = report.point_counts.candidate + report.point_counts.boundary_uncertainty + report.point_counts.outside_envelope
  const qualityText = currentInterval.status === 'candidate_observed'
    ? currentInterval.coverage_sufficient ? 'Candidate observed. Coverage count meets the demo threshold.' : 'Candidate observed in a sparsely sampled interval.'
    : currentInterval.status === 'insufficient_observations'
      ? currentInterval.boundary_uncertainty ? 'Boundary returns need review before drawing a conclusion.' : 'Too few observations to assess this interval.'
      : 'No candidate observed in sampled returns. Unobserved areas remain unknown.'

  return <div className="app">
    <header className="topbar">
      <div className="brand"><span className="brand-symbol" aria-hidden="true"><i /><i /><i /></span><div className="wordmark">CorridorLens<span>.</span></div></div>
      <div className="top-run"><span className="top-divider" /><div><strong>{report.source}</strong><small>Supplied reference · {missingCrs ? 'Source CRS absent' : 'Source coordinates'}</small></div></div>
      <div className="top-actions"><span className="demo-label"><span className="status-dot" /> Demonstration run</span><button className="button" onClick={() => setReload(x => x + 1)}>Reload run</button></div>
    </header>
    <main className="workspace">
      <aside className="findings-panel">
        <div className="side-title"><h1>Findings</h1><span className="number">{formatCount(report.evidence.length)}</span></div>
        <p className="support">Select a finding to locate it in the survey and inspect its measurements.</p>
        <div className="finding-filter" aria-label="Filter findings">{([['all','All'], ['candidate','Candidates'], ['boundary_uncertainty','Uncertain']] as const).map(([value,label]) => <button key={value} className={filter === value ? 'active' : ''} aria-pressed={filter === value} onClick={() => { setFilter(value); if (value !== 'all' && finding?.status !== value) setFinding(null) }}>{label}</button>)}</div>
        <div className="column-label"><span>CHAINAGE / RECORD</span><span>STATUS</span></div>
        <div className="findings-list">
          {findings.map(item => <button key={item.evidence_id} className={`finding-row ${finding?.evidence_id === item.evidence_id ? 'selected' : ''}`} aria-pressed={finding?.evidence_id === item.evidence_id} onClick={() => chooseFinding(item)}>
            <div><span className="finding-chainage">{formatNumber(item.chainage_m)} <small>m</small></span><span className="record">#{item.source_record_index}</span></div>
            <div className="finding-status"><span className={`finding-dot ${item.status}`} />{item.status === 'candidate' ? 'Candidate' : 'Uncertain'}</div>
          </button>)}
          {!findings.length && <p className="empty">{filter === 'boundary_uncertainty' && !report.evidence_truncated ? 'No boundary uncertainties were reported in this run.' : 'No exported findings match this filter.'}</p>}
        </div>
        <div className="findings-footer"><strong>{formatCount(report.decoded_point_count)}</strong><span>Source points analysed</span><small>{formatCount(projectedCount)} projected within inspection scope</small><small>{report.evidence_truncated ? 'Evidence export is limited.' : 'All candidate evidence exported.'}</small></div>
      </aside>

      <section className="viewer-panel">
        <div className="viewer-header"><div className="viewer-title"><h1>Corridor inspection</h1><p>Supplied alignment · {formatNumber(report.coverage.at(-1)!.end)} m reference</p></div><div className="viewer-controls"><label className="density">Density <input type="range" min="10" max="100" step="5" value={density} aria-label="Point display density" onChange={e => setDensity(Number(e.target.value))} /><span>{density}%</span></label><button className="button" onClick={() => setReset(x => x + 1)}>Reset view</button></div><div className="finding-navigation" aria-label="Finding navigation" onKeyDown={event => {
          if (event.key === 'ArrowLeft') { event.preventDefault(); previousFinding() }
          if (event.key === 'ArrowRight') { event.preventDefault(); nextFinding() }
        }}><button className="button" disabled={findingIndex <= 0} onClick={previousFinding} aria-label="Previous finding">Previous</button><span role="status">{findingIndex >= 0 ? `${findingIndex + 1} / ${findings.length} findings` : findings.length ? 'Interval selected' : 'No matching findings'}</span><button className="button" disabled={!findings.length || findingIndex >= findings.length - 1} onClick={nextFinding} aria-label="Next finding">Next</button><button className="button focus-button" disabled={!finding} onClick={() => setFocus(value => value + 1)}>Focus in 3D</button></div></div>
        <label className="mobile-finding-select">Finding <select value={finding?.evidence_id ?? ''} onChange={event => {
          const selected = report.evidence.find(record => record.evidence_id === event.target.value)
          if (selected) { setFilter('all'); chooseFinding(selected) }
        }}><option value="" disabled>Select a finding</option>{[...report.evidence].sort((a,b) => a.chainage_m-b.chainage_m).map(record => <option key={record.evidence_id} value={record.evidence_id}>{formatNumber(record.chainage_m)} m · {statusLabel(record.status)}</option>)}</select></label>
        <Viewport run={run} finding={finding} chainage={chainage} density={density} reset={reset} focus={focus}
          benchmarkMode={new URLSearchParams(window.location.search).has('benchmark')} onRender={updateRender} />
        <CrossSection key={section?.path} section={section} finding={finding} report={report} />
        <div className="chainage"><div className="chainage-heading"><h2>Chainage</h2><span>{formatNumber(chainage)} m selected</span></div><div className="chainage-strip" aria-label="Chainage navigation">
          {report.coverage.map((row, index) => <button key={row.start} className={`interval ${row.status} ${interval === index ? 'current' : ''}`} title={`${formatNumber(row.start)}–${formatNumber(row.end)} m · ${row.candidate_count} candidates · ${row.status.replaceAll('_', ' ')}`} aria-label={`${row.start} to ${row.end} metres, ${row.candidate_count} candidates`} aria-pressed={interval === index} style={{ flex: row.end - row.start }} onClick={() => { setInterval(index); setFinding(null) }}><span>{row.start.toFixed(0)}</span>{row.candidate_count > 0 && <i>{row.candidate_count}</i>}</button>)}
          <span className="end-label">{formatNumber(report.coverage.at(-1)!.end, 1)} m</span>
        </div><div className="chainage-key"><span><i className="candidate-key" /> Candidate observed</span><span><i className="no-candidate-key" /> No candidate observed</span><span><i className="uncertain-key" /> Insufficient</span></div></div>
      </section>

      <aside className="inspector-panel">
        <div className="side-title"><h2>Evidence inspector</h2></div>
        <div className="source-context"><p>{report.source} · {missingCrs ? 'Source file has no embedded CRS.' : 'Source coordinate provenance recorded.'}</p><button className="text-button" onClick={() => setSourceExpanded(value => !value)} aria-expanded={sourceExpanded}>Run provenance {sourceExpanded ? '−' : '+'}</button>{sourceExpanded && <div className="source-details"><p>{report.reference.coordinate_provenance}</p><p>{report.reference.reference_provenance}</p><p>{report.envelope.provenance}</p><p className="hash">{report.source_sha256}</p></div>}</div>
        {finding ? <><div className="selected-summary"><span className={`evidence-state ${finding.status}`}><i />{statusLabel(finding.status)}</span><strong>{formatNumber(finding.chainage_m)}<small> m</small></strong><span>Chainage · Source record {finding.source_record_index}</span></div>
        <dl className="measurements"><div><dt>Lateral offset</dt><dd>{finding.lateral_m >= 0 ? '+' : ''}{formatNumber(finding.lateral_m,3)} <small>m</small></dd></div><div><dt>Reference height</dt><dd>{formatNumber(finding.height_m,3)} <small>m</small></dd></div><div><dt>Boundary distance</dt><dd>{formatNumber(finding.boundary_distance_m,3)} <small>m</small></dd></div></dl>
        <p className="measurement-note">Shortest distance to the envelope edge. {finding.status === 'candidate' ? 'Inside the illustrative envelope, beyond tolerance.' : 'Within the tolerance band; boundary status remains uncertain.'}</p>
        <div className="inspector-block"><h3>Source coordinates</h3><dl className="coords">{['E','N','Z'].map((label, i) => <div key={label}><dt>{label}</dt><dd>{formatNumber(finding.source_xyz[i],3)} m</dd></div>)}</dl><button className="text-button" onClick={() => void copyEvidence()}>Copy evidence ID</button>{copyStatus && <p className="support" role="status">{copyStatus}</p>}</div></> : <div className="selected-summary"><span className="evidence-state">Interval observation</span><strong>{formatNumber(currentInterval.start,1)}–{formatNumber(currentInterval.end,1)}<small> m</small></strong><span>Select a finding to inspect exact source evidence.</span></div>}
        <div className="inspector-block"><h3>Interval observations</h3><dl className="coords"><div><dt>Projected points</dt><dd>{formatCount(currentInterval.point_count)}</dd></div><div><dt>Candidates</dt><dd>{currentInterval.candidate_count}</dd></div><div><dt>Boundary returns</dt><dd>{currentInterval.boundary_count}</dd></div></dl><p className="quality-note">{qualityText}</p></div>
        <div className="inspector-block"><p className="support">Illustrative envelope · {formatNumber(report.envelope.boundary_tolerance_m)} m boundary tolerance.</p></div>
      </aside>
    </main>
    <footer className="statusbar"><span><i className="status-dot" /> {formatCount(manifest.region_point_count)} source points in display region</span><span>{new URLSearchParams(window.location.search).has('benchmark') ? `Load ${Math.round(run.loadMs)} ms · render submission ${formatNumber(renderMs,1)} ms` : `${formatCount(manifest.point_count)} available display points`}</span><span>Non-operational demonstration · SNCF Réseau / ODbL</span></footer>
  </div>
}

createRoot(document.getElementById('root')!).render(<App />)
