// Minimap.jsx - ayuda de orientacion (vista superior) de bajo coste: canvas 2D a ~10 Hz.
// FINAL2: esclusa completa (muros paralelos al eje, agua y las dos hojas de la compuerta Miter).
import { useEffect, useRef } from 'react'
import * as THREE from 'three'
import { machine } from '../components/Machine'
import { world } from '../components/World'
import { player } from '../components/CameraSystem'
import { lock, fromLock, mirrorPoint } from '../components/Lock'
import { getState } from '../sim/store'

export default function Minimap() {
  const ref = useRef()
  useEffect(() => {
    let id
    const v = new THREE.Vector3()
    const draw = () => {
      const c = ref.current
      if (c && machine.ready) {
        const g = c.getContext('2d')
        const W = c.width
        const H = c.height
        const bb = machine.bbox
        const rect = (x0, z0, x1, z1) => [
          [x0, z0],
          [x1, z0],
          [x1, z1],
          [x0, z1],
        ]
        // planta de la hoja original y su simetrica respecto al plano de encuentro miter
        const leafA = rect(bb.min.x, bb.min.z, bb.max.x, bb.max.z)
        const walk = rect(-0.3, bb.min.z, 0.3, bb.max.z)
        const mir = (pts) =>
          pts.map(([x, z]) => {
            mirrorPoint(v.set(x, 0, z), v)
            return [v.x, v.z]
          })
        const local = (pts) =>
          pts.map(([x, z]) => {
            fromLock(x, 0, z, v)
            return [v.x, v.z]
          })
        const pts = [...leafA]
        if (lock.ready) pts.push(...mir(leafA))
        if (world.layout) pts.push([0, world.layout.stairEnd + 6])
        const xmin = Math.min(...pts.map((p) => p[0])) - 4
        const xmax = Math.max(...pts.map((p) => p[0])) + 4
        const zmin = Math.min(...pts.map((p) => p[1])) - 4
        const zmax = Math.max(...pts.map((p) => p[1])) + 4
        // misma escala en ambos ejes
        const k = Math.min(W / (xmax - xmin), H / (zmax - zmin))
        const ox = (W - (xmax - xmin) * k) / 2
        const oz = (H - (zmax - zmin) * k) / 2
        const sx = (x) => ox + (x - xmin) * k
        const sy = (z) => oz + (z - zmin) * k
        const poly = (p, fill) => {
          g.fillStyle = fill
          g.beginPath()
          p.forEach(([x, z], i) => (i ? g.lineTo(sx(x), sy(z)) : g.moveTo(sx(x), sy(z))))
          g.closePath()
          g.fill()
        }
        g.fillStyle = 'rgba(12,20,28,0.85)'
        g.fillRect(0, 0, W, H)
        if (lock.ready) {
          const hw = lock.halfWidth
          const L = lock.wallLen
          // agua y muros de la camara
          poly(local(rect(-L, -hw, L, hw)), '#1f3d3a')
          poly(local(rect(-L, hw, L, hw + 12)), '#7d7a70')
          poly(local(rect(-L, -hw - 12, L, -hw)), '#7d7a70')
        }
        // hojas de la compuerta y pasarelas
        const twinOn = lock.ready && getState().showTwin !== false
        poly(leafA, '#56606a')
        poly(walk, '#8b98a5')
        if (twinOn) {
          poly(mir(leafA), '#56606a')
          poly(mir(walk), '#8b98a5')
        }
        // barandales
        for (const b of Object.values(machine.anchors.rails || {})) {
          if (b.isEmpty()) continue
          const r = rect(b.min.x, b.min.z, b.max.x, b.max.z)
          poly(r, '#4aa3ff')
          if (twinOn) poly(mir(r), '#4aa3ff')
        }
        if (world.panel) {
          const p = world.panel.getWorldPosition(v)
          g.fillStyle = '#ffcc33'
          g.fillRect(sx(p.x) - 4, sy(p.z) - 4, 8, 8)
        }
        // cilindro
        const a = machine.anchors.cylinder
        if (a) {
          g.fillStyle = '#ff4d4d'
          for (const q of twinOn ? [a, mirrorPoint(a)] : [a]) {
            g.beginPath()
            g.arc(sx(q.x), sy(q.z), 3, 0, Math.PI * 2)
            g.fill()
          }
        }
        // jugador
        const s = getState()
        if (s.cameraMode !== 'inspection') {
          g.save()
          g.translate(sx(player.pos.x), sy(player.pos.z))
          g.rotate(-player.yaw)
          g.fillStyle = '#39d98a'
          g.beginPath()
          g.moveTo(0, -7)
          g.lineTo(5, 5)
          g.lineTo(-5, 5)
          g.closePath()
          g.fill()
          g.restore()
        }
        g.fillStyle = '#c9d4de'
        g.font = '10px sans-serif'
        g.fillText('N', W - 12, 12)
      }
      id = setTimeout(() => requestAnimationFrame(draw), 100)
    }
    draw()
    return () => clearTimeout(id)
  }, [])
  return <canvas ref={ref} className="minimap" width={170} height={250} />
}
