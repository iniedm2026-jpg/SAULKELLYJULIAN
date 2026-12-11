// HUD.jsx - interfaz del simulador (espanol).
import { useState } from 'react'
import { useStore, setState, getState, run, toast } from '../sim/store'
import { cmd, motion, SPEEDS } from '../sim/motion'
import { MODE_LABEL } from '../components/CameraSystem'
import { GROUPS, machine } from '../components/Machine'
import { learningSteps, howItWorksStage } from '../sim/director'
import Minimap from './Minimap'
import { MainMenu, Settings, Credits, Diagnostics } from './Menus'
import { QUALITY_LABEL } from '../render/QualityManager'
import { clearGuideSelection } from '../render/OriginLines'
import { setInteractionMode, removePart, canRemove, reassembleAll, startInspection, returnInspection, interaction } from '../systems/Interaction'

const VIEWS = ['ESCLUSA', 'GENERAL', 'HOJA 2', 'FRONTAL', 'TRASERA', 'IZQUIERDA', 'DERECHA', 'SUPERIOR', 'INFERIOR', 'ISOMÉTRICA', 'CILINDRO', 'BIELA', 'TELESCOPIO', 'PASAMANOS']
const SHOW = [
  ['FRAME', 'Estructura'],
  ['CYLINDER', 'Cilindro'],
  ['LINKAGES', 'Bielas'],
  ['ARMS', 'Brazos'],
  ['HANDRAIL', 'Pasamanos'],
  ['FASTENERS', 'Tornillería'],
]
const HOW = [
  'El cilindro hidráulico se extiende.',
  'El brazo principal comienza a girar.',
  'La biela transmite el movimiento.',
  'Los eslabones mantienen la geometría.',
  'El pasamanos alcanza la posición superior.',
]
const HOW_GROUP = [GROUPS.cilindro.test, (u) => u.collection === 'ARMS', (u) => u.kinBody === 'SHAFT1' && u.collection === 'LINKAGES', (u) => u.collection === 'LINKAGES', GROUPS.pasamanos.test]

function Section({ title, children, open = true }) {
  const [o, setO] = useState(open)
  return (
    <div className="section">
      <button className="section-title" onClick={() => setO(!o)}>
        {o ? '▾' : '▸'} {title}
      </button>
      {o && <div className="section-body">{children}</div>}
    </div>
  )
}

function Btn({ children, onClick, active, title, kind }) {
  return (
    <button className={'btn' + (active ? ' active' : '') + (kind ? ' ' + kind : '')} onClick={onClick} title={title}>
      {children}
    </button>
  )
}

function Operation() {
  const ext = useStore((s) => s.ext)
  const mot = useStore((s) => s.motion)
  const speed = useStore((s) => s.speed)
  const L = useStore((s) => s.cylLengthCm)
  const a1 = useStore((s) => s.arm1Deg)
  const animMode = useStore((s) => s.animMode)
  const demo = useStore((s) => s.demo)
  return (
    <Section title="OPERACIÓN">
      <div className="grid3">
        <Btn onClick={() => cmd.extend()} kind="go">⬆ EXTENDER</Btn>
        <Btn onClick={() => cmd.retract()}>⬇ RETRAER</Btn>
        <Btn onClick={() => cmd.stop()} kind="stop">⏹ PARAR</Btn>
        <Btn onClick={() => cmd.continue()} title="Reanuda el último sentido de marcha desde la posición actual">⏯ CONTINUAR</Btn>
        <Btn onClick={() => cmd.reset()}>↻ RESET</Btn>
        <Btn onClick={() => cmd.pause()}>⏸ PAUSAR</Btn>
      </div>
      <div className="grid2">
        <Btn onClick={() => cmd.start()} active={motion.auto} title="Ciclo automático: extender, mantener 2 s y retraer">▶ AUTOMÁTICO</Btn>
        <Btn onClick={() => cmd.manual()} active={!motion.auto} title="Órdenes individuales o deslizador">✋ MANUAL</Btn>
      </div>
      <Btn onClick={() => (demo.active ? run('demoStop') : run('demoStart'))} kind="wide" active={demo.active}>
        {demo.active ? '■ DETENER DEMOSTRACIÓN' : '▶ DEMOSTRACIÓN COMPLETA'}
      </Btn>
      {demo.active && <div className="demo-label">🎬 {demo.label}</div>}
      <div className="slider-block">
        <div className="slider-labels">
          <span>RETRACCIÓN</span>
          <b>Posición {ext.toFixed(3)} ({(ext * 100).toFixed(1)} %)</b>
          <span>EXTENSIÓN</span>
        </div>
        <input
          type="range"
          min={0}
          max={1000}
          value={Math.round(ext * 1000)}
          onPointerDown={() => {
            cmd.stop()
            motion.scrubbing = true
          }}
          onPointerUp={() => (motion.scrubbing = false)}
          onChange={(e) => {
            motion.e = Number(e.target.value) / 1000
            setState({ ext: motion.e })
          }}
        />
        <div className="slider-scale">
          <span>0%</span>
          <span>25%</span>
          <span>50%</span>
          <span>75%</span>
          <span>100%</span>
        </div>
      </div>
      <div className="row">
        <span className="lbl">Velocidad</span>
        {SPEEDS.map((s) => (
          <Btn key={s} active={speed === s} onClick={() => { cmd.setSpeed(s); setState({ speed: s }) }}>
            {s}x
          </Btn>
        ))}
      </div>
      <div className="readout">
        <div>Estado: <b>{mot}</b></div>
        <div>Cilindro (pasador–pasador): <b>{L.toFixed(1)} cm</b></div>
        <div>Brazo principal: <b>{a1.toFixed(1)}°</b> sobre la horizontal</div>
        <div>Telescopio (deslizamiento en la ranura): <b>{machine.state && machine.state.telescopeDz ? Object.values(machine.state.telescopeDz)[0].toFixed(1) : '0.0'} cm</b></div>
      </div>
      <div className="row small">
        <span className="lbl">Motor</span>
        <Btn active={animMode === 'procedural'} onClick={() => setState({ animMode: 'procedural' })} title="Solver analítico (recomendado)">Procedural</Btn>
        <Btn active={animMode === 'clip'} onClick={() => setState({ animMode: 'clip' })} title="Animación horneada en Blender (AnimationMixer)">Clip GLB</Btn>
      </div>
    </Section>
  )
}

