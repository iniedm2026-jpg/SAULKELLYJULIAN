// VR · Realidad virtual inmersiva con WebXR para visores Meta Quest (y otros visores WebXR con controles).
//
// Principios:
//  - La cabeza la mueve SOLO el visor (seis grados de libertad). La locomoción artificial mueve y gira un «rig» (grupo
//    padre de la cámara XR); nunca se fuerza la orientación ni la inclinación de la vista.
//  - La cámara del juego (app.camera) queda como «cámara lógica»: tras cada cuadro copia la pose real de la cabeza en
//    coordenadas del mundo. Así el audio espacial, las puertas, el minimapa, la vegetación y la simulación siguen igual.
//  - El cuerpo (cilindro de colisión del jugador) sigue a la cabeza: caminar en la habitación mueve al personaje con las
//    mismas colisiones; si una pared lo impide, la vista se queda del lado correcto.
//  - Todo se maneja con los controles: gatillo (seleccionar e interactuar), grip (agarrar la manija de una puerta),
//    X/A (menú en la mano), B/Y (atrás) y los joysticks (caminar, girar y paso lateral).
import * as THREE from 'three';
import { settings, save } from '../core/settings.js';
import { LANES, GATE_SETS, TOP } from '../core/config.js';
import { TOUR } from '../player/cameras.js';
import { Panel, COLOR } from './panel.js';
import { detectarVisor, perfilXR } from './dispositivo.js';

const B = { gatillo: 0, grip: 1, stick: 3, inferior: 4, superior: 5 };   // gamepad «xr-standard»: 4 = A/X, 5 = B/Y
const DEG = Math.PI / 180, EJE_Y = new THREE.Vector3(0, 1, 0);
const MANOS = ['left', 'right'];
const VISTAS_AEREAS = [
  { pos: [330, 235, -640], look: [-40, 6, 190], caption: 'Vista aérea desde el noreste: esclusas, Centro de Visitantes y lago Miraflores' },
  { pos: [420, 420, 1650], look: [0, 10, 100], caption: 'Las esclusas desde el sur: dos niveles y dos vías paralelas' },
  { pos: [150, 120, 560], look: [0, 5, 250], caption: 'Compuertas inferiores: las más altas del Canal (~25 m) por la marea del Pacífico' },
  { pos: [-900, 520, -300], look: [0, 0, 60], caption: 'Vista general del complejo desde el oeste' },
];

export class ModoVR {
  constructor(app) {
    this.app = app; this.r = app.renderer.r; this.xr = this.r.xr;
    this.activo = false; this.soportado = false; this.sesion = null;
    this.visor = detectarVisor(this.r);
    this.perfil = perfilXR(this.visor, settings.vr.calidad);
    this.modo = 'pie';                                   // pie (caminar) | vista (recorrido o vista aérea, en plataforma)
    this.realinear = true; this.ultimoP = new THREE.Vector3(); this.giroArmado = true; this.bloqueoHasta = 0;
    this.fade = null; this.vineta = 0; this.pulsoVineta = 0; this.suspendido = false;
    this.avisos = []; this.textoRotulo = null; this.textoIndicacion = null; this.hudFirma = '';
    this.menuVisible = false; this.pila = ['inicio']; this.info = null; this.viaSel = LANES[0].id; this.trans = { lane: LANES[0].id, dir: 'norte' };
    this.perf = { ultimo: 0, ema: 1000 / 72, t: 0, min: 999, cuadros: 0, log: 0, pasos: 0 };
    this._h = new THREE.Vector3(); this._v = new THREE.Vector3(); this._q = new THREE.Quaternion(); this._s = new THREE.Vector3();
    this.ray = new THREE.Raycaster();

    // rig: grupo que se mueve por el mundo; dentro, la cámara XR (pose del visor) y los controles
    this.rig = new THREE.Group(); this.rig.name = 'rig_vr';
    this.cam = new THREE.PerspectiveCamera(70, 1, 0.08, this.perfil.lejos); this.cam.name = 'camara_vr';
    this.rig.add(this.cam);
    this.crearControles();
    this.crearComodidad();
    this.menu = new Panel({ ancho: 0.26, alto: 0.32, px: 900, nombre: 'menu_vr', orden: 1100 }); this.menu.visible = false; this.rig.add(this.menu.mesh);
    this.hud = new Panel({ ancho: 0.62, alto: 0.2, px: 1240, nombre: 'avisos_vr', orden: 1050 }); this.hud.visible = false; this.rig.add(this.hud.mesh);
    this.envolverUI();

    this.xr.addEventListener('sessionstart', () => this.alIniciar());
    this.xr.addEventListener('sessionend', () => this.alTerminar());
    if (navigator.xr?.isSessionSupported) {
      navigator.xr.isSessionSupported('immersive-vr').then(ok => { this.soportado = !!ok; this.prepararBotones(); }).catch(() => this.prepararBotones());
    } else this.prepararBotones();
  }

  // ---------------------------------------------------------------- entrada desde la página (botones del modo PC)
  prepararBotones() {
    const a = this.app;
    if (this.soportado) a.ui.menu.agregarOpcionVR?.();
    document.querySelectorAll('.vr-op').forEach(b => b.classList.toggle('oculto', !this.soportado));
    if (this.soportado) console.info(`VR disponible · visor: ${this.visor.modelo} · GPU: ${this.visor.gpu || 'desconocida'}`);
  }

  async entrar() {
    if (this.activo || this._pidiendo) return;
    if (!navigator.xr) { this.app.ui.toast('Este navegador no ofrece WebXR. Abra el juego en el navegador del visor Meta Quest.', 'warn', 6000); return; }
    this._pidiendo = true;
    try {
      this.perfil = perfilXR(this.visor, settings.vr.calidad);
      this.xr.setReferenceSpaceType('local-floor');
      this.xr.setFramebufferScaleFactor(this.perfil.escala);
      this.xr.setFoveation(this.perfil.foveacion);
      const sesion = await navigator.xr.requestSession('immersive-vr', { optionalFeatures: ['local-floor', 'bounded-floor', 'layers'] });
      await this.xr.setSession(sesion);
    } catch (e) {
      console.error(e);
      this.app.ui.toast('No se pudo iniciar la realidad virtual: ' + (e.message || e), 'error', 7000);
    } finally { this._pidiendo = false; }
  }
  salir() { this.sesion?.end().catch(() => { }); }

  alIniciar() {
    const a = this.app, s = this.sesion = this.xr.getSession();
    this.activo = true; this.suspendido = false;
    s.addEventListener('visibilitychange', () => { this.suspendido = s.visibilityState !== 'visible'; if (this.suspendido) this.app.player.vrMove = { f: 0, s: 0, velocidad: 0, yaw: this.app.player.yaw }; });
    try { this.xr.getReferenceSpace()?.addEventListener('reset', () => { this.realinear = true; }); } catch { }
    // frecuencia de imagen pedida al visor (si la sesión lo permite)
    try {
      const fr = s.supportedFrameRates ? [...s.supportedFrameRates] : [];
      if (fr.length && s.updateTargetFrameRate) { const hz = fr.includes(this.perfil.hz) ? this.perfil.hz : fr.reduce((b, f) => Math.abs(f - this.perfil.hz) < Math.abs(b - this.perfil.hz) ? f : b, fr[0]); s.updateTargetFrameRate(hz).catch(() => { }); this.hz = hz; }
    } catch { }
    a.renderer.xrCamera = this.cam;
    this.cam.near = 0.08; this.cam.far = this.perfil.lejos; this.cam.updateProjectionMatrix();
    if (!this.perfil.sombras) { this.sombrasPrevias = a.q.shadows; a.q.shadows = 'off'; this.r.shadowMap.enabled = false; }
    // la página: sin paneles ni menús de pantalla (no se ven dentro del visor)
    a.ui.closePanel(); a.ui.hideInfo(); a.ui.showPause(false); a.ui.menu?.hide(false); a.ui.showHud(false); a.ui.caption(null); a.ui.prompt(null);
    a.input.unlock();
    const veniaDelMenu = a.state !== 'play';
    if (a.state === 'tour') a.cine.stop();
    if (a.transit?.active === false) a.orbit.follow = null;
    a.enterPlay(); a.flow = 'PLAYING'; a.paused = false;
    a.camMode = 'fp'; a.player.setMode('fp'); a.player.character.group.visible = false;
    for (const m of MANOS) this.ctl(m);                  // asignación inicial (si los controles ya están)
    this.modo = 'pie'; this.plataforma.visible = false;
    if (veniaDelMenu) this.colocar(this.puntoMirador());
    else { this.rig.rotation.set(0, a.player.yaw, 0); this.realinear = true; }
    this.ultimoP.copy(a.player.pos);
    a.audio.start();
    this.perf = { ultimo: 0, ema: 1000 / (this.hz || 72), t: 0, min: 999, cuadros: 0, log: 0, pasos: 0 };
    this.abrirMenu(settings.vr.ayudaVista ? 'inicio' : 'bienvenida');
    console.info(`VR iniciada · ${this.visor.modelo} · calidad ${this.perfil.nivel} · escala ${this.perfil.escala} · foveación ${this.perfil.foveacion} · ${this.hz || '?'} Hz`);
  }

