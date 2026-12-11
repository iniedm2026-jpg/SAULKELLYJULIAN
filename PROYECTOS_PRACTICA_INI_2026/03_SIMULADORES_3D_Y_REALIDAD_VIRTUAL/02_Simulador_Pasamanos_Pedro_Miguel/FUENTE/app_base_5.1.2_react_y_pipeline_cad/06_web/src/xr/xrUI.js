// xrUI.js - UIManager de realidad virtual (dibujo de paneles): pantalla de INICIO, MENU ergonomico por secciones
// (RECORRIDO / MECANISMO / INSPECCION / VISTA / ENTORNO / SISTEMA), menu MINIMIZADO (⚙) y panel de COLOCACION MR.
// Solo dibuja (CanvasPanel); las acciones y la ubicacion ergonomica las gestiona XRSystem.
import { motion, label as motionLabel } from '../sim/motion'
import { QUALITY_LABEL } from '../render/QualityManager'

export const MENU_W = 900
export const MENU_H = 1060
export const LOBBY_W = 1100
export const LOBBY_H = 1180

// puntos del recorrido de las instalaciones (mismos destinos que el recorrido en PC)
export const TOUR = [
  ['acceso', '1', 'ACCESO', 'Plataforma de acceso'],
  ['exclusa', '2', 'COMPUERTAS', 'Cruce de las compuertas'],
  ['escalera', '3', 'ESCALERA', 'Bajada a la galería'],
  ['galeria', '4', 'GALERÍA', 'Galería de servicio'],
  ['hidraulica', '5', 'HIDRÁULICA', 'Sala hidráulica · gabinete MG 113'],
  ['electronica', '6', 'CONTROL', 'Sala de control y comunicaciones'],
]

const TABS = [
  ['tour', 'RECORRIDO'],
  ['mech', 'MECANISMO'],
  ['insp', 'INSPECCIÓN'],
  ['view', 'VISTA'],
  ['env', 'ENTORNO'],
  ['sys', 'SISTEMA'],
]

function grid(u, y, items, W, h = 88, gap = 14, padL = 26, padR = 26) {
  const n = items.length
  const w = (W - padL - padR - gap * (n - 1)) / n
  items.forEach((it, i) => it && u.button(it[0], padL + i * (w + gap), y, w, h, it[1], it[2] || {}))
  return y + h + gap
}

function header(u, W, title, sub) {
  u.panel(0, 0, W, u.h, 'rgba(8,16,24,0.97)', 34)
  u.g.strokeStyle = 'rgba(255,138,0,0.75)'
  u.g.lineWidth = 4
  u.g.strokeRect(2, 2, W - 4, u.h - 4)
  u.text(title, 30, 64, 42, '#ff8a00', 'bold')
  if (sub) u.text(sub, W - 30, 64, 28, '#9fb3c8', 'bold', 'right')
}

