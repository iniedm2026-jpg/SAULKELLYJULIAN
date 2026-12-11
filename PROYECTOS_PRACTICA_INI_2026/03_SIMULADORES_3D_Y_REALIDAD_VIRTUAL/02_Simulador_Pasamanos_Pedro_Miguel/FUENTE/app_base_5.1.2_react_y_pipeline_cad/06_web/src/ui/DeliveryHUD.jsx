import { useEffect, useMemo, useRef, useState } from 'react'
import { useStore, setState, run, toast } from '../sim/store'
import { cmd, motion } from '../sim/motion'
import { keys } from '../hooks/useKeys'
import { player } from '../components/CameraSystem'
import { unlockAudio } from '../systems/AudioManager'
import '../styles/delivery.css'

const ZONES = [
  { id: 'acceso', label: 'Acceso', short: 'Acceso', level: 'Superficie', description: 'Acceso exterior y plataforma de la esclusa.' },
  { id: 'exclusa', label: 'Compuertas y pasamanos', short: 'Compuertas', level: 'Superficie', description: 'Cruce sobre las compuertas y mecanismo del pasamanos.' },
  { id: 'escalera', label: 'Escalera de servicio', short: 'Escalera', level: 'Descenso', description: 'Bajada hacia las instalaciones bajo la plataforma.' },
  { id: 'galeria', label: 'Galería subterránea', short: 'Galería', level: 'Bajo la plataforma', description: 'Pasillo de acceso a las salas de equipos.' },
  { id: 'hidraulica', label: 'Sala hidráulica', short: 'Hidráulica', level: 'Bajo la plataforma', description: 'Unidades hidráulicas, tuberías y equipos de accionamiento.' },
  { id: 'electronica', label: 'Sala eléctrica y control', short: 'Control', level: 'Bajo la plataforma', description: 'Gabinetes eléctricos, distribución y control.' },
]

const QUALITY = [['MEDIA', 'Media'], ['ALTA', 'Alta'], ['ULTRA', 'Máxima'], ['BAJA', 'Ligera']]

function Icon({ name, size = 18 }) {
  const paths = {
    walk: <><circle cx="13" cy="4" r="2" /><path d="m8 21 3-7-3-4 4-3 3 5 4 1M11 14l5 7M8 10l-3 4" /></>,
    overview: <><path d="m12 3 9 5-9 5-9-5 9-5Zm-9 9 9 5 9-5M3 16l9 5 9-5" /></>,
    photo: <><rect x="3" y="4" width="18" height="16" rx="3" /><circle cx="8" cy="9" r="1.5" /><path d="m3 17 5-5 4 4 4-6 5 7" /></>,
    help: <><circle cx="12" cy="12" r="9" /><path d="M9.5 8.5a2.7 2.7 0 0 1 5 1.4c0 1.8-2.5 2-2.5 4M12 17h.01" /></>,
    full: <path d="M8 3H3v5M16 3h5v5M3 16v5h5m13-5v5h-5" />,
    close: <path d="m6 6 12 12M6 18 18 6" />,
    arrow: <path d="m9 5 7 7-7 7" />,
    down: <path d="m6 9 6 6 6-6" />,
    gear: <><circle cx="12" cy="12" r="3" /><path d="m9 3-.7 2.1-2.1.7-2-.5-1.5 2.6 1.5 1.6v2.5L3 13.5l1.5 2.6 2-.5 2.1.7L9 19h3l.7-2.1 2.1-.7 2 .5 1.5-2.6-1.5-1.6V10l1.5-1.5-1.5-2.6-2 .5-2.1-.7L12 3H9Z" transform="translate(1 1)" /></>,
    up: <path d="M12 20V4m-6 6 6-6 6 6" />,
    retract: <path d="M12 4v16m-6-6 6 6 6-6" />,
    stop: <rect x="6" y="6" width="12" height="12" rx="1" />,
    cycle: <><path d="M20 7v5h-5M4 17v-5h5" /><path d="M6 7a7 7 0 0 1 12-1l2 3M4 15l2 3a7 7 0 0 0 12-1" /></>,
    pin: <><path d="M19 10c0 5-7 11-7 11S5 15 5 10a7 7 0 1 1 14 0Z" /><circle cx="12" cy="10" r="2" /></>,
    play: <path d="m9 5 11 7-11 7V5Z" />,
    mute: <><path d="m11 5-6 4H2v6h3l6 4V5Zm5 4 5 6m-5 0 5-6" /></>,
    volume: <><path d="m11 5-6 4H2v6h3l6 4V5Zm4 3a6 6 0 0 1 0 8m3-11a10 10 0 0 1 0 14" /></>,
    vr: <><rect x="2" y="7" width="20" height="10" rx="3" /><circle cx="8" cy="12" r="2" /><circle cx="16" cy="12" r="2" /><path d="M10 12h4" /></>,
  }
  return <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.7" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">{paths[name] || paths.pin}</svg>
}

