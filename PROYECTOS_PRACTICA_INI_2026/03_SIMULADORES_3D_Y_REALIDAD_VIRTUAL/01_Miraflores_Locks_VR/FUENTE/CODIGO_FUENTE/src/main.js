// MIRAFLORES LOCKS · Simulador Interactivo 3D | Canal de Panamá
// Punto de entrada: carga por etapas, modos (menú, recorrido, exploración, aérea), interacción y bucle principal.
import * as THREE from 'three';
import { settings, save, quality, resetKeys, PRESETS } from './core/settings.js';
import { events } from './core/events.js';
import { Input } from './core/input.js';
import { LANES, GATE_SETS, POI, TOP, GROUND, Z, GEO } from './core/config.js';
import { createMaterials, prepareTextures } from './world/materials.js';
import { buildTerrain, buildSlabs, buildFarRing } from './world/terrain.js';
import { buildLocks } from './world/locks.js';
import { GateSystem } from './world/gates.js';
import { WaterSystem } from './world/water.js';
import { SkySystem, TIMES } from './world/sky.js';
import { buildBuildings } from './world/buildings.js';
import { buildRoads, ROAD_LINKS } from './world/roads.js';
import { buildBridges } from './world/bridges.js';
import { buildCocoli, cocoliWaterLevel } from './world/cocoli_build.js';
import { cocoliDeck } from './world/cocoli.js';
import { buildPacificSector } from './world/sector_pacifico.js';
import { buildTunnels, TUNNELS } from './world/galerias.js';
import { buildCenterDetails } from './world/detalles_centro.js';
import { Exploracion } from './world/exploracion.js';                 // v1.6: entorno de exploración (Blender) y puertas interactivas
import { NichoPC4, NICHO } from './world/nicho_pc4.js';
import { ResidenciaGPU } from './render/residencia.js';                 // v1.6: texturas en la GPU bajo demanda                      // v1.6: nicho PC-4 y actuadores detallados (Blender)
import { Traffic } from './sim/traffic.js';
import { Birds } from './sim/birds.js';
import { WIND } from './world/materials.js';
import { Minimap } from './ui/minimapa.js';
import { buildVegetation } from './world/vegetation.js';
import { parkedLocomotives } from './world/locomotive.js';
import { CollisionWorld } from './sim/collision.js';
import { Operations, ZONE_NAME } from './sim/operations.js';
import { MirafloresDirector, TransitFacade } from './sim/director.js';
import { CocoliSim } from './sim/cocoli_sim.js';
import { NPCSystem } from './sim/npcs.js';
import { Player } from './player/player.js';
import { OrbitCam, Cinematic, TOUR, MenuCam, CameraFlight, lookQuat, FreeCam } from './player/cameras.js';
import { terrainAt } from './world/terrain.js';
import { siteBlocked, waterAt, bodyCellsAt, WATER_GRID, BUILDINGS, ROADS, BODY } from './world/site.js';
import { REF_VIEWS } from './player/refviews.js';
import { Renderer } from './render/renderer.js';
import { Ambience } from './render/audio.js';
import { UI } from './ui/ui.js';
import { ModoVR } from './xr/vr.js';                                    // VR: realidad virtual inmersiva (WebXR, Meta Quest)

const SIM_DT = 1 / 60;
// V4.3: herramientas internas de desarrollo (vistas de referencia foto/satélite) solo con ?dev=1 en la URL; el menú del
// jugador ya no las muestra
const DEV = /[?&]dev=1/.test(location.search);
const nextFrame = () => new Promise(r => requestAnimationFrame(() => setTimeout(r, 0)));
const sleep = ms => new Promise(r => setTimeout(r, ms));
// V4.1 · Fases reales de la carga: [id, peso en ms medido en el equipo de referencia (Quadro RTX 4000, i7-9700), mensaje].
// La barra avanza por fases completadas; dentro de cada fase se interpola hasta el 90 % de su tramo durante el tiempo
// estimado (corregido según lo que tardaron las fases anteriores en este equipo) y nunca llega al 100 % antes de tiempo.
const PHASES = [
  ['motor', 420, 'Inicializando el simulador…'],
  ['texturas', 2950, 'Generando texturas de hormigón, acero y vegetación…'],
  ['escenario', 440, 'Preparando el escenario de Miraflores…'],
  ['esclusas', 70, 'Cargando modelos tridimensionales: muros, cámaras y compuertas…'],
  ['agua', 115, 'Preparando el agua y sus efectos…'],
  ['modelos', 185, 'Cargando edificios, puentes, carreteras y locomotoras…'],
  ['vegetacion', 150, 'Sembrando la vegetación tropical…'],
  ['navegacion', 40, 'Inicializando sistemas de navegación, cámaras y buques…'],
  ['materiales', 880, 'Preparando materiales y sombreadores…'],
  ['luz', 4000, 'Preparando iluminación, sombras y reflejos…'],      // primeros cuadros reales: sombras, agua y posproceso
  ['experiencia', 120, 'Preparando experiencia interactiva…'],
];

class App {
  constructor() {
    this.state = 'loading'; this.camMode = 'fp'; this.paused = false; this.hudHidden = false;
    this.clock = new THREE.Clock(); this.time = 0; this.fpsAcc = 0; this.fpsN = 0;
    this.pickTimer = 0; this.hover = null;
  }