function Modes() {
  const im = useStore((s) => s.interactionMode)
  const removed = useStore((s) => s.removedCount)
  const ins = useStore((s) => s.inspectingName)
  return (
    <Section title="MODO DE TRABAJO">
      <div className="grid3">
        <Btn active={im === 'operacion'} onClick={() => setInteractionMode('operacion')} title="Máquina ensamblada">⚙ OPERACIÓN</Btn>
        <Btn active={im === 'inspeccion'} onClick={() => setInteractionMode('inspeccion')} title="Selecciona una pieza y sácala para mirarla">🔍 INSPECCIÓN</Btn>
        <Btn active={im === 'desarme'} onClick={() => setInteractionMode('desarme')} title="Retira tornillería y piezas en orden de montaje (clic)">🔧 DESARME</Btn>
      </div>
      {im === 'inspeccion' && <div className="hint">{ins ? 'Arrastra con el ratón para girar la pieza «' + ins + '». Pulsa DEVOLVER PIEZA al terminar.' : 'Haz clic en una pieza y pulsa 🔍 INSPECCIONAR en su ficha.'}</div>}
      {im === 'desarme' && (
        <>
          <div className="hint">Clic sobre una pieza para retirarla: primero tuercas, luego arandelas y tornillos, y después la pieza que sujetaban (se resalta lo que falta retirar). Retiradas: <b>{removed}</b></div>
          <Btn kind="wide2" onClick={() => { reassembleAll(); setState({ explodeLevel: 0 }) }}>🔧 ARMAR MÁQUINA (todo a su posición exacta)</Btn>
        </>
      )}
    </Section>
  )
}

