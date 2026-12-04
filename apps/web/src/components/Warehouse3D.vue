<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref, watch } from 'vue'
import * as THREE from 'three'
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js'
import type { PredictionBundle, RiskField, Scenario, TrackSequence } from '../types'

const props = withDefaults(defineProps<{
  scenario?: Scenario | null
  tracks?: TrackSequence | null
  predictions?: PredictionBundle | null
  risk?: RiskField | null
}>(), { scenario: null, tracks: null, predictions: null, risk: null })

const host = ref<HTMLDivElement | null>(null)
let renderer: THREE.WebGLRenderer | null = null
let scene: THREE.Scene | null = null
let camera: THREE.PerspectiveCamera | null = null
let controls: OrbitControls | null = null
let overlay: THREE.Group | null = null
let resizeObserver: ResizeObserver | null = null

const COLORS = { person: 0x43e6a0, forklift: 0xffc45c, track: 0x35d3ff }

function mapWidth() { return props.scenario?.width_m || 30 }
function mapHeight() { return props.scenario?.height_m || 20 }

function addBox(group: THREE.Group, x1: number, y1: number, x2: number, y2: number, color: number, height: number, opacity = 1) {
  const geometry = new THREE.BoxGeometry(Math.max(0.1, x2 - x1), height, Math.max(0.1, y2 - y1))
  const material = new THREE.MeshStandardMaterial({ color, roughness: 0.82, metalness: 0.08, transparent: opacity < 1, opacity })
  const mesh = new THREE.Mesh(geometry, material)
  mesh.position.set((x1 + x2) / 2, height / 2, (y1 + y2) / 2)
  group.add(mesh)
  return mesh
}

function lineFrom(points: { x: number; y: number }[], color: number, opacity = 1, dashed = false) {
  const geometry = new THREE.BufferGeometry().setFromPoints(points.map((p) => new THREE.Vector3(p.x, 0.12, p.y)))
  const material = dashed
    ? new THREE.LineDashedMaterial({ color, dashSize: 0.45, gapSize: 0.25, transparent: true, opacity })
    : new THREE.LineBasicMaterial({ color, transparent: true, opacity })
  const line = new THREE.Line(geometry, material)
  if (dashed) line.computeLineDistances()
  return line
}

function rebuildOverlay() {
  if (!scene || !overlay) return
  scene.remove(overlay)
  overlay.traverse((object: any) => {
    object.geometry?.dispose?.()
    object.material?.dispose?.()
  })
  overlay = new THREE.Group()
  scene.add(overlay)

  const scenario = props.scenario
  if (scenario) {
    for (const obstacle of scenario.obstacles) {
      const xs = obstacle.vertices.map((v) => v[0])
      const ys = obstacle.vertices.map((v) => v[1])
      addBox(overlay, Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys), 0x30557d, 2.4)
    }
    for (const line of scenario.wait_lines) {
      const xs = line.vertices.map((v) => v[0])
      const ys = line.vertices.map((v) => v[1])
      addBox(overlay, Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys), 0x35d3ff, 0.04, 0.35)
    }
  }

  if (props.risk) {
    for (const cell of props.risk.grid) {
      const color = new THREE.Color().setHSL(0.12 - 0.12 * cell.risk, 1, 0.52)
      const geometry = new THREE.PlaneGeometry(0.92, 0.92)
      const material = new THREE.MeshBasicMaterial({ color, transparent: true, opacity: 0.22 + 0.55 * cell.risk, side: THREE.DoubleSide })
      const mesh = new THREE.Mesh(geometry, material)
      mesh.rotation.x = -Math.PI / 2
      mesh.position.set(cell.x, 0.04, cell.y)
      overlay.add(mesh)
    }
  }

  if (props.tracks) {
    for (const track of props.tracks.tracks) {
      const color = COLORS[track.class] || COLORS.track
      overlay.add(lineFrom(track.points, color, 0.95))
      const last = track.points[track.points.length - 1]
      if (last) {
        const size = track.class === 'forklift' ? [1.9, 1.0] : [0.55, 0.55]
        const marker = new THREE.Mesh(
          new THREE.BoxGeometry(size[0], track.class === 'forklift' ? 1.2 : 1.7, size[1]),
          new THREE.MeshStandardMaterial({ color, emissive: color, emissiveIntensity: 0.16, roughness: 0.6 }),
        )
        marker.position.set(last.x, track.class === 'forklift' ? 0.6 : 0.85, last.y)
        overlay.add(marker)
      }
    }
  }

  if (props.predictions) {
    for (const agent of props.predictions.agents) {
      for (const branch of agent.branches) {
        overlay.add(lineFrom(branch.samples, COLORS[agent.class] || COLORS.track, 0.55, true))
      }
    }
  }
}

onMounted(() => {
  if (!host.value) return
  scene = new THREE.Scene()
  scene.background = new THREE.Color(0x050d18)
  scene.fog = new THREE.Fog(0x050d18, 35, 70)

  camera = new THREE.PerspectiveCamera(45, 1, 0.1, 200)
  camera.position.set(20, 22, 32)
  camera.lookAt(15, 0, 10)

  renderer = new THREE.WebGLRenderer({ antialias: true })
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2))
  host.value.appendChild(renderer.domElement)

  controls = new OrbitControls(camera, renderer.domElement)
  controls.target.set(15, 0, 10)
  controls.enableDamping = true
  controls.maxPolarAngle = Math.PI / 2.05

  scene.add(new THREE.AmbientLight(0x9fc7ff, 1.1))
  const sun = new THREE.DirectionalLight(0xffffff, 2.2)
  sun.position.set(12, 26, 8)
  scene.add(sun)

  const floor = new THREE.Mesh(
    new THREE.PlaneGeometry(mapWidth(), mapHeight()),
    new THREE.MeshStandardMaterial({ color: 0x0c2036, roughness: 0.95 }),
  )
  floor.rotation.x = -Math.PI / 2
  floor.position.set(mapWidth() / 2, 0, mapHeight() / 2)
  scene.add(floor)

  const grid = new THREE.GridHelper(mapWidth(), 30, 0x21476b, 0x142d46)
  grid.position.set(mapWidth() / 2, 0.01, mapHeight() / 2)
  scene.add(grid)

  overlay = new THREE.Group()
  scene.add(overlay)
  rebuildOverlay()

  resizeObserver = new ResizeObserver(() => {
    if (!host.value || !renderer || !camera) return
    const width = host.value.clientWidth
    const height = host.value.clientHeight
    renderer.setSize(width, height, false)
    camera.aspect = width / Math.max(height, 1)
    camera.updateProjectionMatrix()
  })
  resizeObserver.observe(host.value)

  const animate = () => {
    if (!renderer || !scene || !camera) return
    controls?.update()
    renderer.render(scene, camera)
    requestAnimationFrame(animate)
  }
  animate()
})

watch(() => [props.scenario, props.tracks, props.predictions, props.risk], rebuildOverlay, { deep: true })

onBeforeUnmount(() => {
  resizeObserver?.disconnect()
  controls?.dispose()
  renderer?.dispose()
  renderer?.domElement.remove()
})
</script>

<template>
  <div ref="host" class="viewport">
    <div class="viewport-hint">拖拽旋转 · 滚轮缩放 · 地面热区 = 仿真风险指数</div>
  </div>
</template>