  async boot() {
    // BOOT → LOADING → MENU_READY → MENU_INTRO → MAIN_MENU → TRANSITION_TO_GAME → PLAYING (→ TRANSITION_TO_MENU)
    this.flow = 'BOOT';
    this.ui = new UI(this);
    this.flow = 'LOADING';
    const t0 = performance.now(); let tPrev = t0, label = 'inicio'; this.loadTimes = [];
    const tot = PHASES.reduce((a, p) => a + p[1], 0), span = {}; let acc = 0;
    for (const [id, w] of PHASES) { span[id] = [acc / tot, (acc + w) / tot, w]; acc += w; }
    let doneW = 0, doneMs = 0;
    const scale = () => doneW ? Math.min(5, Math.max(0.4, doneMs / doneW)) : 1;
    const phase = async id => {
      const now = performance.now(), ms = now - tPrev;
      this.loadTimes.push([label, Math.round(ms)]);
      if (span[label]) { doneW += span[label][2]; doneMs += ms; }
      tPrev = now; label = id;
      const [p0, p1, w] = span[id];
      this.ui.loading(p0, p1, w * scale(), PHASES.find(p => p[0] === id)[2]);
      await nextFrame();
    };
    const sub = async (id, f, text) => {           // avance real dentro de una fase (p. ej. cada grupo de texturas)
      const [p0, p1, w] = span[id];
      this.ui.loading(p0 + (p1 - p0) * f, p1, w * scale() * (1 - f), text);
      await nextFrame();
    };
    try {
      await phase('motor');
      this.renderer = new Renderer(document.body);
      this.scene = new THREE.Scene();
      this.camera = new THREE.PerspectiveCamera(settings.fov, innerWidth / innerHeight, 0.1, 40000);
      this.input = new Input(this.renderer.dom);
      this.q = quality(); this.q.preset = settings.preset;
      await phase('texturas');
      const pre = await prepareTextures(this.q, (what, f) => sub('texturas', f, `Generando texturas de ${what}…`));
      this.materials = createMaterials(this.q, pre);
      this.col = new CollisionWorld();
      await phase('escenario');
      this.terrain = buildTerrain(); this.scene.add(this.terrain);
      this.scene.add(buildFarRing());
      for (const m of buildSlabs(this.materials)) this.scene.add(m);
      await phase('esclusas');
      this.locks = buildLocks(this.materials, this.col); this.scene.add(this.locks.group);
      this.gates = new GateSystem(this.locks.leaves, this.locks.gaps, this.materials, this.col); this.scene.add(this.gates.group);
      this.ops = new Operations(this.gates);
      await phase('agua');
      this.water = new WaterSystem(this.ops); this.scene.add(this.water.group);
      this.sky = new SkySystem(this.renderer.r, this.scene, this.q);
      await phase('modelos');
      this.buildings = buildBuildings(this.materials, this.col); this.scene.add(this.buildings.group);
      for (const m of buildRoads(this.materials)) this.scene.add(m);
      this.roadLinks = ROAD_LINKS;                                                                       // V4.3: tramos prolongados
      this.bridges = buildBridges(this.materials, this.col); this.scene.add(this.bridges.group);   // V4
      this.cocoli = buildCocoli(this.materials, this.col); this.scene.add(this.cocoli);                 // V4.2
      this.galerias = buildTunnels(this.materials, this.col); this.scene.add(this.galerias);
      this.detallesCentro = buildCenterDetails(this.materials, this.col); this.scene.add(this.detallesCentro);   // v1.5               // v1.5: accesos PE-3 y PC-4
      this.pacific = buildPacificSector(this.materials); this.scene.add(this.pacific);                  // V5.0: sector Pacífico
      this.parked = parkedLocomotives(this.materials); this.scene.add(this.parked);
      await phase('vegetacion');
      this.vegetation = buildVegetation(this.materials, this.q, this.col); this.scene.add(this.vegetation);
      await phase('navegacion');
      this.player = new Player(this.scene, this.camera, this.col, this.water);
      // v1.6 fases: túnel PE-3 (réplica del Tour 360, GLB incrustado) y puertas metálicas interactivas de los vestíbulos de PE-3 y PC-4
      this.residencia = new ResidenciaGPU(this.renderer.r);
      this.exploracion = new Exploracion(this); await this.exploracion.load();
      this.puertasMundo = [
        this.exploracion.worldDoor(this.scene, this.col, [50.675, 15.6, -38.4], [1, 0], 'PE-3'),      // abre hacia la galería del túnel
        this.exploracion.worldDoor(this.scene, this.col, [-1.5, 15.6, -23.3], [-1, 0], 'PC-4', false, ['Puerta_PE3_letrero']),   // abre hacia el vestíbulo; sin letreros (miran al pasillo; el vestíbulo ya tiene los suyos)
      ];
      if (TUNNELS.find(t => t.id === 'PC-4')?.oculto) this.puertasMundo[1].bloqueada = true;            // v1.6 fase 1: PC-4 oculta (sin «E»)
      this.exploracion.retorno = { pos: [49.85, 15.6, -38.4], yaw: Math.PI / 2 };
      // v1.6: nicho PC-4 (al sur de la galería PC-4) y piezas detalladas del actuador en todas las hojas
      this.nicho = new NichoPC4(this); await this.nicho.load(this.scene, this.col);
      { const [bx, , bz] = NICHO['muñon'];                                                            // muñón de la hoja M1 oeste
        this.gates.usarActuadorDetallado(this.nicho.actuador, it => Math.hypot(it.B[0] - bx, it.B[1] - bz) < 0.3, det => this.nicho.ajustarActuador(det)); }
      this.portalMundo = [51.45, 15.0, -38.96, 52.0, 17.8, -37.84];                                      // tras la puerta de PE-3 -> túnel (réplica)
      this.expoAdapt = 1; this.stepAcc = 0; this.indoorK = 0;
      this.ops.isOccupied = (laneId, setId) => this.state === 'play' && this.camMode !== 'aerial' && this.gates.occupied(laneId, setId, this.player.groundSolid);
      this.orbit = new OrbitCam(this.camera);
      this.cine = new Cinematic(this.camera);
      this.menuCam = new MenuCam(this.camera);
      this.flight = new CameraFlight(this.camera);
      this.free = new FreeCam(this.camera, (x, z) => terrainAt(x, z));                                  // V4.3: cámara libre
      this.terrainH = terrainAt; this.siteBlockedAt = siteBlocked;                                     // V4.3: consultas para pruebas
      this.dev = { waterAt, bodyCellsAt, WATER_GRID, BUILDINGS, ROADS, BODY, terrainAt, cocoliDeck };                 // V5.0: diagnóstico (oculto)
      // V4.3: simulación autónoma (las esclusas funcionan solas desde el primer cuadro); el «tránsito de ejemplo» pasa a
      // ser una solicitud al director y el seguimiento de su buque
      this.director = new MirafloresDirector(this.scene, this.ops, this.water, this.materials); this.director.init();
      this.transit = new TransitFacade(this.director);
      this.cocoliSim = new CocoliSim(this.scene, this.cocoli, this.materials, () => this.director.k); this.cocoliSim.init();   // V4.3
      this.water.extra = (x, z) => cocoliWaterLevel(x, z, this.cocoliSim);                              // V5.0: el jugador flota/rescata en Cocolí
      this.traffic = new Traffic(this.scene, this.materials, this.pacific);                              // V5.0: tráfico vehicular
      this.birds = new Birds(this.scene);                                                                 // V5.0: aves en vuelo
      this.minimap = new Minimap(this, document.getElementById('ui'));                                    // V5.0: minimapa GPS
      document.body.classList.toggle('menos-movimiento', !!settings.reduceMotion);
      this.npcs = new NPCSystem(this.scene, this.col, this);                                                                           // V4.3: visitantes y personal
      this.audio = new Ambience();
      // V4.1: el contexto de audio y sus fuentes se preparan durante la carga (quedan suspendidos hasta el primer gesto,
      // que solo los reanuda): así crear el audio no detiene la transición del menú al juego
      this.audio.start();
      this.vr = new ModoVR(this);                                                                        // VR (inactivo hasta entrar con el visor)
      this.raycaster = new THREE.Raycaster(); this.raycaster.far = 4000;
      this.pickables = [...this.gates.leaves.map(i => i.g), ...this.buildings.selectables, ...this.bridges.selectables, this.cocoli, ...this.parked.children, ...this.water.zones.map(z => z.mesh)];
      await phase('materiales');
      this.applyGraphics(false);
      this.sky.setTime(settings.timeOfDay);
      this.renderer.r.toneMappingExposure = (TIMES[settings.timeOfDay] || TIMES['mañana']).exposure;
      this.enterMenuState(); this.menuCam.update(0);
      // se compilan también los objetos ocultos en este momento (follaje cercano, personaje, etc.), para que no se
      // compilen a mitad de una transición cuando la cámara se acerca a ellos
      const hidden = []; this.scene.traverse(o => { if (!o.visible) { hidden.push(o); o.visible = true; } });
      try { await this.renderer.r.compileAsync(this.scene, this.camera); } catch { this.renderer.r.compile(this.scene, this.camera); }
      for (const o of hidden) o.visible = false;
      try { await this.renderer.r.compileAsync(this.exploracion.scene, this.camera); } catch { this.renderer.r.compile(this.exploracion.scene, this.camera); }   // v1.6
      this.uploadTextures();
      await phase('luz');
      // primeros cuadros reales detrás de la pantalla de carga (el primero compila sombras, reflejos y posproceso y sube la
      // geometría a la GPU): así el menú aparece sin congelarse
      addEventListener('resize', () => this.renderer.resize());
      this.input.onLockChange = locked => { if (!locked && !this.vr?.activo && !this.testMode && this.state === 'play' && this.camMode !== 'aerial' && !this.ui.panelKind && !this.keepUnlocked) this.pause(true); this.keepUnlocked = false; };
      this.renderer.dom.addEventListener('click', () => { this.audio.start(); if (this.state === 'play' && !this.paused && this.camMode !== 'aerial' && !this.input.locked) { this.ui.closePanel(); this.ui.hideInfo(); this.input.lock(); } });
      addEventListener('keydown', e => this.onKey(e));
      document.addEventListener('visibilitychange', () => { if (document.hidden && this.state === 'play' && !this.testMode && !this.vr?.activo) this.pause(true); });
      this.renderer.dom.addEventListener('webglcontextlost', e => { e.preventDefault(); this.ui.toast('Se perdió el contexto gráfico. Recargue la página (F5) para continuar.', 'error', 15000); });
      this.flow = 'MENU_READY';
      this.renderer.r.setAnimationLoop(() => this.frame());
      this.warmFrames = [];
      for (let i = 0; i < 3; i++) { const tf = performance.now(); await nextFrame(); this.warmFrames.push(Math.round(performance.now() - tf)); }
      await phase('experiencia');
      await Promise.all([...document.querySelectorAll('#menu img')].map(i => i.decode().catch(() => { })));
      await nextFrame();
      this.loadTimes.push([label, Math.round(performance.now() - tPrev)]);
      this.loadTotal = Math.round(performance.now() - t0);
      console.info('Carga: ' + this.loadTotal + ' ms · ' + this.loadTimes.map(([l, ms]) => l + ' ' + ms + ' ms').join(' · ') + ' · primeros cuadros ' + this.warmFrames.join('/') + ' ms');
    } catch (e) {
      console.error(e);
      this.flow = 'ERROR';
      this.ui.loader.error('Error al cargar: ' + (e.message || e) + '. Pruebe con Microsoft Edge o Google Chrome actualizados y pulse Reintentar.');
      return;
    }
    window.__mira = this;    // acceso para las pruebas automáticas
    await this.ui.loader.complete();
    await this.introMenu();
  }