  alTerminar() {
    const a = this.app;
    this.activo = false; this.sesion = null; a.renderer.xrCamera = null;
    this.mostrarMenu(false); this.hud.visible = false; this.fade = null; this.esfera.material.opacity = 0; this.velo.visible = false;
    a.player.vrMove = null;
    const d = a.camera.getWorldDirection(this._v); a.player.yaw = Math.atan2(-d.x, -d.z); a.player.pitch = 0;
    if (this.modo === 'vista') { this.modo = 'pie'; this.plataforma.visible = false; }
    if (this.sombrasPrevias !== undefined) { a.q.shadows = this.sombrasPrevias; this.sombrasPrevias = undefined; }
    a.camera.fov = settings.fov; a.renderer.resize(); a.applyGraphics(false);
    a.setCam('fp');
    if (a.state === 'play') a.pause(true);                // en la pantalla queda el menú de pausa (incluye «Entrar en VR»)
    console.info('VR terminada');
  }

  // ---------------------------------------------------------------- controles
  crearControles() {
    this.slots = [0, 1].map(i => {
      const ray = this.xr.getController(i), grip = this.xr.getControllerGrip(i);
      const s = { i, ray, grip, fuente: null, previo: [], eje: { x: 0, y: 0 } };
      ray.addEventListener('connected', e => { s.fuente = e.data; this.alConectar(s); });
      ray.addEventListener('disconnected', () => { s.fuente = null; this.alConectar(s); });
      this.rig.add(ray); this.rig.add(grip);
      // rayo y punto
      const g = new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(0, 0, 0), new THREE.Vector3(0, 0, -1)]);
      g.setAttribute('color', new THREE.Float32BufferAttribute([1, 1, 1, 0.35, 0.55, 0.8], 3));
      s.linea = new THREE.Line(g, new THREE.LineBasicMaterial({ vertexColors: true, transparent: true, opacity: 0.85, toneMapped: false, fog: false, depthTest: false }));
      s.linea.renderOrder = 1200; s.linea.frustumCulled = false; ray.add(s.linea);
      s.punto = new THREE.Mesh(new THREE.RingGeometry(0.006, 0.011, 24), new THREE.MeshBasicMaterial({ color: 0xffffff, toneMapped: false, fog: false, depthTest: false, transparent: true, side: THREE.DoubleSide }));
      s.punto.renderOrder = 1201; s.punto.visible = false; this.rig.add(s.punto);
      return s;
    });
  }
  alConectar(s) {
    const f = s.fuente;
    if (s.modelo) { s.grip.remove(s.modelo); s.modelo = null; }
    if (f && f.gamepad && (f.handedness === 'left' || f.handedness === 'right')) { s.modelo = modeloControl(f.handedness); s.grip.add(s.modelo); }
    s.previo = []; s.eje = { x: 0, y: 0 };
    if (this.activo) {
      const quien = f?.handedness === 'left' ? 'izquierdo' : f?.handedness === 'right' ? 'derecho' : '';
      if (f && quien) this.aviso(`Control ${quien} conectado`, 'info', 1800);
      else if (!f) this.aviso('Se perdió un control. Muévalo frente al visor para recuperarlo.', 'warn', 3500);
    }
  }
  // estado de una mano ('left' | 'right'), identificada por handedness (no por el orden de conexión)
  ctl(mano) { return this.slots.find(s => s.fuente && s.fuente.handedness === mano && s.fuente.gamepad) || null; }
  leerControles() {
    for (const s of this.slots) {
      const gp = s.fuente?.gamepad; s.ahora = []; s.flanco = []; s.suelta = [];
      if (!gp) { s.eje = { x: 0, y: 0 }; continue; }
      for (let i = 0; i < gp.buttons.length; i++) { const p = !!gp.buttons[i]?.pressed; s.ahora[i] = p; s.flanco[i] = p && !s.previo[i]; s.suelta[i] = !p && s.previo[i]; }
      s.previo = s.ahora;
      const ax = gp.axes || [];
      s.eje = ax.length >= 4 ? { x: ax[2] || 0, y: ax[3] || 0 } : { x: ax[0] || 0, y: ax[1] || 0 };
    }
  }
  manoMenu() { return settings.vr.manoMenu === 'derecha' ? 'right' : 'left'; }
  otra(m) { return m === 'left' ? 'right' : 'left'; }
  vibrar(mano, k = 0.3, ms = 25) {
    if (!settings.vr.vibracion) return;
    const gp = this.ctl(mano)?.fuente?.gamepad; if (!gp) return;
    try {
      const h = gp.hapticActuators?.[0];
      if (h?.pulse) h.pulse(k, ms);
      else gp.vibrationActuator?.playEffect?.('dual-rumble', { duration: ms, strongMagnitude: k, weakMagnitude: k });
    } catch { }
  }

  // ---------------------------------------------------------------- comodidad: fundido, viñeta y plataforma
  crearComodidad() {
    this.esfera = new THREE.Mesh(new THREE.SphereGeometry(0.3, 16, 12), new THREE.MeshBasicMaterial({ color: 0x000000, side: THREE.BackSide, transparent: true, opacity: 0, depthTest: false, depthWrite: false, toneMapped: false, fog: false }));
    this.esfera.renderOrder = 3000; this.esfera.frustumCulled = false; this.cam.add(this.esfera);
    this.velo = new THREE.Mesh(new THREE.PlaneGeometry(1.8, 1.8), new THREE.ShaderMaterial({
      transparent: true, depthTest: false, depthWrite: false, uniforms: { uK: { value: 0 } },
      vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
      fragmentShader: 'uniform float uK; varying vec2 vUv; void main(){ float r = length(vUv - 0.5) * 2.0; gl_FragColor = vec4(0.0, 0.0, 0.0, smoothstep(0.42, 0.9, r) * uK); }',
    }));
    this.velo.position.z = -0.4; this.velo.renderOrder = 2900; this.velo.frustumCulled = false; this.velo.visible = false; this.cam.add(this.velo);
    const pl = new THREE.Group(); pl.name = 'plataforma_vr';
    const disco = new THREE.Mesh(new THREE.CircleGeometry(0.85, 48), new THREE.MeshBasicMaterial({ color: 0x15283a, transparent: true, opacity: 0.82, toneMapped: false, fog: false, depthWrite: false }));
    disco.rotation.x = -Math.PI / 2; pl.add(disco);
    const aro = new THREE.Mesh(new THREE.RingGeometry(0.8, 0.85, 64), new THREE.MeshBasicMaterial({ color: 0x8dbbe8, transparent: true, opacity: 0.9, toneMapped: false, fog: false, side: THREE.DoubleSide }));
    aro.rotation.x = -Math.PI / 2; aro.position.y = 0.002; pl.add(aro);
    pl.visible = false; this.plataforma = pl; this.rig.add(pl);
  }
  // fundido a negro: fn se ejecuta con la vista en negro (cambios de lugar sin sacudidas)
  fundido(fn, fin) {
    if (this.fade) { fn?.(); fin?.(); return; }
    this.fade = { t: 0, fase: 'baja', fn, fin };
  }
  actualizarFundido(dt) {
    const f = this.fade; if (!f) return;
    f.t += dt; let k;
    if (f.fase === 'baja') {
      k = Math.min(1, f.t / 0.2);
      if (k >= 1) {
        f.fase = 'sube'; f.t = 0;
        try { f.fn?.(); } catch (e) { console.error(e); }
        this.realinear = true; this.ultimoP.copy(this.app.player.pos); this.alinear(0, true);
      }
    } else { k = 1 - Math.min(1, f.t / 0.3); if (f.t >= 0.3) { this.fade = null; try { f.fin?.(); } catch (e) { console.error(e); } } }
    this.esfera.material.opacity = k;
  }

  // ---------------------------------------------------------------- posición del jugador y del rig
  altura() { return settings.vr.alturaExtra || 0; }
  yawCabeza() { const e = new THREE.Euler().setFromQuaternion(this.cam.quaternion, 'YXZ'); return e.y; }
  // coloca la cabeza sobre el cuerpo del jugador en pos y, si se pide, mira hacia yaw (solo con la vista en negro)
  colocar({ pos, yaw }) {
    const P = this.app.player;
    P.spawn(pos.clone ? pos.clone() : new THREE.Vector3(...pos), yaw ?? P.yaw, 0);
    if (yaw != null) this.rig.rotation.y = yaw - this.yawCabeza();
    this.realinear = true; this.ultimoP.copy(P.pos); this.alinear(0, true);
  }
  teletransportar(destino) { this.fundido(() => { this.salirDeVista(false); this.colocar(destino); }); }
  puntoMirador() { const el = this.app.buildings.group.userData.elevator; return { pos: el.top.clone(), yaw: Math.PI / 2 }; }
  puntoExploracion() { return { pos: new THREE.Vector3(52, TOP.upper, -40), yaw: Math.PI / 2 }; }
  // el cuerpo sigue al movimiento real de la cabeza (caminar en la habitación) con las mismas colisiones
  seguirCabeza() {
    const P = this.app.player;
    this.rig.updateMatrixWorld(true);
    const H = this.cam.getWorldPosition(this._h);
    if (this.realinear || this.modo !== 'pie') return;
    const dx = H.x - P.pos.x, dz = H.z - P.pos.z, d2 = dx * dx + dz * dz;
    if (d2 > 1e-6 && d2 < 1.0) P.empujar(dx, dz);         // más de 1 m de golpe es un recentrado del visor, no un paso
  }
  // el rig se desplaza para que la cabeza quede sobre el cuerpo (si una pared detuvo al cuerpo, la vista no la atraviesa)
  alinear(dt, inmediato = false) {
    if (this.modo !== 'pie') return;
    const P = this.app.player;
    this.rig.updateMatrixWorld(true);
    const H = this.cam.getWorldPosition(this._h);
    this.rig.position.x += P.pos.x - H.x; this.rig.position.z += P.pos.z - H.z;
    const obj = P.pos.y + this.altura(), d = obj - this.rig.position.y;
    if (inmediato || this.realinear || Math.abs(d) > 0.8) this.rig.position.y = obj;
    else this.rig.position.y += d * (1 - Math.exp(-dt / 0.09));   // escalones y rampas sin saltos bruscos
    this.realinear = false;
  }
  // giro artificial alrededor de la cabeza (no del centro del rig)
  girar(a) {
    if (!a) return;
    this.rig.updateMatrixWorld(true);
    const H = this.cam.getWorldPosition(this._h);
    this.rig.position.sub(H).applyAxisAngle(EJE_Y, a).add(H);
    this.rig.rotation.y += a;
  }

  // ---------------------------------------------------------------- cuadro (antes de dibujar)
  update(dt, playing) {
    const a = this.app, P = a.player, now = performance.now();
    this.medir(now);
    const escena = a.renderer.scene; if (this.rig.parent !== escena) escena.add(this.rig);     // mundo o túnel PE-3
    this.leerControles();
    if (P.pos.distanceTo(this.ultimoP) > 1.5 && !this.fade) {   // el juego movió al jugador (ascensor, rescate, punto seguro)
      this.realinear = true; this.esfera.material.opacity = 1; this.fade = { t: 0, fase: 'sube' };
    }
    this.actualizarFundido(dt);
    const libre = !this.suspendido;
    if (libre) this.botonesGlobales();
    if (libre) this.apuntar(dt, now);
    // locomoción
    if (this.modo === 'pie') {
      this.seguirCabeza();
      const mov = libre && !this.fade ? this.locomocion(dt, now) : { f: 0, s: 0, run: false };
      const d = this.cam.getWorldDirection(this._v);
      P.vrMove = { f: mov.f, s: mov.s, velocidad: settings.vr.velocidad * (mov.run ? 1.75 : 1), yaw: Math.atan2(-d.x, -d.z) };
      P.update(dt, a.input, playing, false);
      this.alinear(dt);
    } else {
      if (libre && !this.fade) this.locomocion(dt, now, true);
      this.actualizarVista(dt);
    }
    this.ultimoP.copy(P.pos);
    this.actualizarVineta(dt);
    this.colocarMenu(dt); this.colocarHud(dt); this.actualizarAvisos(dt);
    if (this.menuVisible && (this.pagina === 'esclusas' || this.pagina === 'transito' || this.pagina === 'calidad') && (this._redib = (this._redib || 0) + dt) > 0.5) { this._redib = 0; this.dibujarMenu(); }
    this.rig.updateMatrixWorld(true);
    const foco = this.modo === 'pie' ? P.pos : this.cam.getWorldPosition(new THREE.Vector3());
    return { focus: foco, height: this.modo === 'pie' ? 20 : Math.max(20, foco.y) };
  }
  // tras dibujar: la cámara lógica del juego copia la pose real de la cabeza (mundo)
  despuesDeRender() {
    if (!this.activo) return;
    this.cam.matrixWorld.decompose(this.app.camera.position, this.app.camera.quaternion, this._s);
    this.app.camera.updateMatrixWorld(true);
  }

  // ---------------------------------------------------------------- locomoción
  locomocion(dt, now, soloGiro = false) {
    const vr = settings.vr, L = this.ctl('left'), R = this.ctl('right');
    const lx = L?.eje.x || 0, ly = L?.eje.y || 0, rx = R?.eje.x || 0;
    const z = Math.min(0.5, Math.max(0.05, vr.zonaMuerta));
    const dz = v => { const m = Math.abs(v); return m <= z ? 0 : Math.sign(v) * (m - z) / (1 - z); };
    let avance, lateral, giroCrudo;
    if (vr.perfil === 'convencional') { avance = -dz(ly); lateral = dz(lx); giroCrudo = rx; }
    else {
      avance = -dz(ly); lateral = dz(rx); giroCrudo = lx;
      if (Math.abs(ly) > 0.5 && Math.abs(lx) < Math.abs(ly) * 0.6) giroCrudo = 0;     // al avanzar no se gira por accidente
    }
    const bloqueado = this.interactuandoMenu || now < this.bloqueoHasta;
    if (bloqueado) { avance = 0; lateral = 0; giroCrudo = 0; }
    // giro: por pasos (30° o 45°) o continuo regulable
    const manoGiro = vr.perfil === 'convencional' ? 'right' : 'left';
    if (vr.giro === 'continuo') {
      const g = dz(giroCrudo);
      if (g) { const w = -g * vr.velGiro * DEG; this.girar(w * dt); this.giroActual = Math.abs(w); } else this.giroActual = 0;
    } else {
      this.giroActual = 0;
      if (Math.abs(giroCrudo) < 0.35) this.giroArmado = true;
      if (this.giroArmado && Math.abs(giroCrudo) > 0.7) {
        this.giroArmado = false;
        this.girar(-Math.sign(giroCrudo) * (vr.giro === 'pasos30' ? 30 : 45) * DEG);
        this.pulsoVineta = 0.22; this.vibrar(manoGiro, 0.15, 14);
      }
    }
    if (soloGiro) return { f: 0, s: 0, run: false };
    const run = !!L?.ahora?.[B.stick];
    return { f: THREE.MathUtils.clamp(avance, -1, 1), s: THREE.MathUtils.clamp(lateral, -1, 1), run };
  }
  actualizarVineta(dt) {
    const P = this.app.player;
    let obj = 0;
    if (settings.vr.vineta && this.modo === 'pie') obj = Math.max(Math.min(1, Math.hypot(P.vel.x, P.vel.z) / 2.6) * 0.75, Math.min(1, (this.giroActual || 0) / 1.6) * 0.8);
    if (settings.vr.vineta && this.pulsoVineta > 0) { obj = Math.max(obj, 0.7); this.pulsoVineta -= dt; }
    this.vineta += (obj - this.vineta) * (1 - Math.exp(-dt / (obj > this.vineta ? 0.08 : 0.25)));
    this.velo.material.uniforms.uK.value = this.vineta; this.velo.visible = this.vineta > 0.01;
  }

  // ---------------------------------------------------------------- botones globales: menú (X/A) y atrás (B/Y)
  botonesGlobales() {
    const mm = this.manoMenu(), cm = this.ctl(mm);
    if (cm?.flanco[B.inferior]) { this.mostrarMenu(!this.menuVisible); this.vibrar(mm, 0.25, 20); }
    for (const m of MANOS) {
      const c = this.ctl(m); if (!c?.flanco[B.superior]) continue;
      this.vibrar(m, 0.2, 18);
      if (this.menuVisible && this.pila.length > 1) this.volver();
      else if (this.modo === 'vista') this.terminarVista();
      else if (this.menuVisible) this.mostrarMenu(false);
    }
  }

  // ---------------------------------------------------------------- apuntar e interactuar
  apuntar(dt, now) {
    const a = this.app, P = a.player, mm = this.manoMenu();
    this.rig.updateMatrixWorld(true);
    let usoMenu = false, objetivoMundo = null, manoObjetivo = null;
    for (const s of this.slots) {
      const f = s.fuente;
      const vivo = !!(f && f.gamepad && (f.handedness === 'left' || f.handedness === 'right'));
      s.ray.visible = vivo; s.grip.visible = vivo;
      if (!vivo) { s.punto.visible = false; continue; }
      const mano = f.handedness;
      // la mano que sostiene el menú no apunta mientras el menú está abierto
      if (this.menuVisible && mano === mm) { s.linea.visible = false; s.punto.visible = false; continue; }
      s.linea.visible = true;
      const o = s.ray.getWorldPosition(this._h), q = s.ray.getWorldQuaternion(this._q), dir = this._v.set(0, 0, -1).applyQuaternion(q);
      this.ray.set(o, dir); this.ray.far = 60;
      // 1) menú
      let largo = 3, hit = null;
      if (this.menuVisible) { hit = this.ray.intersectObject(this.menu.mesh, false)[0]; }
      if (hit) {
        usoMenu = true; largo = hit.distance;
        const i = this.menu.botonEn(hit.uv);
        if (this.menu.setHover(i) && i >= 0) { this.vibrar(mano, 0.12, 12); a.audio?.uiHover?.(); }
        if (s.flanco[B.gatillo] && i >= 0) {
          this.bloqueoHasta = now + 400; this.vibrar(mano, 0.45, 35); a.audio?.uiSelect?.();
          const b = this.menu.botones[i]; try { b.accion?.(); } catch (e) { console.error(e); }
        }
        this.marcarPunto(s, hit.point, true);
      } else {
        if (this.menuVisible && this.menu.hover >= 0 && !this.slots.some(t => t !== s && t._enMenu)) this.menu.setHover(-1);
        // 2) mundo: puertas (manija), ascensor del mirador y fichas
        if (this.modo === 'pie') {
          const pu = this.puertaApuntada(o, dir);
          if (pu) { objetivoMundo = { tipo: 'puerta', pu }; manoObjetivo = mano; largo = Math.min(3, o.distanceTo(new THREE.Vector3(...pu.centro()))); }
          else if (!objetivoMundo) {
            s._t = (s._t || 0) - dt;
            if (s._t <= 0) { s._t = 0.15; s._ficha = a.describePick(this.pickRayo(o, dir, 90)); }
            if (s._ficha) { objetivoMundo = { tipo: 'ficha', d: s._ficha }; manoObjetivo = mano; }
          }
        }
        s.punto.visible = false;
      }
      s._enMenu = !!hit;
      s.linea.scale.z = largo;
      // gatillo o grip sobre el mundo
      if (!hit && now >= this.bloqueoHasta && (s.flanco[B.gatillo] || s.flanco[B.grip])) this.accionMundo(mano, objetivoMundo && manoObjetivo === mano ? objetivoMundo : null, s.flanco[B.grip]);
    }
    this.interactuandoMenu = usoMenu;
    // indicación (lo que se puede activar)
    const el = a.buildings.group.userData.elevator;
    let ind = null;
    if (this.modo === 'vista') ind = this.vista?.tipo === 'recorrido' ? 'Gatillo: siguiente punto · B o Y: terminar el recorrido' : 'Gatillo: siguiente vista · B o Y: volver al suelo';
    else if (objetivoMundo?.tipo === 'puerta') ind = `Gatillo o grip: ${objetivoMundo.pu.rotulo().toLowerCase()}`;
    else if (!a.exploracion?.inside && P.pos.distanceTo(el.ground) < 5) ind = 'Gatillo: subir al mirador del Centro de Visitantes';
    else if (!a.exploracion?.inside && P.pos.distanceTo(el.top) < 6) ind = 'Gatillo: bajar a la planta baja';
    else if (objetivoMundo?.tipo === 'ficha') ind = `Gatillo: ver ficha · ${objetivoMundo.d.label}`;
    this.indicacion(ind);
    this.objetivoMundo = objetivoMundo;
  }
  marcarPunto(s, p, menu) {
    s.punto.visible = true; s.punto.position.copy(this.rig.worldToLocal(p.clone()));
    s.punto.quaternion.copy(this.menu.mesh.quaternion);
    s.punto.material.color.set(menu && this.menu.hover >= 0 ? 0x5fd38d : 0xffffff);
  }
  puertaApuntada(o, dir) {
    const a = this.app, P = a.player;
    const lista = a.exploracion?.inside ? a.exploracion.puertas : a.puertasMundo || [];
    return lista.find(pu => !pu.bloqueada && pu.alcance(P.pos, o, dir)) || null;
  }
  pickRayo(o, dir, far) {
    const a = this.app; if (a.exploracion?.inside) return null;
    a.raycaster.set(o, dir); a.raycaster.far = far;
    const hits = a.raycaster.intersectObjects(a.pickables, true);
    for (const h of hits) {
      let ob = h.object;
      while (ob && !ob.userData.kind && !ob.userData.info && !ob.name.startsWith('agua:')) ob = ob.parent;
      if (ob) return { obj: ob, point: h.point, dist: h.distance };
    }
    return null;
  }
  accionMundo(mano, obj, grip) {
    const a = this.app, P = a.player, el = a.buildings.group.userData.elevator;
    if (this.modo === 'vista') { if (!grip) this.siguienteVista(); return; }
    if (obj?.tipo === 'puerta') { a.doorTarget = obj.pu; a.interact(); a.doorTarget = null; this.vibrar(mano, 0.6, 60); return; }
    if (grip) return;                                    // el grip solo agarra (manijas de puertas)
    if (!a.exploracion?.inside && (P.pos.distanceTo(el.ground) < 5 || P.pos.distanceTo(el.top) < 6)) { this.vibrar(mano, 0.4, 40); this.fundido(() => a.useElevator()); return; }
    if (obj?.tipo === 'ficha') { this.vibrar(mano, 0.35, 30); a.openFicha(obj.d); }
  }

  // ---------------------------------------------------------------- recorrido guiado y vista aérea (en plataforma)
  iniciarRecorrido() { this.iniciarVista('recorrido', TOUR); }
  iniciarAerea() { this.iniciarVista('aerea', VISTAS_AEREAS); }
  iniciarVista(tipo, lista) {
    const P = this.app.player;
    this.mostrarMenu(false);
    this.vista = { tipo, lista, i: -1, t: 0, regreso: this.modo === 'pie' ? { pos: P.pos.clone(), yaw: this.yawMundoCabeza() } : this.vista?.regreso };
    this.siguienteVista();
  }
  yawMundoCabeza() { const d = this.cam.getWorldDirection(this._v); return Math.atan2(-d.x, -d.z); }
  siguienteVista() {
    const v = this.vista; if (!v) return;
    v.i++; v.t = 0;
    if (v.i >= v.lista.length) { this.terminarVista(); return; }
    const k = v.lista[v.i];
    this.fundido(() => this.colocarEnVista(k));
  }
  colocarEnVista(k) {
    this.modo = 'vista'; this.plataforma.visible = true;
    this.cam.far = 30000; this.cam.updateProjectionMatrix();
    const [px, py, pz] = k.pos, [lx, , lz] = k.look;
    this.rig.rotation.y = Math.atan2(-(lx - px), -(lz - pz)) - this.yawCabeza();
    this.rig.updateMatrixWorld(true);
    const off = this.cam.position.clone().applyAxisAngle(EJE_Y, this.rig.rotation.y);
    this.rig.position.set(px - off.x, py - this.cam.position.y, pz - off.z);
    this.rotulo(k.caption || null);
  }
  actualizarVista(dt) {
    const v = this.vista; if (!v || this.fade) return;
    v.t += dt;
    const k = v.lista[v.i];
    if (v.tipo === 'recorrido' && v.t > (k?.dur || 6) * 2.4) this.siguienteVista();
  }
  terminarVista() {
    const v = this.vista; if (!v) return;
    const destino = v.tipo === 'recorrido' ? this.puntoMirador() : v.regreso || this.puntoMirador();
    this.fundido(() => { this.salirDeVista(true); this.colocar(destino); });
  }
  salirDeVista(limpiar) {
    if (this.modo !== 'vista') return;
    this.modo = 'pie'; this.plataforma.visible = false; this.vista = limpiar ? null : this.vista;
    this.cam.far = this.perfil.lejos; this.cam.updateProjectionMatrix(); this.rotulo(null);
    if (!limpiar) this.vista = null;
  }

  // ---------------------------------------------------------------- menú en la mano
  mostrarMenu(v) {
    this.menuVisible = v; this.menu.visible = v;
    if (v) { this.menuListo = false; this.dibujarMenu(); }
    else { this.menu.setHover(-1); this.interactuandoMenu = false; }
  }
  abrirMenu(pagina) { this.pila = pagina === 'inicio' ? ['inicio'] : ['inicio', pagina]; this.mostrarMenu(true); }
  irA(pagina) { this.pila.push(pagina); this.menu.hover = -1; this.dibujarMenu(); }
  volver() { if (this.pila.length > 1) this.pila.pop(); else { this.mostrarMenu(false); return; } this.menu.hover = -1; this.dibujarMenu(); }
  get pagina() { return this.pila[this.pila.length - 1]; }
  colocarMenu(dt) {
    if (!this.menuVisible) return;
    const g = this.ctl(this.manoMenu())?.grip;
    if (!g) { this.menu.mesh.visible = false; return; }
    this.menu.mesh.visible = true;
    const q = g.getWorldQuaternion(this._q), p = g.getWorldPosition(new THREE.Vector3());
    const lado = this.manoMenu() === 'left' ? 1 : -1;
    const obj = p.add(new THREE.Vector3(0.05 * lado, 0.14, -0.02).applyQuaternion(q));   // sobre el control, hacia el centro
    const local = this.rig.worldToLocal(obj.clone());
    const m = this.menu.mesh;
    if (!this.menuListo) { m.position.copy(local); this.menuListo = true; }
    else m.position.lerp(local, 1 - Math.exp(-dt / 0.045));          // sigue a la mano sin temblar
    // de frente a los ojos y vertical (legible con cualquier giro de la muñeca)
    const cabeza = this.cam.position, mira = new THREE.Matrix4().lookAt(cabeza, m.position, EJE_Y);
    const qObj = new THREE.Quaternion().setFromRotationMatrix(mira);
    m.quaternion.slerp(qObj, 1 - Math.exp(-dt / 0.06));
  }
  dibujarMenu() {
    const pag = (this.paginas()[this.pagina] || this.paginas().inicio)();
    this.menu.dibujar(api => {
      api.titulo(pag.titulo, 74, pag.sub || null);
      let y = pag.sub ? 168 : 140;
      const X = 46, W = api.W - 92;
      for (const f of pag.filas) {
        if (f.texto) { y = api.texto(f.texto, X + 8, y + 4, W - 16, { tam: f.tam || 32, color: f.color || COLOR.texto }) + 8; continue; }
        if (f.sep) { y += 18; continue; }
        if (f.ajuste) {
          api.ctx.fillStyle = COLOR.texto; api.ctx.font = '500 34px Arial'; api.ctx.textAlign = 'left'; api.ctx.textBaseline = 'middle';
          api.ctx.fillText(f.ajuste, X + 8, y + 46);
          api.ctx.fillStyle = '#ffffff'; api.ctx.font = '700 36px Arial'; api.ctx.textAlign = 'center';
          api.ctx.fillText(f.valor, X + W - 200, y + 46);
          api.boton(X + W - 330, y, 92, 92, '−', f.menos, { tam: 52 });
          api.boton(X + W - 92, y, 92, 92, '+', f.mas, { tam: 52 });
          y += 108; continue;
        }
        if (f.fila) {
          const bw = f.botones.length ? 190 : 0, n = f.botones.length;
          api.ctx.fillStyle = '#ffffff'; api.ctx.font = '600 32px Arial'; api.ctx.textAlign = 'left'; api.ctx.textBaseline = 'middle';
          api.ctx.fillText(f.fila, X + 8, y + 30);
          if (f.sub) { api.ctx.fillStyle = COLOR.suave; api.ctx.font = '400 26px Arial'; api.ctx.fillText(f.sub.length > 30 ? f.sub.slice(0, 29) + '…' : f.sub, X + 8, y + 66); }
          f.botones.forEach((b, k) => api.boton(X + W - (n - k) * (bw + 12) + 12, y + 6, bw, 84, b.t, b.a, { tam: 32, inactivo: b.inactivo, activo: b.activo }));
          y += 104; continue;
        }
        if (f.par) {
          const w2 = (W - 16) / 2;
          f.par.forEach((b, k) => api.boton(X + k * (w2 + 16), y, w2, b.alto || 96, b.b, b.a, { activo: b.activo, inactivo: b.inactivo, tam: b.tam }));
          y += (f.par[0].alto || 96) + 14; continue;
        }
        const h = Array.isArray(f.b) ? 112 : 96;
        api.boton(X, y, W, h, f.b, f.a, { activo: f.activo, inactivo: f.inactivo, color: f.color, tam: f.tam });
        y += h + 14;
      }
    });
  }
  paginas() {
    const a = this.app, vr = settings.vr, guardar = () => { save(); this.dibujarMenu(); };
    const atras = { b: '◂ Volver', a: () => this.volver(), color: '#24384d' };
    const esPref = vr.perfil !== 'convencional';
    return {
      inicio: () => ({ titulo: 'MIRAFLORES LOCKS', sub: this.modo === 'vista' ? 'En plataforma de observación' : 'Realidad virtual', filas: [
        { b: 'Continuar', a: () => this.mostrarMenu(false), color: COLOR.botonActivo },
        { b: ['Modos de juego', 'Exploración, recorrido, vista aérea y tránsito'], a: () => this.irA('modos') },
        { b: ['Operación de las esclusas', 'Compuertas, niveles y control manual'], a: () => this.irA('esclusas') },
        { par: [{ b: 'Punto seguro', a: () => this.fundido(() => { this.salirDeVista(true); a.player.toSafe(); }) }, { b: 'Ayuda', a: () => this.irA('ayuda') }] },
        { b: 'Ajustes', a: () => this.irA('ajustes') },
        { b: 'Salir de la realidad virtual', a: () => this.salir(), color: '#5a2a2a' },
      ] }),
      modos: () => ({ titulo: 'Modos de juego', filas: [
        { b: ['Exploración libre', 'A pie sobre los muros de las esclusas'], a: () => { this.mostrarMenu(false); this.teletransportar(this.puntoExploracion()); } },
        { b: ['Mirador del Centro de Visitantes', 'Vista elevada de las cámaras'], a: () => { this.mostrarMenu(false); this.teletransportar(this.puntoMirador()); } },
        { b: ['Recorrido guiado', 'Puntos de interés con rótulos (puede detenerlo)'], a: () => this.iniciarRecorrido() },
        { b: ['Vista aérea', 'Plataformas de observación en altura'], a: () => this.iniciarAerea() },
        { b: ['Tránsito de ejemplo', 'Un buque cruza una vía'], a: () => this.irA('transito') },
        atras,
      ] }),
      transito: () => {
        const t = a.transit, act = !!t?.active;
        return { titulo: 'Tránsito de ejemplo', sub: act ? (t.paused ? 'En pausa' : 'En curso') : 'Elija vía y sentido', filas: [
          { par: LANES.map(l => ({ b: l.id === 'E' ? 'Vía Este' : l.id === 'O' ? 'Vía Oeste' : l.name, a: () => { this.trans.lane = l.id; this.dibujarMenu(); }, activo: this.trans.lane === l.id, inactivo: act })) },
          { par: [{ b: 'Subida', a: () => { this.trans.dir = 'norte'; this.dibujarMenu(); }, activo: this.trans.dir === 'norte', inactivo: act }, { b: 'Bajada', a: () => { this.trans.dir = 'sur'; this.dibujarMenu(); }, activo: this.trans.dir === 'sur', inactivo: act }] },
          { texto: this.trans.dir === 'norte' ? 'Subida: del Pacífico al lago Miraflores.' : 'Bajada: del lago Miraflores al Pacífico.', tam: 28, color: COLOR.suave },
          act ? { par: [{ b: t.paused ? 'Continuar' : 'Pausar', a: () => { t.setPaused(!t.paused); this.dibujarMenu(); } }, { b: 'Detener', a: () => { t.stop(); this.dibujarMenu(); } }] }
            : { b: 'Iniciar tránsito', a: () => { t.start(this.trans.lane, this.trans.dir); this.aviso('Tránsito de ejemplo iniciado. Puede verlo desde el mirador o desde los muros.', 'info', 5000); this.dibujarMenu(); }, color: COLOR.botonActivo },
          { b: 'Ver desde el mirador', a: () => { this.mostrarMenu(false); this.teletransportar(this.puntoMirador()); } },
          atras,
        ] };
      },
      esclusas: () => {
        const ops = a.ops, ln = ops.lanes[this.viaSel], dl = a.director?.lanes[this.viaSel], lane = LANES.find(l => l.id === this.viaSel);
        const modo = dl ? (dl.mode === 'manual' ? 'Control manual' : dl.mode === 'pendiente' ? 'Manual pendiente' : 'Automática') : '';
        const filas = [{ par: LANES.map(l => ({ b: l.id === 'E' ? 'Vía Este' : l.id === 'O' ? 'Vía Oeste' : l.name, a: () => { this.viaSel = l.id; this.dibujarMenu(); }, activo: this.viaSel === l.id, alto: 80, tam: 34 })) }];
        for (const s of GATE_SETS) {
          const st = ln.sets[s.id], d = ops.describe(this.viaSel, s.id), abierta = st.target > 0.5;
          const canEq = s.up !== s.down && Math.abs(d.up - d.down) > 0.05 && !abierta;
          const botones = [{ t: abierta ? 'Cerrar' : 'Abrir', a: () => { a.action('gate-toggle', { lane: this.viaSel, set: s.id }); this.dibujarMenu(); }, inactivo: !!ops.locked[this.viaSel] }];
          if (s.up !== s.down) botones.unshift({ t: 'Igualar', a: () => { a.action('gate-eq', { lane: this.viaSel, set: s.id }); this.dibujarMenu(); }, inactivo: !(canEq && !ops.locked[this.viaSel] && !ln.flow) });
          filas.push({ fila: s.name, sub: d.state, botones });
        }
        if (dl) filas.push({ b: dl.mode === 'auto' ? 'Tomar control manual' : 'Volver a automático', a: () => { a.action('lane-manual', { lane: this.viaSel }); this.dibujarMenu(); } });
        filas.push(atras);
        return { titulo: 'Esclusas · ' + (lane?.name || ''), sub: `Operación: ${modo}${ops.locked[this.viaSel] ? ' · en tránsito' : ''}`, filas };
      },
      info: () => {
        const inf = this.info || { titulo: '', texto: '', acciones: [] };
        const filas = [{ texto: inf.texto, tam: 28 }];
        for (const ac of (inf.acciones || []).slice(0, 3)) {
          filas.push({ b: ac.label, a: () => { if (ac.a === 'gates') { this.irA('esclusas'); return; } a.action(ac.a, ac.data || {}); a.ui.refreshFicha?.(); this.dibujarMenu(); }, color: ac.cls === 'primario' ? COLOR.botonActivo : undefined });
        }
        filas.push({ b: 'Cerrar', a: () => { this.info = null; this.volver(); }, color: '#24384d' });
        return { titulo: inf.titulo, filas };
      },
      ajustes: () => ({ titulo: 'Ajustes', filas: [
        { par: [{ b: 'Controles', a: () => this.irA('controles') }, { b: 'Comodidad', a: () => this.irA('comodidad') }] },
        { par: [{ b: 'Sonido', a: () => this.irA('sonido') }, { b: 'Calidad', a: () => this.irA('calidad') }] },
        { fila: 'Menú en la mano', sub: vr.manoMenu === 'derecha' ? 'Derecha (se abre con A)' : 'Izquierda (se abre con X)', botones: [
          { t: 'Izquierda', a: () => { vr.manoMenu = 'izquierda'; this.menuListo = false; guardar(); }, activo: vr.manoMenu !== 'derecha' },
          { t: 'Derecha', a: () => { vr.manoMenu = 'derecha'; this.menuListo = false; guardar(); }, activo: vr.manoMenu === 'derecha' }] },
        { b: 'Ver la ayuda inicial', a: () => this.irA('bienvenida') },
        { b: 'Cerrar el juego', a: () => { this.salir(); setTimeout(() => window.close(), 400); }, color: '#5a2a2a' },
        atras,
      ] }),
      controles: () => ({ titulo: 'Controles', sub: esPref ? 'Esquema preferido' : 'Esquema convencional', filas: [
        { par: [{ b: ['Preferido', 'Izq.: avanzar y girar'], a: () => { vr.perfil = 'preferido'; guardar(); }, activo: esPref, alto: 112, tam: 34 }, { b: ['Convencional', 'Der.: girar'], a: () => { vr.perfil = 'convencional'; guardar(); }, activo: !esPref, alto: 112, tam: 34 }] },
        { fila: 'Giro', sub: vr.giro === 'continuo' ? 'Continuo' : vr.giro === 'pasos30' ? 'Por pasos de 30°' : 'Por pasos de 45°', botones: [
          { t: '30°', a: () => { vr.giro = 'pasos30'; guardar(); }, activo: vr.giro === 'pasos30' },
          { t: '45°', a: () => { vr.giro = 'pasos45'; guardar(); }, activo: vr.giro === 'pasos45' },
          { t: 'Continuo', a: () => { vr.giro = 'continuo'; guardar(); }, activo: vr.giro === 'continuo' }] },
        { ajuste: 'Velocidad de giro', valor: vr.giro === 'continuo' ? `${vr.velGiro}°/s` : '—', menos: () => { vr.velGiro = Math.max(30, vr.velGiro - 15); guardar(); }, mas: () => { vr.velGiro = Math.min(240, vr.velGiro + 15); guardar(); } },
        { ajuste: 'Velocidad al caminar', valor: `${vr.velocidad.toFixed(1).replace('.', ',')} m/s`, menos: () => { vr.velocidad = Math.max(0.8, +(vr.velocidad - 0.2).toFixed(1)); guardar(); }, mas: () => { vr.velocidad = Math.min(4, +(vr.velocidad + 0.2).toFixed(1)); guardar(); } },
        { ajuste: 'Zona muerta', valor: `${Math.round(vr.zonaMuerta * 100)} %`, menos: () => { vr.zonaMuerta = Math.max(0.05, +(vr.zonaMuerta - 0.03).toFixed(2)); guardar(); }, mas: () => { vr.zonaMuerta = Math.min(0.45, +(vr.zonaMuerta + 0.03).toFixed(2)); guardar(); } },
        atras,
      ] }),
      comodidad: () => ({ titulo: 'Comodidad', filas: [
        { fila: 'Postura', sub: vr.postura === 'sentado' ? 'Sentado' : 'De pie', botones: [
          { t: 'De pie', a: () => { vr.postura = 'pie'; vr.alturaExtra = 0; this.realinear = true; guardar(); }, activo: vr.postura !== 'sentado' },
          { t: 'Sentado', a: () => { vr.postura = 'sentado'; this.calibrarAltura(); guardar(); }, activo: vr.postura === 'sentado' }] },
        { ajuste: 'Altura extra', valor: `${Math.round(vr.alturaExtra * 100)} cm`, menos: () => { vr.alturaExtra = Math.max(-0.4, +(vr.alturaExtra - 0.05).toFixed(2)); guardar(); }, mas: () => { vr.alturaExtra = Math.min(1.2, +(vr.alturaExtra + 0.05).toFixed(2)); guardar(); } },
        { b: 'Calibrar mi altura ahora', a: () => { this.calibrarAltura(); guardar(); } },
        { fila: 'Viñeta al moverse', sub: 'Reduce el mareo', botones: [{ t: vr.vineta ? 'Sí' : 'No', a: () => { vr.vineta = !vr.vineta; guardar(); }, activo: vr.vineta }] },
        { fila: 'Vibración', sub: 'Respuesta de los controles', botones: [{ t: vr.vibracion ? 'Sí' : 'No', a: () => { vr.vibracion = !vr.vibracion; guardar(); }, activo: vr.vibracion }] },
        atras,
      ] }),
      sonido: () => ({ titulo: 'Sonido', filas: [
        { ajuste: 'Volumen', valor: `${Math.round((settings.volume ?? 0.6) * 100)} %`, menos: () => { settings.volume = Math.max(0, +((settings.volume ?? 0.6) - 0.1).toFixed(1)); a.audio?.setVolume(); guardar(); }, mas: () => { settings.volume = Math.min(1, +((settings.volume ?? 0.6) + 0.1).toFixed(1)); a.audio?.setVolume(); guardar(); } },
        { fila: 'Silencio', botones: [{ t: settings.muted ? 'Sí' : 'No', a: () => { settings.muted = !settings.muted; a.audio?.setVolume(); guardar(); }, activo: !!settings.muted }] },
        { texto: 'Los sonidos de compuertas, agua, locomotoras, buques y pasos se oyen en su posición real (audio espacial).', tam: 28, color: COLOR.suave },
        atras,
      ] }),
      calidad: () => ({ titulo: 'Calidad', sub: `${this.visor.modelo} · ${this.hz || 72} Hz · ${this.fpsMedidos || '—'} FPS medidos`, filas: [
        { par: [{ b: 'Automática', a: () => { vr.calidad = 'auto'; guardar(); this.aviso('La calidad se aplica la próxima vez que entre en VR.', 'info', 3500); }, activo: vr.calidad === 'auto' }, { b: 'Alta', a: () => { vr.calidad = 'alta'; guardar(); this.aviso('La calidad se aplica la próxima vez que entre en VR.', 'info', 3500); }, activo: vr.calidad === 'alta' }] },
        { par: [{ b: 'Media', a: () => { vr.calidad = 'media'; guardar(); this.aviso('La calidad se aplica la próxima vez que entre en VR.', 'info', 3500); }, activo: vr.calidad === 'media' }, { b: 'Baja', a: () => { vr.calidad = 'baja'; guardar(); this.aviso('La calidad se aplica la próxima vez que entre en VR.', 'info', 3500); }, activo: vr.calidad === 'baja' }] },
        { texto: `Ahora: nivel ${this.perfil.nivel}, resolución ${Math.round(this.perfil.escala * 100)} %, foveación ${Math.round((this.foveacionActual ?? this.perfil.foveacion) * 100)} %, sombras ${this.r.shadowMap.enabled ? 'sí' : 'no'}.${this.perf.pasos ? ' Se redujo el detalle para mantener la fluidez.' : ''}`, tam: 28, color: COLOR.suave },
        atras,
      ] }),
      ayuda: () => ({ titulo: 'Ayuda', sub: esPref ? 'Esquema preferido' : 'Esquema convencional', filas: [
        { texto: ayudaControles(esPref, vr), tam: 29 },
        atras,
      ] }),
      bienvenida: () => ({ titulo: 'Bienvenido', sub: 'Todo se maneja con los dos controles', filas: [
        { texto: ayudaControles(esPref, vr), tam: 29 },
        { b: 'Entendido', a: () => { vr.ayudaVista = true; save(); this.pila = ['inicio']; this.dibujarMenu(); }, color: COLOR.botonActivo },
      ] }),
    };
  }
  calibrarAltura() {
    const h = this.cam.position.y;                         // altura real de los ojos sobre el piso del visor
    if (h > 0.5) settings.vr.alturaExtra = THREE.MathUtils.clamp(+(1.62 - h).toFixed(2), -0.4, 1.2);
    this.realinear = true;
    this.aviso(`Altura calibrada: ojos a 1,62 m en el juego (${Math.round(settings.vr.alturaExtra * 100)} cm de ajuste).`, 'info', 3500);
  }

  // ---------------------------------------------------------------- avisos, rótulos e indicaciones (panel que flota delante)
  aviso(texto, tipo = 'info', ms = 4200) {
    texto = String(texto || '').replace(/<[^>]+>/g, '');
    if (!texto || /ratón|WASD|tecla|Esc\b|clic|Alt\+F4|F5/i.test(texto)) return;   // instrucciones de teclado: no aplican en VR
    this.avisos.push({ texto, tipo, fin: performance.now() + Math.min(ms, 6000) });
    while (this.avisos.length > 2) this.avisos.shift();
    this.hudFirma = '';
  }
  rotulo(t) { this.textoRotulo = t || null; this.hudFirma = ''; }
  indicacion(t) { if (t !== this.textoIndicacion) { this.textoIndicacion = t; this.hudFirma = ''; } }
  actualizarAvisos() {
    const now = performance.now(), n = this.avisos.length;
    this.avisos = this.avisos.filter(a => a.fin > now);
    if (this.avisos.length !== n) this.hudFirma = '';
    const firma = (this.textoRotulo || '') + '|' + this.avisos.map(a => a.texto).join('|') + '|' + (this.textoIndicacion || '');
    if (firma === this.hudFirma) return;
    this.hudFirma = firma;
    const hay = this.textoRotulo || this.avisos.length || this.textoIndicacion;
    this.hud.visible = !!hay; if (!hay) return;
    this.hud.dibujar(api => {
      let y = 34;
      if (this.textoRotulo) y = api.texto(this.textoRotulo, 40, y, api.W - 80, { tam: 40, color: '#ffffff', peso: 600, centro: true, max: 3 }) + 6;
      for (const a of this.avisos) y = api.texto(a.texto, 40, y, api.W - 80, { tam: 34, color: a.tipo === 'warn' || a.tipo === 'error' ? COLOR.aviso : COLOR.texto, centro: true, max: 2 }) + 4;
      if (this.textoIndicacion) api.texto(this.textoIndicacion, 40, Math.max(y, api.H - 76), api.W - 80, { tam: 34, color: '#5fd38d', peso: 600, centro: true, max: 1 });
    });
  }
  colocarHud(dt) {
    if (!this.hud.visible) { this.hudListo = false; return; }
    const c = this.cam.position, yaw = this.yawCabeza();
    const obj = new THREE.Vector3(c.x - Math.sin(yaw) * 1.3, c.y - 0.32, c.z - Math.cos(yaw) * 1.3);
    const m = this.hud.mesh;
    if (!this.hudListo) { m.position.copy(obj); this.hudListo = true; }
    else {
      const dif = Math.abs(Math.atan2(Math.sin(Math.atan2(-(m.position.x - c.x), -(m.position.z - c.z)) - yaw), Math.cos(Math.atan2(-(m.position.x - c.x), -(m.position.z - c.z)) - yaw)));
      m.position.lerp(obj, 1 - Math.exp(-dt / (dif > 0.6 ? 0.25 : 0.9)));   // sigue la mirada con calma (sin pegarse a la cabeza)
    }
    m.lookAt(this.rig.localToWorld(c.clone()));
  }

  // ---------------------------------------------------------------- integración con la interfaz del juego
  envolverUI() {
    const ui = this.app.ui;
    const envolver = (n, f) => { const o = ui[n].bind(ui); ui[n] = (...args) => { const r = o(...args); if (this.activo) f(...args); return r; }; };
    envolver('toast', (t, tipo, ms) => this.aviso(t, tipo, ms));
    envolver('caption', t => { if (this.modo !== 'vista') this.rotulo(t); });
    envolver('showInfo', (titulo, texto, acciones) => {
      this.info = { titulo, texto, acciones: acciones || [] };
      if (this.menuVisible && this.pagina === 'info') this.dibujarMenu(); else this.abrirMenu('info');
    });
    envolver('hideInfo', () => { if (this.menuVisible && this.pagina === 'info') this.volver(); });
  }

  // ---------------------------------------------------------------- rendimiento: medición y ajuste
  medir(now) {
    const p = this.perf;
    if (p.ultimo) {
      const ms = now - p.ultimo;
      if (ms < 250) { p.ema += (ms - p.ema) * 0.05; p.cuadros++; p.t += ms; p.min = Math.min(p.min, 1000 / Math.max(1, ms)); }
    }
    p.ultimo = now;
    if (p.t > 5000) {
      this.fpsMedidos = Math.round(p.cuadros / (p.t / 1000));
      const objetivo = this.hz || 72;
      console.info(`VR rendimiento · ${this.fpsMedidos} FPS de ${objetivo} Hz · mínimo ${Math.round(p.min)} · ${this.app.renderer.r.info.render.calls} llamadas · ${this.app.exploracion?.inside ? 'túnel PE-3' : 'mundo'}`);
      if (this.fpsMedidos < objetivo * 0.88 && !this.fade) this.reducirDetalle();
      p.t = 0; p.cuadros = 0; p.min = 999;
    }
  }
  reducirDetalle() {
    const a = this.app, p = this.perf;
    const pasos = [
      () => { if ((this.foveacionActual ?? this.perfil.foveacion) >= 1) return false; this.foveacionActual = 1; this.xr.setFoveation(1); return 'foveación máxima'; },
      () => { if (!this.r.shadowMap.enabled) return false; if (this.sombrasPrevias === undefined) this.sombrasPrevias = a.q.shadows; a.q.shadows = 'off'; this.r.shadowMap.enabled = false; return 'sin sombras'; },
      () => { if (this.cam.far <= 5000 || this.modo === 'vista') return false; this.perfil = { ...this.perfil, lejos: 5000 }; this.cam.far = 5000; this.cam.updateProjectionMatrix(); return 'distancia de dibujo menor'; },
    ];
    for (const paso of pasos) { const r = paso(); if (r) { p.pasos++; console.info('VR: se redujo el detalle (' + r + ')'); return; } }
  }
}