// ------------------------------------------------------------------ pantalla de inicio (antes de la simulacion)
export function drawLobby(panel, S, A) {
  panel.draw((u) => {
    const W = LOBBY_W
    header(u, W, 'SIMULADOR DEL MECANISMO', S.sessionLabel)
    u.text('PasamanoMoves Assem BP V5 · gemelo digital · escala técnica real', 30, 108, 26, '#9fb3c8')
    let y = 150
    u.text('ENTORNO', 30, y + 34, 32, '#39d98a', 'bold')
    y += 50
    y = grid(u, y, [
      ['scan_new', 'NUEVO ESCANEO', { active: S.scan === 'new', act: A.scan_new, color: S.canRoomCapture ? '#22364a' : '#2a2f3a' }],
      ['scan_existing', 'USAR ESCANEO EXISTENTE', { active: S.scan === 'existing', act: A.scan_existing, color: S.canScene ? '#22364a' : '#2a2f3a', size: 26 }],
      ['scan_none', 'CONTINUAR SIN ESCANEO', { active: S.scan === 'none', act: A.scan_none, size: 26 }],
    ], W, 96)
    y = u.para(S.scanInfo, 30, y + 18, W - 60, 25, '#cfdbe6', 1.3, 3)
    y += 10
    u.text('AJUSTES', 30, y + 34, 32, '#39d98a', 'bold')
    y += 54
    const q = S.quality
    u.text('Calidad', 30, y + 50, 28, '#e9f1f7')
    grid(u, y, ['BAJA', 'MEDIA', 'ALTA', 'ULTRA'].map((k) => ['q_' + k, QUALITY_LABEL[k], { active: q === k, act: () => A.quality(k), size: 26 }]), W, 76, 12, 260)
    y += 90
    u.text('Altura', 30, y + 50, 28, '#e9f1f7')
    grid(u, y, [
      ['h_real', 'REAL', { active: S.heightMode === 'real', act: A.h_real, size: 26 }],
      ['h_fit', 'AJUSTAR 1,65 m', { active: S.heightMode === 'fit', act: A.h_fit, size: 24 }],
      ['h_down', '–5 cm', { act: A.h_down, size: 26 }],
      ['h_up', '+5 cm', { act: A.h_up, size: 26 }],
    ], W, 76, 12, 260)
    y += 90
    u.text('Mano dominante', 30, y + 50, 28, '#e9f1f7')
    grid(u, y, [
      ['hand_left', 'IZQUIERDA', { active: S.hand === 'left', act: () => A.hand('left'), size: 26 }],
      ['hand_right', 'DERECHA', { active: S.hand === 'right', act: () => A.hand('right'), size: 26 }],
    ], W, 76, 12, 260)
    y += 90
    u.text('Locomoción', 30, y + 50, 28, '#e9f1f7')
    grid(u, y, [
      ['loc_room', 'SOLO CAMINAR', { active: S.locomotion === 'room', act: () => A.locomotion('room'), size: 24 }],
      ['loc_smooth', 'STICK + CAMINAR', { active: S.locomotion === 'smooth+room', act: () => A.locomotion('smooth+room'), size: 24 }],
      ['loc_tele', 'TELETRANSP. + CAMINAR', { active: S.locomotion === 'teleport+room', act: () => A.locomotion('teleport+room'), size: 22 }],
    ], W, 76, 12, 260)
    y += 90
    u.text('Entorno visual', 30, y + 50, 28, '#e9f1f7')
    grid(u, y, [
      ['env_virtual', 'ESCLUSA VIRTUAL', { active: S.envMode === 'virtual', act: () => A.envMode('virtual'), size: 24 }],
      ['env_pass', S.canPassthrough ? 'PASSTHROUGH (MR)' : 'PASSTHROUGH (no disponible)', { active: S.envMode === 'passthrough', act: () => A.envMode('passthrough'), color: S.canPassthrough ? '#22364a' : '#2a2f3a', size: 22 }],
    ], W, 76, 12, 260)
    y += 104
    u.button('lobby_start', 30, y, W - 60, 110, '▶  INICIAR SIMULACIÓN', { act: A.lobby_start, color: '#1f7a3f', size: 42 })
    u.para('Apunta con el rayo del mando (o pellizca con la mano) y pulsa el gatillo. Uso interno ACP.', 30, y + 150, W - 60, 22, '#7f93a8', 1.3, 2)
  })
}

// ------------------------------------------------------------------ menu minimizado
export function drawMini(panel, S) {
  panel.draw((u) => {
    u.panel(0, 0, u.w, u.h, 'rgba(8,16,24,0.92)', 40)
    u.button('menu_open', 8, 8, u.w - 16, u.h - 16, '⚙', { act: S.open, color: '#22364a', size: 90 })
  })
}