  // Transición carga → menú: la interfaz de carga se desvanece, el fondo se abre hacia la escena en vivo (con una subida
  // de exposición) y el menú aparece de forma progresiva sobre el escenario.
  async introMenu() {
    this.flow = 'MENU_INTRO';
    this.expoRamp = { t: 0, T: 2.2, from: 0.55 };
    const rev = this.ui.loader.reveal();
    await sleep(1150);
    this.ui.menu.show(true);
    this.flow = 'MAIN_MENU';
    this.ready = true;
    await rev;
  }

  // Sube a la GPU todas las texturas de la escena durante la carga (evita tirones al revelar el menú o al volar)
  uploadTextures() {
    const seen = new Set();
    this.scene.traverse(o => {
      const mats = o.material ? (Array.isArray(o.material) ? o.material : [o.material]) : [];
      for (const m of mats) for (const k in m) { const t = m[k]; if (t && t.isTexture && !seen.has(t)) { seen.add(t); if (this.residencia?.excluida(t)) continue; try { this.renderer.r.initTexture(t); } catch { } } }   // v1.6: no sube lo que va bajo demanda
    });
    return seen.size;
  }

  // ---------------------------------------------------------------- modos
  // Estado del menú (cámara del menú, escena y simulación vivas) sin tocar todavía su interfaz
  enterMenuState() {
    this.cine.stop(); if (this.transit.active) this.transit.stop();
    this.state = 'menu'; this.paused = false; this.input.unlock();
    this.ui.showPause(false); this.ui.showHud(false); this.ui.closePanel(); this.ui.hideInfo(); this.ui.caption(null);
    this.player.setMode('fp'); this.player.character.group.visible = false;
    this.orbit.follow = null; this.orbit.auto = 0;
  }
  // Regreso al menú desde el juego (menú de pausa): la cámara vuela de vuelta al encuadre del menú y éste reaparece
  toMenu() {
    if (this.flow === 'TRANSITION_TO_GAME' || this.flow === 'TRANSITION_TO_MENU' || this.state === 'menu') return;
    this.enterMenuState();
    this.state = 'transicion'; this.flow = 'TRANSITION_TO_MENU';
    const { p, l } = this.menuCam.poseAt(this.menuCam.t);
    this.flight.start(p, lookQuat(p, l), { onDone: () => { this.state = 'menu'; this.flow = 'MAIN_MENU'; this.ui.menu.show(true); } });
  }
  // Salida del menú hacia un modo: la interfaz se desvanece, la misma cámara viaja hasta la pose inicial del modo y
  // sólo entonces se activan el modo, los controles y su interfaz. Se ignoran pulsaciones repetidas.
  async leaveMenu(a) {
    if (this.flow !== 'MAIN_MENU' || this.state !== 'menu') return;
    this.flow = 'TRANSITION_TO_GAME';
    this.ui.closePanel(); this.ui.hideInfo();
    await this.ui.menu.hide(true);
    const cam = this.camera, look = cam.position.clone().add(cam.getWorldDirection(new THREE.Vector3()).multiplyScalar(500));
    if (settings.reduceMotion) {                                                                        // V5.0: reducir movimiento
      await this.ui.flash?.(true);
      if (a === 'tour') { this.enterPlay(); this.endTour(); }
      else if (a === 'aerial') this.startAerial(); else if (a === 'free' || a === 'explore') this.startFree(); else { const to = this.orbitPose(new THREE.Vector3(0, 12, 200), 700, 0.5, 0.6, () => { this.enterPlay(); this.setCam('aerial'); this.keepUnlocked = true; this.ui.openPanel('transito'); }); this.camera.position.copy(to.pos); this.camera.quaternion.copy(to.quat); to.enter(); }
      this.flow = 'PLAYING'; this.audio.start(); this.ui.flash?.(false); return;
    }
    if (a === 'tour') {
      // la cámara del menú es el primer punto del recorrido: desciende sin corte hasta las compuertas inferiores
      this.startTour({ from: { pos: cam.position.toArray(), look: look.toArray() } });
      this.flow = 'PLAYING'; setTimeout(() => this.audio.start(), 7300); return;
    }
    if (a === 'refviews') {
      this.syncOrbitToCamera(); this.enterPlay(); this.setCam('aerial'); this.syncOrbitToCamera();
      this.flow = 'PLAYING'; this.keepUnlocked = true; this.ui.openPanel('vistas'); this.audio.start(); return;
    }
    const to = a === 'free' ? this.freeStartPose()
      : a === 'aerial' ? this.orbitPose(new THREE.Vector3(0, 12, 0), 820, 0.5, 0.62, () => this.startAerial())
        : this.orbitPose(new THREE.Vector3(0, 12, 200), 700, 0.5, 0.6, () => { this.enterPlay(); this.setCam('aerial'); this.keepUnlocked = true; this.ui.openPanel('transito'); });
    this.state = 'transicion';
    this.flight.start(to.pos, to.quat, { onDone: () => { this.flow = 'PLAYING'; to.enter(); this.audio.start(); } });
  }
  // Pose de la órbita aérea (misma fórmula que OrbitCam) y entrada al modo con la órbita ya en esa pose (sin saltos)
  orbitPose(target, dist, yaw, pitch, enter) {
    const pos = new THREE.Vector3(target.x + Math.sin(yaw) * Math.cos(pitch) * dist, target.y + Math.sin(pitch) * dist, target.z + Math.cos(yaw) * Math.cos(pitch) * dist);
    return { pos, quat: lookQuat(pos, target), enter: () => { this.orbit.follow = null; this.orbit.set(target, dist, yaw, pitch, true); enter(); this.orbit.set(target, dist, yaw, pitch, true); } };
  }
  // Pose de la cámara de tercera persona en el punto de inicio de la exploración libre
  freeStartPose() {
    const cam = this.camera, p0 = cam.position.clone(), q0 = cam.quaternion.clone();
    this.player.spawn(new THREE.Vector3(52, TOP.upper, -40), Math.PI / 2, -0.08);
    this.player.setMode('tp'); this.player.character.group.visible = true;
    this.player.update(0, this.input, false);
    const pos = cam.position.clone(), quat = cam.quaternion.clone();
    cam.position.copy(p0); cam.quaternion.copy(q0);
    return { pos, quat, enter: () => this.startFree() };
  }
  // Ajusta la órbita a la cámara actual (para pasar a vista aérea sin mover la imagen)
  syncOrbitToCamera() {
    const cam = this.camera, dir = cam.getWorldDirection(new THREE.Vector3());
    let d = 600; if (dir.y < -0.05) d = Math.min(3000, Math.max(80, (cam.position.y - 12) / -dir.y));
    const target = cam.position.clone().addScaledVector(dir, d);
    const off = cam.position.clone().sub(target);
    this.orbit.follow = null;
    this.orbit.set(target, d, Math.atan2(off.x, off.z), Math.asin(THREE.MathUtils.clamp(off.y / d, -1, 1)), true);
  }
  enterPlay() { this.state = 'play'; this.paused = false; this.ui.showMenu(false); this.ui.showPause(false); this.ui.showHud(!this.hudHidden); this.orbit.auto = 0; }   // V4.1: el audio lo inicia action() o el final de la transición