function ayudaControles(pref, vr) {
  const giro = vr.giro === 'continuo' ? 'girar (continuo)' : `girar en pasos de ${vr.giro === 'pasos30' ? 30 : 45}°`;
  const menu = vr.manoMenu === 'derecha' ? 'A (mano derecha)' : 'X (mano izquierda)';
  const mov = pref
    ? `• Joystick izquierdo arriba / abajo: avanzar y retroceder.\n• Joystick izquierdo a los lados: ${giro}.\n• Joystick derecho a los lados: paso lateral.`
    : `• Joystick izquierdo: caminar en cualquier dirección.\n• Joystick derecho a los lados: ${giro}.`;
  return `${mov}\n• Mantener pulsado el joystick izquierdo: ir más rápido.\n• Gatillo: seleccionar e interactuar (puertas, ascensor, fichas).\n• Grip: agarrar la manija de una puerta.\n• ${menu}: mostrar u ocultar este menú. Se apunta con la otra mano.\n• B o Y: atrás o terminar el recorrido.\nTambién puede mirar y caminar físicamente.`;
}

// Modelo sencillo del control (sin descargas): empuñadura, anillo de seguimiento, joystick y botones
function modeloControl(mano) {
  const g = new THREE.Group(); g.name = 'control_' + mano;
  const lado = mano === 'left' ? 1 : -1;
  const cuerpo = new THREE.MeshStandardMaterial({ color: 0x24282e, roughness: 0.55, metalness: 0.05 });
  const acento = new THREE.MeshStandardMaterial({ color: mano === 'left' ? 0x3d8bfd : 0xf08c46, roughness: 0.4, emissive: mano === 'left' ? 0x1a3d7a : 0x7a3a12, emissiveIntensity: 0.6 });
  const mango = new THREE.Mesh(new THREE.CapsuleGeometry(0.018, 0.075, 6, 14), cuerpo);
  mango.rotation.x = Math.PI / 2 - 0.5; mango.position.set(0, -0.012, 0.03); g.add(mango);
  const cabeza = new THREE.Mesh(new THREE.CylinderGeometry(0.026, 0.024, 0.022, 24), cuerpo);
  cabeza.position.set(0, 0.012, -0.022); cabeza.rotation.x = -0.35; g.add(cabeza);
  const anillo = new THREE.Mesh(new THREE.TorusGeometry(0.04, 0.005, 8, 36), acento);
  anillo.position.set(0.012 * lado, 0.022, -0.03); anillo.rotation.set(-0.9, 0, 0.25 * lado); g.add(anillo);
  const stick = new THREE.Mesh(new THREE.CylinderGeometry(0.007, 0.007, 0.012, 14), new THREE.MeshStandardMaterial({ color: 0x3a3f46, roughness: 0.7 }));
  stick.position.set(-0.006 * lado, 0.027, -0.028); stick.rotation.x = -0.35; g.add(stick);
  for (const [dx, dz] of [[0.011, -0.012], [0.006, -0.032]]) {
    const b = new THREE.Mesh(new THREE.CylinderGeometry(0.0045, 0.0045, 0.004, 12), acento);
    b.position.set(dx * lado, 0.026, dz); b.rotation.x = -0.35; g.add(b);
  }
  const gatillo = new THREE.Mesh(new THREE.BoxGeometry(0.012, 0.01, 0.022), acento);
  gatillo.position.set(0, -0.006, -0.036); gatillo.rotation.x = 0.5; g.add(gatillo);
  return g;
}
