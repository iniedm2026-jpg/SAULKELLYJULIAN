/* Escalera de la hoja MG 57 (ítem 38 «ESCALERA MODULAR») con el CAD de la escalera y su mecanismo: ensamblaje de Inventor
   «Ensamble de Escalera_MIR» (carpeta Escalera de la entrega; 303 ocurrencias de 124 piezas) y la «Barra de Baranda»
   que une las palancas de los postes del pie (no está en el ensamblaje raíz). La geometría es la del B-rep de cada pieza
   teselada (fuente\recursos\escalera_cad.bin, ver fuente\herramientas\escalera_cad\LEEME.txt); no se dibuja nada a mano.
   Colocación: el descanso superior se apoya en el coronamiento con sus esquinas de amortiguador y su borde cortado queda
   paralelo a la cara del muro; para la hoja MG 57 eso exige el ensamblaje reflejado (las piezas «_MIR» encajan tal cual
   en la hoja gemela MG 56, que las réplicas dibujan reflejada).
   Mecanismo (un grado de libertad, todos los ejes transversales a la hoja; cotas de los ejes medidas en los taladros):
     - el cilindro de la base empuja la palanca 21 del eje elevador; la columna («Brazo Principal») gira sobre ese eje;
     - el tramo va articulado en lo alto de la columna (eje de pivote 27) y su pie es un carro: el eje del balancín, con
       sus ruedas, rueda por los angulares de la base bajo la plataforma; al abatirse la columna hacia el pie, el pie
       rueda hacia la plataforma y el tramo baja hacia la base;
     - la plataforma del pie gira sobre el eje del pedestal de abordaje y se apoya en el tramo mientras pasa bajo ella;
     - los postes del pie giran con el eje elevador (palanca delantera, barra de baranda y palanca trasera) y los postes
       del tramo con la columna (sincronizadoras y palanca 8), de modo que todos se pliegan hacia la plataforma;
     - la baranda inclinada va sujeta en lo alto del poste del tramo y desliza por la guía articulada del poste del pie;
       el pasamanos horizontal desliza dentro del tubo de la guía horizontal, que gira en lo alto de esa guía.
   Recogida (t de 0 a 1): el cilindro sale (arranque y parada suaves) y la columna se abate; el descanso se levanta de su
   apoyo en el coronamiento y sale hacia la hoja, el pie rueda bajo la plataforma, que se levanta apoyada en el tramo, y
   los postes se pliegan hacia la plataforma. Al desplegarse, el movimiento es el inverso. La escalera se recoge antes de
   bajar el pasamanos y se despliega después de subirlo (pm-operacion.js). */