  startFree() {
    this.cine.stop(); this.enterPlay();
    this.player.spawn(new THREE.Vector3(52, TOP.upper, -40), Math.PI / 2, -0.08);
    this.setCam('tp');
    this.ui.toast('Exploración libre · WASD para moverse, ratón para mirar, C cambia de cámara, E interactúa', 'info', 6000);
  }
  startAerial() {
    this.cine.stop(); this.enterPlay();
    this.setCam('aerial');
    this.orbit.set(new THREE.Vector3(0, 12, 0), 820, 0.5, 0.62);
    this.ui.toast('Vista aérea · arrastre para girar, clic derecho para desplazar, rueda para acercar. Clic sobre un elemento para ver su ficha.', 'info', 6500);
  }
  startTour({ from = null } = {}) {
    this.enterPlay(); this.state = 'tour'; this.ui.showHud(false); this.input.unlock();
    this.ui.toast('Recorrido guiado · pulse Esc para saltarlo', 'info', 4000);
    // V4.1: desde el menú, la pose actual de la cámara sustituye al primer punto (vista general) y la cámara baja sin
    // corte hasta el segundo, conservando el rótulo de la vista general
    const keys = from ? [{ pos: from.pos, look: from.look, dur: 7, caption: TOUR[0].caption }, ...TOUR.slice(1)] : TOUR;
    this.cine.play(keys, { onEnd: () => this.endTour() });
  }
  endTour() {
    this.state = 'play'; this.ui.caption(null); this.ui.showHud(!this.hudHidden);
    const el = this.buildings.group.userData.elevator;
    this.player.spawn(el.top.clone(), Math.PI / 2, -0.12);
    this.setCam('fp');
    this.ui.toast('Está en el mirador del Centro de Visitantes. Haga clic para mirar con el ratón. E junto a la torre para bajar.', 'info', 7000);
  }

