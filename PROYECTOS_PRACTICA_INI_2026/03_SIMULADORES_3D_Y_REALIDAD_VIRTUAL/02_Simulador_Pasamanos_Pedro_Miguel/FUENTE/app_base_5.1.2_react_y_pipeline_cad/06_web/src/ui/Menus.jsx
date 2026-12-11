// Menus.jsx - UIManager (PC): MENU PRINCIPAL, AJUSTES (guardados), CREDITOS y DIAGNOSTICO (modo desarrollo).
import { useEffect, useState } from 'react'
import { useStore, setState, getState, run, toast } from '../sim/store'
import { motion } from '../sim/motion'
import { machine } from '../components/Machine'
import { QUALITY_LABEL } from '../render/QualityManager'
import { loadPrefs, savePrefs, resetPrefs } from '../systems/SaveManager'
import { xr } from '../xr/state'
import { audio, unlockAudio, sfx } from '../systems/AudioManager'
import { renderInfo } from '../systems/Diagnostics'

function B({ children, onClick, kind, active, title }) {
  return (
    <button className={'btn' + (kind ? ' ' + kind : '') + (active ? ' active' : '')} onClick={onClick} title={title}>
      {children}
    </button>
  )
}

// salir: en el .exe cierra el lanzador (servidor local); en el navegador intenta cerrar la ventana
async function quitApp() {
  try {
    await fetch('./__salir', { method: 'POST' })
  } catch (e) {
    /* no es el .exe */
  }
  window.close()
  setTimeout(() => toast('Puedes cerrar esta ventana (y el lanzador) para salir.', 5000), 400)
}

export function MainMenu() {
  const open = useStore((s) => s.mainMenu)
  const xrSup = useStore((s) => s.xrSupported)
  if (!open) return null
  const start = () => {
    unlockAudio()
    setState({ mainMenu: false })
  }
  return (
    <div className="mainmenu">
      <div className="mainmenu-box">
        <div className="mm-title">SIMULADOR DEL PASAMANOS</div>
        <div className="mm-sub">PasamanoMoves Assem BP V5 · gemelo digital interactivo · geometría original de Inventor</div>
        <div className="mm-buttons">
          <B kind="go big" onClick={start}>INICIAR</B>
          <B kind={'vr big' + (xrSup ? '' : ' off')} onClick={() => { start(); run('enterVR') }} title={xrSup ? 'Visor Meta Quest detectado' : 'Conecta el visor (Quest Link / Air Link) o abre la app del visor'}>🥽 VR / MR</B>
          <B kind="big" onClick={() => { start(); run('learningGo', 0) }}>TUTORIAL</B>
          <B kind="big" onClick={() => setState({ settingsOpen: true })}>AJUSTES</B>
          <B kind="big" onClick={() => setState({ creditsOpen: true })}>CRÉDITOS</B>
          <B kind="stop big" onClick={quitApp}>SALIR</B>
        </div>
        <div className="mm-foot">Uso interno ACP</div>
      </div>
    </div>
  )
}

export function Settings() {
  const open = useStore((s) => s.settingsOpen)
  const quality = useStore((s) => s.quality)
  const volume = useStore((s) => s.volume)
  const muted = useStore((s) => s.muted)
  const dev = useStore((s) => s.devMode)
  const [p, setP] = useState(loadPrefs())
  if (!open) return null
  const upd = (patch) => {
    const np = savePrefs(patch)
    setP({ ...np })
    if (patch.hand) xr.hand = patch.hand
  }
  const row = (label, opts, key, cur, labels) => (
    <div className="set-row">
      <span>{label}</span>
      <div className="set-opts">
        {opts.map((o, i) => (
          <B key={String(o)} active={cur === o} onClick={() => upd({ [key]: o })}>{labels ? labels[i] : String(o)}</B>
        ))}
      </div>
    </div>
  )
  return (
    <div className="modal">
      <div className="panel settings">
        <div className="panel-title">AJUSTES (se guardan en este equipo)</div>
        <div className="set-row">
          <span>Calidad</span>
          <div className="set-opts">
            {['BAJA', 'MEDIA', 'ALTA', 'ULTRA'].map((q) => (
              <B key={q} active={quality === q} onClick={() => { setState({ quality: q }); savePrefs({ quality: q }) }}>{QUALITY_LABEL[q]}</B>
            ))}
          </div>
        </div>
        <div className="set-row">
          <span>Sonido</span>
          <div className="set-opts">
            <input type="range" min={0} max={100} value={Math.round(volume * 100)} onChange={(e) => { const v = Number(e.target.value) / 100; setState({ volume: v }); savePrefs({ volume: v }) }} />
            <B active={muted} onClick={() => { setState({ muted: !muted }); savePrefs({ muted: !muted }) }}>{muted ? '🔇 Silencio' : '🔊 Activo'}</B>
            <B onClick={() => { unlockAudio(); sfx.button(null); sfx.metal(null, 0.05) }}>Probar</B>
          </div>
        </div>
        <div className="set-sep">Realidad virtual (Meta Quest)</div>
        {row('Mano dominante', ['right', 'left'], 'hand', p.hand, ['Derecha', 'Izquierda'])}
        {row('Locomoción', ['room', 'smooth+room', 'teleport+room'], 'locomotion', p.locomotion, ['Solo caminar (room-scale)', 'Stick + caminar', 'Teletransporte + caminar'])}
        {row('Giro', ['snap', 'smooth'], 'turn', p.turn, ['Por pasos', 'Continuo'])}
        {row('Paso de giro', [15, 30, 45], 'snapDeg', p.snapDeg, ['15°', '30°', '45°'])}
        {row('Velocidad', [0.8, 1.4, 2.2], 'moveSpeed', p.moveSpeed, ['Lenta', 'Normal', 'Rápida'])}
        {row('Viñeta de confort', [true, false], 'vignette', p.vignette, ['Sí', 'No'])}
        <div className="set-sep">Sistema</div>
        <div className="set-row">
          <span>Modo desarrollo</span>
          <div className="set-opts">
            <B active={dev} onClick={() => { setState({ devMode: !dev }); savePrefs({ devMode: !dev }) }}>{dev ? 'Activado (F3)' : 'Desactivado'}</B>
            <B onClick={() => { resetPrefs(); setP(loadPrefs()); toast('Preferencias restablecidas') }}>Restablecer todo</B>
          </div>
        </div>
        <B kind="go" onClick={() => setState({ settingsOpen: false })}>Cerrar</B>
      </div>
    </div>
  )
}