function Disassembly() {
  const lvl = useStore((s) => s.explodeLevel)
  const lines = useStore((s) => s.guideLines)
  return (
    <Section title="DESARMADO POR NIVELES" open={false}>
      <div className="grid3">
        <Btn active={lvl === 1} onClick={() => setState({ explodeLevel: 1 })} title="Subensamblajes">🧩 Nivel 1</Btn>
        <Btn active={lvl === 2} onClick={() => setState({ explodeLevel: 2 })} title="Piezas principales">🧩 Nivel 2</Btn>
        <Btn active={lvl === 3} onClick={() => setState({ explodeLevel: 3 })} title="Todas las piezas (tornillería desenroscada)">🧩 Nivel 3</Btn>
      </div>
      <div className="grid2">
        <Btn onClick={() => setState({ explodeLevel: Math.max(1, lvl + 1 > 3 ? 3 : lvl + 1) })} kind="go">🧩 DESARMAR MÁQUINA</Btn>
        <Btn onClick={() => { reassembleAll(); setState({ explodeLevel: 0 }) }} kind="wide2">🔧 ARMAR MÁQUINA</Btn>
      </div>
      <div className="hint">Nivel 1: subensamblajes · Nivel 2: piezas principales · Nivel 3: todas las piezas, con tornillos, tuercas y arandelas desenroscándose.</div>
      <div className="grid2">
        <Btn active={lines !== 'selected'} onClick={() => setState({ guideLines: 'all' })} title="Una línea roja por grupo de piezas hasta donde encaja">🔴 LÍNEAS: TODAS</Btn>
        <Btn active={lines === 'selected'} onClick={() => { setState({ guideLines: 'selected' }); toast('Haz clic en las piezas para ver su línea guía (otro clic la quita)', 3000) }} title="Solo las líneas de las piezas que pulses">👆 SOLO SELECCIONADAS</Btn>
      </div>
      {lines === 'selected' && <Btn kind="wide2" onClick={() => clearGuideSelection()}>✖ LIMPIAR SELECCIÓN DE LÍNEAS</Btn>}
      <div className="hint">Líneas rojas: van de cada grupo de piezas (p. ej. los tornillos de una misma cara) al punto donde encaja. En «solo seleccionadas», cada clic en una pieza añade o quita su línea; al pulsar una pieza fija se ven las líneas de lo que encaja en ella.</div>
    </Section>
  )
}

function Visual() {
  const show = useStore((s) => s.show)
  const xray = useStore((s) => s.xray)
  const clip = useStore((s) => s.clip)
  const toggle = (k) => setState({ show: { ...getState().show, [k]: !getState().show[k] } })
  return (
    <Section title="VISUALIZACIÓN" open={false}>
      <div className="grid2">
        {SHOW.map(([k, lab]) => (
          <Btn key={k} active={show[k]} onClick={() => toggle(k)}>
            👁 {show[k] ? 'Ocultar' : 'Mostrar'} {lab.toLowerCase()}
          </Btn>
        ))}
      </div>
      <div className="grid2">
        <Btn active={xray} onClick={() => setState({ xray: !xray })}>☢ MODO RAYOS X</Btn>
        <Btn active={clip.enabled} onClick={() => setState({ clip: { ...clip, enabled: !clip.enabled } })}>✂ CORTE</Btn>
      </div>
      {clip.enabled && (
        <div className="row">
          <select value={clip.axis} onChange={(e) => setState({ clip: { ...clip, axis: e.target.value } })}>
            <option value="x">Plano X (ancho)</option>
            <option value="y">Plano Y (altura)</option>
            <option value="z">Plano Z (largo)</option>
          </select>
          <input type="range" min={-1000} max={1000} value={Math.round(clip.value * 100)} onChange={(e) => setState({ clip: { ...clip, value: Number(e.target.value) / 100 } })} />
        </div>
      )}
    </Section>
  )
}

function Selected() {
  const s = useStore((st) => st.selected)
  if (!s) return <div className="panel info muted">Haz clic sobre cualquier pieza (incluso una tuerca) para inspeccionarla.</div>
  const j = s.joint || {}
  return (
    <div className="panel info">
      <div className="panel-title">PIEZA SELECCIONADA</div>
      <table>
        <tbody>
          <tr><td>Nombre original</td><td><b>{s.name}</b></td></tr>
          <tr><td>ID interno</td><td>{s.id}</td></tr>
          <tr><td>Archivo Inventor</td><td>{s.file}</td></tr>
          <tr><td>Tipo</td><td>{s.type}</td></tr>
          {s.function && <tr className="fn"><td>Función</td><td>{s.function.function}</td></tr>}
          {s.function && s.function.motion && <tr className="fn"><td>En el movimiento</td><td>{s.function.motion}</td></tr>}
          {s.description && <tr><td>Descripción</td><td>{s.description}</td></tr>}
          {s.material && <tr><td>Material (render)</td><td>{s.material}</td></tr>}
          <tr><td>Subensamblaje</td><td>{s.subassembly}</td></tr>
          <tr><td>Padre</td><td>{s.parent}</td></tr>
          <tr><td>Estado</td><td>{s.movable ? 'Móvil' : 'Fija'}</td></tr>
          <tr><td>Movimiento</td><td>{j.type}</td></tr>
          {j.dof !== undefined && <tr><td>Grados de libertad</td><td>{j.dof}</td></tr>}
          {j.axis && <tr><td>Eje</td><td>{j.axis}</td></tr>}
          {j.current && <tr><td>Actual</td><td>{j.current}</td></tr>}
          {j.min && <tr><td>Mínimo</td><td>{j.min}</td></tr>}
          {j.max && <tr><td>Máximo</td><td>{j.max}</td></tr>}
          {j.percent && <tr><td>Porcentaje</td><td>{j.percent}</td></tr>}
          {j.stroke && <tr><td>Carrera</td><td>{j.stroke}</td></tr>}
        </tbody>
      </table>
      {s.function && <div className="hint">ⓘ {s.function.note} Base: {s.function.basis}.</div>}
      <div className="grid2">
        <Btn onClick={() => run('focusSelected')}>🎯 Centrar (F)</Btn>
        <Btn onClick={() => run('clearSelection')}>✕ Quitar selección</Btn>
      </div>
      <PartActions />
    </div>
  )
}

