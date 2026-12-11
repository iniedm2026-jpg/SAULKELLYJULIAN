/* Disposición de las esclusas de Pedro Miguel según la hoja «ESCLUSAS DE PEDRO MIGUEL» del plano «Ubicación de la
   maquinaria»: dos vías (oeste y este) separadas por la isla central, con seis conjuntos de compuertas de inglete por
   vía (dos aguas arriba, uno intermedio y tres aguas abajo), cada uno con dos hojas numeradas (MG 50 a MG 73).

   Marco local de la esclusa (window.__sim.lock.frame): +x = aguas arriba (el vértice de las hojas cerradas apunta
   aguas arriba), +y = arriba. Mirando aguas arriba, +z queda a la derecha = ESTE. Por eso la cámara del modelo
   original (z ∈ [−hw, hw], con el pasamanos detallado) es la VÍA OESTE, la isla central queda en z ∈ [hw, hw+18] y la
   cámara paralela es la VÍA ESTE. El plano no indica el norte; se conserva su identificación este/oeste.

   Este módulo también abre los puntos de enganche que la aplicación usa mientras construye las instalaciones:
   nichos de las hojas en los muros, hueco del acceso subterráneo, salas, consola y escalera de la hoja. */
(function () {
  'use strict';
  const PM = window.PM;
  const D = (PM.disp = { listo: false });

  // ------------------------------------------------------------------ parámetros (aproximados, documentados)
  const P = (D.P = {
    nivelSuperior: -1.2,     // nivel aguas arriba (corte Culebra) del modelo original
    desnivel: 9.4,           // Pedro Miguel: un solo escalón (aprox. 9,4 m)
    fondo: -23.0,            // fondo de las cámaras
    umbral: -14.6,           // umbral (busco) de las compuertas superiores
    tolNivel: 0.05,          // tolerancia para considerar iguales dos niveles (m)
    sepGuardia: 23,          // separación entre conjuntos consecutivos (m, estimada: la hoja abierta mide 20 m)
    distIntermedia: 122,     // compuerta intermedia a 400 pies de la superior (estimado)
    xInferior: -314.4,       // bisagras de las compuertas inferiores (≈ 1000 pies útiles de cámara)
    xMuroFin: 150,           // fin de los muros de aproximación aguas arriba
    xMuroIni: -470,          // fin de los muros de aproximación aguas abajo
    rampa: [-368, -399],     // tramo en pendiente de los muros y vías aguas abajo (estimado)
    viaDist: 4.1,            // eje de la vía de remolque desde el paramento (m): deja libre la escalera levantada
    ejeEscY: 0.16,           // eje de giro de la escalera: en la vertical de la bisagra de la hoja, 0,16 m sobre el coronamiento
    angEsc: 18.5,             // giro de la escalera al recogerse (grados): abatimiento descendente; pm-escaleras ajusta el ángulo a la pendiente real
    franja: 1.9,             // franja abierta del nicho junto al paramento (m)
    labio: 4.4,              // tramo del nicho junto a la bisagra cubierto por el coronamiento (m)
    yLabio: 1.05,            // cara inferior de ese coronamiento: por debajo pasan la hoja, el pasamanos a ras de piso,
                             // la escalera recogida (postes plegados hasta ≈0,95 m) y los barandales del pie abatidos
    holguraNicho: 0.25,
  });
  P.nivelInferior = P.nivelSuperior - P.desnivel;

  // Numeración del plano (de oeste a este en cada línea de compuertas): vía oeste impar = muro oeste, par = isla;
  // vía este impar = isla, par = muro este. Conjuntos de aguas arriba (G1) a aguas abajo (G6).
  const MG = {
    O: { G1: [53, 52], G2: [57, 56], G3: [61, 60], G4: [65, 64], G5: [69, 68], G6: [73, 72] },
    E: { G1: [51, 50], G2: [55, 54], G3: [59, 58], G4: [63, 62], G5: [67, 66], G6: [71, 70] },
  };
  D.MG = MG;
  const NOMBRES = { G1: 'Guardia superior', G2: 'Superior', G3: 'Intermedia', G4: 'Inferior', G5: 'Inferior de guardia', G6: 'Inferior exterior' };
  D.NOMBRES = NOMBRES;

  // ------------------------------------------------------------------ geometría de referencia (hoja del modelo CAD)
  function hojaCAD(S, T) {
    const Fi = S.lock.frame.clone().invert();
    const pts = []; const v = new T.Vector3();
    S.machine.root.updateMatrixWorld(true);
    for (const m of S.machine.meshes) {
      const p = m.userData.part; if (!p || p.userData.partType !== 'compuerta_miter') continue;
      const at = m.geometry.attributes.position; const paso = Math.max(1, Math.floor(at.count / 400));
      for (let i = 0; i < at.count; i += paso) pts.push(v.fromBufferAttribute(at, i).applyMatrix4(m.matrixWorld).applyMatrix4(Fi).clone());
    }
    if (pts.length < 10) return null;
    let mx = 0, mz = 0; for (const p of pts) { mx += p.x; mz += p.z; } mx /= pts.length; mz /= pts.length;
    let sxx = 0, szz = 0, sxz = 0; for (const p of pts) { const dx = p.x - mx, dz = p.z - mz; sxx += dx * dx; szz += dz * dz; sxz += dx * dz; }
    const ang = 0.5 * Math.atan2(2 * sxz, sxx - szz); let ux = Math.cos(ang), uz = Math.sin(ang);
    let tmin = 1e9, tmax = -1e9; for (const p of pts) { const t = (p.x - mx) * ux + (p.z - mz) * uz; tmin = Math.min(tmin, t); tmax = Math.max(tmax, t); }
    let A = { x: mx + ux * tmin, z: mz + uz * tmin }, B = { x: mx + ux * tmax, z: mz + uz * tmax };
    if (Math.abs(A.z) < Math.abs(B.z)) [A, B] = [B, A];              // A = bisagra (junto al muro)
    const L = Math.hypot(B.x - A.x, B.z - A.z); ux = (B.x - A.x) / L; uz = (B.z - A.z) / L;
    return { A, B, L, ux: Math.abs(ux), uzAbs: Math.abs(uz) };
  }

  // ------------------------------------------------------------------ cálculo de la disposición (perezoso)
  D.calcular = function () {
    if (D._c) return D._c;
    const S = window.__sim, T = S && S.THREE;
    if (!S || !T || !S.lock || !S.lock.ready || !S.machine || !S.machine.ready) return null;
    const geo = (S.facility && S.facility.geo) || window.__pmGeo;
    const hw = S.lock.halfWidth, top = geo ? geo.top : 1.4738;
    const ref = hojaCAD(S, T); if (!ref) return null;
    const iz0 = hw, iz1 = hw + 18, z0E = iz1, z1E = iz1 + 2 * hw;
    const dA = Math.abs(ref.A.z) - hw;                                // bisagra detrás del paramento
    const sMin = -0.89, sMax = 1.69;                                  // espesor de la hoja respecto a su eje (CAD)
    const xG2 = ref.A.x;
    const xs = { G1: xG2 + P.sepGuardia, G2: xG2, G3: xG2 - P.distIntermedia, G4: P.xInferior, G5: P.xInferior - P.sepGuardia, G6: P.xInferior - 2 * P.sepGuardia };
    const c = { hw, top, iz0, iz1, z0E, z1E, offE: (z0E + z1E) / 2, dA, L: ref.L, ux: ref.ux, uzAbs: ref.uzAbs, sMin, sMax, xs, vertice: ref.L * ref.ux };
    // vías: caras (z del paramento) y sentido hacia dentro del muro (σ)
    c.vias = {
      O: { id: 'O', nombre: 'Vía oeste', zF: [-hw, hw], centro: 0, sigma: [-1, 1], muros: ['Muro oeste', 'Isla central'] },
      E: { id: 'E', nombre: 'Vía este', zF: [z0E, z1E], centro: (z0E + z1E) / 2, sigma: [-1, 1], muros: ['Isla central', 'Muro este'] },
    };
    // hojas: bisagra, dirección cerrada, normal, ángulo de apertura, nicho
    c.hojas = [];
    for (const via of ['O', 'E']) {
      const V = c.vias[via];
      for (const g of Object.keys(xs)) {
        for (const lado of [0, 1]) {
          const zF = V.zF[lado], sig = V.sigma[lado];
          const xh = xs[g], zh = zF + sig * dA;
          const u = { x: ref.ux, z: -sig * ref.uzAbs };               // hacia el centro de la vía y aguas arriba
          const n = { x: ref.uzAbs, z: sig * ref.ux };                // cara de aguas arriba (queda contra el muro al abrir)
          const phi = -sig * Math.atan2(ref.uzAbs, ref.ux);             // giro (eje y) que lleva u a +x
          const num = MG[via][g][lado];
          const h = { id: 'MG' + num, num, via, conjunto: g, lado, muro: V.muros[lado], xh, zh, zF, sig, u, n, phi, L: ref.L };
          h.nicho = nicho(h, c);
          h.cil = cilindro(h);
          h.principal = via === 'O' && g === 'G2';
          c.hojas.push(h);
        }
      }
    }
    // zona del pasamanos detallado: MG 57 (muro oeste) es la hoja del modelo; MG 56 es su gemela reflejada
    D._c = c; D.listo = true;
    return c;
  };

  // Nicho: barrido de la hoja (rectángulo w∈[0, L+0.2], s∈[sMin, sMax]) entre cerrada y abierta; parte dentro del muro.
  function nicho(h, c) {
    let x0 = 1e9, x1 = -1e9, zIn = 0;
    for (let k = 0; k <= 24; k++) {
      const a = h.phi * k / 24, ca = Math.cos(a), sa = Math.sin(a);
      for (const w of [0, 0.5, 1, 2, c.L * 0.5, c.L + 0.2]) for (const s of [c.sMin, 0, c.sMax]) {
        const px = h.u.x * w + h.n.x * s, pz = h.u.z * w + h.n.z * s;
        const x = h.xh + px * ca + pz * sa, z = h.zh - px * sa + pz * ca;
        const dentro = h.sig * (z - h.zF);                            // >0: detrás del paramento
        if (dentro > -0.02) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); zIn = Math.max(zIn, dentro); }
      }
    }
    const m = P.holguraNicho, prof = zIn + m;
    const zA = h.zF, zB = h.zF + h.sig * prof;
    return { x0: x0 - m, x1: x1 + m, z0: Math.min(zA, zB), z1: Math.max(zA, zB), prof, labioX: x0 - m + P.labio };
  }

  // Cilindro hidráulico de la hoja (modernización del Canal: conexión directa, un cilindro por hoja). El vástago se une al
  // ojo que trae el CAD de la hoja («rod eye»: pasador vertical a 5,674 m de la bisagra y 0,118 m del eje de la viga, con
  // el rodamiento 0,585 m bajo la cubierta del pasamanos). El muñón va dentro del muro, en una cámara detrás del fondo del
  // nicho, y el cilindro sale por una abertura del paramento. Muñón a 5,08 m aguas arriba de la bisagra, 5,65 m detrás del
  // fondo del nicho (la camisa, con su cabeza y su corona de pernos, queda entera dentro del muro y por la abertura solo
  // sale el vástago) y 0,2 m por encima del ojo (el cilindro baja menos de 2° hacia la hoja, lo que absorben el anillo
  // cardánico y la rótula del ojo, y su cabeza pasa sobre la viga de la hoja abierta): el vástago entra siempre por el
  // lado abierto del soporte del ojo y no toca el mecanismo del pasamanos, la escalera ni la hoja en toda la apertura.
  // En el muro central, los cilindros de las dos vías se separan 1,3 m a lo largo del muro (0,65 m cada uno) para que sus
  // camisas no se crucen. Carrera: 5,21 m en los muros exteriores (12,94 m entre pasadores con la hoja cerrada, 7,73 m
  // abierta) y 5,02 m y 5,38 m en el muro central.
  const OJO = { w: 5.674, s: 0.118, y: -0.585 };
  const CIL = { dx: 5.08, prof: 5.65, dy: 0.2, r: 0.29, revest: 0.15, separacionCentral: 0.65 };
  // hojas cuyo nicho está en el muro central (entre las dos vías)
  const enMuroCentral = h => (h.via === 'O') === (h.sig > 0);
  D.dxCilindro = h => CIL.dx + (enMuroCentral(h) ? (h.via === 'O' ? -1 : 1) * CIL.separacionCentral : 0);
  D.OJO = OJO; D.CIL = CIL;
  function cilindro(h) {
    const sg = h.sig > 0 ? 1 : -1, sE = h.sig < 0 ? OJO.s : -OJO.s;
    const pto = ang => {
      const ca = Math.cos(ang), sa = Math.sin(ang);
      const ux = h.u.x * ca + h.u.z * sa, uz = -h.u.x * sa + h.u.z * ca, nx = (h.n.x * ca + h.n.z * sa) * sg, nz = (-h.n.x * sa + h.n.z * ca) * sg;
      return [h.xh + ux * OJO.w + nx * sE, h.zh + uz * OJO.w + nz * sE];
    };
    const zBack = h.zF + h.sig * h.nicho.prof;
    const A = [h.xh + D.dxCilindro(h), OJO.y + CIL.dy, zBack + h.sig * CIL.prof];
    const dist = B => Math.hypot(B[0] - A[0], CIL.dy, B[1] - A[2]);
    // cámara del muñón: barrido del cilindro entre el muñón (con su tapa trasera) y el fondo del nicho, más los soportes;
    // holgura de 0,11 m alrededor de las bridas y revestimiento de concreto de 0,15 m
    let xa = A[0] - 0.55, xb = A[0] + 0.55;
    for (let k = 0; k <= 24; k++) {
      const B = pto(h.phi * k / 24), L = dist(B), dx = (B[0] - A[0]) / L, dz = (B[1] - A[2]) / L;
      const tCara = CIL.prof / Math.max(1e-3, -h.sig * dz);
      for (let t = -0.5; t <= tCara + 0.05; t += 0.1) { const x = A[0] + dx * t; xa = Math.min(xa, x); xb = Math.max(xb, x); }
    }
    const holg = CIL.r + 0.11 + CIL.revest;
    const zf = zBack - h.sig * 0.02, zp = zBack + h.sig * (CIL.prof + 0.75 + CIL.revest);
    const cav = { x0: xa - holg, x1: xb + holg, y0: A[1] - 0.765, y1: A[1] + 0.665, z0: Math.min(zf, zp), z1: Math.max(zf, zp) };
    return { A, sE, zBack, cav, retraido: dist(pto(h.phi)), extendido: dist(pto(0)), carrera: dist(pto(0)) - dist(pto(h.phi)) };
  }

  // Muesca del coronamiento en la arista del muro, donde pasan el tramo y el poste superior de la escalera desplegada
  // (barrido con vóxeles de 1 cm de todas las piezas de la escalera en el espesor del coronamiento, de la cara inferior
  // del labio a 1,5 cm bajo la corona, a lo largo de toda la recogida; marco de la hoja cerrada: w desde la bisagra,
  // s). Se prolonga más allá de la arista y se le dan 3 cm de holgura. El resto del coronamiento, incluido el apoyo del
  // descanso, es macizo.
  const MUESCA_ESCALERA = [[1.392, -0.237], [1.474, -0.356], [1.80, -0.356], [1.80, -0.086], [1.47, -0.086], [1.392, -0.227]];
  const HOLGURA_MUESCA = 0.03;
  // polígono convexo en el plano (x, z) del marco de la esclusa, con área positiva (interior a la izquierda de cada lado)
  // y desplazado hacia fuera m metros: cada lado se desplaza y los vértices pasan a la intersección de lados contiguos
  D.desplazarPoligono = function (p, m) {
    let area = 0; for (let i = 0; i < p.length; i++) { const a = p[i], b = p[(i + 1) % p.length]; area += a[0] * b[1] - b[0] * a[1]; }
    if (area < 0) p = p.slice().reverse();
    const L = p.map((a, i) => { const b = p[(i + 1) % p.length], dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz), nx = -dz / l, nz = dx / l; return [a[0] - nx * m, a[1] - nz * m, dx, dz]; });
    return L.map((l1, i) => {
      const l0 = L[(i + L.length - 1) % L.length], det = l0[2] * l1[3] - l0[3] * l1[2];
      if (Math.abs(det) < 1e-9) return [l1[0], l1[1]];
      const t = ((l1[0] - l0[0]) * l1[3] - (l1[1] - l0[1]) * l1[2]) / det;
      return [l0[0] + l0[2] * t, l0[1] + l0[3] * t];
    });
  };
  D.MUESCA_ESCALERA = MUESCA_ESCALERA;
  D.muescaEscalera = h => D.desplazarPoligono(MUESCA_ESCALERA.map(([w, s]) => [h.xh + h.u.x * w - h.n.x * s, h.zh + h.u.z * w - h.n.z * s]), HOLGURA_MUESCA);

  // Perfil de coronamiento / vías (cambio de nivel aguas abajo de las compuertas inferiores)
  D.yCorona = function (x) {
    const c = D._c, top = c ? c.top : 1.4738;
    const [r0, r1] = P.rampa;
    if (x >= r0) return top;
    if (x <= r1) return top - P.desnivel;
    return top - P.desnivel * (r0 - x) / (r0 - r1);
  };

  // ------------------------------------------------------------------ enganches de la construcción de instalaciones
  // Cajas que no deben construirse (nichos de las hojas y hueco del acceso subterráneo).
  function huecos() {
    const c = D.calcular(); if (!c) return [];
    if (D._huecos) return D._huecos;
    const out = [];
    for (const h of c.hojas) {
      const n = h.nicho;
      if (n.x1 < -76 || n.x0 > 76) continue;                           // solo los muros de la aplicación original (|x| < 76 m)
      out.push({ x0: n.x0, x1: n.x1, y0: -60, y1: c.top + 5, z0: n.z0, z1: n.z1 });
      out.push(h.cil.cav);                                              // cámara del muñón del cilindro
    }
    const a = D.accesoSub(); if (a) out.push(a.hueco);
    return (D._huecos = out);
  }
  D.huecos = huecos;
  window.__pmPartirBloque = function (x0, x1, y0, y1, z0, z1) {
    const H = huecos(); if (!H.length) return null;
    const caja = { x0: Math.min(x0, x1), x1: Math.max(x0, x1), y0: Math.min(y0, y1), y1: Math.max(y0, y1), z0: Math.min(z0, z1), z1: Math.max(z0, z1) };
    if (caja.y0 >= (D._c ? D._c.top : 1.47) - 0.01) return null;      // elementos sobre el coronamiento: intactos
    const toca = H.filter(h => !(h.x0 >= caja.x1 || h.x1 <= caja.x0 || h.y0 >= caja.y1 || h.y1 <= caja.y0 || h.z0 >= caja.z1 || h.z1 <= caja.z0));
    if (!toca.length) return null;
    return PM.restarCajas(caja, toca).map(p => [p.x0, p.x1, p.y0, p.y1, p.z0, p.z1]);
  };

  // elementos planos sobre el coronamiento: se recortan solo sobre la franja abierta de los nichos, la muesca de la
  // escalera y la escotilla
  function franjasAbiertas() {
    const c = D.calcular(); if (!c) return [];
    if (D._franjas) return D._franjas;
    const out = [];
    for (const h of c.hojas) {
      const n = h.nicho; if (n.x1 < -76 || n.x0 > 76) continue;
      const za = h.zF, zb = h.zF + h.sig * P.franja;
      out.push({ x0: n.labioX, x1: n.x1, y0: -60, y1: c.top + 5, z0: Math.min(za, zb) - 0.15, z1: Math.max(za, zb) + 0.15 });
      // remates del coronamiento sobre la muesca de la escalera (la franja amarilla del borde, cantos): se recortan
      const hp = D.muescaEscalera(h);
      let hx0 = 1e9, hx1 = -1e9, hz0 = 1e9, hz1 = -1e9; for (const [x, z] of hp) { hx0 = Math.min(hx0, x); hx1 = Math.max(hx1, x); hz0 = Math.min(hz0, z); hz1 = Math.max(hz1, z); }
      out.push({ x0: hx0, x1: hx1, y0: -60, y1: c.top + 5, z0: hz0, z1: hz1 });
    }
    const a = D.accesoSub(); if (a) out.push(a.hueco);
    return (D._franjas = out);
  }
  window.__pmPartirSpan = function (x0, x1, y0, y1, z0, z1) {
    const top = D._c ? D._c.top : 1.47;
    if (Math.min(y0, y1) < top - 0.01) return window.__pmPartirBloque(x0, x1, y0, y1, z0, z1);
    if (Math.max(y0, y1) > top + 0.12) return null;
    const caja = { x0: Math.min(x0, x1), x1: Math.max(x0, x1), y0: Math.min(y0, y1), y1: Math.max(y0, y1), z0: Math.min(z0, z1), z1: Math.max(z0, z1) };
    const H = franjasAbiertas().filter(h => !(h.x0 >= caja.x1 || h.x1 <= caja.x0 || h.z0 >= caja.z1 || h.z1 <= caja.z0));
    if (!H.length) return null;
    return PM.restarCajas(caja, H).map(p => [p.x0, p.x1, p.y0, p.y1, p.z0, p.z1]);
  };
  // escalas del paramento y bolardos: no se construyen sobre el hueco
  window.__pmEnNicho = function (x, z) {
    const c = D.calcular(); if (!c) return false;
    for (const h of c.hojas) {
      const n = h.nicho; if (x < n.x0 - 0.3 || x > n.x1 + 0.3) continue;
      const d = h.sig * (z - h.zF);
      if (Math.abs(d) < 0.2) return true;                                 // sobre el paramento (ya no existe ahí)
      if (d >= 0 && d <= P.franja + 0.1 && x >= n.labioX - 0.3) return true;  // sobre la franja abierta
    }
    return false;
  };
  window.__pmTramosBaranda = function (t, i) {
    const c = D.calcular(); if (!c || Math.abs(t[2] - i[2]) > 0.01) return null;
    const z = t[2], xa = Math.min(t[0], i[0]), xb = Math.max(t[0], i[0]);
    let tramos = [[xa, xb]], corto = false;
    for (const h of c.hojas) {
      const n = h.nicho, d = h.sig * (z - h.zF);
      if (d < -0.3 || d > P.franja + 0.2) continue;
      for (const [a,b] of [[n.labioX,n.x1],[h.xh-1.2,h.xh+1.8]])
        tramos = tramos.flatMap(([p, q]) => { if (b <= p || a >= q) return [[p, q]]; corto = true; return [[p, Math.max(p, a)], [Math.min(q, b), q]].filter(([m, k]) => k - m > 0.6); });
    }
    if (!corto) return null;
    return tramos.map(([p, q]) => [[p, t[1], z], [q, i[1], z]]);
  };
  window.__pmSinViasOriginales = true;
  window.__pmTopeTexto = '';
  // escalera de acceso: escotilla con baranda en el suelo de la isla y escalera hasta la galería
  window.__pmAccesoGeo = function (t, e, pr, Uu, Lu) {
    try {
      const A = D.accesoSub(); if (!A) return;
      const { a, c, xa, xb, z0, z1, Se, Ze, u } = A, N = 22, sube = (a - c) / N, paso = (xa - xb) / N;
      for (let k = 0; k < N; k++) {
        const y = a - (k + 1) * sube, x0 = xa - (k + 1) * paso, x1 = xa - k * paso;
        t.span('int', 'floor', e.floor, x0, x1 + 0.005, y - sube - 0.03, y, z0, z1);
        t.span('int', 'decor', e.darkMetal, x1 - 0.04, x1, y, y + 0.006, z0 + 0.01, z1 - 0.01);
      }
      // paredes del pozo entre el techo de la galería y la losa, y pared del fondo
      const y0 = c + 2.6, y1 = a - 0.32;
      for (const z of [Se, Ze]) t.span('int', 'solid', e.plaster, xb + 1.4, xa + 0.2, y0, y1, z - 0.08, z + 0.08);
      t.span('int', 'solid', e.plaster, xa + 0.05, xa + 0.2, c, y1, Se, Ze);
      // pasamanos rojos (como en la foto IMG-0026) a ambos lados
      for (const z of [z0 + 0.06, z1 - 0.06]) t.pipe('int', 'decor', e.red, [xa + 0.1, a + 0.9, z], [xb - 0.2, c + 0.9, z], 0.03, 8);
      Lu(t, 'int', [(xa + xb) / 2 + 1.5, a - 0.45, u], 0.8, e, 0);
      // escotilla en la superficie: marco amarillo y baranda en tres lados (la entrada queda del lado +x)
      const h = A.hueco;
      t.span('extCover', 'decor', e.yellow, h.x0 - 0.12, h.x1, a, a + 0.02, Se - 0.14, Se - 0.02);
      t.span('extCover', 'decor', e.yellow, h.x0 - 0.12, h.x1, a, a + 0.02, Ze + 0.02, Ze + 0.14);
      t.span('extCover', 'decor', e.yellow, h.x0 - 0.12, h.x0, a, a + 0.02, Se - 0.14, Ze + 0.14);
      Uu(t, 'extCover', [h.x0 - 0.06, a, Se - 0.12], [h.x1 - 0.1, a, Se - 0.12], e);
      Uu(t, 'extCover', [h.x0 - 0.06, a, Ze + 0.12], [h.x1 - 0.1, a, Ze + 0.12], e);
      Uu(t, 'extCover', [h.x0 - 0.06, a, Se - 0.12], [h.x0 - 0.06, a, Ze + 0.12], e);
      t.pipe('extCover', 'solid', e.steel, [h.x1 + 0.5, a, Se - 0.45], [h.x1 + 0.5, a + 1.75, Se - 0.45], 0.035, 8);
      pr(t, 'extCover', [h.x1 + 0.53, a + 1.55, Se - 0.45], 0.95, 0.26, 'ACCESO A GALERÍA', '#e8e6dc', '#24313a', Math.PI / 2);
    } catch (err) { console.error('[PM] acceso subterráneo', err); }
  };

  // Acceso subterráneo: escotilla en el suelo de la isla (fuera de la torre) con escalera a la galería.
  D.accesoSub = function () {
    const S = window.__sim, g = (S && S.facility && S.facility.geo) || window.__pmGeo; if (!g) return null;
    const i = g.sx, r = g.hw, a = g.top, c = g.floor, u = g.corrZ;
    const Se = u - 0.94, Ze = u + 0.94;
    const xa = i + 16.4, xb = i + 11.0;                                 // escalera: arriba en xa, abajo en xb (baja hacia −x)
    return { i, r, a, c, u, Se, Ze, xa, xb, z0: Se + 0.12, z1: Ze - 0.12,
      hueco: { x0: i + 12.6, x1: i + 16.45, y0: c + 2.6 - 0.05, y1: a + 0.5, z0: Se - 0.02, z1: Ze + 0.02 } };
  };
  window.__pmTorreSinEscalera = true;
  window.__pmSalas = i => ({ hid: i - 6.5, ele: i - 12.5 });             // fuera de los nichos de MG 56 y MG 55
  // cuadros con fotos de la visita: en la pared de la galería (antes estaban en la escalera de la torre)
  window.__pmCuadros = function (t, e, g) {
    const Se = g.u - 0.94, y = g.c + 1.45;
    const lista = [
      { photo: 'referencias/20261006_113636.jpg', pos: [g.i + 3.6, y, Se + 0.09], rotY: 0 },
      { photo: 'referencias/20261006_110502.jpg', pos: [g.i + 6.4, y, Se + 0.09], rotY: 0, portrait: true },
      { photo: 'referencias/20261006_115231.jpg', pos: [g.i + 9.2, y, Se + 0.09], rotY: 0 },
    ];
    for (const H of lista) {
      const [w, hgt] = H.portrait ? [0.5, 0.64] : [0.64, 0.48];
      t.box('int', 'decor', e.wood, [H.pos[0], H.pos[1], H.pos[2] - 0.006], [w + 0.06, hgt + 0.06, 0.02]); H.size = [w, hgt];
      H.pos[2] += 0.004;
    }
    return lista;
  };

  // Consola de operación del pasamanos: en superficie, en el lado ESTE de la vía oeste (isla central), junto al paso.
  D.consola = function (landing) {
    const c = D.calcular(); const S = window.__sim; const hw = S.lock.halfWidth, i = S.lock.stairX;
    return { pos: [i - 6.2, landing, hw + P.viaDist + 2.35], rotY: Math.PI };   // mira hacia la compuerta (−z)
  };
  window.__pmConsola = landing => D.consola(landing).pos;
  window.__pmConsolaRot = () => D.consola(0).rotY;

  // Puntos del recorrido, zonas y pozo de la escalera (la escalera ya no está dentro de la torre)
  window.__pmLayout = function (L) {
    const A = D.accesoSub(); if (!A) return;
    const { i, a, c, u, xa, xb } = A;
    L.points.escalera = { position: [xa + 1.6, a, u], yaw: Math.PI / 2, label: 'Acceso subterráneo (isla central)' };
    L.points.galeria = { position: [xb - 1.5, c, u], yaw: Math.PI / 2, label: 'Galería de servicio' };
    const b = L.bounds.find(x => x.zone === 'escalera'); if (b) Object.assign(b, { x0: xb - 0.2, x1: xa + 0.4, z0: A.Se, z1: A.Ze, y0: c - 0.3, y1: a + 1.5 });
    L.shaft = { x0: xb - 0.5, x1: xa + 1.2, z0: A.Se - 0.3, z1: A.Ze + 0.3, y0: c - 0.5, y1: a + 3.5 };
    L.porch = { x0: xb, x1: xa + 2.5, z0: A.Se - 1.2, z1: A.Ze + 1.2, y0: a - 0.5, y1: a + 3 };
    D.layout = L;
  };

  // El cuerpo articulado de la escalera se construye en pm-escaleras.js antes de crear las copias.
})();
