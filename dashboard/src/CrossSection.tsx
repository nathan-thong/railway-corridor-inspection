import { useEffect, useRef, useState } from 'react'
import { fetchBinary } from './data'
import { formatCount, formatNumber } from './types'
import type { Finding, Report, Section } from './types'

export function CrossSection({ section, finding, report }: { section: Section | undefined; finding: Finding | null; report: Report }) {
  const canvas = useRef<HTMLCanvasElement>(null)
  const [points, setPoints] = useState<Float32Array | null>(null)
  const [error, setError] = useState('')
  const [attempt, setAttempt] = useState(0)
  useEffect(() => {
    setPoints(null)
    setError('')
    if (!section) return
    const controller = new AbortController()
    fetchBinary(section.path, controller.signal, attempt > 0 ? 'reload' : 'default').then(buffer => {
      const data = new Float32Array(buffer)
      if (data.length !== section.point_count * 2) throw new Error('Unexpected section buffer size.')
      if (!controller.signal.aborted) setPoints(data)
    }).catch(error => { if (!controller.signal.aborted) setError(error instanceof Error ? error.message : 'Section data could not be loaded.') })
    return () => controller.abort()
  }, [section, attempt])

  useEffect(() => {
    if (!canvas.current) return
    const element = canvas.current
    const draw = () => {
      const width = element.clientWidth, height = element.clientHeight
      if (!width || !height) return
      const dpr = Math.min(window.devicePixelRatio, 2)
      element.width = Math.round(width * dpr)
      element.height = Math.round(height * dpr)
      const ctx = element.getContext('2d')!
      ctx.scale(dpr, dpr)
      ctx.fillStyle = '#faf9f6'
      ctx.fillRect(0, 0, width, height)
      const scale = Math.max(0.01, Math.min((width - 64) / 10, (height - 48) / 5.5))
      const left = (width + 14) / 2, bottom = height - 32 - 0.8 * scale
      const x = (v: number) => left + v * scale
      const y = (v: number) => bottom - v * scale
      ctx.font = '12px ui-sans-serif, system-ui'
      ctx.strokeStyle = '#deded7'
      ctx.lineWidth = 1
      ctx.fillStyle = '#505a55'
      for (let i = -4; i <= 4; i++) {
        ctx.beginPath(); ctx.moveTo(x(i), 8); ctx.lineTo(x(i), height - 25); ctx.stroke()
        ctx.textAlign = 'center'
        if (width >= 320 || i % 2 === 0) ctx.fillText(String(i), x(i), height - 15)
      }
      for (let i = 0; i <= 4; i++) {
        ctx.beginPath(); ctx.moveTo(32, y(i)); ctx.lineTo(width - 12, y(i)); ctx.stroke()
        ctx.textAlign = 'right'; ctx.fillText(String(i), 27, y(i) + 4)
      }
      ctx.strokeStyle = '#969e98'
      ctx.beginPath(); ctx.moveTo(x(0), 8); ctx.lineTo(x(0), height - 25); ctx.stroke()
      ctx.save(); ctx.beginPath(); ctx.rect(32, 8, width - 44, height - 40); ctx.clip()
      if (points) {
        ctx.fillStyle = '#55656180'
        for (let i = 0; i < points.length; i += 2) ctx.fillRect(x(points[i]), y(points[i + 1]), 1.35, 1.35)
      }
      ctx.beginPath()
      report.envelope.vertices.forEach(([lateral, h], i) => i === 0 ? ctx.moveTo(x(lateral), y(h)) : ctx.lineTo(x(lateral), y(h)))
      ctx.closePath()
      ctx.fillStyle = '#668d8210'; ctx.fill()
      ctx.strokeStyle = '#a5bfb3'; ctx.lineWidth = Math.max(1, 2 * report.envelope.boundary_tolerance_m * scale); ctx.stroke()
      ctx.strokeStyle = '#467b6e'; ctx.lineWidth = 1.4; ctx.stroke()
      if (finding) {
        const px = x(finding.lateral_m), py = y(finding.height_m)
        const selectedColor = finding.status === 'candidate' ? '#c83f2d' : '#94611b'
        ctx.strokeStyle = selectedColor; ctx.lineWidth = 1.5
        ctx.beginPath(); ctx.arc(px, py, 8, 0, Math.PI * 2); ctx.stroke()
        ctx.fillStyle = selectedColor; ctx.beginPath(); ctx.arc(px, py, 3, 0, Math.PI * 2); ctx.fill()
      }
      ctx.restore()
      ctx.fillStyle = '#505a55'; ctx.font = '11px ui-sans-serif, system-ui'
      ctx.textAlign = 'center'; ctx.fillText('LATERAL (m)', width / 2, height - 1)
      ctx.save(); ctx.translate(10, height / 2); ctx.rotate(-Math.PI / 2); ctx.fillText('HEIGHT (m)', 0, 0); ctx.restore()
    }
    const observer = new ResizeObserver(draw); observer.observe(element); draw()
    return () => observer.disconnect()
  }, [points, finding, report])

  return <section className="section-panel">
    <div className="panel-heading section-heading"><div><h2>Cross-section</h2><span>{section ? `CH ${formatNumber(section.centre_m)} m · ±${formatNumber(section.half_width_m)} m` : 'Choose a finding or interval'}</span></div><span className="section-caption" role="status">{points ? `${formatCount(points.length / 2)} section points` : error || (section ? 'Loading section…' : 'Section unavailable')}</span></div>
    <div className="section-chart"><canvas ref={canvas} aria-label="Cross-section of the selected chainage with demo envelope and selected evidence when available" role="img" /></div>
    <div className="section-legend" aria-label="Chart legend">
      <span><i className="section-mark section-mark-returns" />Observed returns</span>
      <span><i className="section-mark section-mark-envelope" />Demo envelope</span>
      <span><i className="section-mark section-mark-band" />±{formatNumber(report.envelope.boundary_tolerance_m)} m tolerance</span>
      <span><i className={`section-mark section-mark-selected ${finding?.status === 'boundary_uncertainty' ? 'boundary' : ''}`} />Selected exact evidence{!finding ? ' (none)' : ''}</span>
    </div>
    {finding && <p className="section-note">The marker highlights the exact evidence coordinates over the plotted returns.</p>}
    {error && <div className="section-recovery"><span role="alert">Section data could not be loaded. {error}</span><button type="button" className="button" onClick={() => setAttempt(value => value + 1)}>Retry section</button></div>}
  </section>
}