// ------------------------------------------------------------------ menu principal (secciones)
export function drawMenu(panel, S, A) {
  panel.draw((u) => {
    const W = MENU_W
    header(u, W, 'PASAMANOS', S.modeLabel)
    // pestanas
    const tw = (W - 52 - (TABS.length - 1) * 8) / TABS.length
    TABS.forEach(([id, lab], i) => u.button('tab_' + id, 26 + i * (tw + 8), 90, tw, 70, lab, { active: S.tab === id, act: () => A.tab(id), size: 19 }))
    // estado
    u.panel(26, 174, W - 52, 104, 'rgba(255,255,255,0.06)', 18)
    u.text(motionLabel(), 46, 216, 30, '#39d98a', 'bold')
    u.text('Posición ' + motion.e.toFixed(3) + '  ·  cilindro ' + S.cylCm.toFixed(1) + ' cm  ·  ' + motion.speed + 'x', 46, 258, 26, '#e9f1f7')
    if (S.lives !== null) {
      let hx = W - 44
      for (let i = S.maxLives - 1; i >= 0; i--) {
        u.text('♥', hx, 222, 44, i < S.lives ? '#ff3b3b' : '#3a4654', 'bold', 'right')
        hx -= 48
      }
    }
    let y = 296
    const t = S.tab
    if (t === 'tour') {
      u.text('IR A UN PUNTO DEL RECORRIDO', 30, y + 34, 26, '#39d98a', 'bold')
      y += 52
      const btn = ([id, n, lab]) => ['go_' + id, n + '  ' + lab, { active: S.zone === id, act: () => A.go(id), size: 27 }]
      y = grid(u, y, TOUR.slice(0, 3).map(btn), W, 104)
      y = grid(u, y, TOUR.slice(3).map(btn), W, 104)
      const cur = TOUR.find((z) => z[0] === S.zone)
      u.text('Ubicación actual', 30, y + 34, 24, '#9fb3c8', 'bold')
      u.text(cur ? cur[3] : 'Superficie', 30, y + 76, 32, '#ff8a00', 'bold')
      u.para('Desde la plataforma de acceso se cruzan las compuertas hasta la isla central; la casa de control da paso a la escalera que baja a la galería de servicio y a las salas hidráulica y de control. Puedes caminar, usar el teletransporte o estos botones.', 30, y + 116, W - 60, 25, '#cfdbe6', 1.35, 6)
    } else if (t === 'mech') {
      y = grid(u, y, [['extend', '▲ EXTENDER', { color: '#1f6f3f', act: A.extend }], ['retract', '▼ RETRAER', { color: '#1f4f8a', act: A.retract }], ['stop', '■ STOP', { color: '#8a1d1a', act: A.stop }]], W)
      y = grid(u, y, [['continue', '⏯ CONTINUAR', { act: A.continue }], ['reset', '↺ RESET', { color: '#7a6212', act: A.reset }], ['demo', S.demo ? '■ FIN DEMO' : '▶ DEMO', { act: A.demo, active: S.demo }]], W)
      y = grid(u, y, [['auto', 'AUTOMÁTICO', { active: motion.auto, act: A.auto }], ['manual', 'MANUAL', { active: !motion.auto, act: A.manual }]], W)
      y = grid(u, y, [['slower', '– VELOCIDAD', { act: A.slower }], ['faster', 'VELOCIDAD +', { act: A.faster }]], W)
      // barra de posicion (se puede tocar para ir a una posicion)
      u.panel(26, y + 6, W - 52, 44, 'rgba(255,255,255,0.08)', 14)
      u.panel(26, y + 6, (W - 52) * motion.e, 44, '#2aa55a', 14)
      u.button('seek', 26, y + 6, W - 52, 44, '', { color: 'rgba(0,0,0,0)', textColor: '#fff', act: null })
      u.text('toca la barra para ir a una posición', W / 2, y + 86, 22, '#7f93a8', '', 'center')
    } else if (t === 'insp') {
      y = grid(u, y, [['im_operacion', 'OPERACIÓN', { active: S.im === 'operacion', act: () => A.im('operacion'), size: 26 }], ['im_inspeccion', 'INSPECCIÓN', { active: S.im === 'inspeccion', act: () => A.im('inspeccion'), size: 26 }], ['im_desarme', 'DESARME', { active: S.im === 'desarme', act: () => A.im('desarme'), size: 26 }]], W)
      y = grid(u, y, [['inspect', S.inspecting ? 'DEVOLVER PIEZA' : 'INSPECCIONAR', { act: S.inspecting ? A.returnPart : A.inspect, color: S.inspecting ? '#1f7a3f' : '#22364a', size: 26 }]], W)
      y = grid(u, y, [['explode', 'DESARMAR ' + S.explode + '/3', { act: A.explode, size: 26 }], ['assemble', 'ARMAR', { act: A.assemble, size: 26 }], ['xray', 'RAYOS X', { active: S.xray, act: A.xray, size: 26 }], ['clip', 'CORTE', { active: S.clip, act: A.clip, size: 26 }]], W)
      y = grid(u, y, [['lines', S.lines === 'selected' ? 'LÍNEAS: SELECCIONADAS' : 'LÍNEAS: TODAS', { active: S.lines === 'selected', act: A.lines, size: 24 }], ['linesClear', 'LIMPIAR LÍNEAS', { act: A.linesClear, color: S.lines === 'selected' ? '#22364a' : '#2a2f3a', size: 24 }]], W, 70)
      const p = S.selected
      if (!p) {
        u.para(S.im === 'operacion' ? 'SELECCIONAR: apunta a cualquier pieza (incluso una tuerca) y pulsa el gatillo. Para TOMAR piezas cambia a INSPECCIÓN o DESARME y usa el botón lateral (agarre).' : S.im === 'inspeccion' ? 'Acerca la mano a una pieza y aprieta el botón lateral para sacarla y mirarla de cerca. DEVOLVER PIEZA la regresa a su sitio exacto.' : 'DESARME: agarra una tuerca o tornillo y GIRA la muñeca para desenroscarlo; las piezas salen cuando ya no tienen tornillería que las sujete.', 30, y + 34, W - 60, 27, '#cfdbe6', 1.35, 7)
      } else {
        y = u.para(p.name, 30, y + 40, W - 60, 34, '#ff8a00', 1.2, 2)
        y = u.para([p.type, p.movable ? 'Móvil' : 'Fija', 'ID ' + p.id].filter(Boolean).join(' · '), 30, y + 2, W - 60, 24, '#9fb3c8', 1.3, 2)
        y = u.para('Subensamblaje: ' + (p.subassembly || '—') + ' · Padre: ' + (p.parent || '—'), 30, y, W - 60, 22, '#9fb3c8', 1.3, 2)
        if (p.function) {
          u.text('FUNCIÓN', 30, y + 26, 24, '#39d98a', 'bold')
          y = u.para(p.function.function, 30, y + 58, W - 60, 25, '#e9f1f7', 1.3, 5)
        }
        y = u.para('Archivo: ' + (p.file || '—'), 30, y + 6, W - 60, 20, '#7f93a8', 1.3, 1)
      }
    } else if (t === 'view') {
      y = grid(u, y, [['center', 'CENTRAR', { act: A.center }], ['mode_first', '1ª PERSONA', { active: S.mode === 'first', act: () => A.mode('first') }], ['mode_third', '3ª PERSONA', { active: S.mode === 'third', act: () => A.mode('third') }], ['mode_inspection', 'VUELO', { active: S.mode === 'inspection', act: () => A.mode('inspection') }]], W, 88, 12)
      y = grid(u, y, [['scale_real', 'ESCALA REAL 1:1', { active: S.scale === 1, act: () => A.scale(1), size: 26 }], ['scale_model', 'MAQUETA 1:10', { active: S.scale !== 1, act: () => A.scale(0.1), size: 26, color: S.mr ? '#22364a' : '#2a2f3a' }]], W)
      u.text('ILUMINACIÓN', 30, y + 30, 24, '#9fb3c8', 'bold')
      y = grid(u, y + 44, [['light_noon', 'MEDIODÍA', { active: S.light === 'noon', act: () => A.light('noon'), size: 26 }], ['light_evening', 'TARDE', { active: S.light === 'evening', act: () => A.light('evening'), size: 26 }], ['light_overcast', 'NUBLADO', { active: S.light === 'overcast', act: () => A.light('overcast'), size: 26 }]], W)
      u.para('La maqueta 1:10 es un modo educativo separado (solo en Mixed Reality); la escala técnica real es 1:1.', 30, y + 30, W - 60, 23, '#7f93a8', 1.3, 3)
    } else if (t === 'env') {
      y = grid(u, y, [['env_pass', S.envMode === 'passthrough' ? 'PASSTHROUGH: SÍ' : 'PASSTHROUGH: NO', { active: S.envMode === 'passthrough', act: A.togglePassthrough, color: S.canPassthrough ? '#22364a' : '#2a2f3a', size: 26 }], ['rescan', 'REESCANEAR', { act: A.rescan, color: S.canRoomCapture ? '#22364a' : '#2a2f3a', size: 26 }], ['reposition', 'REPOSICIONAR', { act: A.reposition, color: S.mr ? '#22364a' : '#2a2f3a', size: 26 }]], W)
      u.para(S.scanInfo, 30, y + 30, W - 60, 25, '#cfdbe6', 1.35, 6)
    } else if (t === 'sys') {
      y = grid(u, y, ['BAJA', 'MEDIA', 'ALTA', 'ULTRA'].map((k) => ['q_' + k, QUALITY_LABEL[k], { active: S.quality === k, act: () => A.quality(k), size: 26 }]), W, 80, 10)
      y = grid(u, y, [['vol_down', 'SONIDO –', { act: A.volDown, size: 26 }], ['mute', S.muted ? 'SILENCIO' : 'SONIDO ' + Math.round(S.volume * 100) + '%', { active: S.muted, act: A.mute, size: 24 }], ['vol_up', 'SONIDO +', { act: A.volUp, size: 26 }]], W, 80, 10)
      y = grid(u, y, [['turn', 'GIRO: ' + (S.turn === 'snap' ? 'PASOS ' + S.snapDeg + '°' : 'CONTINUO'), { act: A.turn, size: 24 }], ['vignette', 'VIÑETA ' + (S.vignette ? 'SÍ' : 'NO'), { active: S.vignette, act: A.vignette, size: 24 }], ['speed', 'VELOC. ' + S.moveSpeed + ' m/s', { act: A.speed, size: 24 }]], W, 80, 10)
      y = grid(u, y, [['controls', 'CONTROLES', { active: S.showHelp, act: A.help, size: 26 }], ['dev', 'DESARROLLO', { active: S.dev, act: A.dev, size: 26 }], ['exit', 'SALIR', { color: '#8a1d1a', act: A.exit, size: 26 }]], W, 80, 10)
      if (S.showHelp) {
        const L = S.helpLines
        let yy = y + 20
        for (const [a, b] of L) {
          u.text(a, 30, yy, 23, '#ff8a00', 'bold')
          u.text(b, 330, yy, 22, '#e9f1f7')
          yy += 34
        }
      } else if (S.dev) {
        let yy = y + 20
        for (const line of S.diag) {
          u.text(line, 30, yy, 22, '#cfe3f3')
          yy += 30
        }
      }
    }
    u.button('hide', W - 226, MENU_H - 92, 200, 70, 'OCULTAR', { act: A.hide, size: 26, color: '#3a2a2a' })
  })
}