  setCam(mode) {
    const prev = this.camMode; this.camMode = mode;
    if (prev !== mode && this.state === 'play') this.ui.flash?.();                                       // V5.0: fundido breve entre cámaras
    if (mode === 'aerial') {
      this.input.unlock(); this.player.setMode('tp'); this.player.character.group.visible = this.state === 'play';
      if (prev !== 'aerial') this.orbit.set(this.player.pos.clone().add(new THREE.Vector3(0, 2, 0)), 140, this.player.yaw, 0.55);
      this.ui.setMode('Vista aérea', 'Arrastrar: girar · Clic der.: desplazar · Rueda: acercar · WASD: mover · Clic: seleccionar');
    } else if (mode === 'free') {
      this.free.start(); this.player.setMode('tp'); this.player.character.group.visible = true;
      this.ui.setMode('Cámara libre', 'Inspección: WASD mover · Ratón mirar · Espacio/Ctrl subir/bajar · Shift rápido · F volver al personaje');
      if (this.state === 'play' && !this.paused && !this.ui.panelKind) this.input.lock();
    } else {
      this.player.setMode(mode);
      this.ui.setMode(mode === 'fp' ? 'Primera persona' : 'Tercera persona', 'WASD moverse · Shift correr · Espacio saltar · F cámara libre · R punto seguro · C cámara · E interactuar · G compuertas');
      if (this.state === 'play' && !this.paused && !this.ui.panelKind) this.input.lock();
    }
  }

  pause(v) {
    if (this.state !== 'play') return;
    this.paused = v; this.ui.showPause(v);
    if (v) { this.input.unlock(); this.ui.closePanel(); } else { this.ui.showPause(false); if (this.camMode !== 'aerial') this.input.lock(); }
  }

  // ---------------------------------------------------------------- acciones de la interfaz
  action(a, d) {
    // V4.1: al salir del menú el audio se reanuda al terminar la transición (reanudarlo en el mismo clic detenía la imagen
    // hasta ~280 ms en algunos equipos); el navegador lo permite porque el usuario ya interactuó con la página
    if (!(this.state === 'menu' && ['tour', 'free', 'aerial', 'transit', 'refviews'].includes(a))) this.audio.start();
    const panelOpen = kind => { this.keepUnlocked = true; this.input.unlock(); this.ui.openPanel(kind); };
    if (this.state === 'menu' || this.flow === 'TRANSITION_TO_GAME' || this.flow === 'TRANSITION_TO_MENU' || this.flow === 'MENU_INTRO') {
      if (['tour', 'free', 'aerial', 'transit', 'refviews'].includes(a)) { this.leaveMenu(a); return; }
      if (this.flow !== 'MAIN_MENU' && ['graphics', 'controls', 'exit'].includes(a)) return;
    }
    switch (a) {
      case 'tour': this.startTour(); break;
      case 'free': this.startFree(); break;
      case 'aerial': this.startAerial(); break;
      case 'transit': if (this.state === 'menu') { this.enterPlay(); this.setCam('aerial'); this.orbit.set(new THREE.Vector3(0, 12, 200), 700, 0.5, 0.6); } this.ui.showPause(false); this.paused = false; panelOpen('transito'); break;
      case 'graphics': panelOpen('graficos'); break;
      case 'refviews': if (this.state === 'menu') { this.enterPlay(); this.setCam('aerial'); } this.ui.showPause(false); this.paused = false; panelOpen('vistas'); break;
      case 'refview': {
        const v = REF_VIEWS[+d.k]; this.ui.closePanel();
        if (this.state === 'menu') this.enterPlay();
        this.paused = false; this.ui.showPause(false);
        if (this.camMode !== 'aerial') this.setCam('aerial');
        const [px, py, pz] = v.pos, [lx, ly, lz] = v.look, dx = px - lx, dy = py - ly, dz = pz - lz, dd = Math.hypot(dx, dy, dz);
        this.orbit.follow = null; this.orbit.auto = 0;
        this.orbit.set(new THREE.Vector3(lx, ly, lz), dd, Math.atan2(dx, dz), Math.asin(dy / dd));
        this.ui.toast(v.name + ' · referencia: ' + v.ref, 'info', 6500); break;
      }
      case 'controls': panelOpen('controles'); break;
      case 'gates': if (this.state === 'menu') return; this.ui.showPause(false); this.paused = false; panelOpen('compuertas'); break;
      case 'exit':
        window.close();
        setTimeout(() => this.ui.toast('Para salir, cierre esta ventana (Alt+F4).', 'info', 5000), 300); break;
      case 'resume': this.pause(false); break;
      case 'pause': this.pause(true); break;
      case 'cam-fp': case 'cam-tp': case 'cam-aerial':
        if (this.state === 'menu') this.enterPlay();
        this.paused = false; this.ui.showPause(false); this.setCam(a.slice(4)); break;
      case 'tomenu': this.toMenu(); break;
      case 'close-ficha': this.ui.hideInfo(); break;
      case 'close-panel': this.ui.closePanel(); if (this.state === 'menu') break; break;
      case 'preset': settings.preset = d.p; settings.custom = {}; save(); this.applyGraphics(true); this.ui.renderGraphics(); this.ui.toast('Calidad: ' + PRESETS[d.p].label + '. La densidad de vegetación se aplica al reiniciar.', 'info'); break;
      case 'apply-graphics': {
        const g = this.ui.readGraphics(), base = PRESETS[settings.preset];
        Object.assign(settings, { minimap: g.minimap, mapSize: g.mapSize, mapHeadingUp: g.mapHeadingUp, reduceMotion: g.reduceMotion }); this.minimap?.apply(); document.body.classList.toggle('menos-movimiento', !!g.reduceMotion);   // V5.0
        settings.custom = {};
        for (const k of ['resolution', 'shadows', 'reflections', 'post', 'bloom', 'treeDensity']) if (g[k] !== base[k]) settings.custom[k] = g[k];
        settings.timeOfDay = g.time; settings.fov = g.fov; settings.showFps = g.showFps; settings.volume = g.volume; settings.vol = g.vol; save();
        this.applyGraphics(true); this.ui.toast('Configuración aplicada.', 'info', 2500); break;
      }
      case 'reload': save(); location.reload(); break;
      case 'fullscreen': if (document.fullscreenElement) document.exitFullscreen(); else document.documentElement.requestFullscreen?.().catch(() => { }); setTimeout(() => this.ui.renderGraphics(), 300); break;
      case 'rebind': { const btn = document.querySelector(`[data-a="rebind"][data-k="${d.k}"]`); this.ui.rebind(btn, d.k); break; }
      case 'reset-keys': resetKeys(); this.ui.renderControls(); break;
      case 'gate-toggle': this.ops.toggle(d.lane, d.set); break;
      case 'gate-eq': this.ops.equalize(d.lane, d.set); break;
      case 'gate-look': {
        const lane = LANES.find(l => l.id === d.lane), set = GATE_SETS.find(s => s.id === d.set);
        if (this.camMode !== 'aerial') this.setCam('aerial');
        this.orbit.follow = null;
        this.orbit.set(new THREE.Vector3(lane.x, set.leafTop - 4, set.pairs[0] - 8), 95, lane.x < 0 ? -0.9 : 0.9, 0.62);
        break;
      }
      case 'ops-reset': for (const l of LANES) this.director.setManual(l.id, false); this.ui.toast('Operación automática restablecida en ambas vías.', 'info', 3000); if (this.ui.panelKind === 'compuertas') this.ui.renderGates(); break;
      case 'lane-manual': {
        const ln = this.director.lanes[d.lane];
        if (ln.mode === 'auto') { const r = this.director.setManual(d.lane, true); this.ui.toast(r === 'pendiente' ? `Hay un tránsito en curso en la ${ln.lane.name}: el control manual se concederá al terminar. La otra vía sigue en automático.` : `Control manual de la ${ln.lane.name}. La otra vía y Cocolí siguen funcionando solas.`, 'info', 6000); }
        else { this.director.setManual(d.lane, false); this.ui.toast(`La ${ln.lane.name} vuelve a la operación automática: primero se prepara la vía.`, 'info', 5000); }
        this.ui.renderGates(); break;
      }
      case 'transit-start': {
        const t = this.ui.readTransit(); this.ui.closePanel();
        this.transit.start(t.lane, t.dir);
        if (t.cam === 'follow') { this.setCam('aerial'); this.followShip(); }
        this.ui.toast('Tránsito de ejemplo iniciado. Puede observarlo desde cualquier cámara.', 'info', 4500); break;
      }
      case 'transit-pause': this.transit.setPaused(!this.transit.paused); break;
      case 'transit-restart': this.transit.restart(); break;
      case 'transit-stop': this.transit.stop(); this.orbit.follow = null; this.ui.toast('Se dejó de seguir el tránsito. La operación automática de las esclusas continúa.', 'info'); break;
      case 'transit-follow': if (this.camMode !== 'aerial') this.setCam('aerial'); this.followShip(); break;
      case 'elevator': this.useElevator(); break;
      case 'vr': this.vr?.entrar(); break;                                                                  // VR: entrar con el visor
    }
  }