function PartActions() {
  const im = useStore((s) => s.interactionMode)
  const ins = useStore((s) => s.inspectingName)
  const p = machine.selectedPart
  if (!p) return null
  if (im === 'inspeccion' || ins)
    return (
      <div className="grid2">
        {!ins && <Btn kind="go" onClick={() => { run('clearSelection'); startInspection(p, machine.root, 0.35) }}>🔍 INSPECCIONAR (sacar pieza)</Btn>}
        {ins && <Btn kind="go" onClick={() => returnInspection()}>↩ DEVOLVER PIEZA</Btn>}
      </div>
    )
  if (im === 'desarme') {
    const removed = interaction.removed.has(p)
    return (
      <div className="grid2">
        <Btn kind="go" onClick={() => {
          const r = removePart(p)
          if (!r.ok && r.reason === 'bloqueada') {
            toast('Primero retira ' + r.blockers.length + ' elemento(s) de tornillería (resaltados)', 3200)
            run('highlightParts', r.blockers)
          }
        }}>{removed ? 'Ya retirada' : '🔧 RETIRAR PIEZA'}</Btn>
        <Btn onClick={() => { const r = canRemove(p); toast(r.ok ? 'Se puede retirar' : 'Sujeta por ' + r.blockers.length + ' elemento(s) de tornillería', 2400); if (!r.ok) run('highlightParts', r.blockers) }}>¿Qué la sujeta?</Btn>
      </div>
    )
  }
  return null
}

function HowItWorks() {
  useStore((s) => s.ext)
  const stage = howItWorksStage()
  const dir = motion.dir
  return (
    <div className="panel how">
      <div className="panel-title">¿Cómo funciona?</div>
      <ol>
        {HOW.map((t, i) => (
          <li key={i} className={i === stage ? 'on' : ''} onMouseEnter={() => run('highlightGroup', HOW_GROUP[i])} onMouseLeave={() => run('highlightGroup', null)}>
            {dir < 0 && i === stage ? t.replace('se extiende', 'se retrae').replace('alcanza la posición superior', 'desciende a la posición retraída') : t}
          </li>
        ))}
      </ol>
    </div>
  )
}

function Learning({ K }) {
  const l = useStore((s) => s.learning)
  const steps = learningSteps(K)
  if (!l.active)
    return (
      <Btn kind="wide" onClick={() => run('learningGo', 0)}>🎓 MODO APRENDIZAJE</Btn>
    )
  const st = steps[l.step]
  return (
    <div className="panel learning">
      <div className="panel-title">🎓 {st.title}</div>
      <p>{st.text}</p>
      <div className="grid3">
        <Btn onClick={() => run('learningGo', Math.max(0, l.step - 1))}>◀ Anterior</Btn>
        <Btn onClick={() => run('learningStop')}>Salir</Btn>
        <Btn kind="go" onClick={() => run('learningGo', Math.min(steps.length - 1, l.step + 1))}>Siguiente ▶</Btn>
      </div>
      <div className="dots">{steps.map((_, i) => <span key={i} className={i === l.step ? 'on' : ''} onClick={() => run('learningGo', i)} />)}</div>
    </div>
  )
}