// ------------------------------------------------------------------ colocacion en Mixed Reality
export function drawPlace(panel, S, A) {
  panel.draw((u) => {
    const W = u.w
    header(u, W, 'COLOCAR MÁQUINA', S.scale === 1 ? 'ESCALA REAL 1:1' : 'MAQUETA 1:10')
    u.para(S.placeHint, 30, 120, W - 60, 26, '#e9f1f7', 1.35, 3)
    let y = 230
    y = grid(u, y, [['place_place', 'COLOCAR MÁQUINA', { active: S.phase === 'place', act: A.place_place, size: 26 }], ['place_rotL', '⟲ ROTAR', { act: A.place_rotL, size: 26 }], ['place_rotR', 'ROTAR ⟳', { act: A.place_rotR, size: 26 }]], W, 86, 12)
    y = grid(u, y, [['place_adjust', 'AJUSTAR POSICIÓN', { act: A.place_adjust, size: 26 }], ['place_scale', S.scale === 1 ? 'MODO MAQUETA 1:10' : 'ESCALA REAL 1:1', { act: A.place_scale, size: 24 }]], W, 86, 12)
    u.button('place_confirm', 26, y + 6, W - 52, 100, '✔  CONFIRMAR (anclar en la habitación)', { act: A.place_confirm, color: '#1f7a3f', size: 32 })
  })
}
