// Emulador mínimo de WebXR (visor + dos controles Touch) para pruebas automáticas en el navegador de la PC.
// Se inyecta antes de cargar el juego. Las poses y los botones se manejan desde la prueba con window.__xrEmu.
// No reemplaza la prueba física en el visor: sirve para ejercitar el código VR (sesión, controles, menú, locomoción).
(() => {
  const E = window.__xrEmu = {
    cabeza: { x: 0, y: 1.62, z: 0, yaw: 0, pitch: 0 },
    manos: {
      left: { x: -0.2, y: -0.38, z: -0.32, yaw: 0, pitch: -0.25, botones: [0, 0, 0, 0, 0, 0, 0], ejes: [0, 0, 0, 0], conectado: true },
      right: { x: 0.2, y: -0.38, z: -0.32, yaw: 0, pitch: -0.25, botones: [0, 0, 0, 0, 0, 0, 0], ejes: [0, 0, 0, 0], conectado: true },
    },
    vibraciones: 0, cuadros: 0, sesion: null, frecuencia: null,
  };
  const quat = (yaw, pitch) => {            // yaw (Y) y luego pitch (X)
    const cy = Math.cos(yaw / 2), sy = Math.sin(yaw / 2), cp = Math.cos(pitch / 2), sp = Math.sin(pitch / 2);
    return { x: cy * sp, y: sy * cp, z: -sy * sp, w: cy * cp };
  };
  const rotar = (v, q) => {                  // v rotado por q
    const { x, y, z, w } = q, ix = w * v[0] + y * v[2] - z * v[1], iy = w * v[1] + z * v[0] - x * v[2], iz = w * v[2] + x * v[1] - y * v[0], iw = -x * v[0] - y * v[1] - z * v[2];
    return [ix * w + iw * -x + iy * -z - iz * -y, iy * w + iw * -y + iz * -x - ix * -z, iz * w + iw * -z + ix * -y - iy * -x];
  };
  const matriz = (p, q) => {
    const { x, y, z, w } = q, x2 = x + x, y2 = y + y, z2 = z + z, xx = x * x2, xy = x * y2, xz = x * z2, yy = y * y2, yz = y * z2, zz = z * z2, wx = w * x2, wy = w * y2, wz = w * z2;
    return new Float32Array([1 - (yy + zz), xy + wz, xz - wy, 0, xy - wz, 1 - (xx + zz), yz + wx, 0, xz + wy, yz - wx, 1 - (xx + yy), 0, p[0], p[1], p[2], 1]);
  };
  const transform = (p, q) => ({ position: { x: p[0], y: p[1], z: p[2], w: 1 }, orientation: q, matrix: matriz(p, q), inverse: { matrix: matriz([0, 0, 0], q) } });
  const poseCabeza = () => { const c = E.cabeza; return { p: [c.x, c.y, c.z], q: quat(c.yaw, c.pitch) }; };
  const poseMano = m => {                    // relativa a la cabeza (solo yaw), con su propia orientación
    const c = E.cabeza, h = E.manos[m], qy = quat(c.yaw, 0), off = rotar([h.x, h.y, h.z], qy);
    return { p: [c.x + off[0], c.y + off[1], c.z + off[2]], q: quat(h.yaw, h.pitch) };
  };
  const perspectiva = (fov, near, far) => { const f = 1 / Math.tan(fov / 2), nf = 1 / (near - far); return new Float32Array([f, 0, 0, 0, 0, f, 0, 0, 0, 0, (far + near) * nf, -1, 0, 0, 2 * far * near * nf, 0]); };

  class Espacio extends EventTarget { constructor(n) { super(); this.n = n; } getOffsetReferenceSpace() { return this; } }
  const fuentes = {};
  const crearFuente = m => {
    const h = E.manos[m];
    const gp = { id: '', index: -1, connected: true, mapping: 'xr-standard', timestamp: 0,
      get buttons() { return h.botones.map(v => ({ pressed: !!v, touched: !!v, value: v ? 1 : 0 })); },
      get axes() { return h.ejes.slice(); },
      hapticActuators: [{ type: 'vibration', pulse: () => { E.vibraciones++; return Promise.resolve(true); } }] };
    return { handedness: m, targetRayMode: 'tracked-pointer', targetRaySpace: new Espacio(m + '-rayo'), gripSpace: new Espacio(m + '-agarre'), profiles: ['oculus-touch-v3', 'generic-trigger-squeeze-thumbstick'], gamepad: gp };
  };
  class Sesion extends EventTarget {
    constructor() {
      super(); this.renderState = { baseLayer: null, depthNear: 0.1, depthFar: 1000, inlineVerticalFieldOfView: null };
      this.inputSources = []; this.visibilityState = 'visible'; this.supportedFrameRates = new Float32Array([72, 80, 90, 120]); this.frameRate = 72;
      this.enabledFeatures = ['local-floor']; this.environmentBlendMode = 'opaque'; this._cbs = []; this._id = 0; this._fin = false;
      const tick = t => {
        if (this._fin) return;
        const cbs = this._cbs; this._cbs = [];
        const frame = {
          session: this,
          getViewerPose: () => {
            const { p, q } = poseCabeza();
            const ojo = s => { const o = rotar([s * 0.032, 0, 0], q); return { eye: s < 0 ? 'left' : 'right', projectionMatrix: perspectiva(1.7, this.renderState.depthNear, this.renderState.depthFar), transform: transform([p[0] + o[0], p[1] + o[1], p[2] + o[2]], q), recommendedViewportScale: null, requestViewportScale() { } }; };
            return { transform: transform(p, q), views: [ojo(-1), ojo(1)], emulatedPosition: false };
          },
          getPose: (espacio) => {
            const m = espacio.n?.startsWith('left') ? 'left' : espacio.n?.startsWith('right') ? 'right' : null;
            if (!m || !E.manos[m].conectado) return null;
            const { p, q } = poseMano(m);
            return { transform: transform(p, q), emulatedPosition: false };
          },
        };
        E.cuadros++;
        for (const [, cb] of cbs) { try { cb(t, frame); } catch (e) { console.error(e); } }
        requestAnimationFrame(tick);
      };
      requestAnimationFrame(tick);
      setTimeout(() => { this.inputSources = ['left', 'right'].map(m => (fuentes[m] = crearFuente(m))); const ev = new Event('inputsourceschange'); ev.added = this.inputSources.slice(); ev.removed = []; this.dispatchEvent(ev); }, 150);
    }
    requestReferenceSpace(t) { return Promise.resolve(new Espacio(t)); }
    updateRenderState(s) { Object.assign(this.renderState, s); }
    requestAnimationFrame(cb) { const id = ++this._id; this._cbs.push([id, cb]); return id; }
    cancelAnimationFrame(id) { this._cbs = this._cbs.filter(c => c[0] !== id); }
    updateTargetFrameRate(r) { E.frecuencia = r; this.frameRate = r; return Promise.resolve(); }
    end() { if (this._fin) return Promise.resolve(); this._fin = true; this.dispatchEvent(new Event('end')); E.sesion = null; return Promise.resolve(); }
  }
  // desconectar / reconectar una mano (como cuando el control sale del campo de visión o se apaga)
  E.desconectar = m => { const s = E.sesion; if (!s) return; const f = fuentes[m]; s.inputSources = s.inputSources.filter(x => x !== f); E.manos[m].conectado = false; const ev = new Event('inputsourceschange'); ev.added = []; ev.removed = [f]; s.dispatchEvent(ev); };
  E.reconectar = m => { const s = E.sesion; if (!s) return; E.manos[m].conectado = true; const f = fuentes[m] = crearFuente(m); s.inputSources = [...s.inputSources, f]; const ev = new Event('inputsourceschange'); ev.added = [f]; ev.removed = []; s.dispatchEvent(ev); };
  window.XRWebGLLayer = class {
    constructor(session, gl) { this.framebuffer = null; this.framebufferWidth = gl.drawingBufferWidth; this.framebufferHeight = gl.drawingBufferHeight; this.antialias = true; this.ignoreDepthValues = false; this.fixedFoveation = 0; }
    getViewport(view) { const w = this.framebufferWidth / 2; return { x: view.eye === 'left' ? 0 : w, y: 0, width: w, height: this.framebufferHeight }; }
    static getNativeFramebufferScaleFactor() { return 1; }
  };
  for (const C of [window.WebGL2RenderingContext, window.WebGLRenderingContext]) if (C) C.prototype.makeXRCompatible = function () { return Promise.resolve(); };   // sin visor real, el nativo falla
  const xr = { isSessionSupported: m => Promise.resolve(m === 'immersive-vr'), requestSession: m => { const s = new Sesion(); E.sesion = s; return Promise.resolve(s); }, addEventListener() { }, removeEventListener() { } };
  Object.defineProperty(navigator, 'xr', { value: xr, configurable: true });
})();