(function () {
  'use strict';
  const PM = window.PM, D = PM.disp;
  const RAD = Math.PI / 180;

  // ------------------------------------------------------------------ cinemática (marco del CAD, metros, plano y-z)
  const J = {
    A: [0.2652, -1.1325],   // eje elevador (columna, palanca 21 del cilindro y palanca delantera)
    P: [1.2710, -1.2440],   // eje de pivote 27: columna - tramo
    Q: [0.3820, 0.3170],    // eje del balancín: carro del pie del tramo (rueda por la base, y constante)
    Rv: [0.0890, -0.9520],  // horquilla del vástago en la palanca 21
    B: [0.0975, -0.2885],   // rótula trasera del cilindro en la base
    B1: [0.1527, -0.9920],  // palanca delantera: ojo de la barra de baranda
    D: [0.2000, 0.9000],    // eje de brazos 1: postes del pie
    C1: [0.0068, 1.0277],   // palanca trasera: ojo de la barra de baranda
    E: [0.9855, -1.1325],   // barra de 50,8 mm de la columna: ojo inferior de las sincronizadoras
    F: [1.8550, -1.8070],   // eje de brazos 2: postes del tramo
    G: [1.5117, -1.7086],   // palanca 8: ojo superior de la sincronizadora
    K: [1.3376, 1.1139],    // pasador del pasamanos horizontal en el poste del pie
    S: [0.9400, 1.0400],    // pivote 28 de la guía de la baranda en el poste del pie
    Jg: [1.3370, 0.4450],   // pivote 28 superior de la guía (guía horizontal)
    T: [2.6760, -1.5580],   // pivote 28 de la baranda en el poste del tramo
    Ped: [0.4470, 1.8770]   // eje del pedestal de abordaje (plataforma)
  };
  const sub = (a, b) => [a[0] - b[0], a[1] - b[1]], add = (a, b) => [a[0] + b[0], a[1] + b[1]], mul = (a, k) => [a[0] * k, a[1] * k];
  const len = a => Math.hypot(a[0], a[1]), ang = a => Math.atan2(a[1], a[0]);
  const rot = (v, a) => { const c = Math.cos(a), s = Math.sin(a); return [c * v[0] - s * v[1], s * v[0] + c * v[1]]; };
  const rotP = (p, c, a) => add(c, rot(sub(p, c), a));
  const Lt = len(sub(J.P, J.Q)), Lbar = len(sub(J.C1, J.B1)), Lsin = len(sub(J.G, J.E)), rD = len(sub(J.C1, J.D)), rF = len(sub(J.G, J.F));
  const Lcil0 = len(sub(J.Rv, J.B));
  function circ(c1, r1, c2, r2, ref) {
    const d = len(sub(c2, c1)), a = (r1 * r1 - r2 * r2 + d * d) / (2 * d), h = Math.sqrt(Math.max(r1 * r1 - a * a, 0));
    const u = mul(sub(c2, c1), 1 / d), m = add(c1, mul(u, a)), p = [-u[1], u[0]];
    const s1 = add(m, mul(p, h)), s2 = sub(m, mul(p, h));
    return len(sub(s1, ref)) < len(sub(s2, ref)) ? s1 : s2;
  }
  function pose(phi, prev) {
    const P = rotP(J.P, J.A, phi);
    const dy = P[0] - J.Q[0], Qn = [J.Q[0], P[1] + Math.sqrt(Math.max(Lt * Lt - dy * dy, 0))];
    const th = ang(sub(P, Qn)) - ang(sub(J.P, J.Q));
    const tramo = p => add(P, rot(sub(p, J.P), th));
    const B1 = rotP(J.B1, J.A, phi), C1 = circ(B1, Lbar, J.D, rD, prev ? prev.C1 : J.C1);
    const chi = ang(sub(C1, J.D)) - ang(sub(J.C1, J.D));
    const E = rotP(J.E, J.A, phi), F = tramo(J.F), G0 = tramo(J.G), G = circ(E, Lsin, F, rF, prev ? prev.G : G0);
    const psi = ang(sub(G, F)) - ang(sub(G0, F));
    const S = rotP(J.S, J.D, chi), K = rotP(J.K, J.D, chi), T = add(F, rot(sub(tramo(J.T), F), psi));
    const gb = ang(sub(S, T)) - ang(sub(J.S, J.T)), Jg = add(S, rot(sub(J.Jg, J.S), gb)), gh = ang(sub(Jg, K)) - ang(sub(J.Jg, J.K));
    const Rv = rotP(J.Rv, J.A, phi);
    return { phi, P, Qn, th, B1, C1, chi, E, F, G, psi, S, K, T, gb, Jg, gh, Rv, Lcil: len(sub(Rv, J.B)),
      angCil: ang(sub(Rv, J.B)) - ang(sub(J.Rv, J.B)), angSin: ang(sub(G, E)) - ang(sub(J.G, J.E)), angBar: ang(sub(C1, B1)) - ang(sub(J.C1, J.B1)) };
  }
  // posiciones de referencia cada 0,25° (continuidad de los cuadriláteros articulados)
  const PASO = 0.25 * RAD, TABLA = [];
  const tablaHasta = phi => { while (TABLA.length * PASO <= phi + PASO) { const i = TABLA.length; TABLA.push(pose(i * PASO, i ? TABLA[i - 1] : null)); } };
  function poseEn(phi) { tablaHasta(phi); const i = Math.max(0, Math.min(TABLA.length - 1, Math.floor(phi / PASO))); return pose(phi, TABLA[i]); }

  // levantamiento de la plataforma (grados) en función del giro de la columna (cada 10°): el mínimo que deja el tramo y
  // el carro solo apoyados en ella, medido con vóxeles de 1 cm, más 1° de holgura
  const PLAT = [0, 5.5, 9.5, 13, 15.5, 16.5, 15.5, 13.5, 12.5, 12.5, 12];
  const levantePlat = phi => { const x = Math.max(0, phi / RAD) / 10, i = Math.min(PLAT.length - 2, Math.floor(x)), f = Math.min(1, x - i); return (PLAT[i] * (1 - f) + PLAT[i + 1] * f) * RAD; };

  // matriz 4x4 (filas) de un giro a en el plano y-z alrededor de c, seguido de una traslación t (marco del CAD)
  const giro = (a, c, t) => { const C = Math.cos(a), S = Math.sin(a), ty = (t ? t[0] : 0) + c[0] - C * c[0] + S * c[1], tz = (t ? t[1] : 0) + c[1] - S * c[0] - C * c[1]; return [1, 0, 0, 0, 0, C, -S, ty, 0, S, C, tz, 0, 0, 0, 1]; };
  const prod = (a, b) => { const r = new Array(16).fill(0); for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) for (let k = 0; k < 4; k++) r[i * 4 + j] += a[i * 4 + k] * b[k * 4 + j]; return r; };
  const ID = giro(0, [0, 0]);
  function movimientos(p) {
    const tramo = giro(p.th, J.P, sub(p.P, J.P)), u = mul(sub(p.Rv, J.B), 1 / p.Lcil), cil = giro(p.angCil, J.B);
    return {
      fijo: ID, plataforma: giro(levantePlat(p.phi), J.Ped), columna: giro(p.phi, J.A), tramo, carro: giro(0, [0, 0], sub(p.Qn, J.Q)),
      postePie: giro(p.chi, J.D), posteSup: prod(giro(p.psi, p.F), tramo), baranda: giro(p.gb, J.T, sub(p.T, J.T)),
      guiaBaranda: giro(p.gb, J.S, sub(p.S, J.S)), pasamano: giro(p.gh, J.K, sub(p.K, J.K)), guiaHorizontal: giro(p.gh, J.Jg, sub(p.Jg, J.Jg)),
      sincronizadora: giro(p.angSin, J.E, sub(p.E, J.E)), cilindro: cil, vastago: prod(giro(0, [0, 0], mul(u, p.Lcil - Lcil0)), cil),
      barra: giro(p.angBar, J.B1, sub(p.B1, J.B1))
    };
  }

  // giro de la columna con la escalera recogida y avance del cilindro: 90°, con el tramo casi tendido (unos 5° sobre la
  // hoja) y todo por debajo del labio del nicho. En esa posición el tramo descansa sobre el angular de 2" de la pasarela
  // del modelo de la hoja, que cruza la zona de la escalera a nivel de la cubierta, y la columna y el tramo rozan (1 a
  // 2 cm) la traviesa 6 x 4 del pasamanos y el forro de la hoja; con el pasamanos abajo, la baranda roza un contrapeso.
  const PHI_GUARDADA = +(window.PM_ESC_PHI || 90) * RAD;
  tablaHasta(PHI_GUARDADA);
  const L_GUARDADA = poseEn(PHI_GUARDADA).Lcil;
  function phiDeT(t) {
    const f = PM.suave(PM.clamp(t, 0, 1)), L = Lcil0 + (L_GUARDADA - Lcil0) * f;
    // la longitud del cilindro crece con el giro de la columna: búsqueda en la tabla e interpolación lineal
    let a = 0, b = Math.min(TABLA.length - 1, Math.ceil(PHI_GUARDADA / PASO));
    if (L <= TABLA[0].Lcil) return 0;
    while (b - a > 1) { const c = (a + b) >> 1; if (TABLA[c].Lcil < L) a = c; else b = c; }
    const la = TABLA[a].Lcil, lb = TABLA[b].Lcil;
    return Math.min(PHI_GUARDADA, (a + (lb > la ? (L - la) / (lb - la) : 0)) * PASO);
  }

  // CAD reflejado (x' = -x) -> marco de la hoja: w = z + 3,368; y = y - 0,428; s = -x' - 0,1175. El borde cortado del
  // descanso queda paralelo a la cara del muro y las esquinas de amortiguador del descanso (17 cm bajo su piso) se apoyan
  // en el remate del borde del coronamiento (3 cm); la plataforma del pie queda a la altura de la pasarela y centrada con
  // ella (con la chapa doblada de la pasarela removible)
  const MAPA = [0, 0, 1, 3.368, 0, 1, 0, -0.428, -1, 0, 0, -0.1175, 0, 0, 0, 1];

  // ------------------------------------------------------------------ geometría
  const COLORES = { acero: '#9c9cac', amarillo: '#c58f18' };
  const AMARILLOS = new Set(['postePie', 'posteSup', 'baranda', 'guiaBaranda', 'pasamano', 'guiaHorizontal']);
  function leerRecurso() {
    const el = document.getElementById('pm-escalera-cad'); if (!el) throw new Error('Falta el recurso de la escalera');
    const bin = atob(el.textContent.trim()), u8 = new Uint8Array(bin.length);
    for (let i = 0; i < bin.length; i++) u8[i] = bin.charCodeAt(i);
    const dv = new DataView(u8.buffer);
    if (String.fromCharCode(u8[0], u8[1], u8[2], u8[3]) !== 'PMES') throw new Error('Recurso de la escalera no válido');
    const nj = dv.getUint32(8, true), meta = JSON.parse(new TextDecoder().decode(u8.subarray(12, 12 + nj)));
    let ini = 12 + nj; while (ini % 4) ini++;
    return { meta, buf: u8.buffer, ini };
  }
  function geometriaPieza(T, R, p) {
    const q = new Int16Array(R.buf, R.ini + p.oV, p.nv * 3), pos = new Float32Array(p.nv * 3);
    for (let i = 0; i < p.nv; i++) {
      // reflejo x -> -x (la hoja MG 57 lleva el ensamblaje reflejado; se invierte el orden de los triángulos)
      pos[i * 3] = -(p.q[0] + (q[i * 3] + 32768) * p.q[3]);
      pos[i * 3 + 1] = p.q[1] + (q[i * 3 + 1] + 32768) * p.q[4];
      pos[i * 3 + 2] = p.q[2] + (q[i * 3 + 2] + 32768) * p.q[5];
    }
    const src = p.i16 ? new Uint16Array(R.buf, R.ini + p.oI, p.nt * 3) : new Uint32Array(R.buf, R.ini + p.oI, p.nt * 3);
    const idx = p.nv > 65535 ? new Uint32Array(p.nt * 3) : new Uint16Array(p.nt * 3);
    for (let i = 0; i < p.nt; i++) { idx[i * 3] = src[i * 3]; idx[i * 3 + 1] = src[i * 3 + 2]; idx[i * 3 + 2] = src[i * 3 + 1]; }
    const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(pos, 3)); g.setIndex(new T.BufferAttribute(idx, 1));
    g.computeVertexNormals(); g.computeBoundingBox(); g.computeBoundingSphere();
    return g;
  }

  window.__pmAntesGemelo = function (M) {
    if (D.escalera) return;
    const T = PM.T(), c = D.calcular(), h = c.hojas.find(x => x.id === 'MG57');
    const part = M.parts.find(p => p.userData.partType === 'escalera_referencia');
    if (!part) throw new Error('No existe la escalera de referencia');
    M.root.updateMatrixWorld(true);
    const t0 = performance.now();
    const viejas = M.meshes.filter(m => m.userData.part === part);
    const base = Object.assign({}, viejas[0] ? viejas[0].userData : {});
    const H = new T.Matrix4().set(h.u.x, 0, -h.n.x, h.xh, 0, 1, 0, 0, h.u.z, 0, -h.n.z, h.zh, 0, 0, 0, 1);
    const W = PM.sim().lock.frame.clone().multiply(H);
    const toPart = part.matrixWorld.clone().invert().multiply(W), fromPart = toPart.clone().invert();
    const Mapa = new T.Matrix4().set(...MAPA), MapaI = Mapa.clone().invert();
    const R = leerRecurso();
    // materiales: acero galvanizado para la estructura, pintura amarilla para postes y barandas, color del CAD para las
    // piezas que lo traen (cilindro, chumaceras, bujes)
    const mats = new Map();
    const material = (hex, pintura) => { const k = hex + (pintura ? 'p' : 'a'); if (!mats.has(k)) { const m = new T.MeshStandardMaterial({ color: new T.Color(hex), metalness: pintura ? 0.05 : 0.85, roughness: pintura ? 0.52 : 0.4 }); m.name = 'MAT_ESCALERA_' + hex.slice(1) + (pintura ? '_pintura' : '_acero'); mats.set(k, m); } return mats.get(k); };
    const geos = R.meta.piezas.map(p => geometriaPieza(T, R, p));
    const S = new T.Matrix4().makeScale(-1, 1, 1);        // reflejo en x del CAD
    // las ocurrencias de cada grupo se unen por material en una sola malla (pocas llamadas de dibujo); de cada ocurrencia
    // se guarda su tramo de vértices (E.rangos) para la inspección y las pruebas
    const nodos = new Map(), grupos = [], lotes = new Map(), rangos = [];
    let trisTotal = 0;
    for (const it of R.meta.instancias) {
      if (!nodos.has(it.g)) {
        const gi = grupos.length, node = new T.Group();
        node.name = 'KIN_ESC_' + gi; node.userData.pmStair = gi; node.userData.kinBody = 'ESC_' + gi; node.matrixAutoUpdate = false; part.add(node);
        const gr = { node, nd: { k: it.g, tipo: it.g }, i: gi }; grupos.push(gr); nodos.set(it.g, gr);
      }
      const gr = nodos.get(it.g), p = R.meta.piezas[it.p];
      const hex = p.color ? '#' + new T.Color(p.color[0], p.color[1], p.color[2]).getHexString() : (AMARILLOS.has(it.g) ? COLORES.amarillo : COLORES.acero);
      const mat = material(hex, !!p.color || AMARILLOS.has(it.g)), clave = gr.i + '|' + mat.name;
      if (!lotes.has(clave)) lotes.set(clave, { gr, mat, items: [], nv: 0, nt: 0 });
      const L = lotes.get(clave);
      const Mi = new T.Matrix4().set(...it.m, 0, 0, 0, 1), Mr = S.clone().multiply(Mi).multiply(S);     // ocurrencia reflejada
      L.items.push({ g: geos[it.p], M: toPart.clone().multiply(Mapa).multiply(Mr), it, p, v0: L.nv });
      L.nv += p.nv; L.nt += p.nt; trisTotal += p.nt;
    }
    for (const L of lotes.values()) {
      const pos = new Float32Array(L.nv * 3), nor = new Float32Array(L.nv * 3), idx = L.nv > 65535 ? new Uint32Array(L.nt * 3) : new Uint16Array(L.nt * 3);
      const v = new T.Vector3(), Nm = new T.Matrix3();
      let ti = 0;
      for (const x of L.items) {
        const P = x.g.attributes.position, N = x.g.attributes.normal, I = x.g.index.array; Nm.getNormalMatrix(x.M);
        for (let i = 0; i < P.count; i++) {
          v.fromBufferAttribute(P, i).applyMatrix4(x.M); pos[(x.v0 + i) * 3] = v.x; pos[(x.v0 + i) * 3 + 1] = v.y; pos[(x.v0 + i) * 3 + 2] = v.z;
          v.fromBufferAttribute(N, i).applyMatrix3(Nm).normalize(); nor[(x.v0 + i) * 3] = v.x; nor[(x.v0 + i) * 3 + 1] = v.y; nor[(x.v0 + i) * 3 + 2] = v.z;
        }
        for (let i = 0; i < I.length; i++) idx[ti++] = I[i] + x.v0;
      }
      const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(pos, 3)); g.setAttribute('normal', new T.BufferAttribute(nor, 3)); g.setIndex(new T.BufferAttribute(idx, 1));
      g.computeBoundingBox(); g.computeBoundingSphere();
      const mesh = new T.Mesh(g, L.mat);
      mesh.name = 'ESCALERA_' + L.gr.nd.tipo + '_' + L.mat.name; mesh.castShadow = true; mesh.receiveShadow = true;
      mesh.userData = Object.assign({}, base, { pmStair: L.gr.i, pmStairCAD: true, pmGrupo: L.gr.nd.tipo });
      L.gr.node.add(mesh); M.meshes.push(mesh);
      for (const x of L.items) rangos.push({ ruta: x.it.ruta, archivo: x.p.archivo, grupo: L.gr.nd.tipo, mesh, v0: x.v0, v1: x.v0 + x.p.nv });
    }
    for (const g of geos) g.dispose();
    // el modelo de referencia anterior se sustituye por este ensamblaje
    for (const m of viejas) { m.visible = false; m.parent && m.parent.remove(m); const k = M.meshes.indexOf(m); if (k >= 0) M.meshes.splice(k, 1); }
    const alfa = PHI_GUARDADA;
    const E = D.escalera = { parte: part, grupos, H, toPart, fromPart, alfa, ang: 0, theta: alfa, trisTotal, trisOrig: R.meta.triangulos,
      piezas: R.meta.piezas.length, ocurrencias: R.meta.instancias.length, ms: 0, J, pose: poseEn, phiDeT, Mapa, PHI_GUARDADA, Lcil0, L_GUARDADA, rangos };
    // pieza de la escalera a la que pertenece un vértice de una de sus mallas (inspección)
    E.piezaDe = (mesh, vi) => rangos.find(x => x.mesh === mesh && vi >= x.v0 && vi < x.v1) || null;
    // vértices (mundo) de las ocurrencias cuyo nombre cumple una expresión (pruebas)
    E.puntosPieza = (re, paso = 1) => { const out = [], v = new T.Vector3(); for (const x of rangos) if (re.test(x.ruta)) { x.mesh.updateMatrixWorld(true); const P = x.mesh.geometry.attributes.position; for (let i = x.v0; i < x.v1; i += paso) out.push(v.fromBufferAttribute(P, i).applyMatrix4(x.mesh.matrixWorld).clone()); } return out; };
    D.P.angEsc = alfa / RAD;
    // movimiento de cada grupo en el marco de la hoja para un avance de recogida t ∈ [0, 1]
    const cache = new Map();
    E.mov = t => { const k = t.toFixed(5); let m = cache.get(k); if (!m) { m = movimientos(poseEn(phiDeT(t))); if (cache.size > 96) cache.clear(); cache.set(k, m); } return m; };
    E.matriz = function (gr, t) {
      const m = E.mov(t)[gr.nd.tipo] || ID;
      return Mapa.clone().multiply(new T.Matrix4().set(...m)).multiply(MapaI);
    };
    D.ponerEscalera = function (ang) {
      const t = E.alfa ? PM.clamp(ang / E.alfa, 0, 1) : 0;
      for (const gr of grupos) { gr.node.matrix.copy(toPart).multiply(E.matriz(gr, t)).multiply(fromPart); gr.node.matrixWorldNeedsUpdate = true; }
      E.ang = ang; E.t = t;
    };
    // inspección y pruebas: escalera con un giro cualquiera de la columna (radianes), dentro del recorrido del CAD
    E.ponerGiro = function (phi) {
      const mv = movimientos(poseEn(phi));
      for (const gr of grupos) { const m = Mapa.clone().multiply(new T.Matrix4().set(...(mv[gr.nd.tipo] || ID))).multiply(MapaI); gr.node.matrix.copy(toPart).multiply(m).multiply(fromPart); gr.node.matrixWorldNeedsUpdate = true; }
    };
    D.ponerEscalera(0);
    E.ms = performance.now() - t0;
    M.root.visible = false; // la vista de operación usa la réplica; el CAD completo se muestra en el modo pasamanos
  };

})();