function UIButton({ children, icon, className = '', ...props }) {
  return <button className={`delivery-button ${className}`} type="button" {...props}>{icon && <Icon name={icon} />}<span>{children}</span></button>
}

function assetURL(value) {
  if (!value) return ''
  return typeof window.__visitAsset === 'function' ? window.__visitAsset(value) : value
}

function mediaZone(value) {
  const id = String(value || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase()
  if (/hidraul|bombas/.test(id)) return 'hidraulica'
  if (/electron|electr|control|gabinete/.test(id)) return 'electronica'
  if (/galer|pasillo|tunel/.test(id)) return 'galeria'
  if (/escal/.test(id)) return 'escalera'
  if (/compuerta|exclusa|esclusa|mecanismo|pasaman/.test(id)) return 'exclusa'
  if (/acceso|exterior|entorno/.test(id)) return 'acceso'
  return id
}

function isVideo(item) { return item.type === 'video' || /\.(mp4|mov|webm|m4v)(\?|$)/i.test(item.file || '') }

function ReferencePanel({ zone, onClose }) {
  const media = useMemo(() => Array.isArray(window.__visitMedia) ? window.__visitMedia : [], [])
  const [filter, setFilter] = useState(media.some((m) => mediaZone(m.zone) === zone) ? zone : 'all')
  const [selected, setSelected] = useState(0)
  const [kind, setKind] = useState('all')
  const filtered = useMemo(() => media.filter((m) => (filter === 'all' || mediaZone(m.zone) === filter) && (kind === 'all' || isVideo(m) === (kind === 'videos'))), [media, filter, kind])
  const active = filtered[Math.min(selected, Math.max(0, filtered.length - 1))]
  const activeZone = active && ZONES.find((z) => z.id === mediaZone(active.zone))
  const images = media.filter((m) => !isVideo(m)).length
  const videos = media.length - images
  const closeRef = useRef()
  useEffect(() => { closeRef.current?.focus() }, [])
  const changeFilter = (value) => { setFilter(value); setSelected(0) }
  return <aside className="delivery-references" aria-label="Fotos y videos de las instalaciones">
    <header className="delivery-panel-heading">
      <div><span className="delivery-eyebrow">VISITA A LAS INSTALACIONES</span><h2>Fotos y videos</h2><p>{images} fotografías · {videos} videos</p></div>
      <button type="button" className="delivery-icon-button" onClick={onClose} aria-label="Cerrar referencias" ref={closeRef}><Icon name="close" /></button>
    </header>
    <div className="delivery-reference-filters">
      <label className="delivery-select-label">Zona<select value={filter} onChange={(e) => changeFilter(e.target.value)}><option value="all">Todas las instalaciones</option>{ZONES.map((z) => <option key={z.id} value={z.id}>{z.label}</option>)}</select></label>
      <div className="delivery-segment" aria-label="Tipo de archivo">{[['all', 'Todo'], ['photos', 'Fotos'], ['videos', 'Videos']].map(([value, label]) => <button key={value} type="button" aria-pressed={kind === value} onClick={() => { setKind(value); setSelected(0) }}>{label}</button>)}</div>
    </div>
    {active ? <>
      <div className="delivery-media-display">
        {isVideo(active) ? <video key={active.file} controls playsInline preload="metadata" poster={assetURL(active.poster)} src={assetURL(active.file)} /> : <img key={active.file} src={assetURL(active.file)} style={active.rotate ? {transform: `rotate(${active.rotate}deg)`} : undefined} alt={`${activeZone?.label || active.zone || 'Instalaciones'} · ${active.name || 'Fotografía de la visita'}`} />}
      </div>
      <div className="delivery-media-caption"><div><b>{activeZone?.label || active.zone || 'Instalaciones'}</b><span>{active.name || (isVideo(active) ? 'Video de la visita' : 'Fotografía de la visita')}</span></div><span>{Math.min(selected + 1, filtered.length)} / {filtered.length}</span></div>
      <div className="delivery-media-actions"><UIButton onClick={() => setSelected((n) => (n - 1 + filtered.length) % filtered.length)} disabled={filtered.length < 2}>Anterior</UIButton>{activeZone && <UIButton icon="pin" onClick={() => { run('visitGo', activeZone.id); onClose() }}>Ir a esta zona</UIButton>}<UIButton onClick={() => setSelected((n) => (n + 1) % filtered.length)} disabled={filtered.length < 2}>Siguiente</UIButton></div>
      <div className="delivery-thumbnails" aria-label="Archivos de la visita">{filtered.map((item, index) => <button key={`${item.file}-${index}`} type="button" className={index === selected ? 'is-selected' : ''} onClick={() => setSelected(index)} aria-label={`Ver ${isVideo(item) ? 'video' : 'fotografía'} ${index + 1}: ${item.name || ''}`} aria-pressed={index === selected}>
        {(!isVideo(item) || item.poster) ? <img src={assetURL(isVideo(item) ? item.poster : item.file)} alt="" style={item.rotate ? {transform: `rotate(${item.rotate}deg)`} : undefined} loading="lazy" decoding="async" /> : <div className="delivery-video-placeholder"><Icon name="play" size={26} /></div>}
        {isVideo(item) && <span className="delivery-video-badge"><Icon name="play" size={12} /> Video</span>}
        <span className="delivery-thumbnail-number">{index + 1}</span>
      </button>)}</div>
    </> : <div className="delivery-empty"><Icon name="photo" size={34} /><p>No hay archivos en este filtro.</p><UIButton onClick={() => { changeFilter('all'); setKind('all') }}>Ver todos los archivos</UIButton></div>}
  </aside>
}

function TouchControls() {
  const look = useRef(null)
  useEffect(() => () => { keys.w = false; keys.a = false; keys.s = false; keys.d = false }, [])
  const press = (key, value, event) => {
    event.preventDefault()
    if (value) event.currentTarget.setPointerCapture?.(event.pointerId)
    keys[key] = value
  }
  return <div className="delivery-touch-controls">
    <div className="delivery-touch-move" aria-label="Caminar">
      {[['w', '↑', 'Avanzar'], ['a', '←', 'Caminar a la izquierda'], ['s', '↓', 'Retroceder'], ['d', '→', 'Caminar a la derecha']].map(([key, label, title]) => <button type="button" key={key} className={`direction-${key}`} aria-label={title} onPointerDown={(e) => press(key, true, e)} onPointerUp={(e) => press(key, false, e)} onPointerCancel={(e) => press(key, false, e)} onLostPointerCapture={() => { keys[key] = false }}>{label}</button>)}
      <span>Caminar</span>
    </div>
    <div className="delivery-touch-look" role="application" aria-label="Arrastra para mirar alrededor" onPointerDown={(e) => { e.preventDefault(); e.currentTarget.setPointerCapture(e.pointerId); look.current = { x: e.clientX, y: e.clientY } }} onPointerMove={(e) => { if (!look.current) return; player.yaw -= (e.clientX - look.current.x) * .006; player.pitch = Math.max(-1.35, Math.min(1.35, player.pitch - (e.clientY - look.current.y) * .006)); look.current = { x: e.clientX, y: e.clientY } }} onPointerUp={() => { look.current = null }} onPointerCancel={() => { look.current = null }}><span>↔</span><small>Mirar</small></div>
  </div>
}

function HelpPanel({ onClose }) {
  const closeRef = useRef()
  useEffect(() => { closeRef.current?.focus() }, [])
  return <div className="delivery-modal-scrim" onPointerDown={(e) => { if (e.target === e.currentTarget) onClose() }}><section className="delivery-help" role="dialog" aria-modal="true" aria-labelledby="delivery-help-title">
    <div className="delivery-panel-heading"><div><span className="delivery-eyebrow">GUÍA DE RECORRIDO</span><h2 id="delivery-help-title">Explora las instalaciones</h2></div><button className="delivery-icon-button" type="button" onClick={onClose} ref={closeRef} aria-label="Cerrar ayuda"><Icon name="close" /></button></div>
    <div className="delivery-help-row"><b>Caminar</b><span><kbd>W</kbd><kbd>A</kbd><kbd>S</kbd><kbd>D</kbd> o las flechas</span></div>
    <div className="delivery-help-row"><b>Mirar alrededor</b><span>Clic en la escena y mueve el ratón.</span></div>
    <div className="delivery-help-row"><b>Caminar más rápido</b><span>Mantén <kbd>Shift</kbd>.</span></div>
    <div className="delivery-help-row"><b>Liberar el ratón</b><span>Pulsa <kbd>Esc</kbd> para usar los menús.</span></div>
    <div className="delivery-help-row"><b>Vista general</b><span>Arrastra para girar; usa la rueda para acercarte.</span></div>
    <div className="delivery-help-note"><Icon name="pin" /><p>Selecciona una zona para ir directamente. La escalera de servicio conduce a las salas bajo la plataforma.</p></div>
    <p className="delivery-touch-note">En un teléfono, usa el control de caminar y arrastra sobre “Mirar”.</p>
    <UIButton className="delivery-primary delivery-fill" onClick={onClose}>Continuar recorrido</UIButton>
  </section></div>
}

export default function DeliveryHUD({ onOpenTools }) {
  const loaded = useStore((s) => s.loaded)
  const worldReady = useStore((s) => s.worldReady)
  const twinReady = useStore((s) => s.twinReady)
  const progress = useStore((s) => s.loadProgress)
  const mainMenu = useStore((s) => s.mainMenu)
  const mode = useStore((s) => s.cameraMode)
  const locked = useStore((s) => s.pointerLocked)
  const zoneId = useStore((s) => s.visitZone) || 'acceso'
  const cutaway = useStore((s) => s.visitCutaway)
  const quality = useStore((s) => s.quality)
  const ext = useStore((s) => s.ext)
  const moving = useStore((s) => s.motion)
  const speed = useStore((s) => s.speed)
  const muted = useStore((s) => s.muted)
  const help = useStore((s) => s.help)
  const toastMsg = useStore((s) => s.toast)
  const panelOpen = useStore((s) => s.panelOpen)
  const xrSup = useStore((s) => s.xrSupported)
  const [references, setReferences] = useState(false)
  const [operation, setOperation] = useState(false)
  const [settings, setSettings] = useState(false)
  const [fullScreen, setFullScreen] = useState(!!document.fullscreenElement)
  const [auto, setAuto] = useState(motion.auto)
  const zone = ZONES.find((z) => z.id === zoneId) || ZONES[0]
  const percentage = Math.round(Math.max(0, Math.min(1, ext || 0)) * 100)
  const walking = mode === 'first' || mode === 'third'

  useEffect(() => {
    const onFull = () => setFullScreen(!!document.fullscreenElement)
    const escape = (e) => { if (e.key === 'Escape') { setReferences(false); setSettings(false); setState({ help: false, panelOpen: false }) } }
    document.addEventListener('fullscreenchange', onFull)
    window.addEventListener('keydown', escape)
    return () => { document.removeEventListener('fullscreenchange', onFull); window.removeEventListener('keydown', escape) }
  }, [])
  useEffect(() => { setAuto(motion.auto) }, [moving, ext])
  useEffect(() => { if (panelOpen) setOperation(true) }, [panelOpen])
  useEffect(() => {
    const paused = references || help || settings || mainMenu
    setState({ visitPaused: !!paused })
    Object.keys(keys).forEach((key) => { keys[key] = false })
    return () => { setState({ visitPaused: false }) }
  }, [references, help, settings, mainMenu])

  const releasePointer = () => { Object.keys(keys).forEach((key) => { keys[key] = false }); if (document.pointerLockElement) document.exitPointerLock() }
  const showReferences = () => { releasePointer(); setSettings(false); setReferences((value) => !value) }
  const startWalk = () => { setState({ mainMenu: false, help: false }); run('visitStart', zoneId) }
  const goZone = (value) => { setState({ mainMenu: false }); setReferences(false); run('visitGo', value) }
  const overview = () => { setState({ mainMenu: false }); run('visitView') }
  // realidad virtual (Meta Quest): mismo menu de las gafas que la version anterior, con la pestana RECORRIDO
  const enterVR = () => { releasePointer(); unlockAudio(); setState({ mainMenu: false }); run('enterVR') }
  const full = async () => {
    try { if (document.fullscreenElement) await document.exitFullscreen(); else await document.documentElement.requestFullscreen() }
    catch { toast('Abre el archivo en tu navegador para usar pantalla completa.') }
  }
  const act = (action) => { action(); setAuto(motion.auto) }

  if (!loaded || !worldReady || !twinReady) return <div className="delivery-loading"><div className="delivery-loading-card"><div className="delivery-mark"><Icon name="overview" size={27} /></div><span className="delivery-eyebrow">SIMULADOR INTERACTIVO</span><h1>Pasamanos y compuertas</h1><p>{loaded ? 'Preparando las compuertas y el recorrido…' : 'Preparando las instalaciones y el mecanismo…'}</p><div className="delivery-loading-track"><span style={{ width: `${Math.max(4, Math.min(100, Math.round((progress || 0) * 100)))}%` }} /></div><span className="delivery-loading-percent">{Math.min(100, Math.round((progress || 0) * 100))} %</span></div></div>

  return <div className={`delivery-hud ${walking ? 'is-walking' : 'is-orbiting'} ${references ? 'has-references' : ''}`}>
    <header className="delivery-header">
      <div className="delivery-brand"><span className="delivery-brand-icon"><Icon name="overview" size={22} /></span><div><b>Pasamanos y compuertas</b><span>Recorrido de las instalaciones</span></div></div>
      <div className="delivery-header-actions">
        {xrSup && <UIButton icon="vr" className="delivery-vr" aria-label="Entrar en realidad virtual" onClick={enterVR}>Entrar en VR</UIButton>}
        <UIButton icon="photo" className={references ? 'is-active' : ''} aria-label="Fotos y videos de referencia" aria-pressed={references} onClick={showReferences}>Referencias</UIButton>
        <button className={`delivery-icon-button ${settings ? 'is-active' : ''}`} type="button" aria-label="Ajustes de visualización" aria-expanded={settings} onClick={() => { releasePointer(); setSettings((n) => !n); setReferences(false) }}><Icon name="gear" /></button>
        <button className="delivery-icon-button" type="button" aria-label="Ayuda y controles" onClick={() => { releasePointer(); setState({ help: !help }) }}><Icon name="help" /></button>
        <button className="delivery-icon-button delivery-fullscreen" type="button" aria-label={fullScreen ? 'Salir de pantalla completa' : 'Pantalla completa'} onClick={full}><Icon name="full" /></button>
      </div>
    </header>

    {settings && <section className="delivery-settings" aria-label="Ajustes de visualización"><label className="delivery-select-label">Calidad visual<select value={quality} onChange={(e) => setState({ quality: e.target.value })}>{QUALITY.map(([id, label]) => <option key={id} value={id}>{label}</option>)}</select></label><UIButton icon={muted ? 'mute' : 'volume'} aria-pressed={!muted} onClick={() => setState({ muted: !muted })}>{muted ? 'Activar sonido' : 'Silenciar sonido'}</UIButton><UIButton icon="full" onClick={full}>{fullScreen ? 'Salir de pantalla completa' : 'Pantalla completa'}</UIButton></section>}

    <nav className="delivery-navigation" aria-label="Recorrido por zonas">
      <div className="delivery-view-switch"><UIButton icon="walk" className={walking ? 'is-active' : ''} aria-pressed={walking} onClick={startWalk}>Primera persona</UIButton><UIButton icon="overview" className={!walking ? 'is-active' : ''} aria-pressed={!walking} onClick={overview}>Vista general</UIButton></div>
      <div className="delivery-zone-buttons">{ZONES.map((z, index) => <button key={z.id} type="button" className={`delivery-zone-button ${zoneId === z.id ? 'is-active' : ''}`} onClick={() => goZone(z.id)} aria-label={`Ir a ${z.label}`} aria-current={zoneId === z.id ? 'location' : undefined}><span className="delivery-zone-number">{String(index + 1).padStart(2, '0')}</span><span>{z.short}</span></button>)}</div>
    </nav>

    {!mainMenu && <div className="delivery-location"><Icon name="pin" size={16} /><div><b>{walking ? zone.label : 'Instalaciones de la esclusa'}</b><span>{walking ? zone.level : 'Vista general · arrastra para girar'}</span></div></div>}

    {mainMenu && <section className="delivery-welcome" aria-labelledby="delivery-welcome-title"><span className="delivery-eyebrow">EXPERIENCIA INTERACTIVA 3D</span><h1 id="delivery-welcome-title">Explora cada espacio.</h1><p>Recorre las compuertas, observa el pasamanos en movimiento y baja a las salas de servicio.</p><UIButton icon="walk" className="delivery-primary delivery-fill" onClick={startWalk}>Recorrer instalaciones <Icon name="arrow" size={16} /></UIButton>{xrSup && <UIButton icon="vr" className="delivery-vr delivery-fill" onClick={enterVR}>Recorrer con las gafas (VR)</UIButton>}<div className="delivery-welcome-secondary"><UIButton icon="overview" onClick={overview}>Vista general</UIButton><UIButton icon="photo" onClick={() => { setState({ mainMenu: false }); showReferences() }}>Fotos y videos</UIButton></div><p className="delivery-welcome-note">WASD para caminar · Ratón para mirar · Esc para usar los menús</p></section>}

    {!mainMenu && walking && locked && !references && !help && !settings && <div className="delivery-crosshair" aria-hidden="true" />}
    {!mainMenu && walking && !locked && !references && !help && !settings && !operation && <div className="delivery-pointer-hint">Haz clic en la escena para mirar y caminar <span>WASD · Esc libera el ratón</span></div>}

    {!mainMenu && <section className={`delivery-operation ${operation ? 'is-open' : ''}`} aria-label="Operación del pasamanos">
      <button className="delivery-operation-toggle" type="button" onClick={() => { releasePointer(); setOperation((value) => !value); setState({ panelOpen: false }) }} aria-expanded={operation}><span className="delivery-operation-title"><Icon name="gear" size={18} /><b>Pasamanos</b><span className={`delivery-status-dot ${/extendiendo|retrayendo|autom/i.test(moving) ? 'is-moving' : ''}`} /></span><span className="delivery-mechanism-percent">{percentage}<small>%</small></span><Icon name="down" size={16} /></button>
      <div className="delivery-position-track" role="progressbar" aria-label="Extensión del pasamanos" aria-valuemin={0} aria-valuemax={100} aria-valuenow={percentage}><span style={{ width: `${percentage}%` }} /></div>
      {operation && <div className="delivery-operation-body"><div className="delivery-operation-state">{moving || 'Detenido'}</div><div className="delivery-command-grid"><UIButton icon="up" onClick={() => act(cmd.extend)} className="delivery-extend">Extender</UIButton><UIButton icon="retract" onClick={() => act(cmd.retract)}>Retraer</UIButton><UIButton icon="stop" onClick={() => act(cmd.stop)} className="delivery-stop">Parar</UIButton><UIButton icon="cycle" onClick={() => act(auto ? cmd.stop : cmd.start)} className={auto ? 'is-active' : ''} aria-pressed={auto}>{auto ? 'Detener ciclo' : 'Automático'}</UIButton></div><div className="delivery-operation-foot"><span>Extensión {percentage} %</span><label>Velocidad<select aria-label="Velocidad del mecanismo" value={speed || 1} onChange={(e) => { cmd.setSpeed(Number(e.target.value)); setState({ speed: Number(e.target.value) }) }}><option value={0.5}>0.5×</option><option value={1}>1×</option><option value={1.5}>1.5×</option><option value={2}>2×</option></select></label></div><UIButton className="delivery-text-button" onClick={() => { releasePointer(); run('view', 'GENERAL'); onOpenTools?.() }}>Inspeccionar mecanismo <Icon name="arrow" size={14} /></UIButton></div>}
    </section>}

    {!mainMenu && !walking && <label className="delivery-cutaway"><input type="checkbox" checked={!!cutaway} onChange={(e) => setState({ visitCutaway: e.target.checked })} /><span>Ver salas bajo la plataforma</span></label>}
    {!mainMenu && walking && !references && !help && !settings && <TouchControls />}
    <div className="delivery-footer"><span>Simulador de instalaciones · Pasamanos</span><span>{walking ? 'Recorrido en primera persona' : 'Exploración en 3D'}</span></div>
    {references && <ReferencePanel zone={zoneId} onClose={() => setReferences(false)} />}
    {help && <HelpPanel onClose={() => setState({ help: false })} />}
    {toastMsg && <div className="delivery-toast" role="status">{toastMsg}</div>}
  </div>
}