  followShip() {
    if (!this.transit.ship) return;
    this.orbit.follow = () => { const p = this.transit.shipPosition(); return p ? new THREE.Vector3(p.x, p.y + 25, p.z) : this.orbit.goal; };
    this.orbit.goalDist = 330; this.orbit.goalPitch = 0.42;
  }

  applyGraphics(live) {
    const q = quality(); q.preset = settings.preset;
    this.q = q;
    this.renderer.apply(q, this.scene, this.camera, this.sky?.sun);
    if (this.exploracion?.inside) this.renderer.setScene(this.exploracion.scene);                     // v1.6
    this.camera.fov = settings.fov; this.camera.updateProjectionMatrix();
    // V5.0: neblina más ligera (capturas 07/08: ocultaba el paisaje); además se aclara con la altura de la cámara (ver loop)
    this.fogBase = 0.00017 / (q.viewDistance || 1);
    if (this.scene.fog) this.scene.fog.density = this.fogBase;
    this.audio?.setVolume();
    if (live && this.sky) {
      if (this.sky.timeKey !== settings.timeOfDay) { this.sky.setTime(settings.timeOfDay); this.renderer.r.toneMappingExposure = TIMES[settings.timeOfDay].exposure; }
    }
    const night = ['amanecer', 'atardecer'].includes(settings.timeOfDay);
    this.materials.lampGlow.emissiveIntensity = night ? 3 : 0;
  }

  useElevator() {
    const el = this.buildings.group.userData.elevator, p = this.player.pos;
    const up = p.distanceTo(el.ground) < p.distanceTo(el.top);
    this.player.spawn((up ? el.top : el.ground).clone(), up ? Math.PI / 2 : this.player.yaw, -0.05);
    this.ui.toast(up ? 'Mirador superior del Centro de Visitantes' : 'Planta baja del Centro de Visitantes', 'info', 2500);
  }

  onKey(e) {
    if (this.input.captureNext) return;
    if (this.state === 'menu' && this.flow === 'MAIN_MENU' && !this.ui.panelKind) {
      const c = e.code;
      if (c === 'ArrowUp' || c === 'KeyW') { e.preventDefault(); this.ui.menu.move(-1); return; }
      if (c === 'ArrowDown' || c === 'KeyS') { e.preventDefault(); this.ui.menu.move(1); return; }
      if (c === 'Enter' || c === 'NumpadEnter' || c === 'Space') { e.preventDefault(); this.ui.menu.activate(); return; }
    }
    if (e.code === 'Escape') {
      if (this.minimap?.big) { this.minimap.toggleBig(false); return; }                                 // V5.0
      if (this.state === 'tour') { this.cine.stop(true); return; }
      if (this.ui.panelKind) { this.ui.closePanel(); return; }
      if (this.state === 'play' && (this.camMode === 'aerial' || !this.input.locked)) { this.pause(!this.paused); return; }
      return;
    }
    if (DEV && e.code === 'F9') { this.action('refviews', {}); return; }      // V4.3: solo desarrollo
    if (this.state !== 'play' || this.paused) return;
    const k = settings.keys;
    if (e.repeat && e.code === k.interact) return;                                                     // v1.6: mantener E no repite la acción
    if (e.code === k.fly) { if (this.camMode === 'free') this.setCam(this.prevCam || 'fp'); else { if (this.camMode !== 'aerial') this.prevCam = this.camMode; this.setCam('free'); } }   // V4.3: cámara libre (no mueve al personaje)
    else if (e.code === k.view) { if (this.camMode === 'aerial' || this.camMode === 'free') this.setCam('fp'); else this.setCam(this.camMode === 'fp' ? 'tp' : 'fp'); }
    else if (e.code === k.aerial) { this.setCam(this.camMode === 'aerial' ? 'fp' : 'aerial'); }
    else if (e.code === k.gates) { if (this.ui.panelKind === 'compuertas') { this.ui.closePanel(); if (this.camMode !== 'aerial') this.input.lock(); } else this.action('gates', {}); }
    else if (e.code === k.hud) { this.hudHidden = !this.hudHidden; this.ui.showHud(!this.hudHidden); }
    else if (e.code === k.map) { this.minimap?.toggleBig(); if (!this.minimap?.big && this.camMode !== 'aerial') this.input.lock(); }   // V5.0
    else if (e.code === k.mapNorth) this.minimap?.cmd('north');
    else if (e.code === k.mapIn || e.code === 'NumpadAdd') this.minimap?.cmd('in');
    else if (e.code === k.mapOut || e.code === 'NumpadSubtract') this.minimap?.cmd('out');
    else if (e.code === k.interact) this.interact();
  }

