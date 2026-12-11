/* Compuertas de Pedro Miguel: 24 hojas con el mismo conjunto CAD superior.
   MG57 conserva el desarme; las otras 23 son réplicas independientes optimizadas.
   pm-escaleras define el abatimiento descendente; pm-replicas aplica el mismo solver
   del pasamanos y añade los accionamientos de apertura. */
(function () {
  'use strict';
  const PM = window.PM;
  const C = (PM.compuertas = { listo: false });
  let ANG_ESC = 0;         // giro de la escalera al recogerse (se toma de PM.disp.P.angEsc)
  C.ANG_ESC = ANG_ESC;
  let T, S, F, Fi, G, c, D;
  const mats = {};

  // ------------------------------------------------------------------ utilidades
  function lienzo(w, h, pintar) { const cv = document.createElement('canvas'); cv.width = w; cv.height = h; pintar(cv.getContext('2d'), w, h); const t = new T.CanvasTexture(cv); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 4; return t; }
  function caja(lista, x0, x1, y0, y1, z0, z1) { const g = new T.BoxGeometry(x1 - x0, y1 - y0, z1 - z0); g.translate((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2); lista.push(g); return g; }
  function tubo(lista, a, b, r, seg = 8) { const A = new T.Vector3(...a), B = new T.Vector3(...b), d = B.clone().sub(A), L = d.length(); if (L < 1e-4) return; const g = new T.CylinderGeometry(r, r, L, seg, 1); g.applyQuaternion(new T.Quaternion().setFromUnitVectors(new T.Vector3(0, 1, 0), d.clone().normalize())); g.translate((A.x + B.x) / 2, (A.y + B.y) / 2, (A.z + B.z) / 2); lista.push(g); }
  function unir(lista) {
    let n = 0; const norm = lista.map(g => { const x = g.index ? g.toNonIndexed() : g; for (const k of Object.keys(x.attributes)) if (!['position', 'normal', 'uv'].includes(k)) x.deleteAttribute(k); if (!x.attributes.uv) x.setAttribute('uv', new T.BufferAttribute(new Float32Array(x.attributes.position.count * 2), 2)); n += x.attributes.position.count; return x; });
    const pos = new Float32Array(n * 3), nor = new Float32Array(n * 3), uv = new Float32Array(n * 2); let o = 0;
    for (const g of norm) { pos.set(g.attributes.position.array, o * 3); nor.set(g.attributes.normal.array, o * 3); uv.set(g.attributes.uv.array, o * 2); o += g.attributes.position.count; }
    const out = new T.BufferGeometry(); out.setAttribute('position', new T.BufferAttribute(pos, 3)); out.setAttribute('normal', new T.BufferAttribute(nor, 3)); out.setAttribute('uv', new T.BufferAttribute(uv, 2)); out.computeBoundingSphere(); return out;
  }
  function instanciada(geo, mat, n, nombre) { const m = new T.InstancedMesh(geo, mat, n); m.name = nombre; m.instanceMatrix.setUsage(T.DynamicDrawUsage); m.castShadow = true; m.receiveShadow = true; m.frustumCulled = false; m.userData.noCollide = true; m.raycast = () => {}; G.add(m); return m; }
  const M4 = () => new T.Matrix4();

  // ------------------------------------------------------------------ materiales
  function materiales() {
    const std = o => new T.MeshStandardMaterial(Object.assign({ roughness: 0.75, metalness: 0.3 }, o));
    mats.texHoja = lienzo(256, 512, (g, w, h) => {
      g.fillStyle = '#3a3936'; g.fillRect(0, 0, w, h);
      for (let k = 0; k < 16; k++) { const y = k * h / 16; g.fillStyle = '#46443f'; g.fillRect(0, y, w, 6); g.fillStyle = '#2a2927'; g.fillRect(0, y + 6, w, 2); }
      for (let k = 0; k < 8; k++) { g.fillStyle = '#302f2c'; g.fillRect(k * w / 8, 0, 3, h); }
      g.globalAlpha = 0.3; g.fillStyle = '#7a4b2a'; for (let i = 0; i < 70; i++) g.fillRect(Math.random() * w, Math.random() * h, 2 + Math.random() * 14, 3 + Math.random() * 40);
      g.globalAlpha = 1;
    });
    mats.texHoja.wrapS = mats.texHoja.wrapT = T.RepeatWrapping;
    mats.texRejilla = lienzo(128, 128, (g, w, h) => { g.fillStyle = '#596066'; g.fillRect(0, 0, w, h); g.strokeStyle = '#7d858b'; g.lineWidth = 3; for (let x = 0; x <= w; x += 12) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, h); g.stroke(); } for (let y = 0; y <= h; y += 32) { g.beginPath(); g.moveTo(0, y); g.lineTo(w, y); g.stroke(); } });
    mats.texRejilla.wrapS = mats.texRejilla.wrapT = T.RepeatWrapping; mats.texRejilla.repeat.set(1, 1);
    Object.assign(mats, {
      hoja: std({ map: mats.texHoja, roughness: 0.8, metalness: 0.35 }),
      rejilla: std({ map: mats.texRejilla, roughness: 0.6, metalness: 0.6 }),
      acero: std({ color: '#9aa1a6', roughness: 0.4, metalness: 0.8 }),
      amarillo: std({ color: '#e0a51c', roughness: 0.45, metalness: 0.2 }),
      concreto: std({ color: '#8d897f', roughness: 1, metalness: 0 }),
      corona: std({ color: '#a19c92', roughness: 1, metalness: 0 }),
      tablero: std({ color: '#6f767b', roughness: 0.55, metalness: 0.65 }),
      base: std({ color: '#d9a62e', roughness: 0.85, metalness: 0 }),
      gris: std({ color: '#8f969b', roughness: 0.5, metalness: 0.6 }),
      cajaGris: std({ color: '#c4c7c6', roughness: 0.5, metalness: 0.3 }),
      oxido: std({ color: '#6e4a3a', roughness: 0.85, metalness: 0.45 }),
      cavidad: std({ color: '#4f4c46', roughness: 1, metalness: 0 }),
      placaRoja: std({ color: '#b3231c', roughness: 0.6, metalness: 0.1 }),
      lampara: new T.MeshBasicMaterial({ color: '#ffffff', toneMapped: false }),
      cono: std({ color: '#ec5a17', roughness: 0.6, metalness: 0 }),
    });
  }

  // ------------------------------------------------------------------ postes de aviso
  function geoPoste() {
    const base = [], gris = [], roja = [], caja2 = [], lamp = [];
    caja(base, -0.45, 0.45, 0, 0.25, -0.45, 0.45);
    tubo(gris, [0, 0.25, 0], [0, 2.1, 0], 0.045, 8);
    caja(caja2, -0.2, 0.2, 0.25, 0.48, -0.15, 0.15);
    caja(roja, -0.17, 0.17, 1.42, 1.72, 0.05, 0.08);
    const dome = new T.SphereGeometry(0.11, 14, 10, 0, Math.PI * 2, 0, Math.PI / 2); dome.translate(0, 2.12, 0); lamp.push(dome);
    const cil = new T.CylinderGeometry(0.11, 0.11, 0.08, 14); cil.translate(0, 2.08, 0); lamp.push(cil);
    return { base: unir(base), gris: unir(gris), roja: unir(roja), caja: unir(caja2), lamp: unir(lamp) };
  }

  // ------------------------------------------------------------------ matrices
  // base [u, y, ±n] de una hoja con su ángulo de apertura (marco local de la esclusa)
  function matrizHoja(h, ang, out) {
    const ca = Math.cos(ang), sa = Math.sin(ang);
    const ux = h.u.x * ca + h.u.z * sa, uz = -h.u.x * sa + h.u.z * ca;
    const sg = h.sig > 0 ? 1 : -1;
    const nx = (h.n.x * ca + h.n.z * sa) * sg, nz = (-h.n.x * sa + h.n.z * ca) * sg;
    return (out || M4()).set(ux, 0, nx, h.xh, 0, 1, 0, 0, uz, 0, nz, h.zh, 0, 0, 0, 1);
  }
  C.matrizHoja = matrizHoja;
  C.anguloHoja = (h, a) => h.phi * PM.suave(a);
  // ------------------------------------------------------------------ hojas detalladas (MG 57 + gemela MG 56)
  const princ = {};
  function prepararPrincipal() {
    const R = S.machine.root; R.updateMatrix(); R.updateMatrixWorld(true);
    princ.root = R; princ.M0 = R.matrix.clone(); princ.h = c.hojas.find(h => h.id === 'MG57');
    princ.tomado = false;
  }
  function aplicarPrincipal(k) {
    const R = princ.root, h = princ.h; if (!R || !h) return null;
    const ang = C.anguloHoja(h, k.a);
    let Rw = null;
    if (Math.abs(ang) > 1e-6) {
      const Rl = M4().makeTranslation(h.xh, 0, h.zh).multiply(M4().makeRotationY(ang)).multiply(M4().makeTranslation(-h.xh, 0, -h.zh));
      Rw = F.clone().multiply(Rl).multiply(Fi);
      if (!princ.tomado) { R.updateMatrix(); princ.M0 = R.matrix.clone(); R.matrixAutoUpdate = false; princ.tomado = true; }
      const Wp = R.parent.matrixWorld;
      R.matrix.copy(Wp.clone().invert().multiply(Rw).multiply(Wp).multiply(princ.M0)); R.matrixWorldNeedsUpdate = true;
    } else if (princ.tomado) { R.matrix.copy(princ.M0); R.matrix.decompose(R.position, R.quaternion, R.scale); R.matrixAutoUpdate = true; princ.tomado = false; }
    PM.disp.ponerEscalera(ANG_ESC * (1 - k.esc), Rw);
    return Rw;
  }

  // ------------------------------------------------------------------ réplicas CAD, luces y rótulos
  const inst = {};
  function construirHojas() {
    PM.replicas.construir(T, S, c, G, C);
    // luces de aviso: un poste en cada extremo de cada paso (lado de tierra de la vía de remolque)
    const gp = geoPoste();
    C.postes = [];
    for (const h of c.hojas) {
      let x = h.xh + 1.6, z = h.zF + h.sig * (PM.disp.P.viaDist + 2.05);
      if (h.id === 'MG56') x = h.xh + 5.8;                                               // junto a la torre de control
      C.postes.push({ h, x, z });
    }
    const np = C.postes.length;
    inst.poste = { base: instanciada(gp.base, mats.base, np, 'PM_LUZ_BASES'), gris: instanciada(gp.gris, mats.gris, np, 'PM_LUZ_POSTES'), roja: instanciada(gp.roja, mats.placaRoja, np, 'PM_LUZ_PLACAS'), caja: instanciada(gp.caja, mats.cajaGris, np, 'PM_LUZ_CAJAS'), lamp: instanciada(gp.lamp, mats.lampara, np, 'PM_LUZ_LAMPARAS') };
    const m = M4();
    C.postes.forEach((p, i) => { const r = p.h.sig < 0 ? 0 : Math.PI; m.makeRotationY(r).setPosition(p.x, c.top, p.z); for (const k of ['base', 'gris', 'roja', 'caja', 'lamp']) inst.poste[k].setMatrixAt(i, m); });
    inst.poste.lamp.instanceColor = new T.InstancedBufferAttribute(new Float32Array(np * 3), 3);
    for (const k of ['base', 'gris', 'roja', 'caja', 'lamp']) inst.poste[k].instanceMatrix.needsUpdate = true;
    // luz puntual para el paso detallado (se ve el resplandor de noche o en interiores)
    C.luzPaso = new T.PointLight('#ff3322', 0, 9, 2); G.add(C.luzPaso);
    // rótulos «MG nn» pintados en la viga superior de cada hoja (atlas con los 24 números)
    construirRotulos();
    // conos del paso detallado (como en la foto 0042) y barreras del recorrido
    const gc = new T.ConeGeometry(0.17, 0.7, 14); gc.translate(0, 0.35, 0);
    inst.conos = instanciada(gc, mats.cono, 4, 'PM_CONOS_PASO');
    C.puntosCono = [];
    for (const h of c.hojas.filter(x => x.principal)) for (const dx of [-0.5, 2.9]) C.puntosCono.push({ x: h.xh + dx, z: h.zF + h.sig * 1.2 });
    C.barreras = [];
    // barrera invisible del recorrido: rodea la llegada de la escalera (también el rellano que vuela sobre el agua)
    for (const h of c.hojas) {
      const z0 = h.zF - h.sig * 0.9, z1 = h.zF + h.sig * 1.3, x0 = h.xh - 1.2, x1 = h.xh + 3.4;
      const b = new T.Mesh(new T.BoxGeometry(x1 - x0, 2.6, Math.abs(z1 - z0)), new T.MeshBasicMaterial({ visible: false }));
      b.position.set((x0 + x1) / 2, c.top + 1.3, (z0 + z1) / 2); b.userData = { solid: true, pmBarrera: true }; b.visible = false; G.add(b); b.userData.pmHoja = h.id; C.barreras.push(b);
    }
  }

  function construirRotulos() {
    const n = c.hojas.length;
    const cols = 8, filas = Math.ceil(n / cols);
    const tex = lienzo(1024, 64 * filas * 2, (g, w, hh) => {
      g.fillStyle = '#eceae2'; g.fillRect(0, 0, w, hh);
      c.hojas.forEach((h, i) => { const cx = (i % cols) * w / cols, cy = Math.floor(i / cols) * hh / filas; g.fillStyle = '#f4f2ea'; g.fillRect(cx + 4, cy + 4, w / cols - 8, hh / filas - 8); g.fillStyle = '#1d2226'; g.font = `bold ${Math.round(hh / filas * 0.36)}px Arial`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('MG', cx + w / cols / 2, cy + hh / filas * 0.3); g.font = `bold ${Math.round(hh / filas * 0.44)}px Arial`; g.fillText(String(h.num), cx + w / cols / 2, cy + hh / filas * 0.7); });
    });
    const geo = new T.PlaneGeometry(0.7, 0.62);
    const uvOff = new Float32Array(n * 2);
    c.hojas.forEach((h, i) => { uvOff[i * 2] = (i % cols) / cols; uvOff[i * 2 + 1] = 1 - (Math.floor(i / cols) + 1) / filas; });
    geo.setAttribute('aOff', new T.InstancedBufferAttribute(uvOff, 2));
    const mat = new T.MeshStandardMaterial({ map: tex, roughness: 0.7 });
    mat.onBeforeCompile = sh => {
      sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nattribute vec2 aOff;').replace('#include <uv_vertex>', `#include <uv_vertex>\n#ifdef USE_MAP\nvMapUv = vec2(uv.x / ${cols}.0, uv.y / ${filas}.0) + aOff;\n#endif`);
    };
    inst.rotulo = instanciada(geo, mat, n, 'PM_ROTULOS_MG');
    inst.rotulo.castShadow = false;
    // placas en el paramento del muro, junto al nicho y aguas abajo de él (fotos IMG-0020 y 0021: «MG 54» sobre fondo negro)
    const fondo = instanciada(new T.BoxGeometry(0.95, 1.25, 0.04), new T.MeshStandardMaterial({ color: '#15181b', roughness: 0.8 }), n, 'PM_PLACAS_MG');
    const m = M4();
    c.hojas.forEach((h, i) => {
      const x = h.nicho.x0 - 0.9, z = h.zF - h.sig * 0.03, ry = h.sig < 0 ? 0 : Math.PI;
      m.makeRotationY(ry).setPosition(x, c.top - 0.95, z); fondo.setMatrixAt(i, m);
      m.makeRotationY(ry).setPosition(x, c.top - 0.95, z - h.sig * 0.025); inst.rotulo.setMatrixAt(i, m);
    });
    fondo.instanceMatrix.needsUpdate = true; inst.rotulo.instanceMatrix.needsUpdate = true;
  }

  // ------------------------------------------------------------------ tapas de los nichos (labio junto a la bisagra y tablero de la vía)
  // Coronamiento sobre el nicho junto a la bisagra (labio): macizo, salvo la muesca de la arista por la que bajan el tramo
  // y el poste superior de la escalera (PM.disp.muescaEscalera). El descanso se apoya encima con sus esquinas de
  // amortiguador y al recogerse se levanta y sale hacia la hoja (pm-escaleras.js). Lo macizo es el rectángulo del labio
  // menos ese polígono convexo, en piezas convexas disjuntas: por cada lado del polígono, la parte del rectángulo que
  // queda fuera de ese lado y dentro de los anteriores.
  function recortar(poly, a, b, fuera) {
    const lado = p => { const v = (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]); return fuera ? -v : v; };
    const out = [];
    for (let i = 0; i < poly.length; i++) {
      const p = poly[i], q = poly[(i + 1) % poly.length], lp = lado(p), lq = lado(q);
      if (lp >= 0) out.push(p);
      if ((lp >= 0) !== (lq >= 0)) { const t = lp / (lp - lq); out.push([p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t]); }
    }
    return out;
  }
  const areaPoligono = p => { let a = 0; for (let i = 0; i < p.length; i++) { const u = p[i], v = p[(i + 1) % p.length]; a += u[0] * v[1] - v[0] * u[1]; } return a / 2; };
  function restarPoligono(rect, hueco) {
    const piezas = []; let resto = rect;
    for (let i = 0; i < hueco.length && resto.length >= 3; i++) {
      const a = hueco[i], b = hueco[(i + 1) % hueco.length], pieza = recortar(resto, a, b, true);
      if (pieza.length >= 3 && Math.abs(areaPoligono(pieza)) > 1e-4) piezas.push(pieza);
      resto = recortar(resto, a, b, false);
    }
    return piezas;
  }
  // prisma vertical de base poligonal convexa (x, z) entre y0 e y1
  function prisma(lista, poly, y0, y1) {
    const pos = [], n = poly.length;
    const tri = (a, b, c) => pos.push(...a, ...b, ...c);
    for (let i = 1; i < n - 1; i++) { tri([poly[0][0], y1, poly[0][1]], [poly[i + 1][0], y1, poly[i + 1][1]], [poly[i][0], y1, poly[i][1]]); tri([poly[0][0], y0, poly[0][1]], [poly[i][0], y0, poly[i][1]], [poly[i + 1][0], y0, poly[i + 1][1]]); }
    for (let i = 0; i < n; i++) { const p = poly[i], q = poly[(i + 1) % n]; tri([p[0], y0, p[1]], [p[0], y1, p[1]], [q[0], y1, q[1]]); tri([p[0], y0, p[1]], [q[0], y1, q[1]], [q[0], y0, q[1]]); }
    const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); g.computeVertexNormals(); lista.push(g); return g;
  }
  // punto dentro del labio macizo (pruebas de paso)
  C.dentroLabio = (id, x, y, z) => { const L = C.labios && C.labios[id]; if (!L || y <= L.y0 || y >= L.y1) return false; return L.piezas.some(p => p.every((a, i) => { const b = p[(i + 1) % p.length]; return (b[0] - a[0]) * (z - a[1]) - (b[1] - a[1]) * (x - a[0]) > 0; })); };

  // caja de concreto con las coordenadas de textura de los paramentos de pm-entorno (u = x/8 o z/8, v según la altura)
  function cajaMuro(lista, x0, x1, y0, y1, z0, z1) {
    const g = caja(lista, x0, x1, y0, y1, z0, z1), p = g.attributes.position, n = g.attributes.normal, uv = g.attributes.uv;
    const P = PM.disp.P, H = c.top - P.fondo;
    for (let i = 0; i < p.count; i++) {
      const x = p.getX(i), y = p.getY(i), z = p.getZ(i);
      if (Math.abs(n.getY(i)) > 0.5) uv.setXY(i, x / 8, z / 8);
      else uv.setXY(i, (Math.abs(n.getZ(i)) > 0.5 ? x : z) / 8, (y - P.fondo) / H);
    }
  }
  // pared menos una abertura rectangular en x-y que la atraviesa
  function paredConAbertura(lista, x0, x1, y0, y1, z0, z1, ab) {
    for (const p of PM.restarCajas({ x0, x1, y0, y1, z0, z1 }, [{ x0: ab.x0, x1: ab.x1, y0: ab.y0, y1: ab.y1, z0: z0 - 1, z1: z1 + 1 }])) cajaMuro(lista, p.x0, p.x1, p.y0, p.y1, p.z0, p.z1);
  }

  // Fondo y extremos de cada nicho: paramento de concreto opaco (detrás de los nichos de la isla central el muro original
  // es hueco) con la abertura por la que sale el cilindro de la hoja. Detrás de la abertura, la cámara del muñón revestida
  // de concreto; la abertura lleva un ángulo de acero en el dintel y en el alféizar (fotos de la salida del nicho).
  function construirParamentos(lista) {
    const P = PM.disp.P, rv = PM.disp.CIL.revest, e = 0.015;
    for (const h of c.hojas) {
      const n = h.nicho, s = h.sig, cv = h.cil.cav, zB = h.cil.zBack;
      const top = PM.disp.yCorona((n.x0 + n.x1) / 2), yTab = top - 0.3;
      const ybot = (h.conjunto === 'G1' || h.conjunto === 'G2') ? P.umbral - 0.5 : P.fondo;
      const zs0 = Math.min(zB - s * e, zB + s * 0.3), zs1 = Math.max(zB - s * e, zB + s * 0.3);
      const ab = { x0: cv.x0 + rv, x1: cv.x1 - rv, y0: cv.y0 + rv, y1: cv.y1 - rv };
      paredConAbertura(lista.cara, n.x0, n.labioX, ybot, P.yLabio, zs0, zs1, ab);
      paredConAbertura(lista.cara, n.labioX, n.x1, ybot, yTab, zs0, zs1, ab);
      const zn0 = Math.min(h.zF, zB), zn1 = Math.max(h.zF, zB);
      cajaMuro(lista.cara, n.x0 - 0.3, n.x0 + e, ybot, P.yLabio, zn0, zn1);
      cajaMuro(lista.cara, n.x1 - e, n.x1 + 0.3, ybot, top - 0.01, zn0, zn1);
      // cámara del muñón (revestimiento de 0,15 m dentro de la excavación; concreto en sombra)
      const zFondo = s > 0 ? cv.z1 : cv.z0, zc0 = Math.min(zB, zFondo), zc1 = Math.max(zB, zFondo);
      caja(lista.cavidad, cv.x0, cv.x1, cv.y0, cv.y0 + rv, zc0, zc1);
      caja(lista.cavidad, cv.x0, cv.x1, cv.y1 - rv, cv.y1, zc0, zc1);
      caja(lista.cavidad, cv.x0, cv.x0 + rv, cv.y0, cv.y1, zc0, zc1);
      caja(lista.cavidad, cv.x1 - rv, cv.x1, cv.y0, cv.y1, zc0, zc1);
      caja(lista.cavidad, cv.x0, cv.x1, cv.y0, cv.y1, Math.min(zFondo, zFondo - s * rv), Math.max(zFondo, zFondo - s * rv));
      // ángulos de acero del dintel y del alféizar
      const zp0 = zB - s * (e + 0.02), zp1 = zB - s * e, zi = zB + s * 0.22;
      for (const [y0, y1, yA0, yA1] of [[ab.y1 - 0.02, ab.y1 + 0.16, ab.y1 - 0.02, ab.y1], [ab.y0 - 0.16, ab.y0 + 0.02, ab.y0, ab.y0 + 0.02]]) {
        caja(lista.oxido, ab.x0 - 0.06, ab.x1 + 0.06, y0, y1, Math.min(zp0, zp1), Math.max(zp0, zp1));
        caja(lista.oxido, ab.x0, ab.x1, yA0, yA1, Math.min(zp0, zi), Math.max(zp0, zi));
      }
    }
  }

  function construirTapas() {
    const lista = { concreto: [], corona: [], tablero: [], amarillo: [], oxido: [], cara: [], cavidad: [] };
    mats.cara = (PM.entorno && PM.entorno.mats && PM.entorno.mats.cara) || mats.concreto;
    C.caminables = [];
    const P = PM.disp.P;
    construirParamentos(lista);
    for (const h of c.hojas) {
      const n = h.nicho, s = h.sig, zF = h.zF;
      const zl0 = Math.min(zF, zF + s * n.prof), zl1 = Math.max(zF, zF + s * n.prof);
      const top = PM.disp.yCorona((n.x0 + n.x1) / 2);
      // labio: coronamiento sobre la parte del nicho junto a la bisagra; el descanso de la escalera se apoya encima
      const piezas = restarPoligono([[n.x0, zl0], [n.labioX, zl0], [n.labioX, zl1], [n.x0, zl1]], PM.disp.muescaEscalera(h));
      for (const p of piezas) { prisma(lista.concreto, p, P.yLabio, top - 0.06); prisma(lista.corona, p, top - 0.06, top); }
      (C.labios = C.labios || {})[h.id] = { piezas, y0: P.yLabio, y1: top };   // para las pruebas de paso bajo el labio
      // tablero de acero bajo la vía de remolque (deja abierta la franja junto al paramento)
      const zt0 = Math.min(zF + s * P.franja, zF + s * n.prof), zt1 = Math.max(zF + s * P.franja, zF + s * n.prof);
      caja(lista.tablero, n.labioX, n.x1, top - 0.3, top, zt0, zt1);
      caja(lista.amarillo, n.labioX, n.x1, top - 0.005, top + 0.008, s > 0 ? zt0 : zt1 - 0.12, s > 0 ? zt0 + 0.12 : zt1);
      // baranda en el borde de la franja abierta (lado de tierra) y colisión para el recorrido
      const zb = zF + s * (P.franja + 0.06);
      tubo(lista.amarillo, [n.labioX + 0.1, top + 1.05, zb], [n.x1 - 0.1, top + 1.05, zb], 0.03, 6);
      tubo(lista.amarillo, [n.labioX + 0.1, top + 0.55, zb], [n.x1 - 0.1, top + 0.55, zb], 0.025, 6);
      for (let x = n.labioX + 0.1; x <= n.x1 - 0.05; x += 2.2) tubo(lista.amarillo, [x, top, zb], [x, top + 1.05, zb], 0.028, 6);
      const muroB = new T.Mesh(new T.BoxGeometry(n.x1 - n.labioX, 1.2, 0.2), new T.MeshBasicMaterial({ visible: false }));
      muroB.position.set((n.labioX + n.x1) / 2, top + 0.6, zb); muroB.userData = { solid: true, pmBorde: true }; muroB.visible = false; G.add(muroB); (C.bordes = C.bordes || []).push(muroB);
      for (const [x0, x1, z0, z1] of [[n.x0, n.labioX, zl0, zl1], [n.labioX, n.x1, zt0, zt1]]) {
        const m = new T.Mesh(new T.BoxGeometry(x1 - x0, 0.2, z1 - z0), new T.MeshBasicMaterial({ visible: false }));
        m.position.set((x0 + x1) / 2, top - 0.1, (z0 + z1) / 2); m.userData = { walkable: true, solid: true, pmCaminable: true }; m.visible = false; G.add(m); C.caminables.push(m);
      }
    }
    for (const [k, l] of Object.entries(lista)) { if (!l.length) continue; const mesh = new T.Mesh(unir(l), mats[k] || mats.concreto); mesh.name = 'PM_TAPAS_NICHOS_' + k; mesh.castShadow = true; mesh.receiveShadow = true; mesh.userData.noCollide = true; mesh.raycast = () => {}; G.add(mesh); }
  }

  // ------------------------------------------------------------------ borde de los muros de cámara (recorrido a pie)
  // Barrera invisible a lo largo de los cuatro paramentos de las cámaras para no caer al agua desde el coronamiento; se
  // interrumpe solo donde baja la escalera de cada hoja. Va en un grupo propio, siempre visible para el motor de colisión.
  function construirBordesCamara() {
    const P = PM.disp.P, hw = S.lock.halfWidth, geo = S.facility.geo;
    const caras = [[-hw, -1], [hw, 1], [geo.iz1, -1], [geo.far, 1]];          // cara y lado del muro (hacia fuera de la cámara)
    const GB = new T.Group(); GB.name = 'PM_BORDES_CAMARA'; GB.matrixAutoUpdate = false; GB.matrix.copy(F); S.three.scene.add(GB);
    const mat = new T.MeshBasicMaterial({ visible: false });
    C.bordesCamara = [];
    for (const [zc, lado] of caras) {
      const huecos = c.hojas.filter(h => Math.abs(h.zF - zc) < 0.6).map(h => { const w = (h.zF - h.zh) / h.u.z, x = h.xh + h.u.x * w; return [x - 1.3, x + 1.3]; }).sort((a, b) => a[0] - b[0]);
      const tramos = []; let x = P.xMuroIni;
      for (const [a, b] of huecos) { if (a > x) tramos.push([x, a]); x = Math.max(x, b); }
      if (x < P.xMuroFin) tramos.push([x, P.xMuroFin]);
      for (const [a, b] of tramos) for (let x0 = a; x0 < b - 0.01; x0 += 10) {
        const x1 = Math.min(b, x0 + 10), y = PM.disp.yCorona((x0 + x1) / 2);
        const m = new T.Mesh(new T.BoxGeometry(x1 - x0, 1.6, 0.2), mat);
        m.position.set((x0 + x1) / 2, y + 0.6, zc + lado * 0.25); m.updateMatrix();
        m.userData = { solid: true, pmBordeCamara: true }; GB.add(m); C.bordesCamara.push(m);
      }
    }
  }

  // ------------------------------------------------------------------ agua por zonas (dos vías)
  function forma(puntos) { const sh = new T.Shape(); puntos.forEach(([x, z], i) => (i ? sh.lineTo(x, -z) : sh.moveTo(x, -z))); sh.closePath(); const g = new T.ShapeGeometry(sh); g.rotateX(-Math.PI / 2); return g; }
  // Textura del agua, generada aquí (no depende de archivos): mosaico periódico de 512 px con la suma de 90 ondas de número
  // de onda entero (encajan en el mosaico), amplitud decreciente con la frecuencia y direcciones repartidas alrededor de
  // una dominante; normal en RGB y altura en A.
  function oleaje(N, semilla) {
    let s = semilla >>> 0; const rnd = () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296);
    const ondas = [];
    for (let i = 0; i < 90; i++) {
      const k = 2 + Math.floor(Math.pow(rnd(), 1.6) * 46);
      const th = (rnd() - 0.5) * 2.6 + (rnd() < 0.18 ? Math.PI : 0);
      const kx = Math.round(k * Math.cos(th)), ky = Math.round(k * Math.sin(th));
      if (!kx && !ky) continue;
      ondas.push({ kx, ky, a: Math.pow(Math.hypot(kx, ky), -1.35) * (0.6 + 0.8 * rnd()), f: rnd() * Math.PI * 2 });
    }
    const h = new Float32Array(N * N), gx = new Float32Array(N * N), gy = new Float32Array(N * N);
    const cx = new Float32Array(N), sx = new Float32Array(N), cy = new Float32Array(N), sy = new Float32Array(N);
    for (const o of ondas) {
      // cos(ax + ay) = cos ax · cos ay − sen ax · sen ay: tablas por fila y por columna
      for (let i = 0; i < N; i++) { const ax = 2 * Math.PI * o.kx * i / N, ay = 2 * Math.PI * o.ky * i / N + o.f; cx[i] = Math.cos(ax); sx[i] = Math.sin(ax); cy[i] = Math.cos(ay); sy[i] = Math.sin(ay); }
      const wx = 2 * Math.PI * o.kx / N * o.a, wy = 2 * Math.PI * o.ky / N * o.a;
      for (let y = 0; y < N; y++) { const c2 = cy[y], s2 = sy[y], f = y * N; for (let x = 0; x < N; x++) { const co = cx[x] * c2 - sx[x] * s2, se = sx[x] * c2 + cx[x] * s2; h[f + x] += o.a * co; gx[f + x] -= wx * se; gy[f + x] -= wy * se; } }
    }
    let hmin = Infinity, hmax = -Infinity, g2 = 0;
    for (let i = 0; i < N * N; i++) { hmin = Math.min(hmin, h[i]); hmax = Math.max(hmax, h[i]); g2 += gx[i] * gx[i] + gy[i] * gy[i]; }
    const esc = 0.35 / Math.sqrt(g2 / (N * N));                          // pendiente eficaz 0,35
    const d = new Uint8Array(N * N * 4);
    for (let i = 0; i < N * N; i++) {
      const nx = -gx[i] * esc, ny = -gy[i] * esc, l = Math.hypot(nx, ny, 1);
      d[i * 4] = Math.round((nx / l * 0.5 + 0.5) * 255); d[i * 4 + 1] = Math.round((ny / l * 0.5 + 0.5) * 255);
      d[i * 4 + 2] = Math.round((1 / l * 0.5 + 0.5) * 255); d[i * 4 + 3] = Math.round((h[i] - hmin) / (hmax - hmin) * 255);
    }
    const t = new T.DataTexture(d, N, N, T.RGBAFormat);
    t.wrapS = t.wrapT = T.RepeatWrapping; t.magFilter = T.LinearFilter; t.minFilter = T.LinearMipmapLinearFilter;
    t.generateMipmaps = true; t.anisotropy = 8; t.needsUpdate = true; t.name = 'PM_AGUA_OLEAJE';
    return t;
  }
  // Superficie del agua: la textura se muestrea en coordenadas del mundo (las UV de las mallas del agua están en metros)
  // en tres capas que se desplazan con el tiempo: oleaje de 9 m y rizos de 3,2 m en direcciones distintas, y una capa de
  // 45 m que rompe la repetición. Las pendientes se suman, se atenúan con la distancia y en ángulos rasantes (para que
  // no aparezcan manchas por el reflejo del suelo) y la altura aclara u oscurece el tono un 22 %.
  function texturaAgua(mat) {
    const U = C.tiempoAgua = { value: 0 };
    mat.normalMap = oleaje(512, 5807); mat.normalScale.set(1, 1);
    const previo = mat.onBeforeCompile;
    mat.onBeforeCompile = (sh, r) => {
      if (previo) previo.call(mat, sh, r);
      sh.uniforms.uPmT = U;
      sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vPmW;')
        .replace('#include <project_vertex>', '#include <project_vertex>\nvPmW = (modelMatrix * vec4(transformed, 1.0)).xyz;');
      sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vPmW;\nuniform float uPmT;')
        .replace('#include <color_fragment>', `#include <color_fragment>
        vec2 pmP = vPmW.xz;
        vec4 pmA = texture2D(normalMap, pmP / 9.0 + vec2(0.021, 0.013) * uPmT);
        vec4 pmB = texture2D(normalMap, mat2(0.8, -0.6, 0.6, 0.8) * pmP / 3.2 + vec2(-0.024, 0.031) * uPmT);
        vec4 pmC = texture2D(normalMap, mat2(0.28, 0.96, -0.96, 0.28) * pmP / 45.0 + vec2(0.004, -0.003) * uPmT);
        diffuseColor.rgb *= 0.78 + 0.44 * (pmA.a * 0.45 + pmB.a * 0.15 + pmC.a * 0.4);`)
        .replace('#include <normal_fragment_maps>', `{
        vec3 pmNA = pmA.xyz * 2.0 - 1.0, pmNB = pmB.xyz * 2.0 - 1.0, pmNC = pmC.xyz * 2.0 - 1.0;
        vec2 pmNBr = mat2(0.8, 0.6, -0.6, 0.8) * pmNB.xy, pmNCr = mat2(0.28, -0.96, 0.96, 0.28) * pmNC.xy;
        float pmV = clamp(dot(normal, -normalize(vViewPosition)), 0.0, 1.0);
        float pmF = mix(1.0, 0.3, smoothstep(25.0, 450.0, length(vViewPosition))) * mix(0.38, 1.0, smoothstep(0.02, 0.45, pmV));
        vec2 pmG = (pmNA.xy / pmNA.z * 0.9 + pmNBr / pmNB.z * 0.55 * pmF + pmNCr / pmNC.z * 0.7) * 0.46 * pmF;
        normal = normalize((viewMatrix * vec4(normalize(vec3(pmG.x, 1.0, pmG.y)), 0.0)).xyz);
        }`)
        .replace('#include <clearcoat_normal_fragment_maps>', '#include <clearcoat_normal_fragment_maps>\nclearcoatNormal = normal;');
    };
    mat.customProgramCacheKey = () => 'pmAguaOleaje';
  }
  function construirAgua() {
    const lt = S.pm.entorno;
    const mat = (lt && lt.water && lt.water.material) || new T.MeshStandardMaterial({ color: '#415345', roughness: 0.25 });
    C.matAgua = mat;
    // aspecto de agua: azul verdoso profundo, superficie pulida que refleja el cielo (entorno de la escena) y oleaje fino
    mat.color.set('#17505a'); mat.roughness = 0.1; mat.metalness = 0;
    if ('envMapIntensity' in mat) mat.envMapIntensity = 0.7;
    if ('clearcoat' in mat) { mat.clearcoat = 0.25; mat.clearcoatRoughness = 0.12; }
    if ('specularIntensity' in mat) mat.specularIntensity = 0.8;
    texturaAgua(mat);
    mat.needsUpdate = true;
    C.agua = { O: [], E: [] };
    const P = PM.disp.P, GS = PM.op.GS;
    for (const via of ['O', 'E']) {
      const V = c.vias[via], [zA, zB] = V.zF, zc = V.centro;
      const linea = g => { const xh = c.xs[g], xf = xh + (c.dA / c.uzAbs) * c.ux; return [[xf, zA], [xh + c.vertice, zc], [xf, zB]]; };
      const xFin = P.xMuroFin + 2, xIni = P.xMuroIni - 4;
      for (let z = 0; z < 7; z++) {
        const geos = [];
        const arriba = z === 0 ? null : GS[z - 1], abajo = z === 6 ? null : GS[z];
        const bajo = abajo ? linea(abajo) : [[xIni, zA], [xIni, zB]];
        const alto = arriba ? linea(arriba).reverse() : [[xFin, zB], [xFin, zA]];
        const pts = [...bajo, ...alto];
        geos.push(forma(pts));
        // nichos de las hojas del conjunto de aguas abajo (se abren hacia esta zona)
        if (abajo) for (const h of c.hojas.filter(x => x.via === via && x.conjunto === abajo)) { const n = h.nicho; geos.push(forma([[n.x0, n.z0], [n.x1, n.z0], [n.x1, n.z1], [n.x0, n.z1]])); }
        const m = new T.Mesh(unir(geos), mat); m.name = `PM_AGUA_${via}_Z${z}`; m.receiveShadow = true; m.userData = { noCollide: true, water: true }; m.raycast = () => {}; G.add(m);
        C.agua[via].push(m);
      }
    }
    // corte Culebra (aguas arriba) y lago Miraflores (aguas abajo)
    const corte = new T.Mesh(forma([[P.xMuroFin + 2, -70], [1100, -70], [1100, 120], [P.xMuroFin + 2, 120]]), mat); corte.position.y = P.nivelSuperior; corte.name = 'PM_AGUA_CORTE';
    const lago = new T.Mesh(forma([[-1400, -800], [P.xMuroIni - 4, -800], [P.xMuroIni - 4, 900], [-1400, 900]]), mat); lago.position.y = P.nivelInferior; lago.name = 'PM_AGUA_LAGO';
    for (const m of [corte, lago]) { m.receiveShadow = true; m.userData = { noCollide: true, water: true }; m.raycast = () => {}; G.add(m); }
    C.aguaFija = [corte, lago];
    // zonas para la detección de caídas del recorrido
    const zonas = []; for (const via of ['O', 'E']) { const [zA, zB] = c.vias[via].zF; zonas.push([P.xMuroIni, P.xMuroFin, zA, zB]); }
    for (const o of [S.world, lt]) if (o) o.waterRects = zonas;
  }

  // ------------------------------------------------------------------ actualización por fotograma
  let tmp, tmp2, col;
  function actualizar() {
    const O = PM.op; if (!O.listo) return;
    // hojas detalladas
    const k57 = O.conj('O', 'G2');
    const Rw = aplicarPrincipal(k57);
    PM.replicas.actualizar();
    // luces de aviso (rojo encendido cuando el paso no está habilitado)
    const on = [];
    C.postes.forEach((p, i) => { const k = O.conj(p.h.via, p.h.conjunto); const enc = k.luz; on.push(enc); col.set(enc ? '#ff2b14' : '#3d0c08'); inst.poste.lamp.setColorAt(i, col); });
    inst.poste.lamp.instanceColor.needsUpdate = true;
    const kMain = k57; C.luzPaso.intensity = kMain.luz ? 6 : 0;
    const pm = C.postes.find(p => p.h.id === 'MG57'); if (pm) C.luzPaso.position.set(pm.x, c.top + 2.3, pm.z);
    // conos y barreras del paso detallado: presentes mientras el paso no esté habilitado
    const cerradoPaso = !O.pasoHabilitado(kMain);
    C.puntosCono.forEach((p, i) => { tmp.makeTranslation(p.x, c.top, p.z); if (!cerradoPaso) tmp.makeScale(0, 0, 0); inst.conos.setMatrixAt(i, tmp); });
    inst.conos.instanceMatrix.needsUpdate = true;
    C.barrerasActivas = cerradoPaso;
    // agua por zonas
    for (const via of ['O', 'E']) C.agua[via].forEach((m, z) => (m.position.y = O.vias[via].zonas[z]));
    void Rw;
  }

  function registrarColisiones() {
    const W = S.world, O = PM.op; if (!W) return;
    const cols = W.colliders || (W.colliders = []), walk = W.walkable || (W.walkable = []);
    // las mallas invisibles solo cuentan como colisión si se marcan (userVisible): el motor descarta las ocultas
    for (const m of C.caminables || []) { m.userData.userVisible = true; if (!walk.includes(m)) walk.push(m); if (!cols.includes(m)) cols.push(m); }
    for (const m of C.bordes || []) { m.userData.userVisible = true; if (!cols.includes(m)) cols.push(m); }
    for (const m of C.bordesCamara || []) if (!cols.includes(m)) cols.push(m);
    for (const b of C.barreras || []) { b.userData.userVisible = true; const i = cols.indexOf(b); const h = c.hojas.find(h => h.id === b.userData.pmHoja); const bloqueada = !O.pasoHabilitado(O.conj(h.via, h.conjunto)); if (bloqueada && i < 0) cols.push(b); else if (!bloqueada && i >= 0) cols.splice(i, 1); }
    // pasarelas de la cámara paralela del modelo original: se sustituyen por réplicas CAD
    const sn = S.secondGate; if (sn && sn.navMeshes) for (const nm of sn.navMeshes) for (const list of [walk,cols]) { const i = list.indexOf(nm.mesh); if (i >= 0) list.splice(i, 1); }
  }

  // Losas grises del descanso de la escalera del modelo original: coinciden con el descanso de la escalera del CAD y con la
  // abertura del coronamiento por la que sale al recogerse. Se dejan de dibujar y siguen siendo superficie transitable.
  function ocultarLosasDescanso() {
    let n = 0;
    S.three.scene.traverse(m => { const g = m.geometry, p = g && g.parameters; if (m.isMesh && p && p.height === 0.04 && p.depth === 1.3 && m.userData.walkable && m.material && m.material.color && m.material.color.getHexString() === '6b737b') { m.visible = false; m.userData.userVisible = true; n++; } });
    C.losasOcultas = n;
  }

  // la cámara paralela del modelo original (copias estáticas de la hoja detallada) se oculta: sus hojas son ahora réplicas MG 54/55
  function ocultarParalelaOriginal() {
    const sn = S.secondGate; if (sn && sn.leaves) sn.leaves.forEach(l => (l.wrapper.visible = false));
    if (S.leafLOD && S.leafLOD.leaves) for (const l of S.leafLOD.leaves) if (l.key === 'parA' || l.key === 'parB') l.group.visible = false;
    S.three.scene.traverse(o => { if (o.name === 'AGUA_CAMARA_PARALELA') o.visible = false; });
    const lt = S.pm.entorno; if (lt && lt.water) lt.water.visible = false;
  }

  // ------------------------------------------------------------------ integración
  function construir() {
    T = PM.T(); S = PM.sim(); c = PM.disp.calcular(); D = PM.disp;
    F = S.lock.frame.clone(); Fi = F.clone().invert();
    materiales();
    ANG_ESC = PM.disp.P.angEsc * Math.PI / 180; C.ANG_ESC = ANG_ESC;
    tmp = M4(); tmp2 = M4(); col = new T.Color();
    G = new T.Group(); G.name = 'PM_COMPUERTAS_PEDRO_MIGUEL'; G.matrixAutoUpdate = false; G.matrix.copy(F); S.three.scene.add(G);
    C.grupo = G;
    prepararPrincipal();
    construirHojas();
    construirTapas();
    construirBordesCamara();
    construirAgua();
    C.listo = true;
    PM.emit('compuertasListas');
  }
  PM.on('operacionLista', () => {
    const intentar = () => { const S2 = PM.sim(); if (S2.secondGate && S2.secondGate.ready && S2.leafLOD && S2.leafLOD.ready !== false && S2.facility && S2.facility.geo) { try { construir(); } catch (e) { console.error('[PM] compuertas', e); } } else setTimeout(intentar, 300); };
    intentar();
  });
  let tReg = 0;
  PM.alTick(dt => {
    if (!C.listo) return;
    C.tiempoAgua.value += dt;
    actualizar();
    ocultarParalelaOriginal();
    tReg -= dt; if (tReg <= 0) { tReg = 0.25; registrarColisiones(); if (!C.losasOcultas) ocultarLosasDescanso(); }
  });
})();
