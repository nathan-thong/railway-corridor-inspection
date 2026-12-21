import * as THREE from 'three'

export interface BenchmarkSample {
  density: number
  points: number
  frames: number
  fps: number
  medianFrameMs: number
  p95FrameMs: number
  medianSubmissionMs: number
  drawCalls: number
}

export interface BenchmarkReport {
  renderer: string
  vendor: string
  userAgent: string
  viewport: { width: number; height: number; pixelRatio: number }
  drawingBuffer: { width: number; height: number }
  sourcePoints: number
  samples: BenchmarkSample[]
}

const percentile = (values: number[], fraction: number) => {
  const sorted = [...values].sort((a, b) => a - b)
  return sorted[Math.min(sorted.length - 1, Math.floor((sorted.length - 1) * fraction))] ?? 0
}

export async function benchmarkRenderer(renderer: THREE.WebGLRenderer, scene: THREE.Scene,
  camera: THREE.PerspectiveCamera, points: THREE.Points, target: THREE.Vector3, count: number,
  signal: AbortSignal): Promise<BenchmarkReport> {
  const context = renderer.getContext()
  const debug = context.getExtension('WEBGL_debug_renderer_info')
  const rendererName = String(context.getParameter(debug?.UNMASKED_RENDERER_WEBGL ?? context.RENDERER))
  const vendor = String(context.getParameter(debug?.UNMASKED_VENDOR_WEBGL ?? context.VENDOR))
  const viewport = renderer.getSize(new THREE.Vector2())
  const buffer = renderer.getDrawingBufferSize(new THREE.Vector2())
  const savedPosition = camera.position.clone()
  const offset = savedPosition.clone().sub(target)
  const savedRange = { ...points.geometry.drawRange }
  const report: BenchmarkReport = {
    renderer: rendererName, vendor, userAgent: navigator.userAgent,
    viewport: { width: viewport.x, height: viewport.y, pixelRatio: renderer.getPixelRatio() },
    drawingBuffer: { width: buffer.x, height: buffer.y }, sourcePoints: count, samples: [],
  }
  try {
    for (const density of [25, 45, 100]) {
      const budget = Math.floor(count * density / 100)
      points.geometry.setDrawRange(0, budget)
      const intervals: number[] = [], submissions: number[] = []
      let previous = 0, started = 0, warmup = 0
      await new Promise<void>((resolve, reject) => {
        let frameId = 0
        const finish = (error?: Error) => {
          cancelAnimationFrame(frameId)
          signal.removeEventListener('abort', abort)
          document.removeEventListener('visibilitychange', visibilityChanged)
          if (error) reject(error)
          else resolve()
        }
        const abort = () => finish(new Error('Benchmark cancelled.'))
        const visibilityChanged = () => { if (document.hidden) finish(new Error('Keep the benchmark tab visible until it completes.')) }
        const frame = (timestamp: number) => {
          if (signal.aborted) { abort(); return }
          if (document.hidden) { visibilityChanged(); return }
          if (!started) started = timestamp
          const angle = (timestamp - started) * 0.00038
          camera.position.set(target.x + offset.x * Math.cos(angle) - offset.z * Math.sin(angle),
            target.y + offset.y, target.z + offset.x * Math.sin(angle) + offset.z * Math.cos(angle))
          camera.lookAt(target)
          const start = performance.now()
          renderer.render(scene, camera)
          const submit = performance.now() - start
          if (warmup >= 5 && previous) { intervals.push(timestamp - previous); submissions.push(submit) }
          warmup++
          previous = timestamp
          if (timestamp - started >= 2200 && intervals.length >= 5) finish()
          else frameId = requestAnimationFrame(frame)
        }
        signal.addEventListener('abort', abort, { once: true })
        document.addEventListener('visibilitychange', visibilityChanged)
        if (signal.aborted) abort()
        else frameId = requestAnimationFrame(frame)
      })
      if (!intervals.length) throw new Error('Keep the benchmark tab visible until it completes.')
      report.samples.push({ density, points: budget, frames: intervals.length,
        fps: 1000 * intervals.length / intervals.reduce((sum, time) => sum + time, 0),
        medianFrameMs: percentile(intervals, 0.5), p95FrameMs: percentile(intervals, 0.95),
        medianSubmissionMs: percentile(submissions, 0.5), drawCalls: renderer.info.render.calls })
    }
    return report
  } finally {
    points.geometry.setDrawRange(savedRange.start, savedRange.count)
    camera.position.copy(savedPosition)
    camera.lookAt(target)
  }
}
