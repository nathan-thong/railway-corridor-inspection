import { useEffect, useRef, useState } from 'react'
import * as THREE from 'three'
import { OrbitControls } from 'three/addons/controls/OrbitControls.js'
import type { Finding, RunData } from './types'
import { formatCount } from './types'
import { benchmarkRenderer, type BenchmarkReport } from './benchmark'

interface Props {
  run: RunData
  finding: Finding | null
  chainage: number
  density: number
  reset: number
  onRender: (milliseconds: number) => void
  focus: number
  benchmarkMode: boolean
}

interface ViewState {
  points: THREE.Points
  marker: THREE.Mesh
  section: THREE.LineSegments
  camera: THREE.PerspectiveCamera
  controls: OrbitControls
  render: () => void
  reset: () => void
  setView: (preset: 'overview' | 'side' | 'top') => void
  benchmark: () => Promise<BenchmarkReport>
}

function coprimeStride(count: number): number {
  const gcd = (a: number, b: number): number => b ? gcd(b, a % b) : a
  let stride = Math.max(1, Math.floor(count * 0.6180339887))
  while (gcd(stride, count) !== 1) stride++
  return stride
}

export function Viewport({ run, finding, chainage, density, reset, onRender, focus, benchmarkMode }: Props) {
  const host = useRef<HTMLDivElement>(null)
  const view = useRef<ViewState | null>(null)
  const [error, setError] = useState('')
  const [benchmark, setBenchmark] = useState<BenchmarkReport | null>(null)
  const [benchmarkRunning, setBenchmarkRunning] = useState(false)
  const [benchmarkError, setBenchmarkError] = useState('')

  useEffect(() => {
    if (!host.current) return
    const element = host.current
    const scene = new THREE.Scene()
    scene.background = new THREE.Color('#20272a')
    let renderer: THREE.WebGLRenderer
    try {
      renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' })
    } catch {
      setError('WebGL is unavailable. The cross-section and evidence list remain usable.')
      return
    }
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2))
    renderer.outputColorSpace = THREE.SRGBColorSpace
    element.appendChild(renderer.domElement)
    renderer.domElement.setAttribute('aria-label', 'Interactive 3D track-relative point cloud')
    renderer.domElement.setAttribute('aria-describedby', 'camera-instructions')
    renderer.domElement.tabIndex = 0
    const length = run.report.coverage.at(-1)?.end ?? 20
    const camera = new THREE.PerspectiveCamera(48, 1, 0.05, 250)
    const controls = new OrbitControls(camera, renderer.domElement)
    controls.minDistance = 1
    controls.maxDistance = 100
    controls.enableDamping = false
    controls.screenSpacePanning = true
    const resetCamera = () => {
      controls.target.set(length * 0.46, 1.2, 0)
      const fit = Math.max(1, 1.55 / camera.aspect)
      camera.position.copy(controls.target).add(new THREE.Vector3(length * 0.42, 9.3, 15.5).multiplyScalar(fit))
      controls.update()
    }
    const setView = (preset: 'overview' | 'side' | 'top') => {
      if (!controls.enabled) return
      if (preset === 'overview') {
        resetCamera()
        return
      }
      controls.target.set(length / 2, 1.2, 0)
      const distance = Math.max(12, length * 0.85) * Math.max(1, 1.55 / camera.aspect)
      camera.position.copy(controls.target).add(preset === 'side'
        ? new THREE.Vector3(0, 0, distance)
        : new THREE.Vector3(0, distance, 0.01))
      controls.update()
    }
    resetCamera()

    // Exported positions are [chainage, lateral, height]. Render with Y up and left at negative Z.
    const position = new Float32Array(run.positions.length)
    const color = new Float32Array(run.positions.length)
    const count = run.manifest.point_count
    const stride = coprimeStride(count)
    // Permute display order deterministically so small draw ranges still span the region.
    for (let i = 0; i < position.length; i += 3) {
      const source = ((i / 3 * stride) % count) * 3
      position[i] = run.positions[source]
      position[i + 1] = run.positions[source + 2]
      position[i + 2] = -run.positions[source + 1]
      if (run.colors) {
        for (let axis = 0; axis < 3; axis++) color[i + axis] = 0.19 + 0.81 * run.colors[source + axis] / 255
      } else {
        const height = Math.min(1, Math.max(0, (position[i + 1] + 0.4) / 5))
        color[i] = 0.36 + height * 0.3
        color[i + 1] = 0.52 + height * 0.28
        color[i + 2] = 0.53 + height * 0.15
      }
    }
    const geometry = new THREE.BufferGeometry()
    geometry.setAttribute('position', new THREE.BufferAttribute(position, 3))
    geometry.setAttribute('color', new THREE.BufferAttribute(color, 3))
    const points = new THREE.Points(geometry, new THREE.PointsMaterial({ size: 0.035, vertexColors: true, sizeAttenuation: true }))
    scene.add(points)

    const grid = new THREE.GridHelper(40, 40, '#566367', '#343e42')
    grid.position.set(length / 2, -0.15, 0)
    scene.add(grid)
    const outline = run.report.envelope.vertices
    const lines: number[] = []
    const vertex = (s: number, v: [number, number]) => [s, v[1], -v[0]]
    outline.forEach((v, i) => {
      const next = outline[(i + 1) % outline.length]
      lines.push(...vertex(0, v), ...vertex(0, next), ...vertex(length, v), ...vertex(length, next), ...vertex(0, v), ...vertex(length, v))
    })
    const wire = new THREE.BufferGeometry()
    wire.setAttribute('position', new THREE.Float32BufferAttribute(lines, 3))
    scene.add(new THREE.LineSegments(wire, new THREE.LineBasicMaterial({ color: '#80b6b0' })))
    const alignment = new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(0, 0, 0), new THREE.Vector3(length, 0, 0)])
    scene.add(new THREE.Line(alignment, new THREE.LineBasicMaterial({ color: '#e7e4d7' })))

    const findingPoints = new THREE.BufferGeometry().setFromPoints(run.report.evidence.map(e => new THREE.Vector3(e.chainage_m, e.height_m, -e.lateral_m)))
    findingPoints.setAttribute('color', new THREE.Float32BufferAttribute(run.report.evidence.flatMap(e => {
      const color = new THREE.Color(e.status === 'candidate' ? '#ff654f' : '#e6ae58')
      return [color.r, color.g, color.b]
    }), 3))
    scene.add(new THREE.Points(findingPoints, new THREE.PointsMaterial({ vertexColors: true, size: 0.14, depthTest: false })))
    const marker = new THREE.Mesh(new THREE.SphereGeometry(0.13, 10, 8), new THREE.MeshBasicMaterial({ color: '#ff674f', depthTest: false }))
    scene.add(marker)
    const sectionGeometry = new THREE.BufferGeometry().setFromPoints([
      new THREE.Vector3(0, -0.2, -3), new THREE.Vector3(0, 4.2, -3),
      new THREE.Vector3(0, 4.2, -3), new THREE.Vector3(0, 4.2, 3),
      new THREE.Vector3(0, 4.2, 3), new THREE.Vector3(0, -0.2, 3),
      new THREE.Vector3(0, -0.2, 3), new THREE.Vector3(0, -0.2, -3),
    ])
    const section = new THREE.LineSegments(sectionGeometry, new THREE.LineBasicMaterial({ color: '#edd4a3', transparent: true, opacity: 0.85 }))
    scene.add(section)
    let pendingFrame = 0
    let measuring = false
    const lifetime = new AbortController()
    const render = () => {
      if (pendingFrame || measuring || lifetime.signal.aborted) return
      pendingFrame = requestAnimationFrame(() => {
        pendingFrame = 0
        const start = performance.now()
        renderer.render(scene, camera)
        onRender(performance.now() - start)
      })
    }
    const resize = () => {
      const width = element.clientWidth, height = element.clientHeight
      if (!width || !height) return
      camera.aspect = width / height
      camera.updateProjectionMatrix()
      renderer.setSize(width, height, false)
      render()
    }
    const onCameraKey = (event: KeyboardEvent) => {
      if (!controls.enabled || event.altKey || event.ctrlKey || event.metaKey) return
      const horizontal = event.key === 'ArrowRight' ? 1 : event.key === 'ArrowLeft' ? -1 : 0
      const vertical = event.key === 'ArrowDown' ? 1 : event.key === 'ArrowUp' ? -1 : 0
      const zoom = event.key === '+' || event.key === '=' ? 0.85 : event.key === '-' ? 1.18 : 1
      if (!horizontal && !vertical && zoom === 1) return
      event.preventDefault()
      const offset = camera.position.clone().sub(controls.target)
      if (event.shiftKey && (horizontal || vertical)) {
        const step = offset.length() * 0.055
        const right = new THREE.Vector3(1, 0, 0).applyQuaternion(camera.quaternion)
        const up = new THREE.Vector3(0, 1, 0).applyQuaternion(camera.quaternion)
        const delta = right.multiplyScalar(horizontal * step).addScaledVector(up, -vertical * step)
        controls.target.add(delta)
        camera.position.add(delta)
      } else {
        const spherical = new THREE.Spherical().setFromVector3(offset)
        spherical.theta += horizontal * 0.12
        spherical.phi += vertical * 0.12
        spherical.makeSafe()
        spherical.radius = THREE.MathUtils.clamp(spherical.radius * zoom, controls.minDistance, controls.maxDistance)
        camera.position.copy(controls.target).add(new THREE.Vector3().setFromSpherical(spherical))
      }
      controls.update()
      render()
    }
    renderer.domElement.addEventListener('keydown', onCameraKey)
    controls.addEventListener('change', render)
    const observer = new ResizeObserver(resize)
    observer.observe(element)
    view.current = { points, marker, section, camera, controls, render, reset: resetCamera, setView,
      benchmark: async () => {
        measuring = true
        controls.enabled = false
        if (pendingFrame) cancelAnimationFrame(pendingFrame)
        pendingFrame = 0
        try { return await benchmarkRenderer(renderer, scene, camera, points, controls.target.clone(), count, lifetime.signal) }
        finally {
          measuring = false
          if (!lifetime.signal.aborted) { controls.enabled = true; controls.update(); render() }
        }
      },
    }
    resize()
    resetCamera()
    return () => {
      observer.disconnect()
      renderer.domElement.removeEventListener('keydown', onCameraKey)
      lifetime.abort()
      if (pendingFrame) cancelAnimationFrame(pendingFrame)
      controls.dispose()
      scene.traverse(object => {
        const mesh = object as THREE.Mesh
        mesh.geometry?.dispose()
        const materials = Array.isArray(mesh.material) ? mesh.material : [mesh.material]
        materials.forEach(material => material?.dispose())
      })
      renderer.dispose()
      renderer.domElement.remove()
      view.current = null
    }
  }, [run, onRender])

  useEffect(() => {
    if (!view.current) return
    view.current.points.geometry.setDrawRange(0, Math.max(1, Math.floor(run.manifest.point_count * density / 100)))
    view.current.render()
  }, [run, density])

  useEffect(() => {
    const current = view.current
    if (!current) return
    current.marker.visible = !!finding
    if (finding) {
      current.marker.position.set(finding.chainage_m, finding.height_m, -finding.lateral_m)
      const material = current.marker.material as THREE.MeshBasicMaterial
      material.color.set(finding.status === 'candidate' ? '#ff674f' : '#e6ae58')
    }
    current.section.position.x = chainage
    current.render()
  }, [run, finding, chainage])

  useEffect(() => { view.current?.reset(); view.current?.render() }, [reset])
  useEffect(() => {
    if (!view.current || focus === 0 || !finding) return
    const current = view.current
    const target = new THREE.Vector3(finding.chainage_m, finding.height_m, -finding.lateral_m)
    const direction = current.camera.position.clone().sub(current.controls.target).normalize()
    current.controls.target.copy(target)
    current.camera.position.copy(target).addScaledVector(direction, 6.5)
    current.controls.update()
    current.render()
  }, [focus])

  async function runBenchmark() {
    if (!view.current || benchmarkRunning) return
    setBenchmarkRunning(true); setBenchmarkError(''); setBenchmark(null)
    try { setBenchmark(await view.current.benchmark()) }
    catch (error) { setBenchmarkError(error instanceof Error ? error.message : String(error)) }
    finally { setBenchmarkRunning(false) }
  }

  return <div className="viewport">
    <div className="canvas-host" ref={host} />
    {error && <div className="viewport-error">{error}</div>}
    <div className="viewport-label">Track-relative point cloud</div>
    <div className="camera-views" aria-label="Camera viewpoints">
      {(['overview', 'side', 'top'] as const).map(preset => <button key={preset} className="camera-button" disabled={!!error || benchmarkRunning} onClick={() => view.current?.setView(preset)}>{preset === 'overview' ? 'Overview' : preset === 'side' ? 'Side' : 'Top'}</button>)}
      <details className="camera-help"><summary>Controls</summary><p id="camera-instructions">Drag to orbit, scroll or pinch to zoom, right-drag or two-finger drag to pan. Focus the 3D view for arrow-key orbit, Shift + arrows to pan, and + / − to zoom.</p></details>
    </div>
    <div className="viewport-legend"><span><i className="legend-cloud" /> Survey points</span><span><i className="legend-envelope" /> Envelope</span><span><i className="legend-candidate" /> Candidate</span></div>
    <div className="viewport-count">{formatCount(Math.floor(run.manifest.point_count * density / 100))} display points</div>
    <div className="viewport-help">Drag to orbit · Controls for keyboard and touch</div>
    {benchmarkMode && <div className="benchmark-panel"><button className="button" onClick={() => void runBenchmark()} disabled={benchmarkRunning}>{benchmarkRunning ? 'Measuring orbit…' : 'Measure rendering'}</button>{benchmarkError && <p>{benchmarkError}</p>}{benchmark && <pre>{JSON.stringify(benchmark, null, 2)}</pre>}</div>}
  </div>
}
