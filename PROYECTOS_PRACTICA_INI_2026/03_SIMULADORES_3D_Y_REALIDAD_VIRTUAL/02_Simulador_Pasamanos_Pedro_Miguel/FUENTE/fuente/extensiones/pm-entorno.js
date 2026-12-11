/* Entorno de las esclusas de Pedro Miguel: muros prolongados con los nichos de las hojas, cambio de nivel aguas abajo,
   torre de control, edificios auxiliares, colinas y Puente Centenario. Las compuertas, el agua, el crucero y las
   locomotoras están en pm-compuertas.js y pm-crucero.js; la disposición en pm-disposicion.js.
   Coordenadas: marco local de la esclusa (+x aguas arriba, +z hacia el este). Medidas en metros; las posiciones del
   entorno son aproximadas (ver Documentacion\CAMBIOS_PRUEBAS_LIMITACIONES.txt). */
(function () {
  'use strict';
  const PM = window.PM;
  const E = (PM.entorno = {
    listo: false,
    vis: { edificio: true, puente: true, barco: true, locomotoras: true, agua: true, secundarios: true },
    oculto: false, // "Ocultar entorno": deja solo el pasamanos y su compuerta
    foco: false,   // modo pasamanos: sin barcos, locomotoras ni paisaje lejano (no cambia E.vis)
    grupos: {},
  });
  let P;
  const Pfijos = { anchoCanal: [-70, 120], xPuente: 520, escalaPuente: 0.5 };

  let T, S, F, G, hw, top, zPar0, zPar1, off;
  const mats = {};

  // ------------------------------------------------------------------ utilidades
  function rnd(seed) { let s = seed >>> 0; return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296); }
  function lienzo(w, h, pintar) { const c = document.createElement('canvas'); c.width = w; c.height = h; pintar(c.getContext('2d'), w, h); const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 4; return t; }
  function ruido(g, w, h, n, a, colores, r) { for (let i = 0; i < n; i++) { g.globalAlpha = a * r(); g.fillStyle = colores[(r() * colores.length) | 0]; const s = 1 + r() * 3; g.fillRect(r() * w, r() * h, s, s); } g.globalAlpha = 1; }

  function texturas() {
    const r = rnd(7);
    mats.texMuro = lienzo(512, 512, (g, w, h) => {
      // v = 0 fondo, v = 1 coronamiento. Zonas: siempre sumergida, franja húmeda entre niveles, hormigón seco.
      const vU = (P.nivelSuperior - P.fondo) / (top - P.fondo), vL = (P.nivelInferior - P.fondo) / (top - P.fondo);
      const y = v => h * (1 - v);
      const gr = g.createLinearGradient(0, 0, 0, h);
      gr.addColorStop(0, '#9c978c'); gr.addColorStop(1 - vU - 0.02, '#8a857a'); gr.addColorStop(1 - vU + 0.01, '#5d5a50');
      gr.addColorStop(1 - vL, '#47463e'); gr.addColorStop(1, '#2f302b');
      g.fillStyle = gr; g.fillRect(0, 0, w, h);
      for (let i = 0; i < 70; i++) { const x = r() * w, len = (0.1 + r() * 0.5) * h; g.globalAlpha = 0.05 + r() * 0.12; g.fillStyle = r() < 0.5 ? '#2c2a24' : '#5a5246'; g.fillRect(x, y(1), 2 + r() * 6, len); }
      g.globalAlpha = 0.25; g.fillStyle = '#3d4a2c'; g.fillRect(0, y(vU) - 6, w, 12);
      g.globalAlpha = 0.18; g.fillStyle = '#222'; for (let k = 1; k < 16; k++) g.fillRect(0, y(k / 16), w, 1.5);
      ruido(g, w, h, 4000, 0.25, ['#222', '#bbb', '#6b5f4a'], r);
    });
    mats.texMuro.wrapS = T.RepeatWrapping; mats.texMuro.wrapT = T.ClampToEdgeWrapping;
    mats.texCorona = lienzo(256, 256, (g, w, h) => { g.fillStyle = '#7f7b73'; g.fillRect(0, 0, w, h); ruido(g, w, h, 5000, 0.3, ['#77736b', '#a9a49a', '#858078'], r); g.globalAlpha = 0.25; g.fillStyle = '#7a756b'; g.fillRect(0, h / 2 - 1, w, 2); g.fillRect(w / 2 - 1, 0, 2, h); });
    mats.texCorona.wrapS = mats.texCorona.wrapT = T.RepeatWrapping;
    mats.texHierba = lienzo(256, 256, (g, w, h) => { g.fillStyle = '#6d8550'; g.fillRect(0, 0, w, h); ruido(g, w, h, 9000, 0.35, ['#58703f', '#7f9a5c', '#617a46', '#8aa063'], r); });
    mats.texHierba.wrapS = mats.texHierba.wrapT = T.RepeatWrapping;
    mats.texAsfalto = lienzo(256, 64, (g, w, h) => { g.fillStyle = '#6b6e6f'; g.fillRect(0, 0, w, h); ruido(g, w, h, 3000, 0.3, ['#555', '#888'], r); g.fillStyle = '#d6a915'; for (let x = 0; x < w; x += 64) g.fillRect(x, h / 2 - 1.5, 32, 3); });
    mats.texAsfalto.wrapS = T.RepeatWrapping;
    mats.texCompuerta = lienzo(256, 512, (g, w, h) => {
      g.fillStyle = '#2d3133'; g.fillRect(0, 0, w, h);
      for (let k = 0; k < 18; k++) { const yy = k * h / 18; g.fillStyle = '#3b4043'; g.fillRect(0, yy, w, 5); g.fillStyle = '#1f2224'; g.fillRect(0, yy + 5, w, 2); }
      for (let k = 0; k < 6; k++) { g.fillStyle = '#25292b'; g.fillRect(k * w / 6, 0, 3, h); }
      g.globalAlpha = 0.25; g.fillStyle = '#6a4a32'; for (let i = 0; i < 40; i++) g.fillRect(r() * w, r() * h, 3 + r() * 20, 2 + r() * 30);
      g.globalAlpha = 1; ruido(g, w, h, 2500, 0.2, ['#111', '#555'], r);
    });
    mats.texCompuerta.wrapS = mats.texCompuerta.wrapT = T.RepeatWrapping;
    mats.texTeja = lienzo(256, 256, (g, w, h) => {
      g.fillStyle = '#b34a2f'; g.fillRect(0, 0, w, h);
      for (let yy = 0; yy < h; yy += 16) { g.fillStyle = '#8f3522'; g.fillRect(0, yy, w, 3); for (let x = (yy / 16) % 2 ? 0 : 8; x < w; x += 16) { g.fillStyle = 'rgba(255,190,150,0.18)'; g.fillRect(x + 3, yy + 4, 6, 10); g.fillStyle = 'rgba(80,20,10,0.25)'; g.fillRect(x + 12, yy + 3, 2, 12); } }
      ruido(g, w, h, 1500, 0.2, ['#5a1d10', '#d77a5c'], r);
    });
    mats.texTeja.wrapS = mats.texTeja.wrapT = T.RepeatWrapping;
    mats.texEstuco = lienzo(128, 128, (g, w, h) => { g.fillStyle = '#efeee8'; g.fillRect(0, 0, w, h); ruido(g, w, h, 1500, 0.12, ['#d9d7cf', '#ffffff', '#cfcdc4'], r); });
    mats.texEstuco.wrapS = mats.texEstuco.wrapT = T.RepeatWrapping;
  }

  function materiales() {
    const std = (o) => new T.MeshStandardMaterial(Object.assign({ roughness: 0.9, metalness: 0 }, o));
    Object.assign(mats, {
      cara: std({ map: mats.texMuro, roughness: 1 }),
      corona: std({ map: mats.texCorona, roughness: 1 }),
      hierba: std({ map: mats.texHierba, roughness: 1 }),
      asfalto: std({ map: mats.texAsfalto, roughness: 0.95 }),
      roca: std({ color: '#6f6a5f', roughness: 1 }),
      compuerta: std({ map: mats.texCompuerta, roughness: 0.7, metalness: 0.35 }),
      amarillo: std({ color: '#e2b417', roughness: 0.45, metalness: 0.15 }),
      blanco: std({ map: mats.texEstuco, roughness: 0.92 }),
      azul: std({ color: '#1f4f9a', roughness: 0.6 }),
      teja: std({ map: mats.texTeja, roughness: 0.85 }),
      vidrio: std({ color: '#22323b', roughness: 0.15, metalness: 0.4 }),
      acero: std({ color: '#8c9396', roughness: 0.35, metalness: 0.85 }),
      oscuro: std({ color: '#2a2e31', roughness: 0.6, metalness: 0.4 }),
      inox: std({ color: '#aab0b2', roughness: 0.32, metalness: 0.85 }),
      cascoNegro: std({ color: '#1c232b', roughness: 0.55, metalness: 0.2 }),
      cascoRojo: std({ color: '#9b2a20', roughness: 0.6 }),
      cubierta: std({ color: '#3f7a4f', roughness: 0.7 }),
      superestructura: std({ color: '#f1f1ee', roughness: 0.6 }),
      naranja: std({ color: '#e0661f', roughness: 0.5 }),
      tronco: std({ color: '#5a4636', roughness: 1 }),
      copa: std({ color: '#3f6b35', roughness: 1, flatShading: true }),
      cable: new T.LineBasicMaterial({ color: '#d9d4c3' }),
    });
  }

  // Geometrías combinadas: lista de {geo, mat, matrix} → una malla por material (menos llamadas de dibujo).
  class Lote {
    constructor() { this.por = new Map(); }
    add(geo, mat, matrix) { const g = (geo.index ? geo.toNonIndexed() : geo.clone()); if (matrix) g.applyMatrix4(matrix); if (!g.attributes.uv) g.setAttribute('uv', new T.BufferAttribute(new Float32Array(g.attributes.position.count * 2), 2)); if (!g.attributes.normal) g.computeVertexNormals(); for (const k of Object.keys(g.attributes)) if (!['position', 'normal', 'uv'].includes(k)) g.deleteAttribute(k); (this.por.get(mat) || this.por.set(mat, []).get(mat)).push(g); }
    caja(mat, cx, cy, cz, sx, sy, sz, ry = 0) { const m = new T.Matrix4().compose(new T.Vector3(cx, cy, cz), new T.Quaternion().setFromAxisAngle(new T.Vector3(0, 1, 0), ry), new T.Vector3(sx, sy, sz)); this.add(Lote.cubo || (Lote.cubo = new T.BoxGeometry(1, 1, 1)), mat, m); }
    tubo(mat, a, b, r, seg = 8) { const A = new T.Vector3(...a), B = new T.Vector3(...b), d = B.clone().sub(A), L = d.length(); if (L < 1e-4) return; const m = new T.Matrix4().compose(A.clone().add(B).multiplyScalar(0.5), new T.Quaternion().setFromUnitVectors(new T.Vector3(0, 1, 0), d.divideScalar(L)), new T.Vector3(r, L, r)); this.add(new T.CylinderGeometry(1, 1, 1, seg, 1), mat, m); }
    mallas(sombras = true) {
      const out = [];
      for (const [mat, lista] of this.por) {
        let n = 0; for (const g of lista) n += g.attributes.position.count;
        const pos = new Float32Array(n * 3), nor = new Float32Array(n * 3), uv = new Float32Array(n * 2); let o = 0;
        for (const g of lista) { pos.set(g.attributes.position.array, o * 3); nor.set(g.attributes.normal.array, o * 3); uv.set(g.attributes.uv.array, o * 2); o += g.attributes.position.count; g.dispose(); }
        const geo = new T.BufferGeometry(); geo.setAttribute('position', new T.BufferAttribute(pos, 3)); geo.setAttribute('normal', new T.BufferAttribute(nor, 3)); geo.setAttribute('uv', new T.BufferAttribute(uv, 2)); geo.computeBoundingSphere(); geo.computeBoundingBox();
        const m = new T.Mesh(geo, mat); m.castShadow = sombras; m.receiveShadow = true; m.userData.noCollide = true; m.raycast = () => {}; out.push(m);
      }
      return out;
    }
  }

  // Caja con UV métricas: caras laterales usan la textura de muro (v = altura relativa entre fondo y coronamiento).
  function cajaMuro(lote, x0, x1, y0, y1, z0, z1, caras = 'tsSZ') {
    const pos = [], nor = [], uv = [];
    const H = top - P.fondo, vy = y => (y - P.fondo) / H;
    const quad = (a, b, c, d, n, ua, ub, uc, ud) => { for (const [p, u] of [[a, ua], [b, ub], [c, uc], [a, ua], [c, uc], [d, ud]]) { pos.push(...p); nor.push(...n); uv.push(...u); } };
    if (caras.includes('t')) quad([x0, y1, z1], [x1, y1, z1], [x1, y1, z0], [x0, y1, z0], [0, 1, 0], [x0 / 6, z1 / 6], [x1 / 6, z1 / 6], [x1 / 6, z0 / 6], [x0 / 6, z0 / 6]);
    const lado = (pa, pb, n, ua, ub) => quad([pa[0], y0, pa[1]], [pb[0], y0, pb[1]], [pb[0], y1, pb[1]], [pa[0], y1, pa[1]], n, [ua, vy(y0)], [ub, vy(y0)], [ub, vy(y1)], [ua, vy(y1)]);
    if (caras.includes('s')) lado([x1, z0], [x0, z0], [0, 0, -1], x1 / 8, x0 / 8);
    if (caras.includes('S')) lado([x0, z1], [x1, z1], [0, 0, 1], x0 / 8, x1 / 8);
    if (caras.includes('x')) lado([x0, z0], [x0, z1], [-1, 0, 0], z0 / 8, z1 / 8);
    if (caras.includes('X')) lado([x1, z1], [x1, z0], [1, 0, 0], z1 / 8, z0 / 8);
    const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new T.Float32BufferAttribute(nor, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(uv, 2));
    // la corona usa su propio material: se separa en dos geometrías
    const nTop = caras.includes('t') ? 6 : 0;
    if (nTop) { const gt = new T.BufferGeometry(); gt.setAttribute('position', new T.Float32BufferAttribute(pos.slice(0, 18), 3)); gt.setAttribute('normal', new T.Float32BufferAttribute(nor.slice(0, 18), 3)); gt.setAttribute('uv', new T.Float32BufferAttribute(uv.slice(0, 12), 2)); lote.add(gt, mats.corona); }
    if (pos.length > 18 * (nTop ? 1 : 0)) { const gs = new T.BufferGeometry(); gs.setAttribute('position', new T.Float32BufferAttribute(pos.slice(nTop * 3), 3)); gs.setAttribute('normal', new T.Float32BufferAttribute(nor.slice(nTop * 3), 3)); gs.setAttribute('uv', new T.Float32BufferAttribute(uv.slice(nTop * 2), 2)); lote.add(gs, mats.cara); }
  }
  function plano(lote, mat, x0, x1, z0, z1, y, rep = 8) {
    const g = new T.BufferGeometry();
    const p = [x0, y, z1, x1, y, z1, x1, y, z0, x0, y, z1, x1, y, z0, x0, y, z0];
    const u = [x0 / rep, z1 / rep, x1 / rep, z1 / rep, x1 / rep, z0 / rep, x0 / rep, z1 / rep, x1 / rep, z0 / rep, x0 / rep, z0 / rep];
    g.setAttribute('position', new T.Float32BufferAttribute(p, 3)); g.setAttribute('normal', new T.Float32BufferAttribute([0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0], 3)); g.setAttribute('uv', new T.Float32BufferAttribute(u, 2));
    lote.add(g, mat);
  }
  function grupo(nombre, padre = G) { const g = new T.Group(); g.name = nombre; padre.add(g); return g; }
  function agregar(g, mallas) { mallas.forEach(m => g.add(m)); return mallas; }
  const neblina = (hex, f) => new T.Color(hex).lerp(new T.Color('#c3d1de'), f);

  // ------------------------------------------------------------------ prisma con coronamiento en pendiente (rampa de los muros)
  function prismaMuro(lote, x0, x1, y0, yt0, yt1, z0, z1) {
    const pos = [], uv = [];
    const v = [[x0, y0, z0], [x1, y0, z0], [x1, yt1, z0], [x0, yt0, z0], [x0, y0, z1], [x1, y0, z1], [x1, yt1, z1], [x0, yt0, z1]];
    const H = top - P.fondo, vy = y => (y - P.fondo) / H;
    const q = (a, b, cc, d, mat, nx, ny, nz) => {
      let idx = [a, b, cc, a, cc, d];
      const A = new T.Vector3(...v[a]), B = new T.Vector3(...v[b]), Cc = new T.Vector3(...v[cc]);
      const n = B.clone().sub(A).cross(Cc.clone().sub(A));
      if (n.x * nx + n.y * ny + n.z * nz < 0) idx = [a, cc, b, a, d, cc];
      const g = new T.BufferGeometry(); const p = idx.map(i => v[i]).flat(); const u = idx.map(i => v[i]).map(w => [(w[0] + w[2]) / 8, vy(w[1])]).flat();
      g.setAttribute('position', new T.Float32BufferAttribute(p, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(u, 2)); g.computeVertexNormals(); lote.add(g, mat);
    };
    q(3, 2, 6, 7, mats.corona, 0, 1, 0); q(0, 3, 7, 4, mats.cara, -1, 0, 0); q(1, 5, 6, 2, mats.cara, 1, 0, 0); q(0, 1, 2, 3, mats.cara, 0, 0, -1); q(4, 7, 6, 5, mats.cara, 0, 0, 1);
    void pos; void uv;
  }
  // muro entre x0 y x1 con los nichos de las hojas y las cámaras de sus cilindros restados (piezas con coronamiento según
  // el perfil)
  function muro(lote, x0, x1, z0, z1, huecos, yBase) {
    const piezas = PM.restarCajas({ x0, x1, y0: yBase, y1: top + 1, z0, z1 }, huecos);
    const [r0, r1] = P.rampa;
    for (const p of piezas) {
      // se trocea en el tramo de la rampa para seguir el perfil
      const cortes = [p.x0, ...[r1, r0].filter(x => x > p.x0 && x < p.x1), p.x1];
      for (let k = 0; k < cortes.length - 1; k++) {
        const a = cortes[k], b = cortes[k + 1];
        const ya = PM.disp.yCorona(a), yb = PM.disp.yCorona(b);
        if (Math.abs(ya - yb) < 1e-4) cajaMuro(lote, a, b, p.y0, ya, p.z0, p.z1, 'tsSxX');
        else prismaMuro(lote, a, b, p.y0, ya, yb, p.z0, p.z1);
      }
    }
  }

  // ------------------------------------------------------------------ estructura: muros, fondos, umbral, tierra
  function construirEstructura() {
    const g = (E.grupos.estructura = grupo('PM_ESTRUCTURA'));
    const L = new Lote();
    const c = PM.disp.calcular();
    const muros = [[-hw - 12, -hw], [hw, hw + 18], [zPar1, zPar1 + 12]];
    const tramos = [[P.xMuroIni, -76], [76, P.xMuroFin]];
    const nichosDe = (z0, z1) => c.hojas.flatMap(h => [{ x0: h.nicho.x0, x1: h.nicho.x1, y0: -60, y1: top + 5, z0: h.nicho.z0, z1: h.nicho.z1 }, h.cil.cav]).filter(n => n.z1 > z0 - 0.01 && n.z0 < z1 + 0.01);
    for (const [z0, z1] of muros) for (const [x0, x1] of tramos) muro(L, x0, x1, z0, z1, nichosDe(z0, z1), P.fondo);
    // caras profundas bajo los muros originales (de −2,49 m al fondo), sin los nichos de G1 y G2
    const yb = (S.world && typeof S.world.ground === 'number') ? S.world.ground : -2.49;
    for (const [z, cara] of [[-hw, 'S'], [hw, 's'], [hw + 18, 'S'], [zPar1, 's']]) {
      const dz = cara === 'S' ? -0.4 : 0.4;
      const ns = c.hojas.map(h => h.nicho).filter(n => n.z0 <= z + 0.01 && n.z1 >= z - 0.01 && n.x1 > -76 && n.x0 < 76);
      const piezas = PM.restarCajas({ x0: -76, x1: 76, y0: P.fondo, y1: yb + 0.05, z0: Math.min(z, z + dz), z1: Math.max(z, z + dz) }, ns.map(n => ({ x0: n.x0, x1: n.x1, y0: -60, y1: 10, z0: n.z0 - 1, z1: n.z1 + 1 })));
      for (const p of piezas) cajaMuro(L, p.x0, p.x1, p.y0, p.y1, p.z0, p.z1, cara);
    }
    // paredes interiores de los nichos de G1 y G2 bajo el muro original (de la cota −2,49 m hacia abajo)
    for (const h of c.hojas.filter(x => x.nicho.x0 < 76 && x.nicho.x1 > -76)) {
      const n = h.nicho, ybot = (h.conjunto === 'G1' || h.conjunto === 'G2') ? P.umbral - 0.5 : P.fondo;
      const zBack = h.sig < 0 ? n.z0 : n.z1, zFace = h.zF;
      cajaMuro(L, n.x0, n.x1, ybot, yb + 0.05, Math.min(zBack, zBack + h.sig * 0.4), Math.max(zBack, zBack + h.sig * 0.4), h.sig < 0 ? 'S' : 's');
      for (const [x, cara] of [[n.x0, 'X'], [n.x1, 'x']]) cajaMuro(L, cara === 'X' ? x - 0.4 : x, cara === 'X' ? x : x + 0.4, ybot, yb + 0.05, n.z0, n.z1, cara);
      void zFace;
    }
    // fondos de los nichos y de las cámaras fuera del plano original, umbral aguas arriba
    for (const h of c.hojas) { const n = h.nicho; plano(L, mats.roca, n.x0, n.x1, n.z0, n.z1, (h.conjunto === 'G1' || h.conjunto === 'G2') ? P.umbral - 0.02 : P.fondo + 0.01, 6); }
    for (const [z0, z1] of [[-hw, hw], [zPar0, zPar1]]) {
      plano(L, mats.roca, P.xMuroIni, -80, z0, z1, P.fondo, 6); plano(L, mats.roca, 80, P.xMuroFin, z0, z1, P.fondo, 6);
      plano(L, mats.roca, 11, P.xMuroFin, z0, z1, P.umbral, 6);
      cajaMuro(L, -1.5, 11, P.fondo, P.umbral, z0, z1, 'tx');
    }
    // tierra (hierba) siguiendo el perfil del coronamiento, carreteras y taludes hacia el lago y el corte
    const zs0 = -hw - 12, zn0 = zPar1 + 12, xa = P.xMuroIni, xc = P.xMuroFin, X = 1100;
    const [r0, r1] = P.rampa;
    const franjas = [[xa, r1], [r1, r0], [r0, X]];
    const planoPerfil = (mat, x0, x1, z0, z1, dy, rep) => {
      const ya = PM.disp.yCorona(x0) + dy, yb2 = PM.disp.yCorona(x1) + dy;
      const gg = new T.BufferGeometry(); const p = [x0, ya, z1, x1, yb2, z1, x1, yb2, z0, x0, ya, z1, x1, yb2, z0, x0, ya, z0];
      const u = [x0 / rep, z1 / rep, x1 / rep, z1 / rep, x1 / rep, z0 / rep, x0 / rep, z1 / rep, x1 / rep, z0 / rep, x0 / rep, z0 / rep];
      gg.setAttribute('position', new T.Float32BufferAttribute(p, 3)); gg.setAttribute('uv', new T.Float32BufferAttribute(u, 2)); gg.computeVertexNormals(); L.add(gg, mat);
    };
    for (const [x0, x1] of franjas) {
      const xx0 = Math.max(x0, xa), xx1 = Math.min(x1, X); if (xx1 <= xx0) continue;
      // junto a los muros (fuera del tramo original de ±76 m)
      for (const [z0, z1] of [[zs0 - 60, zs0], [zn0, zn0 + 60]]) {
        if (xx1 <= -76 || xx0 >= 76) planoPerfil(mats.hierba, Math.max(xx0, xa), Math.min(xx1, xc > xx1 ? xx1 : xc), z0, z1, -0.02, 10);
        else { if (xx0 < -76) planoPerfil(mats.hierba, xx0, -76, z0, z1, -0.02, 10); if (xx1 > 76) planoPerfil(mats.hierba, 76, Math.min(xx1, xc), z0, z1, -0.02, 10); }
      }
      planoPerfil(mats.hierba, xx0, xx1, -800, zs0 - 60, -0.02, 10);
      planoPerfil(mats.hierba, xx0, xx1, zn0 + 60, 900, -0.02, 10);
      for (const zr of [zs0 - 9, zn0 + 1]) { if (xx1 <= -76) planoPerfil(mats.asfalto, xx0, xx1, zr, zr + 8, 0.005, 8); else if (xx0 >= 76 && xx0 < xc) planoPerfil(mats.asfalto, xx0, Math.min(xx1, xc), zr, zr + 8, 0.005, 8); else if (xx0 < -76) planoPerfil(mats.asfalto, xx0, -76, zr, zr + 8, 0.005, 8); }
    }
    plano(L, mats.hierba, xc, X, zs0 - 60, Pfijos.anchoCanal[0], top - 0.02, 10);
    plano(L, mats.hierba, xc, X, Pfijos.anchoCanal[1], zn0 + 60, top - 0.02, 10);
    const talud = (x0, x1, z0, z1, ya, yb2, eje) => {
      const g2 = new T.BufferGeometry(); let p;
      if (eje === 'x') p = [x0, ya, z0, x0, ya, z1, x1, yb2, z1, x0, ya, z0, x1, yb2, z1, x1, yb2, z0];
      else p = [x0, ya, z0, x1, ya, z0, x1, yb2, z1, x0, ya, z0, x1, yb2, z1, x0, yb2, z1];
      const n0 = new T.Vector3(p[3] - p[0], p[4] - p[1], p[5] - p[2]).cross(new T.Vector3(p[6] - p[0], p[7] - p[1], p[8] - p[2]));
      if (n0.y < 0) for (let i = 0; i < p.length; i += 9) for (let k = 0; k < 3; k++) { const t = p[i + 3 + k]; p[i + 3 + k] = p[i + 6 + k]; p[i + 6 + k] = t; }
      g2.setAttribute('position', new T.Float32BufferAttribute(p, 3)); g2.computeVertexNormals(); L.add(g2, mats.roca);
    };
    for (const [z0, z1] of [[-800, zs0], [zn0, 900]]) talud(xa, xa - 14, z0, z1, PM.disp.yCorona(xa) - 0.02, P.nivelInferior - 2, 'x');
    talud(xc, X, Pfijos.anchoCanal[0], Pfijos.anchoCanal[0] + 6, top - 0.02, P.nivelSuperior - 3, 'z');
    talud(xc, X, Pfijos.anchoCanal[1], Pfijos.anchoCanal[1] - 6, top - 0.02, P.nivelSuperior - 3, 'z');
    // Muros guía de la isla central y morros redondeados, según las vistas del conjunto.
    for (const [base,dir,len] of [[P.xMuroFin,1,68],[P.xMuroIni,-1,82]]) {
      const zc=hw+9, y=PM.disp.yCorona(base), tip=base+dir*len, sh=new T.Shape();
      sh.moveTo(base,-(zc-9));sh.lineTo(tip,-(zc-9));
      sh.bezierCurveTo(tip+dir*12,-(zc-9),tip+dir*12,-(zc+9),tip,-(zc+9));
      sh.lineTo(base,-(zc+9));sh.closePath();
      const geo=new T.ExtrudeGeometry(sh,{depth:y-P.fondo,bevelEnabled:false,curveSegments:16,material:0,extrudeMaterial:1});geo.rotateX(-Math.PI/2);geo.translate(0,P.fondo,0);
      const nose=new T.Mesh(geo,[mats.corona,mats.cara]);nose.name='PM_MURO_GUIA_'+(dir>0?'CORTE':'LAGO');nose.receiveShadow=true;nose.userData.noCollide=true;nose.raycast=()=>{};g.add(nose);(E.morros||(E.morros=[])).push(nose);
      for(let d=3;d<len-5;d+=9)for(const side of [-1,1]){
        const x=base+dir*d,z=zc+side*8.5;
        const bollard=new T.Mesh(new T.CylinderGeometry(.24,.33,.65,8),mats.oscuro||mats.roca);bollard.position.set(x,y+.325,z);g.add(bollard);
      }
      const hut=new T.Mesh(new T.BoxGeometry(4,2.8,5),mats.blanco);hut.position.set(tip-dir*14,y+1.4,zc);g.add(hut);
      const roof=new T.Mesh(new T.ConeGeometry(4,1.1,4),mats.teja||mats.corona);roof.rotation.y=Math.PI/4;roof.scale.z=1.15;roof.position.set(tip-dir*14,y+3.2,zc);g.add(roof);
    }
    agregar(g, L.mallas(false));
    // superficies caminables del coronamiento de las prolongaciones (siguiendo la rampa)
    E.caminables = [];
    for(const nose of E.morros||[]){const m=new T.Mesh(nose.geometry,new T.MeshBasicMaterial({visible:false}));m.userData={walkable:true,solid:true,pmCaminable:true};m.visible=false;g.add(m);E.caminables.push(m);}
    for (const [z0, z1] of muros) for (const [x0, x1] of tramos) {
      const cortes = [x0, ...[r1, r0].filter(x => x > x0 && x < x1), x1];
      for (let k = 0; k < cortes.length - 1; k++) {
        const a = cortes[k], b = cortes[k + 1], ya = PM.disp.yCorona(a), yb2 = PM.disp.yCorona(b);
        const m = new T.Mesh(new T.BoxGeometry(Math.hypot(b - a, yb2 - ya), 0.2, z1 - z0), new T.MeshBasicMaterial({ visible: false }));
        m.position.set((a + b) / 2, (ya + yb2) / 2 - 0.1, (z0 + z1) / 2); m.rotation.z = Math.atan2(yb2 - ya, b - a);
        m.userData = { walkable: true, solid: true, pmCaminable: true }; m.visible = false; g.add(m); E.caminables.push(m);
      }
    }
  }

  // ------------------------------------------------------------------ torre de control (fotos IMG-0009, IMG-0011 y video WA0006)
  function letrero(lineas, ancho, alto, fondo = '#f4f3ee', tinta = '#3a4048') {
    const tex = lienzo(512, Math.round(512 * alto / ancho), (g, w, h) => {
      g.fillStyle = fondo; g.fillRect(0, 0, w, h); g.strokeStyle = '#b9b6ad'; g.lineWidth = 6; g.strokeRect(6, 6, w - 12, h - 12);
      g.fillStyle = tinta; g.textAlign = 'center'; g.textBaseline = 'middle';
      lineas.forEach((t, i) => { g.font = `${i ? 400 : 600} ${Math.round(h / (lineas.length + 1.2))}px "Times New Roman", serif`; g.fillText(t, w / 2, h * (i + 1) / (lineas.length + 1)); });
    });
    return new T.Mesh(new T.PlaneGeometry(ancho, alto), new T.MeshStandardMaterial({ map: tex, roughness: 0.8 }));
  }
  function tejado(lote, x0, x1, z0, z1, y0, alto, mat) {
    // cubierta a cuatro aguas con cumbrera en la dirección más larga
    const lx = x1 - x0, lz = z1 - z0, cx = (x0 + x1) / 2, cz = (z0 + z1) / 2;
    const largoX = lx >= lz, mitad = Math.min(lx, lz) / 2;
    const r0 = largoX ? [x0 + mitad, y0 + alto, cz] : [cx, y0 + alto, z0 + mitad];
    const r1 = largoX ? [x1 - mitad, y0 + alto, cz] : [cx, y0 + alto, z1 - mitad];
    const c = [[x0, y0, z0], [x1, y0, z0], [x1, y0, z1], [x0, y0, z1]];
    const tris = largoX
      ? [[c[0], c[1], r1], [c[0], r1, r0], [c[2], c[3], r0], [c[2], r0, r1], [c[1], c[2], r1], [c[3], c[0], r0]]
      : [[c[1], c[2], r1], [c[1], r1, r0], [c[3], c[0], r0], [c[3], r0, r1], [c[0], c[1], r0], [c[2], c[3], r1]];
    const pos = [], uv = [];
    for (let t of tris) {
      const a = new T.Vector3(...t[0]), b = new T.Vector3(...t[1]), d = new T.Vector3(...t[2]);
      if (b.clone().sub(a).cross(d.clone().sub(a)).y < 0) t = [t[0], t[2], t[1]];
      for (const p of t) { pos.push(...p); uv.push((largoX ? p[0] : p[2]) / 2.2, (p[1] - y0) / 1.2 + (largoX ? p[2] : p[0]) / 2.2); }
    }
    const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(uv, 2)); g.computeVertexNormals();
    lote.add(g, mat);
  }
  // logotipo del Canal de Panamá (recursoslogo_canal_de_panama.png, incrustado en la construcción): se usa la parte de
  // la imagen de 600 × 600 px que tiene la estrella y el texto, con su fondo transparente
  function logotipo(ancho) {
    const RECORTE = [0, 125, 600, 350], el = document.getElementById('pm-logo-canal');
    const cv = document.createElement('canvas'); cv.width = 1024; cv.height = Math.round(1024 * RECORTE[3] / RECORTE[2]);
    const tex = new T.CanvasTexture(cv); tex.colorSpace = T.SRGBColorSpace; tex.anisotropy = 4;
    if (el) { const img = new Image(); img.onload = () => { cv.getContext('2d').drawImage(img, ...RECORTE, 0, 0, cv.width, cv.height); tex.needsUpdate = true; }; img.src = 'data:image/png;base64,' + el.textContent.trim(); }
    return new T.Mesh(new T.PlaneGeometry(ancho, ancho * RECORTE[3] / RECORTE[2]), new T.MeshStandardMaterial({ map: tex, transparent: true, roughness: 0.8 }));
  }
  function construirCasa() {
    const cg = window.__pmCasaGeo; if (!cg) return;
    const g = (E.grupos.edificio = grupo('PM_TORRE_CONTROL_PEDRO_MIGUEL'));
    // la torre queda entre las dos vías de remolque de la isla (fondo reducido a 6,3 m; frente de 8,2 m como el modelo)
    const z0 = hw + P.viaDist + 1.475 + 0.2, z1 = z0 + 6.3, dz = z0 - cg.z0;
    const x0 = cg.x0, x1 = cg.x1, a = cg.top, N = cg.N, B = cg.B, cx = cg.cx, zm = (z0 + z1) / 2;
    E.torre = { x0, x1, z0, z1, dz };
    const L = new Lote(), sol = new Lote();
    const e = 0.3, aw = 2.6, ah = 3.3;                               // arco de paso (atraviesa la planta baja a lo largo de la isla)
    // planta baja: dos bloques a los lados del paso, fachadas cortas con el gran arco
    for (const [za, zb] of [[z0, zm - aw / 2 - 0.15], [zm + aw / 2 + 0.15, z1]]) {
      sol.add(new T.BoxGeometry(x1 - x0, N, zb - za), mats.blanco, new T.Matrix4().makeTranslation(cx, a + N / 2, (za + zb) / 2));
    }
    const fachadaArco = x => {
      const s = new T.Shape(); s.moveTo(zm - aw / 2 - 0.15, 0); s.lineTo(zm - aw / 2, 0); s.lineTo(zm - aw / 2, ah - aw / 2); s.absarc(zm, ah - aw / 2, aw / 2, Math.PI, 0, true); s.lineTo(zm + aw / 2, 0); s.lineTo(zm + aw / 2 + 0.15, 0); s.lineTo(zm + aw / 2 + 0.15, N); s.lineTo(zm - aw / 2 - 0.15, N); s.closePath();
      const gg = new T.ExtrudeGeometry(s, { depth: x1 - x0, bevelEnabled: false, curveSegments: 16 });
      gg.rotateY(-Math.PI / 2); gg.translate(x1, a, 0); return gg;
    };
    sol.add(fachadaArco(), mats.blanco);
    // zócalo azul, ventanas en arco y puerta en arco en la fachada larga (hacia la vía oeste), logotipo
    const zo = 0.6;
    L.caja(mats.azul, cx, a + zo / 2, z0 - 0.02, x1 - x0 + 0.06, zo, 0.05);
    L.caja(mats.azul, cx, a + zo / 2, z1 + 0.02, x1 - x0 + 0.06, zo, 0.05);
    for (const xx of [x0 - 0.02, x1 + 0.02]) { L.caja(mats.azul, xx, a + zo / 2, (z0 + zm - aw / 2 - 0.15) / 2, 0.05, zo, zm - aw / 2 - 0.15 - z0); L.caja(mats.azul, xx, a + zo / 2, (z1 + zm + aw / 2 + 0.15) / 2, 0.05, zo, z1 - zm - aw / 2 - 0.15); }
    const arco = (w, h) => { const s = new T.Shape(); s.moveTo(-w / 2, 0); s.lineTo(w / 2, 0); s.lineTo(w / 2, h - w / 2); s.absarc(0, h - w / 2, w / 2, 0, Math.PI, false); s.closePath(); return new T.ShapeGeometry(s, 12); };
    const vano = (px, pz, ry, w, h, y) => L.add(arco(w, h), mats.vidrio, new T.Matrix4().compose(new T.Vector3(px, a + y, pz), new T.Quaternion().setFromAxisAngle(new T.Vector3(0, 1, 0), ry), new T.Vector3(1, 1, 1)));
    vano(cx - 2.6, z0 - 0.02, Math.PI, 1.2, 2.4, 0.9); vano(cx + 2.6, z0 - 0.02, Math.PI, 1.4, 3.0, 0);
    vano(cx - 2.6, z1 + 0.02, 0, 1.2, 2.4, 0.9); vano(cx + 2.6, z1 + 0.02, 0, 1.2, 2.4, 0.9);
    const logo = logotipo(2.4); logo.position.set(cx, a + 2.45, z0 - 0.03); logo.rotation.y = Math.PI; g.add(logo);
    // rótulo «PEDRO MIGUEL» sobre el arco de la fachada corta de aguas abajo
    const placa = letrero(['PEDRO MIGUEL'], 2.6, 0.42, 'rgba(0,0,0,0)', '#3a4048'); placa.material.transparent = true; placa.position.set(x0 - 0.03, a + 3.65, zm); placa.rotation.y = -Math.PI / 2; g.add(placa);
    // losa con faja azul y piso superior en voladizo con ventanas
    const vo = 0.55, yL = a + N;
    L.caja(mats.blanco, cx, yL + 0.13, zm, x1 - x0 + 2 * vo + 0.3, 0.26, z1 - z0 + 2 * vo + 0.3);
    for (const [px, pz, sx, sz] of [[cx, z0 - vo - 0.16, x1 - x0 + 2 * vo + 0.34, 0.03], [cx, z1 + vo + 0.16, x1 - x0 + 2 * vo + 0.34, 0.03], [x0 - vo - 0.16, zm, 0.03, z1 - z0 + 2 * vo + 0.34], [x1 + vo + 0.16, zm, 0.03, z1 - z0 + 2 * vo + 0.34]]) L.caja(mats.azul, px, yL + 0.13, pz, sx, 0.28, sz);
    const ux0 = x0 - vo, ux1 = x1 + vo, uz0 = z0 - vo, uz1 = z1 + vo, yU = yL + 0.26;
    L.caja(mats.blanco, cx, yU + B / 2, zm, ux1 - ux0, B, uz1 - uz0);
    const yv = yU + 1.5;
    for (let k = 0; k < 8; k++) { const px = ux0 + 0.9 + k * (ux1 - ux0 - 1.8) / 7; L.caja(mats.vidrio, px, yv, uz0 - 0.02, 0.62, 0.75, 0.03); L.caja(mats.vidrio, px, yv, uz1 + 0.02, 0.62, 0.75, 0.03); }
    for (let k = 0; k < 5; k++) { const pz = uz0 + 0.9 + k * (uz1 - uz0 - 1.8) / 4; L.caja(mats.vidrio, ux0 - 0.02, yv, pz, 0.03, 0.85, 0.9); L.caja(mats.vidrio, ux1 + 0.02, yv, pz, 0.03, 0.85, 0.9); }
    L.caja(mats.azul, cx, yU + 0.42, uz0 - 0.03, ux1 - ux0, 0.1, 0.03); L.caja(mats.azul, cx, yU + 0.42, uz1 + 0.03, ux1 - ux0, 0.1, 0.03);
    // alero ancho y cubierta de teja a cuatro aguas con linterna
    const ae = 0.95, yA = yU + B;
    L.caja(mats.blanco, cx, yA + 0.1, zm, ux1 - ux0 + 2 * ae, 0.2, uz1 - uz0 + 2 * ae);
    tejado(L, ux0 - ae, ux1 + ae, uz0 - ae, uz1 + ae, yA + 0.2, 1.6, mats.teja);
    const lx0 = cx - 2.0, lx1 = cx + 2.0, lz0 = zm - 1.5, lz1 = zm + 1.5, yLi = yA + 1.2;
    L.caja(mats.blanco, cx, yLi + 0.4, zm, lx1 - lx0, 0.8, lz1 - lz0);
    tejado(L, lx0 - 0.5, lx1 + 0.5, lz0 - 0.5, lz1 + 0.5, yLi + 0.8, 0.9, mats.teja);
    // escalera exterior naranja con cerramiento de lamas, junto a la fachada larga de la vía este, hasta el balcón
    const sx0 = x0 + 0.6, sx1 = x1 - 1.6, zs = z1 + 0.65, n = 18;
    for (let k = 0; k < n; k++) { const f = (k + 0.5) / n; L.caja(mats.naranja, sx0 + (sx1 - sx0) * f, a + f * (N + 0.26), zs, 0.32, 0.05, 1.0); }
    for (const dzz of [-0.5, 0.5]) { L.tubo(mats.naranja, [sx0, a + 1.0, zs + dzz], [sx1, a + N + 1.26, zs + dzz], 0.035); L.tubo(mats.naranja, [sx0, a, zs + dzz], [sx1, a + N + 0.26, zs + dzz], 0.06); }
    for (let k = 0; k <= 12; k++) { const f = k / 12, x = sx0 + (sx1 - sx0) * f; L.caja(mats.naranja, x, a + f * (N + 0.26) / 2, zs + 0.52, 0.05, f * (N + 0.26), 0.04); }
    L.caja(mats.naranja, (sx1 + x1 + vo) / 2, a + N + 0.26, zs, x1 + vo - sx1, 0.06, 1.1);
    agregar(g, L.mallas());
    const solidos = agregar(g, sol.mallas());
    solidos.forEach(m => { m.userData = { solid: true, pmSolido: true }; m.raycast = T.Mesh.prototype.raycast; });
    E.solidosCasa = solidos;
  }

  // ------------------------------------------------------------------ edificios auxiliares, alumbrado, barandas, árboles
  function edificioBajo(L, cx, cz, lx, lz, alto, puertas = 0, rot = 0) {
    (E.edificios = E.edificios || []).push([cx, cz, lx / 2, lz / 2]);
    const m = new T.Matrix4().makeRotationY(rot).setPosition(cx, 0, cz);
    const sub = new Lote();
    sub.caja(mats.blanco, 0, top + alto / 2, 0, lx, alto, lz);
    sub.caja(mats.azul, 0, top + 0.3, 0, lx + 0.06, 0.6, lz + 0.06);
    for (let k = 0; k < puertas; k++) { const px = -lx / 2 + (k + 0.5) * lx / puertas; sub.caja(mats.oscuro, px, top + 1.9, -lz / 2 - 0.02, Math.min(3.6, lx / puertas - 1.2), 3.6, 0.04); }
    for (let k = 0; k < Math.floor(lx / 4); k++) sub.caja(mats.vidrio, -lx / 2 + 2 + k * 4, top + alto - 1, lz / 2 + 0.02, 1.4, 0.8, 0.04);
    sub.caja(mats.blanco, 0, top + alto + 0.08, 0, lx + 1.2, 0.16, lz + 1.2);
    tejado(sub, -lx / 2 - 0.6, lx / 2 + 0.6, -lz / 2 - 0.6, lz / 2 + 0.6, top + alto + 0.16, Math.min(lx, lz) * 0.22, mats.teja);
    for (const [mat, lista] of sub.por) for (const geo of lista) L.add(geo, mat, m);
  }
  function construirSecundarios() {
    const g = (E.grupos.secundarios = grupo('PM_SECUNDARIOS'));
    const L = new Lote();
    const c = PM.disp.calcular();
    edificioBajo(L, (S.lock.stairX || 0) + 25, -hw - 12 - 18, 38, 11, 5.2, 6, Math.PI);
    edificioBajo(L, -120, -hw - 12 - 22, 22, 9, 4.2, 3);
    edificioBajo(L, -210, zPar1 + 12 + 20, 16, 8, 3.6, 2, Math.PI);
    edificioBajo(L, 110, zPar1 + 12 + 22, 12, 7, 3.4, 1, Math.PI);
    // postes de alumbrado en las prolongaciones del muro central (siguiendo el perfil)
    for (let x = P.xMuroIni + 10; x <= P.xMuroFin - 5; x += 32) {
      if (x > -80 && x < 80) continue;
      const z = hw + 8.9, y = PM.disp.yCorona(x); L.tubo(mats.acero, [x, y, z], [x, y + 19, z], 0.12, 8);
      L.caja(mats.acero, x, y + 19.1, z, 1.2, 0.2, 0.5);
    }
    // barandas amarillas junto a los paramentos de las prolongaciones (interrumpidas en los nichos)
    const bordes = [[-hw - 0.3, -hw], [hw + 0.3, hw], [hw + 17.7, hw + 18], [zPar1 + 0.3, zPar1]];
    for (const [zb, zf] of bordes) for (const [x0, x1] of [[P.xMuroIni, -76], [76, P.xMuroFin]]) {
      const ns = c.hojas.filter(h => Math.abs(h.zF - zf) < 0.01).map(h => [h.nicho.x0, h.nicho.x1]);
      let tramos = [[x0, x1]];
      for (const [a, b] of ns) tramos = tramos.flatMap(([p, q]) => (b <= p || a >= q) ? [[p, q]] : [[p, Math.max(p, a)], [Math.min(q, b), q]].filter(([m, n2]) => n2 - m > 1));
      for (const [p, q] of tramos) {
        for (let x = p; x < q; x += 3) { const y = PM.disp.yCorona(x); L.caja(mats.amarillo, x, y + 0.52, zb, 0.05, 1.05, 0.05); const x2 = Math.min(q, x + 3), y2 = PM.disp.yCorona(x2); L.tubo(mats.amarillo, [x, y + 1.05, zb], [x2, y2 + 1.05, zb], 0.03, 6); }
      }
    }
    agregar(g, L.mallas());
    // árboles (instanciados) en las zonas de hierba
    const r = rnd(11), copas = [], troncos = [];
    const zonas = [[-420, 140, -230, -95], [-420, 140, 145, 300], [150, 700, -260, -95], [150, 700, 145, 320], [-420, -80, -88, -42], [80, 140, -88, -42], [-420, -80, 92, 138]];
    for (const [x0, x1, z0, z1] of zonas) {
      const n = Math.round((x1 - x0) * (z1 - z0) / 900);
      for (let i = 0; i < n; i++) {
        const x = x0 + r() * (x1 - x0), z = z0 + r() * (z1 - z0);
        if (E.edificios.some(([bx, bz, rx, rz]) => Math.abs(x - bx) < rx + 4 && Math.abs(z - bz) < rz + 4)) continue;
        const s = 0.8 + r() * 0.9, y = PM.disp.yCorona(x);
        troncos.push(new T.Matrix4().compose(new T.Vector3(x, y + 1.3 * s, z), new T.Quaternion(), new T.Vector3(0.18 * s, 2.6 * s, 0.18 * s)));
        copas.push(new T.Matrix4().compose(new T.Vector3(x, y + 4 * s, z), new T.Quaternion().setFromAxisAngle(new T.Vector3(0, 1, 0), r() * 6), new T.Vector3(2.4 * s, 2.1 * s, 2.3 * s)));
      }
    }
    const inst = (geo, mat, lista) => { const m = new T.InstancedMesh(geo, mat, lista.length); lista.forEach((x, i) => m.setMatrixAt(i, x)); m.castShadow = true; m.receiveShadow = true; m.userData.noCollide = true; m.raycast = () => {}; g.add(m); return m; };
    inst(new T.CylinderGeometry(1, 1.2, 1, 6), mats.tronco, troncos);
    inst(new T.IcosahedronGeometry(1, 1), mats.copa, copas);
    construirColinas(g);
  }

  function colina(cx, cz, rx, rz, h, semilla, colorBase) {
    const geo = new T.SphereGeometry(1, 40, 14, 0, Math.PI * 2, 0, Math.PI / 2);
    const p = geo.attributes.position, f1 = 1 + (semilla % 3), f2 = 1 + (semilla % 2), ph = semilla * 1.7;
    for (let i = 0; i < p.count; i++) {
      const x = p.getX(i), y = p.getY(i), z = p.getZ(i), ang = Math.atan2(z, x);
      const k = 1 + 0.08 * Math.sin(ang * (2 + f1) + ph) * (1 - y) + 0.05 * Math.sin(ang * 7 + ph * 2);
      const hy = y * (0.9 + 0.12 * Math.sin(ang * f2 + ph)) ;
      p.setXYZ(i, x * rx * k, Math.pow(Math.max(0, hy), 0.85) * h, z * rz * k);
    }
    geo.computeVertexNormals();
    const n = geo.attributes.normal, col = [], sol = new T.Vector3(-0.4, 0.8, -0.35).normalize(), nv = new T.Vector3();
    const base = new T.Color(colorBase), dist = Math.hypot(cx, cz - 25), haze = Math.min(0.22, Math.max(0.04, (dist - 400) / 3000));   // con el alcance de la vista general la bruma fuerte las blanqueaba
    for (let i = 0; i < p.count; i++) {
      nv.fromBufferAttribute(n, i);
      const luz = 0.62 + 0.42 * Math.max(0, nv.dot(sol)), y = p.getY(i) / h;
      const c = base.clone().offsetHSL(0.01 * Math.sin(i * 0.7), 0, -0.04 * y + 0.03 * Math.sin(i * 1.3)).multiplyScalar(luz).lerp(new T.Color('#c3d1de'), haze);
      col.push(c.r, c.g, c.b);
    }
    geo.setAttribute('color', new T.Float32BufferAttribute(col, 3));
    const m = new T.Mesh(geo, new T.MeshBasicMaterial({ vertexColors: true, fog: false }));
    m.position.set(cx, top - 3, cz); m.userData.noCollide = true; m.raycast = () => {};
    return m;
  }
  function construirColinas(g) {
    const verde = '#4a7a3c', claro = '#6a9450';
    // colinas del Corte Culebra a ambos lados del canal (junto al puente) y relieve lejano alrededor
    const lista = [
      [470, -205, 150, 120, 62, 1, verde], [500, 265, 160, 130, 74, 2, verde], [720, -150, 210, 150, 88, 3, verde], [740, 220, 210, 160, 96, 4, verde],
      [980, 40, 260, 170, 70, 5, claro], [200, -560, 300, 150, 48, 6, verde], [-160, -600, 320, 160, 40, 7, claro], [-560, -480, 280, 170, 36, 8, verde],
      [160, 600, 300, 160, 52, 9, verde], [-280, 620, 320, 170, 42, 10, claro],
    ].filter(c => c[0] > -400);   // aguas abajo de x = −400 está el lago Miraflores (relieve en pm-region.js)
    for (const c of lista) g.add(colina(...c));
    // torres de transmisión sobre las colinas cercanas al corte (visibles en las fotografías)
    const L = new Lote();
    const torre = (x, z, base, h) => {
      for (const [dx, dz] of [[-3, -3], [3, -3], [3, 3], [-3, 3]]) L.tubo(mats.acero, [x + dx, base, z + dz], [x + dx * 0.25, base + h, z + dz * 0.25], 0.25, 4);
      for (let k = 1; k < 5; k++) { const y = base + h * k / 5, s = 3 * (1 - 0.75 * k / 5); L.caja(mats.acero, x, y, z, 2 * s, 0.3, 0.3); L.caja(mats.acero, x, y, z, 0.3, 0.3, 2 * s); }
      L.caja(mats.acero, x, base + h * 0.85, z, 14, 0.4, 0.4);
    };
    torre(500, 265, top + 66, 42); torre(470, -205, top + 55, 38);
    const ms = L.mallas(false); ms.forEach(m => { m.material = m.material.clone(); m.material.fog = false; m.material.color = neblina('#8c9396', 0.35); g.add(m); });
  }

  // ------------------------------------------------------------------ visibilidad
  E.mostrar = (clave, v) => { if (clave in E.vis) { E.vis[clave] = v; if (v) E.oculto = false; PM.emit('entorno'); } };
  E.mostrarTodo = () => { Object.keys(E.vis).forEach(k => (E.vis[k] = true)); E.oculto = false; PM.emit('entorno'); };
  E.ocultarEntorno = () => { Object.keys(E.vis).forEach(k => (E.vis[k] = false)); E.oculto = true; PM.emit('entorno'); };
  E.estadoVis = () => ({ ...E.vis, oculto: E.oculto, foco: E.foco });
  E.ponerFoco = v => { E.foco = !!v; PM.emit('entorno'); };

  function aplicarVisibilidad() {
    const st = PM.st();
    const studio = !!(S.pm.studio && S.pm.studio.active), pt = st.envMode === 'passthrough';
    // La vista del conjunto abarca más de 600 m; el alcance original ocultaba la esclusa entera.
    // El modo esclusas alcanza Miraflores (≈ 3,8 km) y el Puente Centenario (≈ 2,8 km); el modo pasamanos conserva
    // el alcance corto (mejor precisión de profundidad y rendimiento).
    const lejos = !E.foco, fN = lejos ? 1800 : 400, fF = lejos ? 9000 : 2000, cF = lejos ? 12000 : 2500;
    if(S.three.scene.fog && !studio && !pt){S.three.scene.fog.near=fN;S.three.scene.fog.far=fF;}
    if(S.three.camera.far!==cF){S.three.camera.far=cF;S.three.camera.updateProjectionMatrix();}
    // la cúpula del cielo (radio ≈ 330 m) acompaña a la cámara: en la vista general la cámara se aleja más que eso
    const cielo = S.pm.entorno && S.pm.entorno.sky;
    if (cielo && cielo.parent) { const p = S.three.camera.getWorldPosition(E._vc || (E._vc = new T.Vector3())); cielo.parent.worldToLocal(p); if (cielo.position.distanceToSquared(p) > 1) { cielo.position.copy(p); cielo.updateMatrixWorld(); } }
    const fac = S.facility || {};
    const extVis = fac.ext ? fac.ext.visible : true;
    E.ocultoAhora = E.oculto || studio || pt;
    // «Ocultar entorno» oculta también las instalaciones originales (la compuerta con el pasamanos sigue a la vista)
    if (E.oculto && !studio) { if (fac.root) fac.root.visible = false; if (S.pm.entorno && S.pm.entorno.group) S.pm.entorno.group.visible = false; E._forzado = true; }
    else if (E._forzado) { if (fac.root) fac.root.visible = true; if (S.pm.entorno && S.pm.entorno.group) S.pm.entorno.group.visible = true; E._forzado = false; }
    G.visible = !studio && !pt;
    E.grupos.estructura.visible = !E.oculto && extVis;
    E.grupos.edificio && (E.grupos.edificio.visible = E.vis.edificio && !E.oculto && !!(fac.extCover ? fac.extCover.visible : true));
    const RG = PM.region;
    if (RG && RG.listo) {
      RG.puente.visible = E.vis.puente && !E.oculto && !E.foco;
      RG.lejos.visible = !E.oculto && !E.foco && !pt && !studio;
      RG.agua.visible = E.vis.agua && !E.oculto && !pt && !studio;
      RG.rotulos.visible = !E.oculto && !E.foco && !pt && !studio && !PM.enVR();
    }
    E.grupos.secundarios.visible = E.vis.secundarios && !E.oculto && !E.foco;
    for (const m of E.arbolesOriginales || []) m.visible = E.vis.secundarios && !E.oculto && !E.foco;
    // compuertas (excepto la del pasamanos detallado), agua, crucero y locomotoras
    const CP = PM.compuertas, CR = PM.crucero;
    if (CP && CP.grupo) {
      CP.grupo.visible = !studio && !pt;
      for (const o of CP.grupo.children) if (!/^PM_AGUA/.test(o.name)) o.visible = !E.oculto && extVis;
      for (const o of CP.grupo.children) if (/^PM_AGUA/.test(o.name)) o.visible = !o.userData.pmSustituida && E.vis.agua && !E.oculto && !pt;
    }
    if (CR && CR.grupoBarco) CR.grupoBarco.visible = E.vis.barco && !E.ocultoAhora && !E.foco;
    if (CR && CR.grupoMulas) CR.grupoMulas.visible = E.vis.locomotoras && !E.ocultoAhora && extVis && !E.foco;
    if (CR && CR.grupoVias) CR.grupoVias.visible = !E.ocultoAhora && extVis;
  }

  function registrarColisiones() {
    const W = S.world; if (!W) return;
    const cols = W.colliders || (W.colliders = []), walk = W.walkable || (W.walkable = []);
    for (const m of E.solidosCasa || []) { if (m.visible === false) m.userData.userVisible = true; if (!cols.includes(m)) cols.push(m); }
    for (const m of E.caminables || []) { m.userData.userVisible = true; if (!walk.includes(m)) walk.push(m); if (!cols.includes(m)) cols.push(m); }
  }

  // ------------------------------------------------------------------ construcción e integración
  function construir() {
    T = PM.T(); S = PM.sim(); P = Object.assign({}, PM.disp.P, Pfijos);
    F = S.lock.frame.clone();
    hw = S.lock.halfWidth; const geo = S.facility.geo; top = geo.top; zPar0 = geo.iz1; zPar1 = geo.far; off = geo.off;
    texturas(); materiales();
    G = new T.Group(); G.name = 'ENTORNO_PEDRO_MIGUEL'; G.matrixAutoUpdate = false; G.matrix.copy(F); S.three.scene.add(G);
    construirEstructura();
    construirCasa();
    construirSecundarios();
    E.grupos.puente = new T.Group(); // el Puente Centenario a escala real lo construye pm-region.js
    E.arbolesOriginales = [];
    if (S.facility && S.facility.ext) S.facility.ext.traverse(o => {
      if (!o.isMesh || !o.material || !o.material.color || !/decor/.test(o.name)) return;
      const hsl = {}; o.material.color.getHSL(hsl);
      if ((hsl.h > 0.18 && hsl.h < 0.45 && hsl.s > 0.15 && hsl.l < 0.55) || (hsl.h < 0.12 && hsl.s > 0.12 && hsl.l < 0.32)) E.arbolesOriginales.push(o);
    });
    E.P = P; E.mats = mats;
    E.listo = true;
    PM.emit('entornoListo');
  }

  PM.on('listo', () => {
    const intentar = () => { const S2 = PM.sim(); if (S2.secondGate && S2.secondGate.ready && S2.leafLOD && S2.leafLOD.ready !== false && S2.facility && S2.facility.geo && PM.disp.calcular()) { try { construir(); } catch (e) { console.error('[PM] entorno', e); } } else setTimeout(intentar, 300); };
    intentar();
  });
  let tReg = 0;
  PM.alTick(dt => {
    if (!E.listo) return;
    aplicarVisibilidad();
    tReg -= dt; if (tReg <= 0) { tReg = 0.5; registrarColisiones(); }
  });
})();
