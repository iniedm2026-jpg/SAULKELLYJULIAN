// director.jsx - MODO APRENDIZAJE (pasos interactivos) y DEMOSTRACION COMPLETA (secuencia automatica).
import { useEffect, useRef } from 'react'
import { useFrame } from '@react-three/fiber'
import { getState, setState, registerCommand, run, toast } from './store'
import { motion, cmd } from './motion'
import { GROUPS, machine } from '../components/Machine'
import { xr } from '../xr/state'

// en VR no se mueve la camara automaticamente (seguridad de movimiento): solo en pantalla
const view = (name, dur) => {
  if (!xr.presenting) run('view', name, dur)
}

const isMainArm = (u) => u.collection === 'ARMS' && (u.kinBody === 'SHAFT1' || u.kinBody === 'SHAFT2')

export function learningSteps(K) {
  const c = K ? K.cylinder : {}
  const s = K ? K.solver : {}
  const lim = K ? K.limits_bvh : null
  const d = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1])
  const rB = s.B0 ? d(s.B0, s.O1).toFixed(1) : '15.2'
  const link = s.P1_0 ? (d(s.P2_0, s.P1_0) / 100).toFixed(2) : '3.21'
  const stopName = (k) => {
    const p = lim && lim[k] && lim[k].pairs && lim[k].pairs[0]
    return p ? `${(p.a.inventorName || '').replace(/:\d+$/, '')} contra ${(p.b.inventorName || '').replace(/:\d+$/, '')}` : 'contacto con la estructura'
  }
  const rh = machine.railHeight
  const fmt = (x) => (x !== undefined ? x.toFixed(2).replace('.', ',') : '—')
  return [
    {
      title: 'PASO 1 — CILINDRO HIDRÁULICO',
      text: `Cilindro de tirantes Parker Serie 2HD (Ø interior ${c.bore_in || 2.5} in, carrera de catálogo ${c.stroke_in || 7} in = ${(c.stroke_cm || 17.78).toFixed(2)} cm). La camisa gira sobre su pasador de apoyo y el vástago termina en una horquilla unida a la biela principal. Al entrar aceite, el vástago sale y aumenta la distancia entre pasadores.`,
      group: (u) => u.collection === 'CYLINDER', view: 'CILINDRO', goto: 0.3, xray: true,
    },
    {
      title: 'PASO 2 — BRAZO PRINCIPAL',
      text: `La horquilla empuja la manivela de la biela principal (radio ${rB} cm), sujeta al eje del brazo principal. El eje gira y con él los dos brazos principales (lado izquierdo y derecho).`,
      group: isMainArm, view: 'BIELAS', goto: 0.5,
    },
    {
      title: 'PASO 3 — BIELAS Y ESLABÓN',
      text: `El eslabón central (${link} m, con tensor roscado) une la biela principal con la biela secundaria del segundo eje. Al estar cruzado, el segundo eje gira en sentido contrario y los brazos se abren de forma simétrica.`,
      group: (u) => u.collection === 'LINKAGES', view: 'BIELAS', goto: 0.65,
    },
    {
      title: 'PASO 4 — TELESCOPIO',
      text: 'Los dos tramos del barandal los mueven brazos distintos. El TELESCOPIO UHMW-PE está fijo al tramo B con dos pasadores y los pasadores del tramo A deslizan por su ranura: los tramos solo pueden separarse o acercarse a lo largo de la ranura, nunca desalinearse. Esa guía sincroniza el segundo eje (el telescopio no se deforma).',
      group: (u) => /TELESCOPIO/i.test(u.inventorName || ''), view: 'TELESCOPIO', goto: 0.8, xray: false,
    },
    {
      title: 'PASO 5 — PASAMANOS',
      text: `Cada tramo cuelga de sus brazos mediante pines de liberación rápida y los brazos auxiliares forman paralelogramos: el tubo sube sin inclinarse. Topes: extendido — ${stopName('upper')} (contacto en la geometría original); retraído — el barandal queda A RAS DE PISO (${fmt(rh && rh.retraido)} m sobre la rejilla) y sube hasta ${fmt(rh && rh.extendido)} m extendido. ${flushNote(K)}`,
      group: (u) => u.collection === 'HANDRAIL', view: 'PASAMANOS', goto: 1,
    },
  ]
}

