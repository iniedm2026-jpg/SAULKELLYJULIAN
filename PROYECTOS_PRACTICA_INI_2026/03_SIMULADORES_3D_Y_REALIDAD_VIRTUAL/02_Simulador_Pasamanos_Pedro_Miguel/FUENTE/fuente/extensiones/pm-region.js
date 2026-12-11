/* Entorno regional de Pedro Miguel (solo visual, detalle reducido): Corte Culebra con el Puente Centenario aguas arriba,
   lago Miraflores y esclusas de Miraflores aguas abajo, terreno lejano y rótulos discretos.
   Posiciones: coordenadas de OpenStreetMap (compuertas de Pedro Miguel y Miraflores, tablero del Puente Centenario)
   llevadas al marco local con un plano tangente alineado con el eje real de las cámaras (rumbo 312° hacia aguas
   arriba). Referencia: vértice de la compuerta superior de la vía oeste (MG 56/57) en x = 8,6 m. Ver
   Documentacion\FUENTES_CONSULTADAS.txt. Las formas del terreno, de las orillas y de Miraflores son reconstrucciones
   aproximadas; los niveles de agua son los publicados (lago Gatún 26 m, lago Miraflores 16,5 m, mar 0 m) llevados a la
   escala del modelo (corte −1,2 m · lago −10,6 m · Pacífico −27,2 m). */
