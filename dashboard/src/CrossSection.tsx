import { useEffect, useRef, useState } from 'react'
import { fetchBinary } from './data'
import { formatCount, formatNumber } from './types'
import type { Finding, Report, Section } from './types'

export function CrossSection({ section, finding, report }: { section: Section | undefined; finding: Finding | null; report: Report }) {
  const canvas = useRef<HTMLCanvasElement>(null)
  const [points, setPoints] = useState<Float32Array | null>(null)
  const [error, setError] = useState('')
  useEffect(() => {
    setPoints(null)
    setError('')
    if (!section) return
    const controller = new AbortController()
    fetchBinary(section.path, controller.signal).then(buffer => {
      const data = new Float32Array(buffer)
      if (data.length !== section.point_count * 2) throw new Error('Unexpected section buffer size.')
      if (!controller.signal.aborted) setPoints(data)
    }).catch(error => { if (!controller.signal.aborted) setError(error.message) })
    return () => controller.abort()
  }, [section])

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
      const scale = Math.min((width - 80) / 10, (height - 42) / 5.5)
      const left = width / 2, bottom = height - 29 - 0.8 * scale
      const x = (v: number) => left + v * scale
      const y = (v: number) => bottom - v * scale
      ctx.font = '11px ui-sans-serif, system-ui'
      ctx.strokeStyle = '#deded7'
      ctx.lineWidth = 1
      ctx.fillStyle = '#747a77'
      for (let i = -4; i <= 4; i++) {
        ctx.beginPath(); ctx.moveTo(x(i), 8); ctx.lineTo(x(i), height - 25); ctx.stroke()
        ctx.textAlign = 'center'; ctx.fillText(String(i), x(i), height - 12)
      }
      for (let i = 0; i <= 4; i++) {
        ctx.beginPath(); ctx.moveTo(35, y(i)); ctx.lineTo(width - 18, y(i)); ctx.stroke()
        ctx.textAlign = 'right'; ctx.fillText(String(i), 30, y(i) + 4)
      }
      ctx.strokeStyle = '#969e98'
      ctx.beginPath(); ctx.moveTo(x(0), 8); ctx.lineTo(x(0), height - 25); ctx.stroke()
      ctx.save(); ctx.beginPath(); ctx.rect(35, 8, width - 53, height - 33); ctx.clip()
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
        ctx.font = 'bold 11px ui-sans-serif, system-ui'; ctx.textAlign = 'left'; ctx.fillText('Selected', px + 12, py - 8)
      }
      ctx.restore()
      ctx.fillStyle = '#555f5b'; ctx.font = '10px ui-sans-serif, system-ui'
      ctx.textAlign = 'center'; ctx.fillText('LATERAL (m)', width / 2, height - 1)
      ctx.save(); ctx.translate(9, height / 2); ctx.rotate(-Math.PI / 2); ctx.fillText('HEIGHT (m)', 0, 0); ctx.restore()
    }
    const observer = new ResizeObserver(draw); observer.observe(element); draw()
    return () => observer.disconnect()
  }, [points, finding, report])

  return <section className="section-panel">
    <div className="panel-heading section-heading"><div><h2>Cross-section</h2><span>{section ? `CH ${formatNumber(section.centre_m)} m · ±${formatNumber(section.half_width_m)} m` : 'Choose a finding or interval'}</span></div><span className="section-caption" role="status">{points ? `${formatCount(points.length / 2)} section points` : error || (section ? 'Loading section…' : 'Section unavailable')}</span></div>
    <div className="section-chart"><canvas ref={canvas} aria-label="Cross-section of the selected chainage with envelope and evidence" role="img" /></div>
  </section>
}