// FINAL2: el tope inferior es la pose a ras de piso; antes aparece el primer contacto rigido del CAD
function flushNote(K) {
  const f = K && K.limits_bvh && K.limits_bvh.ras_de_piso
  if (!f || !f.interferences) return ''
  const big = f.interferences.filter((i) => i.max_penetration_cm > 1)
  return big.length ? `Para llegar a ras de piso hay ${big.length} interferencias de más de 1 cm con la geometría actual (p. ej. ${(big[0].a.inventorName || '').replace(/:\d+$/, '')} contra ${(big[0].b.inventorName || '').replace(/:\d+$/, '')}, ${big[0].max_penetration_cm.toFixed(1).replace('.', ',')} cm): revisar con el responsable del diseño.` : ''
}

export function howItWorksStage() {
  const e = motion.e
  if (motion.dir === 0 && !motion.auto) return -1
  if (e < 0.12) return 0
  if (e < 0.35) return 1
  if (e < 0.6) return 2
  if (e < 0.85) return 3
  return 4
}

export default function Director({ K }) {
  const demo = useRef(null)
  const steps = useRef(learningSteps(K))

  useEffect(() => {
    steps.current = learningSteps(K)
    registerCommand('learningGo', (i) => {
      const st = steps.current[i]
      if (!st) return
      setState({ learning: { active: true, step: i }, xray: !!st.xray })
      run('highlightGroup', st.group)
      view(st.view, 1.4)
      cmd.goTo(st.goto)
    })
    registerCommand('learningStop', () => {
      setState({ learning: { active: false, step: 0 }, xray: false })
      run('highlightGroup', null)
    })
    registerCommand('demoStart', () => {
      run('learningStop')
      setState({ demo: { active: true, label: 'Cámara inicial' }, explodeLevel: 0 })
      cmd.set(0)
      demo.current = { phase: 0, t: 0 }
      view('GENERAL', 1.6)
    })
    registerCommand('demoStop', () => {
      demo.current = null
      setState({ demo: { active: false, label: '' } })
      run('highlightGroup', null)
      cmd.stop()
    })
  }, [K])

  useFrame((_, dt) => {
    const d = demo.current
    if (!d) return
    d.t += dt
    const lab = (s) => setState({ demo: { active: true, label: s } })
    switch (d.phase) {
      case 0: // camara inicial
        if (d.t > 2.2) {
          d.phase = 1
          d.t = 0
          lab('Acercamiento al cilindro hidráulico')
          view('CILINDRO', 1.8)
          run('highlightGroup', GROUPS.cilindro.test)
        }
        break
      case 1:
        if (d.t > 2.6) {
          d.phase = 2
          d.t = 0
          lab('Extensión del cilindro')
          cmd.setSpeed(0.6)
          cmd.goTo(1)
        }
        break
      case 2: // extension: brazos y bielas
        if (motion.e > 0.22 && !d.arms) {
          d.arms = true
          lab('Movimiento de brazos (eje principal)')
          view('BIELAS', 2.0)
          run('highlightGroup', isMainArm)
        }
        if (motion.e > 0.5 && !d.links) {
          d.links = true
          lab('Movimiento de bielas y eslabón central')
          run('highlightGroup', GROUPS.biela.test)
        }
        if (motion.e > 0.62 && !d.tele) {
          d.tele = true
          lab('Telescopio: el tramo A desliza por la ranura')
          view('TELESCOPIO', 1.8)
          run('highlightGroup', (u) => /TELESCOPIO/i.test(u.inventorName || ''))
        }
        if (motion.e > 0.82 && !d.rail) {
          d.rail = true
          lab('Pasamanos desplegándose')
          view('PASAMANOS', 2.0)
          run('highlightGroup', GROUPS.pasamanos.test)
        }
        if (motion.e >= 0.999) {
          d.phase = 3
          d.t = 0
          lab('Pasamanos desplegado (pausa)')
          view('GENERAL', 2.0)
          run('highlightGroup', null)
        }
        break
      case 3:
        if (d.t > 3.0) {
          d.phase = 4
          d.t = 0
          lab('Retracción')
          view('FRONTAL', 2.2)
          cmd.goTo(0)
        }
        break
      case 4:
        if (motion.e <= 0.001) {
          d.phase = 5
          d.t = 0
          lab('Posición inicial')
          view('GENERAL', 1.8)
        }
        break
      case 5:
        if (d.t > 2.0) {
          demo.current = null
          cmd.setSpeed(getState().speed)
          setState({ demo: { active: false, label: '' } })
          toast('Demostración completada')
        }
        break
      default:
        break
    }
  })
  return null
}