function Help() {
  return (
    <div className="panel help-panel">
      <div className="panel-title">CONTROLES</div>
      <table>
        <tbody>
          {[
            ['WASD', 'Movimiento'], ['Shift', 'Caminar más rápido'], ['Space', 'Pequeño salto'], ['C / Ctrl', 'Agacharse'], ['Mouse', 'Mirar (clic para capturar el ratón)'],
            ['Clic', 'Seleccionar pieza (centro de pantalla en 1ª/3ª persona)'], ['E', 'Interactuar con la consola'], ['V', 'Cambiar cámara (1ª → 2ª → 3ª → inspección)'],
            ['F / doble clic', 'Centrar la cámara en la pieza'], ['R', 'Reset mecanismo'], ['Rueda', 'Zoom (inspección / 3ª persona)'], ['Esc', 'Liberar mouse'], ['H', 'Mostrar/ocultar esta ayuda'],
            ['Cámara libre', 'WASD + ratón, Space sube, C baja, Shift rápido'], ['F3', 'Diagnóstico (modo desarrollo)'],
          ].map(([k, v]) => (
            <tr key={k}><td><kbd>{k}</kbd></td><td>{v}</td></tr>
          ))}
        </tbody>
      </table>
      <Btn onClick={() => setState({ help: false })}>Cerrar</Btn>
    </div>
  )
}

function Lives({ mode }) {
  const lives = useStore((s) => s.lives)
  const maxLives = useStore((s) => s.maxLives)
  const over = useStore((s) => s.gameOver)
  const flash = useStore((s) => s.fallFlash)
  const falls = useStore((s) => s.falls)
  const recent = Date.now() - flash < 900
  if (mode === 'inspection') return null
  return (
    <>
      <div className="lives" title="Vidas: se pierde una al caer más de 1,6 m (fuera de la pasarela, plataforma o escaleras)">
        {Array.from({ length: maxLives }, (_, i) => (
          <span key={i} className={i < lives ? 'heart on' : 'heart'}>♥</span>
        ))}
        <small>caídas: {falls}</small>
      </div>
      {recent && <div className="fall-flash" />}
      {over && (
        <div className="panel gameover">
          <div className="panel-title">FIN DEL JUEGO</div>
          <p>Te caíste {falls} veces. Recuerda: en la pasarela, mantente entre los barandales y usa las escaleras.</p>
          <div className="grid2">
            <button className="big green" onClick={() => run('restartGame')}>REINTENTAR</button>
            <button className="big blue" onClick={() => { run('restartGame'); run('setMode', 'inspection') }}>INSPECCIÓN</button>
          </div>
        </div>
      )}
    </>
  )
}

function PanelOverlay() {
  const ext = useStore((s) => s.ext)
  const mot = useStore((s) => s.motion)
  const L = useStore((s) => s.cylLengthCm)
  return (
    <div className="panel console">
      <div className="panel-title">CONSOLA DE OPERACIÓN</div>
      <div className="console-screen">
        <div>Estado: <b>{mot}</b></div>
        <div>Posición: <b>{Math.round(ext * 100)} %</b></div>
        <div>Extensión del cilindro: <b>{L.toFixed(1)} cm</b></div>
        <div>Movimiento activo: <b>{motion.dir !== 0 || motion.auto ? 'SÍ' : 'NO'}</b></div>
      </div>
      <div className="grid2">
        <button className="big green" onClick={() => run('pressPanel', 'extend')}>EXTENDER</button>
        <button className="big blue" onClick={() => run('pressPanel', 'retract')}>RETRAER</button>
        <button className="big red" onClick={() => run('pressPanel', 'stop')}>PARAR</button>
        <button className="big yellow" onClick={() => run('pressPanel', 'reset')}>RESET</button>
      </div>
      <Btn onClick={() => setState({ panelOpen: false })}>Cerrar (E)</Btn>
    </div>
  )
}