  // ---------------------------------------------------------------- interacción
  pick(ndcX, ndcY, maxDist) {
    this.raycaster.setFromCamera({ x: ndcX, y: ndcY }, this.camera);
    this.raycaster.far = maxDist;
    const hits = this.raycaster.intersectObjects(this.pickables, true);
    for (const h of hits) {
      let o = h.object;
      while (o && !o.userData.kind && !o.userData.info && !o.name.startsWith('agua:')) o = o.parent;
      if (o) return { obj: o, point: h.point, dist: h.distance };
    }
    return null;
  }
  describePick(p) {
    if (!p) return null;
    const o = p.obj;
    let g = o; while (g && g.userData.kind !== 'gate' && g.parent) g = g.parent;
    if (g && g.userData.kind === 'gate') { const s = GATE_SETS.find(x => x.id === g.userData.setId), l = LANES.find(x => x.id === g.userData.laneId); return { type: 'gate', laneId: l.id, setId: s.id, label: `${s.name} · ${l.name}` }; }
    if (o.name.startsWith('agua:')) { const [, lane, zone] = o.name.split(':'); const l = LANES.find(x => x.id === lane); return { type: 'water', label: `${ZONE_NAME[zone][0].toUpperCase() + ZONE_NAME[zone].slice(1)} · ${l.name}`, lane, zone }; }
    if (o.userData.info) return { type: 'info', label: o.userData.info.title, info: o.userData.info };
    return null;
  }
  interact() {
    if (this.doorTarget) { const msg = this.doorTarget.alternar(this.player.pos, this.time); if (msg) this.ui.toast(msg, 'warn', 2200); return; }   // v1.6: puertas
    const el = this.buildings.group.userData.elevator;
    if (this.player.pos.distanceTo(el.ground) < 5 || this.player.pos.distanceTo(el.top) < 6) { this.useElevator(); return; }
    const d = this.hover; if (!d) return;
    this.openFicha(d);
  }
  openFicha(d) {
    if (this.camMode !== 'aerial') { this.keepUnlocked = true; this.input.unlock(); }
    if (d.type === 'gate') this.ui.showGateInfo(d.laneId, d.setId);
    else if (d.type === 'water') {
      const lvl = this.ops.level(d.lane, d.zone);
      this.ui.showInfo(d.label, `Cámara de 33,5 m de ancho y 304,8 m útiles (1000 × 110 pies).\nNivel actual del agua: ${lvl.toFixed(2).replace('.', ',')} m sobre el nivel medio del mar.`, [{ a: 'gates', label: 'Panel de compuertas', cls: 'primario' }]);
    } else this.ui.showInfo(d.info.title, d.info.text);
  }