(function () {
  'use strict';
  const PM = window.PM;
  const RG = (PM.region = { listo: false });
  let T, S, G, P, top;

  // ------------------------------------------------------------------ datos geográficos en el marco local (m)
  const GEO = {
    rumboEje: 312.0,                         // rumbo del eje de Pedro Miguel hacia aguas arriba (OSM: 131,8–132,1° hacia aguas abajo)
    mfSup: { x: -2987, zE: -47.1, zO: -98.5 }, // compuertas superiores de Miraflores (vía este / vía oeste)
    mfMed: { x: -3322, zE: -70.1, zO: -121.4 },
    mfInf: { x: -3752, zE: -96.6, zO: -150.4 },
    puente: { so: [2751.5, -1008.7], ne: [2768.8, 40.2], cruce: [2761.5, -404.6] },
    nivelMar: -27.2, nivelMfMedio: -18.95,
  };
  RG.GEO = GEO;
  // rumbo geográfico (grados) de una dirección del marco local (dx, dz)
  RG.rumbo = (dx, dz) => ((GEO.rumboEje + Math.atan2(dz, dx) * 180 / Math.PI) % 360 + 360) % 360;

  const neblina = (hex, f) => new T.Color(hex).lerp(new T.Color('#c3d1de'), f);
  function forma(puntos) { const sh = new T.Shape(); puntos.forEach(([x, z], i) => (i ? sh.lineTo(x, -z) : sh.moveTo(x, -z))); sh.closePath(); return sh; }
  function planoForma(puntos, y, mat, nombre, padre) {
    const g = new T.ShapeGeometry(forma(puntos)); g.rotateX(-Math.PI / 2);
    const uv = g.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) / 10, uv.getY(i) / 10);
    const m = new T.Mesh(g, mat); m.position.y = y; m.name = nombre; m.receiveShadow = true; m.userData.noCollide = true; m.raycast = () => {}; padre.add(m); return m;
  }
  // polígono a ambos lados de una polilínea (centro) con anchos variables
  function cinta(centro, anchos) {
    const izq = [], der = [];
    for (let i = 0; i < centro.length; i++) {
      const a = centro[Math.max(0, i - 1)], b = centro[Math.min(centro.length - 1, i + 1)];
      let dx = b[0] - a[0], dz = b[1] - a[1]; const l = Math.hypot(dx, dz) || 1; dx /= l; dz /= l;
      const w = anchos[i] / 2;
      izq.push([centro[i][0] - dz * w, centro[i][1] + dx * w]); der.push([centro[i][0] + dz * w, centro[i][1] - dx * w]);
    }
    return { izq, der, poligono: izq.concat(der.slice().reverse()) };
  }
  function colina(cx, cz, rx, rz, h, semilla, y0, color) {
    const geo = new T.SphereGeometry(1, 36, 12, 0, Math.PI * 2, 0, Math.PI / 2);
    const p = geo.attributes.position, ph = semilla * 1.7;
    for (let i = 0; i < p.count; i++) {
      const x = p.getX(i), y = p.getY(i), z = p.getZ(i), ang = Math.atan2(z, x);
      const k = 1 + 0.09 * Math.sin(ang * (3 + semilla % 3) + ph) * (1 - y) + 0.05 * Math.sin(ang * 7 + ph * 2);
      p.setXYZ(i, x * rx * k, Math.pow(Math.max(0, y * (0.92 + 0.1 * Math.sin(ang * 2 + ph))), 0.85) * h, z * rz * k);
    }
    geo.computeVertexNormals();
    const n = geo.attributes.normal, col = [], sol = new T.Vector3(-0.4, 0.8, -0.35).normalize(), nv = new T.Vector3(), base = new T.Color(color);
    for (let i = 0; i < p.count; i++) { nv.fromBufferAttribute(n, i); const luz = 0.6 + 0.42 * Math.max(0, nv.dot(sol)); const c = base.clone().offsetHSL(0, 0, 0.03 * Math.sin(i * 1.7)).multiplyScalar(luz).lerp(new T.Color('#c3d1de'), 0.12); col.push(c.r, c.g, c.b); }
    geo.setAttribute('color', new T.Float32BufferAttribute(col, 3));
    const m = new T.Mesh(geo, new T.MeshLambertMaterial({ vertexColors: true })); m.position.set(cx, y0, cz); m.userData.noCollide = true; m.raycast = () => {};
    return m;
  }
  function caja(lista, x0, x1, y0, y1, z0, z1) { const g = new T.BoxGeometry(Math.abs(x1 - x0), Math.abs(y1 - y0), Math.abs(z1 - z0)); g.translate((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2); lista.push(g); }
  function unir(lista) {
    let n = 0; const ls = lista.map(g => { const x = g.index ? g.toNonIndexed() : g; n += x.attributes.position.count; return x; });
    const pos = new Float32Array(n * 3), nor = new Float32Array(n * 3); let o = 0;
    for (const g of ls) { pos.set(g.attributes.position.array, o * 3); nor.set(g.attributes.normal.array, o * 3); o += g.attributes.position.count; }
    const out = new T.BufferGeometry(); out.setAttribute('position', new T.BufferAttribute(pos, 3)); out.setAttribute('normal', new T.BufferAttribute(nor, 3)); out.computeBoundingSphere(); return out;
  }
  function malla(geo, mat, padre, nombre) { const m = new T.Mesh(geo, mat); m.name = nombre; m.userData.noCollide = true; m.raycast = () => {}; m.receiveShadow = true; padre.add(m); return m; }
  // caja orientada a lo largo de un eje (a: punto inicial, d: dirección unitaria, largo, ancho, alto)
  function bloque(lista, cx, cz, dx, dz, largo, ancho, y0, y1) {
    const g = new T.BoxGeometry(largo, y1 - y0, ancho); g.rotateY(-Math.atan2(dz, dx)); g.translate(cx, (y0 + y1) / 2, cz); lista.push(g);
  }

  // ------------------------------------------------------------------ agua: corte, lago y Miraflores
  function construirAgua(gAgua, gLejos) {
    const C = PM.compuertas, mat = C && C.aguaFija && C.aguaFija[0] ? C.aguaFija[0].material : new T.MeshStandardMaterial({ color: '#4d7a83', roughness: 0.2, metalness: 0.1 });
    if (C && C.aguaFija) C.aguaFija.forEach(m => { m.visible = false; m.userData.pmSustituida = true; });
    RG.matAgua = mat;
    // corte Culebra: de los muros de aproximación al puente y más allá (el canal gira hacia el oeste)
    const xc = P.xMuroFin + 2;
    // (recto hasta x = 1100, donde termina el entorno cercano que ya tiene sus orillas a z = −70 y 120)
    const corte = cinta([[xc, 25], [1100, 25], [1500, -25], [1900, -150], [2400, -300], [2761, -405], [3200, -520], [3900, -720], [4700, -930]],
      [190, 190, 205, 220, 225, 228, 230, 230, 230]);
    RG.corte = corte;
    planoForma(corte.poligono, P.nivelSuperior, mat, 'PM_AGUA_CORTE_REGIONAL', gAgua);
    // lago Miraflores, entre los muros de Pedro Miguel y la aproximación de Miraflores
    const xl = P.xMuroIni - 4, mz = (GEO.mfSup.zE + GEO.mfSup.zO) / 2;
    const lago = [[xl, -120], [-700, -420], [-1150, -560], [-1700, -560], [-2150, -430], [-2450, -230], [GEO.mfSup.x + 40, mz - 75], [GEO.mfSup.x, mz - 75],
      [GEO.mfSup.x, mz + 75], [GEO.mfSup.x + 40, mz + 75], [-2450, 120], [-2150, 330], [-1700, 470], [-1150, 500], [-700, 400], [xl, 170]];
    RG.lago = lago;
    planoForma(lago, P.nivelInferior, mat, 'PM_AGUA_LAGO_MIRAFLORES', gAgua);
    // cámaras de Miraflores (superior al nivel del lago, inferior a nivel intermedio) y canal hacia el Pacífico
    for (const [zA, zB, zC] of [[GEO.mfSup.zE, GEO.mfMed.zE, GEO.mfInf.zE], [GEO.mfSup.zO, GEO.mfMed.zO, GEO.mfInf.zO]]) {
      const w = 16.8;
      planoForma([[GEO.mfSup.x, zA - w], [GEO.mfMed.x, zB - w], [GEO.mfMed.x, zB + w], [GEO.mfSup.x, zA + w]], P.nivelInferior, mat, 'PM_AGUA_MF_SUPERIOR', gLejos);
      planoForma([[GEO.mfMed.x, zB - w], [GEO.mfInf.x, zC - w], [GEO.mfInf.x, zC + w], [GEO.mfMed.x, zB + w]], GEO.nivelMfMedio, mat, 'PM_AGUA_MF_INFERIOR', gLejos);
    }
    const mzI = (GEO.mfInf.zE + GEO.mfInf.zO) / 2;
    RG.canalSur = cinta([[GEO.mfInf.x, mzI], [-4200, mzI - 40], [-4800, mzI - 120], [-5600, mzI - 260]], [150, 190, 230, 260]);
    planoForma(RG.canalSur.poligono, GEO.nivelMar, mat, 'PM_AGUA_PACIFICO', gLejos);
  }

  // ------------------------------------------------------------------ terreno lejano (orillas)
  function construirTerreno(g) {
    // mismo material de hierba que el entorno cercano (sin costuras de color)
    const Em = PM.entorno && PM.entorno.mats;
    const hierba = (Em && Em.hierba) || new T.MeshLambertMaterial({ color: '#6f8f52' }), hierbaBaja = hierba;
    const Z0 = -2600, Z1 = 2200, XA = 1100, XB = 6000, XS = -6200;
    const yT = top - 0.3, yL = P.nivelInferior + 2.65, yS = GEO.nivelMar + 5;
    // orillas del corte aguas arriba de x = 1100 (el entorno cercano ya cubre hasta ahí)
    const izq = RG.corte.izq.slice(1), der = RG.corte.der.slice(1);
    const cortar = (lista, lado) => { const a = lista[0]; return [[XA, lado], [XA, a[1]], ...lista, [XB, lista[lista.length - 1][1]], [XB, lado]]; };
    planoForma(cortar(izq.map(p => [p[0], p[1]]).sort((a, b) => a[0] - b[0]), Z1), yT, hierba, 'PM_TERRENO_CORTE_ESTE', g);
    planoForma(cortar(der.map(p => [p[0], p[1]]).sort((a, b) => a[0] - b[0]), Z0), yT, hierba, 'PM_TERRENO_CORTE_OESTE', g);
    // franjas laterales entre x = −470 y 1100 (fuera del terreno cercano, que llega a z = −800 / 900)
    for (const [z0, z1] of [[Z0, -800], [900, Z1]]) {
      planoForma([[-368, z0], [XA, z0], [XA, z1], [-368, z1]], yT, hierba, 'PM_TERRENO_LATERAL', g);
      planoForma([[XS + 1, z0], [-399, z0], [-399, z1], [XS + 1, z1]], yL - 0.02, hierbaBaja, 'PM_TERRENO_LATERAL_BAJO', g);
    }
    // orillas del lago Miraflores y alrededores de Miraflores (al nivel del coronamiento bajo de Pedro Miguel)
    const lago = RG.lago, xl = lago[0][0];
    const sur = lago.slice(0, 8), norte = lago.slice(8);
    planoForma([[xl, -800], ...sur, [GEO.mfSup.x, -800]], yL, hierbaBaja, 'PM_TERRENO_LAGO_OESTE', g);
    planoForma([[GEO.mfSup.x, 900], ...norte, [xl, 900]], yL, hierbaBaja, 'PM_TERRENO_LAGO_ESTE', g);
    // tramo de Miraflores (entre las compuertas superiores e inferiores) a ambos lados de las cámaras
    const mfO = GEO.mfSup.zO - 30, mfE = GEO.mfSup.zE + 30;
    planoForma([[GEO.mfSup.x, -800], [GEO.mfSup.x, sur[sur.length - 1][1]], [GEO.mfSup.x - 1, mfO], [GEO.mfInf.x, GEO.mfInf.zO - 30], [GEO.mfInf.x, -800]], yL, hierbaBaja, 'PM_TERRENO_MF_OESTE', g);
    planoForma([[GEO.mfSup.x, 900], [GEO.mfInf.x, 900], [GEO.mfInf.x, GEO.mfInf.zE + 30], [GEO.mfSup.x - 1, mfE], [GEO.mfSup.x, norte[0][1]]], yL, hierbaBaja, 'PM_TERRENO_MF_ESTE', g);
    // lado del Pacífico, más bajo, con el canal
    const cs = RG.canalSur;
    planoForma([[GEO.mfInf.x, -800], ...cs.izq, [XS, cs.izq[cs.izq.length - 1][1]], [XS, -800]], yS, hierbaBaja, 'PM_TERRENO_PACIFICO_OESTE', g);
    planoForma([[GEO.mfInf.x, 900], [XS, 900], [XS, cs.der[cs.der.length - 1][1]], ...cs.der.slice().reverse()], yS, hierbaBaja, 'PM_TERRENO_PACIFICO_ESTE', g);
    // talud del escalón de Miraflores hacia el lado del Pacífico
    const talud = new T.BufferGeometry(), xa = GEO.mfInf.x, xb = GEO.mfInf.x - 60;
    const tri = [];
    for (const [z0, z1] of [[-800, GEO.mfInf.zO - 30], [GEO.mfInf.zE + 30, 900]]) tri.push(xa, yL, z0, xb, yS, z0, xb, yS, z1, xa, yL, z0, xb, yS, z1, xa, yL, z1);
    talud.setAttribute('position', new T.Float32BufferAttribute(tri, 3)); talud.computeVertexNormals();
    const mT = new T.Mesh(talud, new T.MeshLambertMaterial({ color: neblina('#6f6a5f', 0.25), side: T.DoubleSide })); mT.userData.noCollide = true; mT.raycast = () => {}; g.add(mT);
    // relieve: colinas del Corte Culebra (Cerro Contratistas junto al extremo oeste del puente, Cerro de Oro al este)
    // y relieve suave alrededor del lago. Formas y alturas aproximadas.
    const verde = '#4f7c3f', claro = '#6c9450';
    for (const c of [[2650, -1250, 330, 260, 115, 1, verde], [2950, 330, 300, 240, 125, 2, verde], [1700, -520, 300, 200, 60, 3, claro], [1900, 330, 280, 200, 70, 4, verde],
      [3600, -1050, 420, 300, 95, 5, verde], [3700, 160, 380, 300, 105, 6, claro], [4600, -1250, 500, 400, 110, 7, verde], [4700, -350, 420, 320, 85, 8, claro]])
      g.add(colina(c[0], c[1], c[2], c[3], c[4], c[5], yT - 1, c[6]));
    for (const c of [[-1300, -950, 420, 260, 55, 9, claro], [-2100, -900, 380, 260, 48, 10, verde], [-1500, 880, 420, 280, 60, 11, verde], [-2600, 760, 360, 260, 45, 12, claro],
      [-3500, -700, 380, 280, 70, 13, verde], [-3300, 650, 360, 260, 62, 14, claro], [-4700, -900, 500, 360, 80, 15, verde], [-4600, 750, 480, 320, 75, 16, verde]])
      g.add(colina(c[0], c[1], c[2], c[3], c[4], c[5], yL - 1, c[6]));
  }

  // ------------------------------------------------------------------ esclusas de Miraflores (detalle reducido)
  function construirMiraflores(g) {
    const E = PM.entorno, M = (E && E.mats) || {};
    const cara = M.cara || new T.MeshLambertMaterial({ color: '#8d8a82' }), corona = M.corona || new T.MeshLambertMaterial({ color: '#b9b5aa' });
    const lejos = m => { const c = m.clone(); c.color = (c.color || new T.Color('#999')).clone().lerp(new T.Color('#c3d1de'), 0.18); return c; };
    const mCara = lejos(cara), mCorona = lejos(corona);
    const yC = P.nivelInferior + 2.8, fondo = GEO.nivelMar - 14;
    const muros = [], coronas = [], compuertas = [], casa = [], techo = [];
    const vias = [['zE', +1], ['zO', -1]];
    // eje de cada vía entre compuertas (las dos vías son casi paralelas)
    const ejes = vias.map(([k]) => [[GEO.mfSup.x, GEO.mfSup[k]], [GEO.mfMed.x, GEO.mfMed[k]], [GEO.mfInf.x, GEO.mfInf[k]]]);
    const hw = 16.8;
    const tramo = (a, b, off, ancho, y1, lista, listaTop) => {
      const dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz), ux = dx / l, uz = dz / l, nx = -uz, nz = ux;
      const cx = (a[0] + b[0]) / 2 + nx * off, cz = (a[1] + b[1]) / 2 + nz * off;
      bloque(lista, cx, cz, ux, uz, l, ancho, fondo, y1 - 0.02); bloque(listaTop, cx, cz, ux, uz, l, ancho, y1 - 0.02, y1);
    };
    for (const eje of ejes) for (let i = 0; i < 2; i++) {
      // muros laterales de cada vía (15 m) — el muro central queda entre ambas vías
      tramo(eje[i], eje[i + 1], -(hw + 7.5), 15, yC, muros, coronas);
      tramo(eje[i], eje[i + 1], hw + 7.5, 15, yC, muros, coronas);
    }
    // muro central prolongado como muro guía (512 m aguas arriba y unos 440 m aguas abajo, según OSM)
    const cS = [GEO.mfSup.x, (GEO.mfSup.zE + GEO.mfSup.zO) / 2], cI = [GEO.mfInf.x, (GEO.mfInf.zE + GEO.mfInf.zO) / 2];
    const ux = (cI[0] - cS[0]) / Math.hypot(cI[0] - cS[0], cI[1] - cS[1]), uz = (cI[1] - cS[1]) / Math.hypot(cI[0] - cS[0], cI[1] - cS[1]);
    tramo([cS[0] - ux * 512, cS[1] - uz * 512], cS, 0, 7, yC, muros, coronas);
    tramo(cI, [cI[0] + ux * 440, cI[1] + uz * 440], 0, 7, GEO.nivelMar + 9, muros, coronas);
    // compuertas (hojas cerradas en V, apuntando aguas arriba): dobles en los extremos, sencillas en el centro
    const lineas = [[GEO.mfSup, 0], [GEO.mfSup, 22], [GEO.mfMed, 0], [GEO.mfInf, -24], [GEO.mfInf, 0]];
    const mComp = new T.MeshLambertMaterial({ color: neblina('#3c403b', 0.2) });
    for (const [L, dxs] of lineas) for (const [k] of vias) {
      const x = L.x + dxs, z = L[k], yTop = yC - 0.4;
      for (const s of [-1, 1]) { const ang = s * 0.32; const g2 = new T.BoxGeometry(2.2, yTop - fondo, hw * 1.06); g2.rotateY(ang); g2.translate(x + 2.8, (yTop + fondo) / 2, z + s * hw / 2); compuertas.push(g2); }
    }
    // casa de control sobre el muro central, junto a las compuertas superiores (forma aproximada)
    const xh = GEO.mfSup.x - 70, zh = (GEO.mfSup.zE + GEO.mfSup.zO) / 2 - 0.5;
    caja(casa, xh - 12, xh + 12, yC, yC + 13, zh - 6, zh + 6); caja(casa, xh - 4, xh + 4, yC + 13, yC + 18, zh - 4, zh + 4);
    const roof = new T.ConeGeometry(16, 4.5, 4); roof.rotateY(Math.PI / 4); roof.scale(1, 1, 0.55); roof.translate(xh, yC + 15.2, zh); techo.push(roof);
    malla(unir(muros), mCara, g, 'PM_MF_MUROS'); malla(unir(coronas), mCorona, g, 'PM_MF_CORONAMIENTO');
    malla(unir(compuertas), mComp, g, 'PM_MF_COMPUERTAS');
    malla(unir(casa), new T.MeshLambertMaterial({ color: neblina('#f2f1ec', 0.15) }), g, 'PM_MF_CASA');
    malla(unir(techo), new T.MeshLambertMaterial({ color: neblina('#b4583d', 0.15) }), g, 'PM_MF_TECHO');
  }

  // ------------------------------------------------------------------ Puente Centenario (atirantado; 1 052 m; vanos 200 + 420 + 200 m; torres de 184 m; gálibo 80 m)
  function construirPuente(g) {
    const so = GEO.puente.so, ne = GEO.puente.ne, cr = GEO.puente.cruce;
    const L = Math.hypot(ne[0] - so[0], ne[1] - so[1]), dx = (ne[0] - so[0]) / L, dz = (ne[1] - so[1]) / L;
    const base = P.nivelSuperior, yT = base + 80, hTorre = 184;
    const mat = new T.MeshStandardMaterial({ color: '#e2e0d8', roughness: 0.85, emissive: '#5b5a55', emissiveIntensity: 0.6 }), matOsc = new T.MeshStandardMaterial({ color: '#c9c6bc', roughness: 0.9, emissive: '#4a4945', emissiveIntensity: 0.5 });
    const tab = [], pilas = [], torres = [];
    // posición a lo largo del tablero (t en m desde el extremo suroeste)
    const tCruce = (cr[0] - so[0]) * dx + (cr[1] - so[1]) * dz;
    const P2 = t => [so[0] + dx * t, so[1] + dz * t];
    // tablero (34 m de ancho) con el gálibo de 80 m sobre el canal; desciende hacia los extremos (terreno más alto)
    const segs = 24;
    for (let i = 0; i < segs; i++) {
      const t0 = L * i / segs, t1 = L * (i + 1) / segs, [x0, z0] = P2(t0), [x1, z1] = P2(t1);
      const yA = yT - Math.max(0, Math.abs(t0 - tCruce) - 420) * 0.04, yB = yT - Math.max(0, Math.abs(t1 - tCruce) - 420) * 0.04;
      const geo = new T.BoxGeometry(t1 - t0 + 0.2, 3.2, 34); geo.rotateZ(Math.atan2(yB - yA, t1 - t0)); geo.rotateY(-Math.atan2(dz, dx)); geo.translate((x0 + x1) / 2, (yA + yB) / 2, (z0 + z1) / 2); tab.push(geo);
    }
    // torres (vano principal centrado sobre el eje del canal: posición estimada)
    const tT = [tCruce - 210, tCruce + 210];
    for (const t of tT) {
      const [x, z] = P2(t);
      for (let k = 0; k < 8; k++) { const y0 = base + hTorre * k / 8, y1 = base + hTorre * (k + 1) / 8, s0 = 14 - 8 * k / 8, s1 = 14 - 8 * (k + 1) / 8; const gg = new T.CylinderGeometry(s1 / 2, s0 / 2, y1 - y0, 4); gg.rotateY(Math.PI / 4 - Math.atan2(dz, dx)); gg.translate(x, (y0 + y1) / 2, z); torres.push(gg); }
    }
    // pilas de los vanos laterales y de los accesos
    for (const t of [tT[0] - 200, tT[1] + 200, tT[0] - 100, tT[1] + 100]) { if (t < 20 || t > L - 20) continue; const [x, z] = P2(t); caja(pilas, x - 3, x + 3, base - 2, yT - 2 - Math.max(0, Math.abs(t - tCruce) - 420) * 0.04, z - 6, z + 6); }
    malla(unir(tab), mat, g, 'PM_PUENTE_TABLERO'); malla(unir(torres), mat, g, 'PM_PUENTE_TORRES'); malla(unir(pilas), matOsc, g, 'PM_PUENTE_PILAS');
    // tirantes en un plano central, en abanico desde lo alto de cada torre
    const pts = [];
    tT.forEach(t => { const [x, z] = P2(t); for (const s of [-1, 1]) for (let i = 1; i <= 16; i++) { const yA = base + hTorre * (0.66 + 0.32 * i / 16); const [xd, zd] = P2(t + s * (12 + 186 * i / 16)); pts.push(x, yA, z, xd, yT + 1.6, zd); } });
    const lg = new T.BufferGeometry(); lg.setAttribute('position', new T.Float32BufferAttribute(pts, 3));
    const l = new T.LineSegments(lg, new T.LineBasicMaterial({ color: neblina('#f4f4f2', 0.25) })); l.raycast = () => {}; g.add(l);
    RG.puenteTorres = tT.map(P2);
  }

  // ------------------------------------------------------------------ rótulos discretos (tamaño constante en pantalla)
  function rotulo(texto, sub, pos, g) {
    const c = document.createElement('canvas'); c.width = 512; c.height = 112; const x = c.getContext('2d');
    x.fillStyle = 'rgba(14,26,34,0.78)'; const r = 18; x.beginPath(); x.moveTo(r, 0); x.arcTo(512, 0, 512, 112, r); x.arcTo(512, 112, 0, 112, r); x.arcTo(0, 112, 0, 0, r); x.arcTo(0, 0, 512, 0, r); x.fill();
    x.fillStyle = '#f4f1e8'; x.font = 'bold 40px Segoe UI, Arial, sans-serif'; x.textAlign = 'center'; x.fillText(texto, 256, sub ? 50 : 70);
    if (sub) { x.fillStyle = '#e8b764'; x.font = '28px Segoe UI, Arial, sans-serif'; x.fillText(sub, 256, 92); }
    const tex = new T.CanvasTexture(c); tex.colorSpace = T.SRGBColorSpace;
    const sp = new T.Sprite(new T.SpriteMaterial({ map: tex, depthTest: false, depthWrite: false, sizeAttenuation: false, fog: false, transparent: true }));
    sp.scale.set(0.16, 0.035, 1); sp.position.set(...pos); sp.renderOrder = 999; sp.name = 'PM_ROTULO_' + texto; g.add(sp); return sp;
  }
  function construirRotulos(g) {
    const mz = (GEO.mfSup.zE + GEO.mfSup.zO) / 2;
    rotulo('Esclusas de Miraflores', '≈ 2,6 km · 2 escalones hacia el Pacífico', [GEO.mfMed.x, P.nivelInferior + 60, mz - 25], g);
    rotulo('Lago Miraflores', '16,5 m sobre el mar (aprox.)', [-1500, P.nivelInferior + 30, -40], g);
    rotulo('Puente Centenario', '≈ 2,8 km aguas arriba', [GEO.puente.cruce[0], P.nivelSuperior + 205, GEO.puente.cruce[1]], g);
    rotulo('Corte Culebra', 'hacia el lago Gatún (26 m)', [1500, P.nivelSuperior + 40, -40], g);
  }

  // ------------------------------------------------------------------ construcción
  function construir() {
    T = PM.T(); S = PM.sim(); P = PM.disp.P; top = S.facility.geo.top;
    G = new T.Group(); G.name = 'PM_REGION'; G.matrixAutoUpdate = false; G.matrix.copy(S.lock.frame); S.three.scene.add(G);
    const gAgua = new T.Group(); gAgua.name = 'PM_REGION_AGUA'; G.add(gAgua);
    const gLejos = new T.Group(); gLejos.name = 'PM_REGION_LEJANA'; G.add(gLejos);
    const gMF = new T.Group(); gMF.name = 'PM_MIRAFLORES'; gLejos.add(gMF);
    const gP = new T.Group(); gP.name = 'PM_PUENTE_CENTENARIO'; gLejos.add(gP);
    const gR = new T.Group(); gR.name = 'PM_ROTULOS'; G.add(gR);
    construirAgua(gAgua, gLejos); construirTerreno(gLejos); construirMiraflores(gMF); construirPuente(gP); construirRotulos(gR);
    Object.assign(RG, { grupo: G, agua: gAgua, lejos: gLejos, miraflores: gMF, puente: gP, rotulos: gR, listo: true });
    PM.emit('regionLista');
  }
  PM.on('cruceroListo', () => { try { construir(); } catch (e) { console.error('[PM] región', e); } });
})();