export default function HUD({ K }) {
  const loaded = useStore((s) => s.loaded)
  const prog = useStore((s) => s.loadProgress)
  const stage = useStore((s) => s.loadStage)
  const mode = useStore((s) => s.cameraMode)
  const locked = useStore((s) => s.pointerLocked)
  const near = useStore((s) => s.nearPanel)
  const panelOpen = useStore((s) => s.panelOpen)
  const help = useStore((s) => s.help)
  const toastMsg = useStore((s) => s.toast)
  const quality = useStore((s) => s.quality)
  const second = useStore((s) => s.secondView)
  const stats = useStore((s) => s.stats)
  const compact = useStore((s) => s.uiCompact)
  const xrOn = useStore((s) => s.xr)
  const xrSup = useStore((s) => s.xrSupported)
  const [collapsedUser, setCollapsed] = useState(null)
  const collapsed = collapsedUser === null ? !!compact : collapsedUser
  if (!loaded)
    return (
      <div className="loading">
        <div className="loading-box">
          <div className="loading-title">Simulador del pasamanos</div>
          <div className="loading-sub">{stage}</div>
          <div className="bar"><div style={{ width: Math.round(prog * 100) + '%' }} /></div>
          <div className="loading-sub">{Math.round(prog * 100)} %</div>
        </div>
      </div>
    )
  return (
    <>
      <div className="topbar">
        <div className="brand">
          <b>Simulador · Pasamanos</b>
          <span>PasamanoMoves Assem BP V5 · modelo original de Inventor</span>
        </div>
        <div className="modes">
          {['first', 'second', 'third', 'free', 'inspection'].map((m) => (
            <Btn key={m} active={mode === m} onClick={() => run('setMode', m)}>{MODE_LABEL[m]}</Btn>
          ))}
          {mode === 'second' && (
            <select value={second} onChange={(e) => setState({ secondView: e.target.value })}>
              <option value="mecanismo">Cámara del mecanismo</option>
              <option value="panel">Cámara del panel</option>
              <option value="pasamanos">Cámara del pasamanos</option>
              <option value="cilindro">Cámara del cilindro</option>
            </select>
          )}
        </div>
        <div className="quality">
          <span className="lbl">CALIDAD</span>
          <select value={quality} onChange={(e) => setState({ quality: e.target.value })}>
            {['BAJA', 'MEDIA', 'ALTA', 'ULTRA'].map((q) => <option key={q} value={q}>{QUALITY_LABEL[q]}</option>)}
          </select>
          <Btn onClick={() => setState({ help: !help })}>⌨ Controles</Btn>
          <Btn onClick={() => setState({ settingsOpen: true })} title="Ajustes">⚙</Btn>
          <Btn onClick={() => setState({ mainMenu: true })} title="Menú principal">☰</Btn>
          <Btn onClick={() => window.open('./guia.html', '_blank')} title="Guía de uso completa">📖 Guía</Btn>
          <Btn
            kind={xrSup ? 'vr' : 'vr off'}
            onClick={() => run('enterVR')}
            title={xrSup ? 'Entrar en realidad virtual con el visor Meta Quest / Oculus' : 'No se detecta visor: conecta el Quest con Link o Air Link, o abre la dirección en el navegador del Quest'}
          >
            🥽 VR
          </Btn>
        </div>
      </div>

      <div className={'leftpanel' + (collapsed ? ' collapsed' : '')}>
        <button className="collapse" onClick={() => setCollapsed(!collapsed)} title="Plegar / desplegar panel">{collapsed ? '»' : '«'}</button>
        {!collapsed && (
          <>
            <Operation />
            <Modes />
            <Disassembly />
            <Visual />
          </>
        )}
      </div>

      <div className="rightpanel">
        <Minimap />
        <Selected />
        <HowItWorks />
        <Learning K={K} />
      </div>

      <div className="views">
        {VIEWS.map((v) => (
          <Btn key={v} onClick={() => run('view', v)}>🎥 {v}</Btn>
        ))}
        <Btn onClick={() => run('view', 'GENERAL')} kind="go">Centrar cámara</Btn>
      </div>

      {(mode === 'first' || mode === 'third') && locked && <div className="crosshair" />}
      {(mode === 'first' || mode === 'third') && !locked && <div className="center-hint">Haz clic en la escena para caminar (Esc libera el ratón)</div>}
      {near && !panelOpen && mode !== 'inspection' && <div className="interact">Pulsa <kbd>E</kbd> para interactuar con la consola</div>}
      {panelOpen && <PanelOverlay />}
      {help && <Help />}
      {toastMsg && <div className="toast">{toastMsg}</div>}
      <Diagnostics />
      <Settings />
      <Credits />
      <MainMenu />
      {xrOn && (
        <div className="xr-overlay">
          <div className="xr-box">
            <div className="xr-title">🥽 Simulador en el visor VR</div>
            <p>La imagen se muestra en los lentes. Usa los mandos: <b>X</b> abre el menú, <b>stick izquierdo</b> camina, <b>stick derecho</b> gira, <b>gatillo</b> selecciona piezas y pulsa botones.</p>
            <button className="big red" onClick={() => run('exitVR')}>SALIR DE VR</button>
          </div>
        </div>
      )}
      <Lives mode={mode} />
      <div className="footer">
        {stats && (
          <span>
            {stats.parts} ocurrencias · {stats.meshes} mallas · {stats.uniqueGeometries} geometrías únicas · {(stats.triangles / 1e6).toFixed(2)} M triángulos
          </span>
        )}
        <span>Uso interno ACP</span>
      </div>
    </>
  )
}