  // ---------------------------------------------------------------- bucle
  frame() {
    // V3: tiempo real del cuadro (hasta 0,25 s). La simulación (compuertas, agua, tránsito y locomotoras) avanza en pasos
    // fijos de 1/60 s, de modo que su velocidad no depende de los FPS; cámaras y personaje usan pasos de hasta 0,1 s.
    const raw = Math.min(0.25, this.clock.getDelta());
    const dt = Math.min(0.1, raw);
    this.time += raw;
    const playing = this.state === 'play' && !this.paused;
    // simulación
    if (this.state !== 'loading' && !(this.state === 'play' && this.paused)) {
      this.simAcc = (this.simAcc || 0) + raw * (this.simSpeed || 1);
      let n = 0;
      while (this.simAcc >= SIM_DT && n < 30) { this.ops.update(SIM_DT); this.transit.update(SIM_DT); this.cocoliSim.update(SIM_DT); this.simAcc -= SIM_DT; n++; }
      if (n === 30) this.simAcc = 0;
      this.simSteps = (this.simSteps || 0) + n;
    }
    this.water.update(raw, this.time);
    const inside = !!this.exploracion?.inside;                                                         // v1.6
    if (inside && this.state !== 'play') this.exploracion.forceExit();                                // menú o recorrido: de vuelta al mundo
    this.npcs.update(dt, this.camera.position, this.state === 'play' && this.camMode !== 'aerial' && !inside ? this.player : null);   // V4.3
    this.traffic?.update(dt, this.state === 'play' && this.camMode !== 'aerial' && !inside ? this.player : null, this.camera.position);   // V5.0
    // v1.6: puertas, entorno de exploración y esclusa de PE-3
    for (const pu of this.puertasMundo || []) pu.update(dt);
    this.exploracion?.update(dt);
    this.exploracion?.gestionarGPU(); this.nicho?.gestionarGPU(this.camera.position); this.residencia?.update();   // v1.6: GPU bajo demanda
    if (playing && !inside && this.camMode !== 'aerial' && this.camMode !== 'free' && this.portalMundo) {
      const P = this.player.pos, [x0, y0, z0, x1, y1, z1] = this.portalMundo;
      if (P.x > x0 && P.x < x1 && P.y > y0 && P.y < y1 && P.z > z0 && P.z < z1) this.exploracion.enter();
    }
    this.birds?.update(dt);
    { WIND.uWindTime.value += dt; const tw = WIND.uWindTime.value; WIND.uWindAmp.value = 0.7 + 0.45 * (0.5 + 0.5 * Math.sin(tw * 0.071)) * (0.6 + 0.4 * Math.sin(tw * 0.29 + 1.3)); }   // V5.0: viento con ráfagas
    this.vegetation.userData.lod?.update(this.camera.position, this.time);      // V4.3: detalle de árboles según la cámara
    // cámara
    let focus = this.player.pos, height = 20;
    if (this.vr?.activo) { const r = this.vr.update(dt, playing); focus = r.focus; height = r.height; }          // VR: cabeza, rig y controles
    else if (this.state === 'menu') { this.menuCam.update(dt); focus = this.camera.position.clone().add(this.camera.getWorldDirection(new THREE.Vector3()).multiplyScalar(400)); height = this.camera.position.y; }
    else if (this.state === 'transicion') { this.flight.update(dt); focus = this.camera.position.clone().add(this.camera.getWorldDirection(new THREE.Vector3()).multiplyScalar(120)); height = this.camera.position.y; }
    else if (this.state === 'tour') { this.cine.update(dt); focus = this.camera.position.clone().add(this.camera.getWorldDirection(new THREE.Vector3()).multiplyScalar(80)); height = this.camera.position.y; }
    else if (this.camMode === 'aerial') {
      this.player.update(dt, this.input, false); this.player.character.group.visible = true;
      this.orbit.update(dt, this.input, playing && !this.ui.panelKind);
      focus = this.orbit.target; height = this.camera.position.y - focus.y + 20;
      for (const [x, y] of this.input.takeClicks()) {
        if (!playing || this.ui.panelKind) continue;
        const p = this.pick(x / innerWidth * 2 - 1, -(y / innerHeight) * 2 + 1, 6000), d = this.describePick(p);
        if (d) this.openFicha(d);
      }
    } else if (this.camMode === 'free') {
      this.player.update(dt, this.input, false, false);
      this.free.update(dt, this.input, playing && this.input.locked && !this.ui.panelKind);
      focus = this.camera.position; height = Math.max(20, this.camera.position.y - terrainAt(this.camera.position.x, this.camera.position.z) + 20);
      this.input.takeClicks();
    } else {
      this.player.update(dt, this.input, playing && this.input.locked);
      focus = this.player.pos; height = 20;
      this.input.takeClicks();
      this.pickTimer -= dt;
      if (this.pickTimer <= 0 && playing) {
        this.pickTimer = 0.12;
        const el = this.buildings.group.userData.elevator;
        const cd = this.camera.getWorldDirection(this._cd || (this._cd = new THREE.Vector3()));
        this.doorTarget = (this.exploracion?.inside ? this.exploracion.puertas : this.puertasMundo || []).find(pu => !pu.bloqueada && pu.alcance(this.player.pos, this.camera.position, cd)) || null;
        if (this.doorTarget) this.ui.prompt(this.input.locked || this.testMode ? `<kbd>E</kbd>${this.doorTarget.rotulo()}` : null);
        else if (this.exploracion?.inside) this.ui.prompt(null);
        else if (this.player.pos.distanceTo(el.ground) < 5) this.ui.prompt('<kbd>E</kbd>Subir al mirador del Centro de Visitantes');
        else if (this.player.pos.distanceTo(el.top) < 6) this.ui.prompt('<kbd>E</kbd>Bajar a la planta baja');
        else {
          this.hover = this.describePick(this.pick(0, 0, 90));
          this.ui.prompt(this.hover && this.input.locked ? `<kbd>E</kbd>${this.hover.label}` : null);
        }
      }
    }
    if (!playing) { this.ui.prompt(null); this.doorTarget = null; }
    if (this.camMode === 'aerial' || this.camMode === 'free') this.doorTarget = null;
    // v1.6 · recintos cerrados: exposición que se adapta poco a poco (exterior brillante -> interior), pasos y reverberación
    {
      const P = this.player.pos, fpv = this.camMode === 'fp' || this.camMode === 'tp';
      const roof = fpv && !inside ? this.col.ceiling(P.x, P.z, P.y + 1.0) < P.y + 7 : false;
      this.indoorK += ((inside || roof ? 1 : 0) - this.indoorK) * (1 - Math.exp(-dt / 0.6));
      // bajo techo en el mundo (galerías y vestíbulos de la 1.5): misma exposición que la 1.5 (1,0), con la que se calibraron
      // sus materiales; el nicho PC-4 y el entorno de exploración (mapas de luz horneados) adaptan hacia 1,3
      const target = inside ? this.exploracion.exposicion : (this.nicho?.dentro(P) ? this.nicho.exposicion : 1.0);
      this.expoAdapt += (target - this.expoAdapt) * (1 - Math.exp(-raw / 0.9));
      this.audio?.setCerrado?.(inside ? 1 : this.indoorK);
      if (playing && fpv && this.player.onGround && (inside || this.indoorK > 0.5)) {
        const sp = Math.hypot(this.player.vel.x, this.player.vel.z);
        if (sp > 0.6) {
          this.stepAcc += sp * dt;
          if (this.stepAcc > (sp > 4 ? 0.95 : 0.72)) {
            this.stepAcc = 0;
            const metal = inside ? this.exploracion.sobreMetal(P) : /rejilla|metal|pasarela|rampita/.test(this.player.groundSolid?.tag || '');
            this.audio?.paso(metal ? 'metal' : 'concreto', P.x, P.y + 1.5, P.z, sp > 4, true);
          }
        } else this.stepAcc = Math.min(this.stepAcc, 0.4);
      }
    }
    this.ui.clickHint(playing && this.camMode !== 'aerial' && !this.input.locked && !this.ui.panelKind && !this.testMode && document.getElementById('ficha').classList.contains('oculto'));
    const shadowsOn = this.q.shadows !== 'off';
    this.sky.animateClouds = this.q.reflections === 'completos';
    this.sky.update(this.sky.animateClouds ? dt : 0, focus, Math.max(20, height), shadowsOn);
    if (this.scene.fog && this.fogBase) { const alt = Math.max(0, this.camera.position.y - 60); this.scene.fog.density = this.fogBase / (1 + alt / 450); }   // V5.0: vista aérea más nítida
    // audio
    let moving = 0, flowing = 0;
    for (const ln of Object.values(this.ops.lanes)) { for (const s of Object.values(ln.sets)) if (s.t !== s.target) moving = 1; if (ln.flow) flowing = 1; }
    this.audio.update(dt, this);                       // V4.3: mezclador 3D por eventos
    {
      let ramp = 1;
      if (this.expoRamp) {             // V4.1: subida de exposición al revelar el escenario detrás de la carga
        const r = this.expoRamp; r.t += raw; const u = Math.min(1, r.t / r.T), e = u * u * (3 - 2 * u);
        ramp = r.from + (1 - r.from) * e;
        if (u >= 1) this.expoRamp = null;
      }
      this.renderer.r.toneMappingExposure = (TIMES[settings.timeOfDay] || TIMES['mañana']).exposure * ramp * (this.expoAdapt || 1);   // v1.6: × adaptación
    }
    this.renderer.render();
    this.vr?.despuesDeRender();                                                                         // VR: la cámara lógica toma la pose del visor
    // HUD
    this.fpsAcc += dt; this.fpsN++;
    if (this.fpsAcc > 0.5) { this.fpsNow = Math.round(this.fpsN / this.fpsAcc); this.ui.fps(this.fpsNow); this.fpsAcc = 0; this.fpsN = 0; }
    const dir = this.camera.getWorldDirection(new THREE.Vector3());
    const heading = Math.atan2(dir.x, -dir.z) * 180 / Math.PI + GEO.axisBearingDeg; // rumbo respecto al norte real
    this.ui.compass(-heading);
    this.minimap?.update(dt);                                                                          // V5.0
    this.input.endFrame();
  }
}

const app = new App();
app.boot();