export function Credits() {
  const open = useStore((s) => s.creditsOpen)
  if (!open) return null
  return (
    <div className="modal">
      <div className="panel settings">
        <div className="panel-title">CRÉDITOS</div>
        <p><b>Modelo mecánico:</b> ensamblaje original de Autodesk Inventor «PasamanoMoves Assem BP V5» (geometría, posiciones, nombres y colores sin modificar).</p>
        <p><b>Simulador:</b> conversión CAD → Blender → glTF, cinemática derivada de la geometría medida y aplicación web 3D / WebXR. Uso interno ACP.</p>
        <p><b>Software de terceros (licencias abiertas):</b> three.js (MIT), React (MIT), @react-three/fiber y drei (MIT), three-mesh-bvh (MIT), meshoptimizer (MIT), glTF-Transform (MIT). Pruebas: IWER — Immersive Web Emulation Runtime de Meta (MIT). Entorno, texturas y sonidos: generados en el propio equipo (sin recursos fotográficos ni de audio externos).</p>
        <p className="muted">El entorno de esclusa es genérico e inspirado en infraestructura industrial; no reproduce edificios, logotipos ni fotografías reales.</p>
        <B kind="go" onClick={() => setState({ creditsOpen: false })}>Cerrar</B>
      </div>
    </div>
  )
}

// DIAGNOSTICO (modo desarrollo): FPS, tiempo de frame, draw calls, triangulos, mecanismo, telescopio, XR, memoria
export function Diagnostics() {
  const dev = useStore((s) => s.devMode)
  const [, force] = useState(0)
  useEffect(() => {
    const onKey = (e) => {
      if (e.key === 'F3') {
        e.preventDefault()
        setState({ devMode: !getState().devMode })
      }
    }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [])
  useEffect(() => {
    if (!dev) return
    const t = setInterval(() => force((x) => x + 1), 250)
    return () => clearInterval(t)
  }, [dev])
  if (!dev) return null
  const r = renderInfo
  const st = machine.state
  const tDy = st && st.telescopeDy ? Object.values(st.telescopeDy) : []
  const tDz = st && st.telescopeDz ? Object.values(st.telescopeDz) : []
  const mem = performance.memory ? (performance.memory.usedJSHeapSize / 1048576).toFixed(0) + ' MB (JS)' : 'n/d en este navegador'
  return (
    <div className="diag">
      <div className="panel-title">DIAGNÓSTICO (F3)</div>
      <table>
        <tbody>
          <tr><td>FPS</td><td>{r.fps.toFixed(0)}</td></tr>
          <tr><td>Tiempo de frame</td><td>{r.frameMs.toFixed(2)} ms (máx {r.frameMaxMs.toFixed(1)})</td></tr>
          <tr><td>Draw calls</td><td>{r.calls}</td></tr>
          <tr><td>Triángulos</td><td>{(r.triangles / 1e6).toFixed(2)} M</td></tr>
          <tr><td>Programas / texturas</td><td>{r.programs} / {r.textures}</td></tr>
          <tr><td>Mecanismo</td><td>{motion.e.toFixed(3)} · v {motion.v.toFixed(3)}/s</td></tr>
          <tr><td>Cilindro</td><td>{st ? st.L.toFixed(2) : '-'} cm</td></tr>
          <tr><td>Telescopio (desliz.)</td><td>{tDz.map((x) => x.toFixed(1)).join(' / ')} cm</td></tr>
          <tr><td>Telescopio (desfase)</td><td>{tDy.map((x) => x.toFixed(3)).join(' / ')} cm</td></tr>
          <tr><td>Eslabón (holgura)</td><td>{st && st.linkResidual !== undefined ? st.linkResidual.toFixed(2) : '-'} cm</td></tr>
          <tr><td>Piezas ocultas por LOD</td><td>{machine.lodCulled || 0} (&lt; 1 px)</td></tr>
          <tr><td>XR</td><td>{xr.presenting ? 'sesión ' + (xr.sessionMode || 'immersive-vr') + ' · ' + xr.floorType : 'sin sesión'}</td></tr>
          <tr><td>Tracking</td><td>{xr.presenting ? (xr.trackingInfo || '—') : '—'}</td></tr>
          <tr><td>Audio</td><td>{audio.ctx ? audio.ctx.state : 'sin iniciar'} · {audio.stats.played} sonidos</td></tr>
          <tr><td>Memoria</td><td>{mem}</td></tr>
        </tbody>
      </table>
    </div>
  )
}
