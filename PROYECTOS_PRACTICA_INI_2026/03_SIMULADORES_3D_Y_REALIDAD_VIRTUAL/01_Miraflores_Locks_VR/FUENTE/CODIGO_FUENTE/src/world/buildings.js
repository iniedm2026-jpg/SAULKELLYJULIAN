// Edificios e instalaciones: caseta de control (1913), Centro de Visitantes, casetas, faros de los muros guía,
// taller de locomotoras, vertedero de Miraflores, silueta de Pedro Miguel y perfil lejano de la ciudad de Panamá.
import * as THREE from 'three';
import { DIM, Z, TOP, GROUND, POI, wallTop, CONTROL_HOUSE } from '../core/config.js';
import { MeshBatch, polyPrism } from './geom.js';
import { SPILL, terrainAt } from './terrain.js';
import { BUILDINGS, inLockZone, pointInPoly } from './site.js';
import { facade, textTexture } from './textures.js';
import { waterMaterial } from './water.js';
import { mulberry32 } from '../core/noise.js';
import { EDIFICIO_721 } from './data/corozal.js';
import LOGO_URL from '../assets/logo_canal_de_panama.png';

const info = (obj, title, text) => { obj.traverse(o => { o.userData.info = { title, text }; }); return obj; };

function mesh(batch, mat, { cast = true, recv = true, name = '' } = {}) {
  const m = new THREE.Mesh(batch.build(), mat); m.castShadow = cast; m.receiveShadow = recv; m.name = name; return m;
}

// Panel con arco (para las arcadas): rectángulo con abertura de medio punto, extruido
function archPanel(width, height, openW, spring, depth) {
  // contorno único: la abertura llega hasta el suelo
  const s = new THREE.Shape();
  s.moveTo(-width / 2, 0); s.lineTo(-openW / 2, 0); s.lineTo(-openW / 2, spring);
  s.absarc(0, spring, openW / 2, Math.PI, 0, true);
  s.lineTo(openW / 2, 0); s.lineTo(width / 2, 0); s.lineTo(width / 2, height); s.lineTo(-width / 2, height); s.lineTo(-width / 2, 0);
  const g = new THREE.ExtrudeGeometry(s, { depth, bevelEnabled: false, curveSegments: 14 });
  g.translate(0, 0, -depth / 2);
  // UV en metros
  const p = g.attributes.position, uv = g.attributes.uv;
  for (let i = 0; i < p.count; i++) uv.setXY(i, p.getX(i) + p.getZ(i), p.getY(i));
  return g;
}

// V2 · Contorno de arco de medio punto (plano XY, base en y=0): rectángulo de ancho w hasta 'spring' + semicírculo
function archShape(w, spring) {
  const s = new THREE.Shape();
  s.moveTo(-w / 2, 0); s.lineTo(w / 2, 0); s.lineTo(w / 2, spring); s.absarc(0, spring, w / 2, 0, Math.PI, false); s.lineTo(-w / 2, 0);
  return s;
}
function archPlane(w, spring) {
  const g = new THREE.ShapeGeometry(archShape(w, spring), 16);
  const p = g.attributes.position, uv = g.attributes.uv;
  for (let i = 0; i < p.count; i++) uv.setXY(i, p.getX(i), p.getY(i));
  return g;
}
// Moldura en U invertida alrededor de un arco (contorno único), extruida 'depth' hacia +z
function archFrame(w, spring, band, depth) {
  const s = new THREE.Shape(), r = w / 2, R = r + band;
  s.moveTo(-R, 0); s.lineTo(-R, spring); s.absarc(0, spring, R, Math.PI, 0, true); s.lineTo(R, 0); s.lineTo(r, 0); s.lineTo(r, spring);
  s.absarc(0, spring, r, 0, Math.PI, false); s.lineTo(-r, 0); s.lineTo(-R, 0);
  const g = new THREE.ExtrudeGeometry(s, { depth, bevelEnabled: false, curveSegments: 16 });
  const p = g.attributes.position, uv = g.attributes.uv;
  for (let i = 0; i < p.count; i++) uv.setXY(i, p.getX(i) + p.getZ(i), p.getY(i));
  return g;
}
// Emblema de estrella (rojo/azul) y texto, dibujado en un lienzo (representación simplificada del letrero real)
// V3: logotipo original del Canal de Panamá (PNG con transparencia proporcionado por el usuario), sin modificar
let _logo = null;
export function logoTexture() {
  if (_logo) return _logo;
  _logo = new THREE.TextureLoader().load(LOGO_URL);
  _logo.colorSpace = THREE.SRGBColorSpace; _logo.anisotropy = 8;
  return _logo;
}
function emblemTexture() { return logoTexture(); }

// Techo a cuatro aguas (tronco de pirámide)
// V3: desplaza los colisionadores de un bloque construido en coordenadas de la V2 (el grupo se desplaza igual)
function offsetCol(col, dx, dz) {
  return {
    addBox: (x0, y0, z0, x1, y1, z1, tag, walk) => col.addBox(x0 + dx, y0, z0 + dz, x1 + dx, y1, z1 + dz, tag, walk),
    addRamp: (x0, x1, z0, z1, y0, fn, tag, walk) => col.addRamp(x0 + dx, x1 + dx, z0 + dz, z1 + dz, y0, z => fn(z - dz), tag, walk),
    addSegment: (ax, az, bx, bz, t, y0, y1, tag, walk) => col.addSegment(ax + dx, az + dz, bx + dx, bz + dz, t, y0, y1, tag, walk),
  };
}

function hipRoof(w, d, h, overhang = 0.8, topFrac = 0.25) {
  const W = w / 2 + overhang, D = d / 2 + overhang, tw = W * topFrac, td = Math.max(D - (W - tw), D * topFrac);
  const b = new MeshBatch();
  const P = (x, y, z) => [x, y, z];
  const quads = [
    [P(-W, 0, D), P(W, 0, D), P(tw, h, td), P(-tw, h, td)],
    [P(W, 0, -D), P(-W, 0, -D), P(-tw, h, -td), P(tw, h, -td)],
    [P(W, 0, D), P(W, 0, -D), P(tw, h, -td), P(tw, h, td)],
    [P(-W, 0, -D), P(-W, 0, D), P(-tw, h, td), P(-tw, h, -td)],
  ];
  for (const q of quads) {
    const a = new THREE.Vector3(...q[0]), bb = new THREE.Vector3(...q[1]), c = new THREE.Vector3(...q[3]);
    const n = bb.clone().sub(a).cross(c.clone().sub(a)).normalize();
    const L = a.distanceTo(bb), H = a.distanceTo(c);
    b.quad(q[0], q[1], q[2], q[3], n.toArray(), [0, 0], [L, 0], [L * 0.75, H], [L * 0.25, H]);
  }
  b.quad(P(-tw, h, td), P(tw, h, td), P(tw, h, -td), P(-tw, h, -td), [0, 1, 0], [0, 0], [1, 0], [1, 1], [0, 1]);
  return b.build();
}

export function buildBuildings(materials, col) {
  const group = new THREE.Group(); group.name = 'edificios';
  const selectables = [];

  // ---------------------------------------------------------------- Caseta de control (muro central) · V2
  // Reconstruida a partir de las fotos 110421, 110422, 110502, 110503 (fachada este y extremo norte) y 121844 (pasaje
  // interior). Planta baja alta y maciza, zócalo azul, arco ciego + dos puertas en arco por fachada larga, rótulo
  // "MIRAFLORES LOCKS / PANAMA CANAL / 1913" pintado sobre la primera puerta y emblema del Canal; balcón corrido con
  // antepecho; planta alta con ventanas pequeñas; alero blanco; techo de tejas a cuatro aguas con linternón superior.
  // La vía central (de retorno) atraviesa la planta baja por un pasaje con arcos en ambos extremos; las vías de remolque
  // pasan por fuera. Medidas estimadas [EST] (ver CAMBIOS_V2.md).
  {
    const g = new THREE.Group(); g.name = 'Caseta de control';
    const H = CONTROL_HOUSE, hw = H.halfW, z0 = H.z0, z1 = H.z1, y0 = TOP.upper, GF = H.gf, ph = H.passageHalfW;
    const L = z1 - z0;
    const soffit = new MeshBatch();
    const bluS = new MeshBatch(), tread0 = new MeshBatch();     // V4.3: escaleras azules (estructura) y peldaños
    const st = new MeshBatch(), blue = new MeshBatch(), dark = new MeshBatch(), frames = new MeshBatch(), blind = new MeshBatch(), red = new MeshBatch(), steel = new MeshBatch(), yel = new MeshBatch();
    const M4 = new THREE.Matrix4(), Q = new THREE.Quaternion(), ONE = new THREE.Vector3(1, 1, 1), UP = new THREE.Vector3(0, 1, 0);
    // coloca una geometría plana/extruida (definida en XY, frente hacia +z) sobre una fachada: n = normal exterior
    const onFace = (batch, geo, n, x, y, z) => {
      const yaw = n === '+x' ? Math.PI / 2 : n === '-x' ? -Math.PI / 2 : n === '-z' ? Math.PI : 0;
      Q.setFromAxisAngle(UP, yaw); M4.compose(new THREE.Vector3(x, y, z), Q, ONE); batch.geometry(geo, M4);
    };
    // --- planta baja: dos bloques macizos a los lados del pasaje + tímpanos con arco en los extremos + techo del pasaje
    // V4.3: las dos puertas en arco de cada fachada larga son vanos ABIERTOS que atraviesan el bloque hasta el pasaje
    // central (fotos «ENTRADA A TORRE DE CONTROL», «TORRE DE CONTROL MIRAFLORE(S)» del paquete V4.3 y 110318 del
    // 06-10-2026: a través de los arcos se ve el piso del pasaje y el otro lado). Cada vano es un túnel en arco de
    // 2,1 m con su propio colisionador (jambas y dintel); el arco ciego sigue siendo ciego.
    const door = { w: 2.1, spring: 3.4 }, blindA = { w: 2.3, spring: 3.3 }, DOOR_F = [0.42, 0.82], DHW = 1.5;
    const doorZ = (s, f) => s > 0 ? z1 - f * L : z0 + f * L;        // misma fracción que el orden de la fachada (zAt)
    for (const s of [-1, 1]) {
      const a = s < 0 ? -hw : ph, b = s < 0 ? -ph : hw, zs = DOOR_F.map(f => doorZ(s, f)).sort((p, q) => p - q);
      let za = z0;
      for (const zc of zs) {
        st.box(a, y0, za, b, y0 + GF, zc - DHW); col.addBox(a, y0, za, b, y0 + GF, zc - DHW, 'caseta', false);
        const tun = archPanel(2 * DHW, GF, door.w, door.spring, b - a);           // túnel en arco: plano XY extruido en z
        Q.setFromAxisAngle(UP, Math.PI / 2); M4.compose(new THREE.Vector3((a + b) / 2, y0, zc), Q, ONE); st.geometry(tun, M4);
        col.addBox(a, y0, zc - DHW, b, y0 + GF, zc - door.w / 2, 'caseta', false);            // jamba
        col.addBox(a, y0, zc + door.w / 2, b, y0 + GF, zc + DHW, 'caseta', false);            // jamba
        col.addBox(a, y0 + door.spring + door.w / 2 - 0.15, zc - DHW, b, y0 + GF, zc + DHW, 'caseta', false);   // dintel
        blue.box(a + 0.01, y0 - 0.01, zc - door.w / 2 + 0.02, b - 0.01, y0 + 0.012, zc + door.w / 2 - 0.02, ['py']);   // umbral pintado
        za = zc + DHW;
      }
      st.box(a, y0, za, b, y0 + GF, z1); col.addBox(a, y0, za, b, y0 + GF, z1, 'caseta', false);
    }
    // zócalo azul cortado en los vanos (exterior x = ±hw, interior del pasaje x = ±ph)
    const zocalo = (xa, xb, zA, zB, h, face, s) => {
      const zs = DOOR_F.map(f => doorZ(s, f)).sort((p, q) => p - q); let za = zA;
      for (const zc of zs) { if (zc - door.w / 2 > za) blue.box(xa, y0, za, xb, y0 + h, zc - door.w / 2, [face]); za = zc + door.w / 2; }
      if (zB > za) blue.box(xa, y0, za, xb, y0 + h, zB, [face]);
    };
    const pArch = 3.3, pw = 2 * ph;
    for (const [zf, n] of [[z0, '-z'], [z1, '+z']]) {
      const panel = archPanel(pw, GF, pw - 0.3, pArch, 0.7);
      M4.makeTranslation(0, y0, zf + (n === '-z' ? 0.35 : -0.35)); st.geometry(panel, M4);
      onFace(frames, archFrame(pw - 0.3, pArch, 0.35, 0.08), n, 0, y0, zf + (n === '-z' ? -0.0 : 0.0));
      col.addBox(-ph, y0 + pArch + ph - 0.2, n === '-z' ? zf : zf - 0.7, ph, y0 + GF, n === '-z' ? zf + 0.7 : zf, 'caseta', false);   // V4.3: sin sobresalir de la fachada
    }
    st.box(-ph, y0 + 6.6, z0 + 0.7, ph, y0 + GF, z1 - 0.7, ['ny']);                       // cielo raso del pasaje
    col.addBox(-ph, y0 + 6.6, z0, ph, y0 + GF, z1, 'caseta', false);
    // zócalo azul exterior e interior del pasaje (V4.3: interrumpido en los vanos abiertos)
    for (const s of [-1, 1]) {
      zocalo(s < 0 ? -hw - 0.03 : hw, s < 0 ? -hw : hw + 0.03, z0, z1, 0.75, s < 0 ? 'nx' : 'px', s);
      zocalo(s < 0 ? -ph : ph - 0.02, s < 0 ? -ph + 0.02 : ph, z0 + 0.7, z1 - 0.7, 1.0, s < 0 ? 'px' : 'nx', s);
    }
    for (const [zf, n] of [[z0, -1], [z1, 1]]) for (const [a, b] of [[-hw, -ph + 0.15], [ph - 0.15, hw]])
      blue.box(a, y0, n < 0 ? zf - 0.03 : zf, b, y0 + 0.75, n < 0 ? zf : zf + 0.03, [n < 0 ? 'nz' : 'pz']);
    // --- fachadas largas: arco ciego, puerta 1 (con rótulo encima), emblema, puerta 2 (orden de sur a norte en la este)
    const signTex = (() => {
      const c = document.createElement('canvas'); c.width = 1024; c.height = 400; const x = c.getContext('2d');
      x.fillStyle = '#3b3e42'; x.textAlign = 'center'; x.textBaseline = 'middle';
      const spaced = (t, y, sp) => {
        let size = 100; x.font = `${size}px Georgia, "Times New Roman", serif`;
        const width = () => [...t].reduce((a, ch) => a + x.measureText(ch).width, 0) + sp * (t.length - 1);
        while (width() > 960 && size > 40) { size -= 4; x.font = `${size}px Georgia, "Times New Roman", serif`; }
        let cx = 512 - width() / 2; for (const ch of t) { const cw = x.measureText(ch).width; x.fillText(ch, cx + cw / 2, y); cx += cw + sp; }
      };
      spaced('MIRAFLORES LOCKS', 80, 8); spaced('PANAMA CANAL', 215, 12);
      x.font = '58px Georgia, serif'; x.fillText('1913', 512, 330);
      const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
    })();
    const signM = new THREE.MeshStandardMaterial({ map: signTex, transparent: true, roughness: 0.8, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4 });
    const embM = new THREE.MeshStandardMaterial({ map: emblemTexture(), transparent: true, roughness: 0.7, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4 });
    const decals = [];
    for (const s of [1, -1]) {            // s=+1 fachada este (x=+hw), s=-1 fachada oeste (simétrica por giro de 180°)
      const n = s > 0 ? '+x' : '-x', x = s * (hw + 0.005);
      const zAt = f => s > 0 ? z1 - f * L : z0 + f * L;        // fracción medida desde el extremo sur (este) / norte (oeste)
      // arco ciego
      onFace(blind, archPlane(blindA.w, blindA.spring), n, x, y0 + 0.75, zAt(0.10));
      onFace(frames, archFrame(blindA.w, blindA.spring, 0.28, 0.08), n, s * hw, y0 + 0.75, zAt(0.10));
      // puertas en arco: V4.3 vano abierto (túnel hacia el pasaje) con su moldura; ya no hay plano oscuro que lo tape
      for (const f of DOOR_F) {
        onFace(frames, archFrame(door.w, door.spring, 0.28, 0.08), n, s * hw, y0, zAt(f));
        onFace(frames, archFrame(door.w, door.spring, 0.12, 0.05), s > 0 ? '-x' : '+x', s * ph, y0, zAt(f));   // moldura interior (lado del pasaje)
        // ventanita alta sobre cada puerta
        if (f > 0.5) { dark.box(s > 0 ? hw : -hw - 0.01, y0 + 7.3, zAt(f) - 0.45, s > 0 ? hw + 0.01 : -hw, y0 + 8.0, zAt(f) + 0.45, [s > 0 ? 'px' : 'nx']); }
      }
      dark.box(s > 0 ? hw : -hw - 0.01, y0 + 7.45, zAt(0.30) - 0.4, s > 0 ? hw + 0.01 : -hw, y0 + 8.0, zAt(0.30) + 0.4, [s > 0 ? 'px' : 'nx']);
      // rótulo pintado sobre la puerta 1 y emblema entre las puertas
      const sign = new THREE.Mesh(new THREE.PlaneGeometry(8.2, 3.2), signM);
      sign.position.set(s * (hw + 0.02), y0 + 5.9, zAt(0.40)); sign.rotation.y = s * Math.PI / 2; decals.push(sign);
      const emb = new THREE.Mesh(new THREE.PlaneGeometry(3.4, 3.4), embM);
      emb.position.set(s * (hw + 0.02), y0 + 3.6, zAt(0.61)); emb.rotation.y = s * Math.PI / 2; decals.push(emb);
    }
    // rótulo pequeño "MIRAFLORES 1913" en el extremo norte, junto al arco
    const smallM = new THREE.MeshStandardMaterial({ map: textTexture(['MIRAFLORES', '1913'], { w: 512, h: 200, color: '#3b3e42', font: '64px Georgia, serif', key: 'caseta-norte' }), transparent: true, roughness: 0.8, polygonOffset: true, polygonOffsetFactor: -4 });
    const small = new THREE.Mesh(new THREE.PlaneGeometry(2.6, 1.0), smallM); small.position.set((ph + hw) / 2, y0 + 7.0, z0 - 0.02); small.rotation.y = Math.PI; decals.push(small);
    // tubería roja contra incendios en la esquina noreste
    const pipe = new THREE.CylinderGeometry(0.08, 0.08, 12.4, 8); pipe.translate(hw - 0.15, y0 + 6.2, z0 - 0.15); red.geometry(pipe, new THREE.Matrix4());
    // --- balcón corrido con antepecho macizo
    // V4.3: el balcón es caminable (en la foto de Schmucki hay visitantes asomados) y se llega por las escaleras azules
    // de los extremos; el antepecho se abre donde desembarca cada escalera. La albardilla ya no es una tapa que cubría
    // todo el balcón: son remates sobre el antepecho.
    const yB = y0 + GF, ov = 1.0, yBF = yB + 0.45;
    const SX = [-hw + 0.05, -hw + 1.05];                 // tramo del antepecho abierto hacia cada escalera (lado oeste)
    st.box(-hw - ov, yB, z0 - ov, hw + ov, yBF, z1 + ov);
    col.addBox(-hw - ov, yB, z0 - ov, hw + ov, yBF, z1 + ov, 'balcón', true);
    const parapet = (a, b, c, d) => {
      st.box(a, yBF, c, b, yB + 1.55, d);
      st.box(a - 0.05, yB + 1.55, c - 0.05, b + 0.05, yB + 1.65, d + 0.05, ['py', 'px', 'nx', 'pz', 'nz']);   // albardilla
      col.addBox(a, yBF, c, b, yBF + 1.75, d, 'antepecho', false);
    };
    parapet(-hw - ov, -hw - ov + 0.22, z0 - ov, z1 + ov); parapet(hw + ov - 0.22, hw + ov, z0 - ov, z1 + ov);
    for (const zf of [z0 - ov, z1 + ov - 0.22]) { parapet(-hw - ov + 0.22, SX[0], zf, zf + 0.22); parapet(SX[1], hw + ov - 0.22, zf, zf + 0.22); }
    // V4.2: cara inferior del balcón en gris claro (en la foto del 16-01-2026 se lee por su sombra; sin oclusión ambiental
    // en el motor, el blanco sobre blanco la borraba)
    soffit.box(-hw - ov, yB - 0.02, z0 - ov, hw + ov, yB, z1 + ov, ['ny']);
    // --- planta alta con ventanas pequeñas
    const yU0 = yB + 0.45, yU1 = yB + 3.85;
    st.box(-hw, yU0, z0, hw, yU1, z1); col.addBox(-hw, yU0, z0, hw, yU1 + 0.6, z1, 'caseta', false);
    const nWin = 8;
    for (const s of [-1, 1]) for (let i = 0; i < nWin; i++) {
      const z = z0 + 3.2 + i * (L - 6.4) / (nWin - 1) - (s < 0 ? 0 : 0);
      if (s > 0 && i < 2) continue;      // esquina noreste: ventanal de la sala de control (en el extremo)
      dark.box(s > 0 ? hw : -hw - 0.01, yU0 + 1.45, z - 0.45, s > 0 ? hw + 0.01 : -hw, yU0 + 2.55, z + 0.45, [s > 0 ? 'px' : 'nx']);
      st.box(s > 0 ? hw : -hw - 0.12, yU0 + 1.38, z - 0.55, s > 0 ? hw + 0.12 : -hw, yU0 + 1.45, z + 0.55, ['py', 'px', 'nx', 'pz', 'nz']);
    }
    // ventanal de la sala de control en el extremo norte y ventanas del extremo sur
    for (const [x0w, x1w] of [[-4.6, -1.7], [-1.3, 1.3], [1.7, 4.6]]) dark.box(x0w, yU0 + 1.3, z0 - 0.01, x1w, yU0 + 2.8, z0, ['nz']);
    for (const [x0w, x1w] of [[-3.2, -2.3], [2.3, 3.2]]) dark.box(x0w, yU0 + 1.45, z1, x1w, yU0 + 2.55, z1 + 0.01, ['pz']);
    dark.box(hw, yU0 + 1.3, z0 + 0.8, hw + 0.01, yU0 + 2.8, z0 + 5.4, ['px']);
    // --- alero blanco y techo de tejas de dos niveles (linternón con celosías)
    const yE = yU1, eav = 1.8;
    st.box(-hw - eav, yE, z0 - eav, hw + eav, yE + 0.6, z1 + eav);
    // V4.2: pendiente del techo según la foto de dominio público del 16-01-2026 (≈ 22° en lugar de ≈ 16°)
    const RISE = 2.95, roof = hipRoof(2 * hw, L, RISE, eav, 0.42); roof.translate(0, yE + 0.6, (z0 + z1) / 2);
    const yR = yE + 0.6 + RISE - 0.1, cw = 2.9, cl = 11.5, zc = (z0 + z1) / 2;
    st.box(-cw, yR - 0.4, zc - cl, cw, yR + 1.0, zc + cl);
    for (const s of [-1, 1]) for (let z = zc - cl + 0.8; z < zc + cl - 0.6; z += 1.5) dark.box(s > 0 ? cw : -cw - 0.01, yR + 0.2, z, s > 0 ? cw + 0.01 : -cw, yR + 0.8, z + 1.1, [s > 0 ? 'px' : 'nx']);
    st.box(-cw - 0.8, yR + 1.0, zc - cl - 0.8, cw + 0.8, yR + 1.22, zc + cl + 0.8);
    const roof2 = hipRoof(2 * cw, 2 * cl, 1.45, 1.0, 0.2); roof2.translate(0, yR + 1.22, zc);
    // --- V4.3 · Escaleras exteriores azules (acero abierto) en AMBOS extremos, lado oeste
    // Fotos del paquete V4.3: «MIRAFLORES LOCKS» (extremo sur visto desde la cámara inferior de la vía Este: escalera en la
    // mitad oeste de la fachada), «LOCOMOTORA SUBIENDO…» (tramos en zigzag con balaustres verticales azules y descanso
    // volado junto al arco) y «VISTA DE NOCHE» (extremo norte visto desde la vía Este hacia el sur: escalera a la derecha,
    // es decir al oeste); foto 110318 del 06-10-2026 (extremo norte). Sustituye el «cuerpo azul con escalerilla amarilla»
    // de la V2, que era una interpretación errónea. Disposición: tramo 0 perpendicular a la fachada hasta un descanso en la
    // esquina; tramo A (pegado a la fachada) hasta un descanso volado junto al arco; tramo B (exterior) hasta el balcón.
    // Medidas [EST]. Cada tramo tiene rampa de colisión continua (se sube sin saltos) y barandas que bloquean.
    {
      const RISE0 = 3.3, RISE1 = 6.1, XW = -hw + 0.05, XE = XW + 1.0, XL = -1.15, XL2 = -0.15;
      const yTop = yBF - y0;
      for (const o of [-1, 1]) {                         // o = -1 extremo norte (z0), +1 extremo sur (z1)
        const zf = o < 0 ? z0 : z1, Z_ = u => zf + o * u;
        const bx = (x0, x1, u0, u1, ya, yb, batch) => batch.box(Math.min(x0, x1), y0 + ya, Math.min(Z_(u0), Z_(u1)), Math.max(x0, x1), y0 + yb, Math.max(Z_(u0), Z_(u1)));
        const cbox = (x0, x1, u0, u1, ya, yb, tag, walk) => col.addBox(Math.min(x0, x1), y0 + ya, Math.min(Z_(u0), Z_(u1)), Math.max(x0, x1), y0 + yb, Math.max(Z_(u0), Z_(u1)), tag, walk);
        // peldaños + zancas + barandas de un tramo recto. eje 'x': de a a b en el carril u = c0..c1; eje 'u': de a a b en x = c0..c1
        const flight = (axis, a, b, c0, c1, ya, yb, sides) => {
          const run = Math.abs(b - a), n = Math.max(2, Math.round((yb - ya) / 0.2)), dir = Math.sign(b - a);
          for (let k = 0; k < n; k++) {
            const p0 = a + dir * run * k / n, p1 = a + dir * run * (k + 1) / n, y = ya + (yb - ya) * (k + 1) / n;
            if (axis === 'x') bx(p0, p1 + dir * 0.03, c0 + 0.03, c1 - 0.03, y - 0.04, y, tread0);
            else bx(c0 + 0.03, c1 - 0.03, p0, p1 + dir * 0.03, y - 0.04, y, tread0);
          }
          const len = Math.hypot(run, yb - ya), ang = Math.atan2(yb - ya, run), mid = (a + b) / 2;
          [c0, c1].forEach((c, ci) => {
            const put = (h, th, w) => {
              const g = new THREE.BoxGeometry(len, th, w);
              if (axis === 'x') { Q.setFromAxisAngle(new THREE.Vector3(0, 0, 1), ang * dir); M4.compose(new THREE.Vector3(mid, y0 + (ya + yb) / 2 + h, Z_(c)), Q, ONE); }
              else { g.rotateY(Math.PI / 2); Q.setFromAxisAngle(new THREE.Vector3(1, 0, 0), -ang * dir * o); M4.compose(new THREE.Vector3(c, y0 + (ya + yb) / 2 + h, Z_(mid)), Q, ONE); }
              bluS.geometry(g, M4);
            };
            put(-0.12, 0.28, 0.07);                                                     // zanca
            if (!sides.includes(ci)) return;
            put(1.0, 0.055, 0.055); put(0.52, 0.04, 0.04);                              // pasamanos y barra intermedia
            const nb = Math.max(1, Math.floor(run / 0.16));
            for (let k = 0; k <= nb; k++) {                                            // balaustres verticales (foto)
              const f = k / nb, p = a + (b - a) * f, y = ya + (yb - ya) * f;
              if (axis === 'x') bx(p - 0.015, p + 0.015, c - 0.015, c + 0.015, y, y + 1.0, bluS); else bx(c - 0.015, c + 0.015, p - 0.015, p + 0.015, y, y + 1.0, bluS);
            }
          });
        };
        // baranda recta horizontal (descansos)
        const rail = (x0, x1, u0, u1, y) => {
          bx(x0 - 0.03, x1 + 0.03, u0 - 0.03, u1 + 0.03, y + 0.97, y + 1.03, bluS); bx(x0 - 0.02, x1 + 0.02, u0 - 0.02, u1 + 0.02, y + 0.5, y + 0.54, bluS);
          const L2 = Math.max(Math.abs(x1 - x0), Math.abs(u1 - u0)), n = Math.max(1, Math.floor(L2 / 0.16));
          for (let k = 0; k <= n; k++) { const f = k / n, x = x0 + (x1 - x0) * f, u = u0 + (u1 - u0) * f; bx(x - 0.015, x + 0.015, u - 0.015, u + 0.015, y, y + 1.0, bluS); }
        };
        const post = (x, u, ya, yb) => bx(x - 0.07, x + 0.07, u - 0.07, u + 0.07, ya, yb, bluS);
        // tramo 0 (perpendicular a la fachada): del coronamiento (u = 4,7) al descanso de esquina (u = 1,9)
        flight('u', 4.7, 1.9, XW, XE, 0, RISE0, [0, 1]);
        col.addRamp(XW, XE, Math.min(Z_(4.7), Z_(1.9)), Math.max(Z_(4.7), Z_(1.9)), y0 - 0.2, z => y0 + RISE0 * Math.min(1, Math.max(0, (4.7 - o * (z - zf)) / 2.8)), 'escalera', true);
        cbox(XW - 0.12, XW + 0.02, 1.9, 4.7, 0, RISE0 + 1.25, 'baranda', false); cbox(XE - 0.02, XE + 0.12, 1.9, 4.7, 0, RISE0 + 1.25, 'baranda', false);
        // descanso de esquina (L0)
        bx(XW, XE, 0.1, 1.9, RISE0 - 0.1, RISE0, bluS); cbox(XW, XE, 0.1, 1.9, RISE0 - 0.25, RISE0, 'descanso', true);
        rail(XW, XW, 0.1, 1.9, RISE0); rail(XE, XE, 1.0, 1.9, RISE0);
        cbox(XW - 0.12, XW + 0.02, 0.1, 1.9, RISE0, RISE0 + 1.25, 'baranda', false); cbox(XE - 0.02, XE + 0.12, 1.0, 1.9, RISE0, RISE0 + 1.25, 'baranda', false);
        post(XW + 0.07, 1.83, 0, RISE0 - 0.1); post(XE - 0.07, 1.83, 0, RISE0 - 0.1);
        // tramo A (pegado a la fachada, u 0,1..1,0): de la esquina al descanso volado junto al arco
        flight('x', XE, XL, 0.1, 1.0, RISE0, RISE1, [1]);
        col.addRamp(XE, XL, Math.min(Z_(0.1), Z_(1.0)), Math.max(Z_(0.1), Z_(1.0)), y0 + RISE0 - 0.3, (z, x) => y0 + RISE0 + (RISE1 - RISE0) * Math.min(1, Math.max(0, (x - XE) / (XL - XE))), 'escalera', true);
        // descanso volado (L1) con ménsulas a la fachada (sin pilares: por debajo pasa la vía central hacia el arco)
        bx(XL, XL2, 0.1, 1.9, RISE1 - 0.1, RISE1, bluS); cbox(XL, XL2, 0.1, 1.9, RISE1 - 0.25, RISE1, 'descanso', true);
        rail(XL2, XL2, 0.1, 1.9, RISE1); rail(XL, XL2, 1.9, 1.9, RISE1);
        cbox(XL2 - 0.02, XL2 + 0.12, 0.1, 1.9, RISE1, RISE1 + 1.25, 'baranda', false); cbox(XL, XL2, 1.88, 2.0, RISE1, RISE1 + 1.25, 'baranda', false);
        for (const xm of [XL + 0.1, XL2 - 0.1]) {                                       // ménsulas diagonales a la fachada
          const g = new THREE.BoxGeometry(0.1, 2.0, 0.1); Q.setFromAxisAngle(new THREE.Vector3(1, 0, 0), o * 0.75); M4.compose(new THREE.Vector3(xm, y0 + RISE1 - 0.85, Z_(0.75)), Q, ONE); bluS.geometry(g, M4);
        }
        // tramo B (exterior, u 1,0..1,9): del descanso volado al desembarco del balcón (L2)
        flight('x', XL, XE, 1.0, 1.9, RISE1, yTop, [0, 1]);
        col.addRamp(XE, XL, Math.min(Z_(1.0), Z_(1.9)), Math.max(Z_(1.0), Z_(1.9)), y0 + RISE1 - 0.3, (z, x) => y0 + RISE1 + (yTop - RISE1) * Math.min(1, Math.max(0, (XL - x) / (XL - XE))), 'escalera', true);
        cbox(XE, XL, 0.96, 1.04, RISE0, yTop + 1.25, 'baranda', false);                // baranda entre los tramos A y B
        cbox(XE, XL, 1.86, 1.98, RISE1 - 0.2, yTop + 1.25, 'baranda', false);          // baranda exterior del tramo B
        // desembarco superior (L2) frente al hueco del antepecho
        bx(XW, XE, 1.0, 1.9, yTop - 0.12, yTop, bluS); cbox(XW, XE, 1.0, 1.9, yTop - 0.2, yTop, 'descanso', true);
        rail(XW, XW, 1.0, 1.9, yTop); rail(XW, XE, 1.9, 1.9, yTop);
        cbox(XW - 0.12, XW + 0.02, 1.0, 1.9, yTop, yTop + 1.25, 'baranda', false); cbox(XW, XE, 1.86, 1.98, yTop, yTop + 1.25, 'baranda', false);
        post(XW + 0.07, 1.83, RISE0, yTop - 0.12);
      }
    }
    // --- materiales y montaje
    const blindM = new THREE.MeshStandardMaterial({ color: 0xe4e1da, roughness: 0.9, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
    const darkM = new THREE.MeshStandardMaterial({ color: 0x1c2227, roughness: 0.35, metalness: 0.3, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
    const blueM = new THREE.MeshStandardMaterial({ color: 0x1f4f9e, roughness: 0.5 });
    g.add(mesh(st, materials.stucco), mesh(frames, materials.stucco), mesh(blind, blindM, { cast: false }), mesh(dark, darkM, { cast: false }), mesh(blue, blueM),
      mesh(red, materials.red), mesh(steel, materials.steelDark), mesh(yel, materials.yellowRail));
    g.add(mesh(bluS, new THREE.MeshStandardMaterial({ color: 0x24539e, roughness: 0.45, metalness: 0.35 })), mesh(tread0, materials.steelDark));   // V4.3
    const r1 = new THREE.Mesh(roof, materials.roof), r2 = new THREE.Mesh(roof2, materials.roof);
    r1.castShadow = r2.castShadow = true; r1.receiveShadow = r2.receiveShadow = true; g.add(r1, r2);
    for (const d of decals) g.add(d);
    g.add(mesh(soffit, new THREE.MeshStandardMaterial({ color: 0xb9bcbf, roughness: 0.9 }), { cast: false }));   // V4.2: cara inferior del balcón
    info(g, 'Caseta de control (1913)', 'Edificio sobre el muro central, junto a las compuertas centrales. Desde aquí se dirige la operación de las compuertas, válvulas y locomotoras. La vía central atraviesa la planta baja por un pasaje con arcos en ambos extremos; las vías de remolque pasan por los costados.');
    group.add(g); selectables.push(g);
  }

  // ---------------------------------------------------------------- Centro de Visitantes de Miraflores · V2
  // Reconstruido a partir de las fotos 110435, 110444, 110318, 110438 y del fotograma 121856_30: de norte a sur,
  // podio gris de placas grandes, bloque de piedra color arena con un gran ventanal en arco, muro cortina de vidrio
  // con montantes blancos (retranqueado) y, al sur, terrazas-mirador blancas apiladas en voladizo hacia las esclusas,
  // sostenidas por columnas redondas y cubiertas por una gran losa plana de borde gris que corona el edificio.
  // Al norte, la estructura de acceso con grandes anillos de acero (110318, 110438). Medidas [EST].
  // V3: la imagen satelital (2025-06-30) y las huellas de OpenStreetMap muestran el edificio 68 m más al sur y 30 m más
  // cerca de las esclusas que en la V2 (justo al este del muro lateral, frente a las compuertas centrales). Se conserva la
  // reconstrucción de la V2 (proporciones según las fotos) y se traslada completa con sus colisionadores. El mirador de
  // anillos (inaugurado el 25-feb-2024 según la prensa; foto ACP 2024-02-25) queda al norte del ala gris.
  const VCO = { dx: -26, dz: 68 }, colVC = offsetCol(col, VCO.dx, VCO.dz);
  {
    const col = colVC;
    const g = new THREE.Group(); g.name = 'Centro de Visitantes';
    const y0 = GROUND.upper, FH = 4.5;
    const tan = new MeshBatch(), gray = new MeshBatch(), white = new MeshBatch(), glass = new MeshBatch(), mull = new MeshBatch(), slab = new MeshBatch(), railG = new MeshBatch(), metal = new MeshBatch(), dark = new MeshBatch(), ringB = new MeshBatch(), shellB = new MeshBatch();
    const M4 = new THREE.Matrix4();
    const solidBox = (b, x0, ya, z0, x1, yb, z1, tag = 'visitantes', walk = false) => { b.box(x0, ya, z0, x1, yb, z1); col.addBox(x0, ya, z0, x1, yb, z1, tag, walk); };
    // planta: x oeste = fachada hacia las esclusas
    const T = { x0: 96, x1: 124, z0: -110, z1: -88, h: 21.5 };          // bloque de piedra (arena)
    const C = { x0: 100, x1: 124, z0: -88, z1: -66, h: 18.0 };          // muro cortina
    const R = { x0: 104, x1: 124, z0: -66, z1: -44, h: 18.0 };          // núcleo de las terrazas
    const P = { x0: 88, x1: 110, z0: -128, z1: -110, h: 12.5 };         // podio gris
    const TX = 94.5;                                                    // borde oeste de las terrazas en voladizo
    solidBox(tan, T.x0, y0, T.z0, T.x1, y0 + T.h, T.z1);
    tan.box(T.x0 - 0.25, y0 + T.h, T.z0 - 0.25, T.x1 + 0.25, y0 + T.h + 0.6, T.z1 + 0.25);   // remate
    solidBox(white, C.x0 + 0.3, y0, C.z0, C.x1, y0 + C.h, C.z1);
    solidBox(white, R.x0 + 0.3, y0, R.z0, R.x1, y0 + R.h, R.z1);
    solidBox(gray, P.x0, y0, P.z0, P.x1, y0 + P.h, P.z1);
    // cilindro de piedra en la unión del podio y el bloque
    const cyl = new THREE.CylinderGeometry(1.7, 1.7, 15, 24); cyl.translate(T.x0 - 0.6, y0 + 7.5, T.z0 + 1.2); tan.geometry(cyl, new THREE.Matrix4());
    col.addBox(T.x0 - 2.3, y0, T.z0 - 0.5, T.x0, y0 + 15, T.z0 + 2.9, 'visitantes', false);
    // gran ventanal en arco del bloque de piedra (oeste y norte)
    const arch = { w: 7.4, spring: 13.0, base: 2.2 };
    const placeArch = (yaw, x, z) => {
      const Q = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), yaw), V = new THREE.Vector3(1, 1, 1);
      M4.compose(new THREE.Vector3(x, y0 + arch.base, z), Q, V); glass.geometry(archPlane(arch.w, arch.spring), M4);
      M4.compose(new THREE.Vector3(x, y0 + arch.base, z), Q, V); tan.geometry(archFrame(arch.w, arch.spring, 0.55, 0.25), M4);
      // montantes: dos verticales y horizontales cada 2,3 m
      const dir = new THREE.Vector3(0, 0, 1).applyQuaternion(Q), side = new THREE.Vector3(1, 0, 0).applyQuaternion(Q);
      for (const u of [-arch.w / 6, arch.w / 6]) {
        const p = new THREE.Vector3(x, y0 + arch.base, z).addScaledVector(side, u).addScaledVector(dir, 0.04);
        const hgt = arch.spring + Math.sqrt((arch.w / 2) ** 2 - u * u) - 0.1;
        const bx = new THREE.BoxGeometry(0.16, hgt, 0.1); bx.translate(0, hgt / 2, 0);
        M4.compose(p, Q, V); mull.geometry(bx, M4);
      }
      for (let yy = 2.3; yy < arch.spring + arch.w / 2 - 0.3; yy += 2.3) {
        const half = yy <= arch.spring ? arch.w / 2 : Math.sqrt(Math.max(0, (arch.w / 2) ** 2 - (yy - arch.spring) ** 2));
        if (half < 0.4) continue;
        const bx = new THREE.BoxGeometry(2 * half, 0.14, 0.1);
        M4.compose(new THREE.Vector3(x, y0 + arch.base + yy, z).addScaledVector(dir, 0.04), Q, V); mull.geometry(bx, M4);
      }
    };
    placeArch(-Math.PI / 2, T.x0 - 0.01, (T.z0 + T.z1) / 2);
    placeArch(Math.PI, T.x1 - 7, T.z0 - 0.01);
    // muros cortina (oeste del tramo central y del núcleo de terrazas): vidrio + montantes + franjas de forjado
    const curtain = (x, za, zb, h) => {
      glass.box(x - 0.05, y0 + 0.3, za, x, y0 + h - 0.4, zb, ['nx']);
      for (let z = za + 1.6; z < zb - 0.2; z += 1.6) mull.box(x - 0.14, y0 + 0.3, z - 0.05, x, y0 + h - 0.4, z + 0.05, ['nx', 'pz', 'nz']);
      for (let y = y0 + FH; y < y0 + h - 1; y += FH) white.box(x - 0.18, y - 0.35, za, x, y + 0.25, zb, ['nx', 'py', 'ny']);
    };
    curtain(C.x0 + 0.3, C.z0, C.z1, C.h);
    curtain(R.x0 + 0.3, R.z0, R.z1, R.h);
    // podio gris: placas grandes (líneas de junta) y una franja de vidrio
    for (let y = y0 + 2.5; y < y0 + P.h; y += 2.5) dark.box(P.x0 - 0.02, y - 0.03, P.z0, P.x0, y + 0.03, P.z1, ['nx']);
    for (let z = P.z0 + 3; z < P.z1; z += 3) dark.box(P.x0 - 0.02, y0, z - 0.03, P.x0, y0 + P.h, z + 0.03, ['nx']);
    glass.box(P.x0 - 0.03, y0 + 0.4, P.z0 + 3, P.x0, y0 + 3.6, P.z1 - 3, ['nx']);
    // terrazas-mirador apiladas (mismo voladizo en todos los niveles) con barandal de vidrio
    const terraceTop = [];
    for (let k = 1; k <= 3; k++) {
      const y = y0 + FH * k;
      slab.box(TX, y - 0.75, R.z0, R.x0 + 0.3, y, R.z1);
      col.addBox(TX, y - 0.75, R.z0, R.x0 + 0.3, y, R.z1, 'terraza', true);
      terraceTop.push(y);
      // barandal de vidrio: borde oeste, sur y tramo norte expuesto
      railG.box(TX, y, R.z0, TX + 0.05, y + 1.1, R.z1, ['nx', 'px']);
      white.box(TX - 0.04, y + 1.06, R.z0, TX + 0.12, y + 1.14, R.z1);
      railG.box(TX, y, R.z1 - 0.05, R.x0 + 0.3, y + 1.1, R.z1, ['pz', 'nz']);
      white.box(TX, y + 1.06, R.z1 - 0.1, R.x0 + 0.3, y + 1.14, R.z1 + 0.04);
      railG.box(TX, y, R.z0, C.x0 + 0.3, y + 1.1, R.z0 + 0.05, ['pz', 'nz']);
      white.box(TX, y + 1.06, R.z0 - 0.04, C.x0 + 0.3, y + 1.14, R.z0 + 0.1);
      col.addBox(TX - 0.15, y, R.z0, TX + 0.15, y + 2.2, R.z1, 'baranda', false);
      col.addBox(TX, y, R.z1 - 0.15, R.x0 + 0.3, y + 2.2, R.z1 + 0.1, 'baranda', false);
      col.addBox(TX, y, R.z0 - 0.1, C.x0 + 0.3, y + 2.2, R.z0 + 0.15, 'baranda', false);
    }
    // columnas redondas blancas en el borde de las terrazas (de piso a cubierta)
    const colGeo = new THREE.CylinderGeometry(0.45, 0.45, R.h + 0.6, 18);
    for (const z of [R.z0 + 4.5, R.z1 - 4.5]) {
      M4.makeTranslation(TX + 1.6, y0 + (R.h + 0.6) / 2, z); white.geometry(colGeo, M4);
      col.addBox(TX + 1.15, y0, z - 0.45, TX + 2.05, y0 + R.h, z + 0.45, 'columna', false);
    }
    // gran cubierta plana con borde gris que vuela sobre muro cortina y terrazas
    const RY = y0 + C.h;
    metal.box(TX - 1.6, RY, C.z0 - 0.5, C.x1 + 1.0, RY + 1.3, R.z1 + 1.6);
    dark.box(TX - 1.6, RY - 0.02, C.z0 - 0.5, C.x1 + 1.0, RY, R.z1 + 1.6, ['ny']);
    // pérgola de acero oscuro sobre el bloque de piedra
    for (const x of [T.x0 + 2, T.x1 - 2]) for (const z of [T.z0 + 2, T.z1 - 2]) dark.box(x - 0.15, y0 + T.h + 0.6, z - 0.15, x + 0.15, y0 + T.h + 4.2, z + 0.15);
    dark.box(T.x0 + 1, y0 + T.h + 4.0, T.z0 + 1, T.x1 - 1, y0 + T.h + 4.4, T.z1 - 1);
    // V4.3 · Mirador de anillos (inaugurado el 25-02-2024, TVN) reconstruido según las fotos del usuario 110318 y 110438
    // (06-10-2026): serie de ANILLOS DE CELOSÍA de acero gris (dos cordones circulares unidos por montantes radiales, como
    // una escalera curvada), una plataforma-mirador elevada que los atraviesa con barandas de vidrio y pasamanos metálico,
    // escaleras de acero con barandas de vidrio y una cubierta curva de chapa sobre la parte alta de los anillos. En la V4.2
    // eran dos aros lisos con una losa que parecía flotar (captura 09). Posición y medidas [EST] (en las fotos no se puede
    // medir); la plataforma descansa sobre vigas y columnas y los anillos sobre zapatas.
    const ringX = 102, ringR = 6.8, RZ = 8, RW = 0.62;                  // radio exterior y canto de la celosía
    const RINGS = [-176, -169.5, -163, -156.5].map(z => z + RZ);        // ejes de los anillos (de norte a sur)
    const rc = y0 + ringR - 0.35;                                       // centro (los anillos arrancan de zapatas a ras)
    const tube = (r, z) => { const t = new THREE.TorusGeometry(r, 0.11, 8, 72); t.translate(ringX, rc, z); ringB.geometry(t, new THREE.Matrix4()); };
    for (const z of RINGS) {
      tube(ringR, z); tube(ringR - RW, z);                               // cordones exterior e interior
      for (let k = 0; k < 64; k++) {                                     // montantes radiales y diagonales alternas
        const a = k / 64 * Math.PI * 2, c = Math.cos(a), s = Math.sin(a);
        const rung = new THREE.CylinderGeometry(0.045, 0.045, RW, 5); rung.rotateZ(a - Math.PI / 2);
        rung.translate(ringX + c * (ringR - RW / 2), rc + s * (ringR - RW / 2), z); ringB.geometry(rung, new THREE.Matrix4());
        if (k % 2 === 0) {
          const a2 = (k + 1) / 64 * Math.PI * 2, p0 = new THREE.Vector3(ringX + c * ringR, rc + s * ringR, z), p1 = new THREE.Vector3(ringX + Math.cos(a2) * (ringR - RW), rc + Math.sin(a2) * (ringR - RW), z);
          const len = p0.distanceTo(p1), d = new THREE.CylinderGeometry(0.035, 0.035, len, 5);
          d.rotateZ(Math.atan2(p1.y - p0.y, p1.x - p0.x) - Math.PI / 2); d.translate((p0.x + p1.x) / 2, (p0.y + p1.y) / 2, z); ringB.geometry(d, new THREE.Matrix4());
        }
      }
      for (const sx of [-1, 1]) {                                        // zapatas de concreto y colisión de los arranques
        gray.box(ringX + sx * (ringR - RW / 2) - 0.7, y0 - 0.3, z - 0.6, ringX + sx * (ringR - RW / 2) + 0.7, y0 + 0.15, z + 0.6);
        col.addBox(ringX + sx * (ringR - RW / 2) - 0.6, y0, z - 0.35, ringX + sx * (ringR - RW / 2) + 0.6, y0 + 3.5, z + 0.35, 'anillo', false);
      }
    }
    // vigas longitudinales que unen los anillos (cordón superior y a media altura)
    for (const a of [Math.PI / 2, Math.PI / 2 + 0.9, Math.PI / 2 - 0.9, Math.PI + 0.35, -0.35]) {
      const x = ringX + Math.cos(a) * (ringR - RW / 2), y = rc + Math.sin(a) * (ringR - RW / 2), len = RINGS[3] - RINGS[0];
      const b = new THREE.CylinderGeometry(0.1, 0.1, len, 8); b.rotateX(Math.PI / 2); b.translate(x, y, (RINGS[0] + RINGS[3]) / 2); ringB.geometry(b, new THREE.Matrix4());
    }
    // plataforma-mirador: losa con canto, sobre vigas apoyadas en los anillos y en columnas redondas
    const pY = y0 + 5.4, PX0 = ringX - 4.4, PX1 = ringX + 4.4, PZ0 = RINGS[0] - 2.2, PZ1 = RINGS[3] + 2.0;
    slab.box(PX0, pY - 0.35, PZ0, PX1, pY, PZ1);
    col.addBox(PX0, pY - 0.35, PZ0, PX1, pY, PZ1, 'mirador', true);
    for (const z of RINGS) dark.box(PX0 - 1.2, pY - 0.75, z - 0.18, PX1 + 1.2, pY - 0.35, z + 0.18);       // vigas transversales a los anillos
    for (const x of [PX0 + 0.4, PX1 - 0.4]) dark.box(x - 0.2, pY - 0.75, PZ0, x + 0.2, pY - 0.35, PZ1);     // vigas longitudinales
    for (const [x, z] of [[PX0 + 0.4, PZ0 + 0.6], [PX1 - 0.4, PZ0 + 0.6], [PX0 + 0.4, PZ1 - 0.6], [PX1 - 0.4, PZ1 - 0.6]]) {
      const c = new THREE.CylinderGeometry(0.22, 0.22, pY - 0.75 - y0, 14); c.translate(x, (y0 + pY - 0.75) / 2, z); gray.geometry(c, new THREE.Matrix4());
      col.addBox(x - 0.25, y0, z - 0.25, x + 0.25, pY - 0.75, z + 0.25, 'columna', false);
    }
    // barandas de vidrio con pasamanos metálico (abiertas hacia la escalera sur)
    const SG = [ringX - 1.5, ringX + 1.5];
    const glassRail = (x0, z0, x1, z1) => {
      railG.box(Math.min(x0, x1) - 0.025, pY, Math.min(z0, z1) - 0.025, Math.max(x0, x1) + 0.025, pY + 1.05, Math.max(z0, z1) + 0.025);
      metal.box(Math.min(x0, x1) - 0.05, pY + 1.05, Math.min(z0, z1) - 0.05, Math.max(x0, x1) + 0.05, pY + 1.12, Math.max(z0, z1) + 0.05);
      col.addBox(Math.min(x0, x1) - 0.12, pY, Math.min(z0, z1) - 0.12, Math.max(x0, x1) + 0.12, pY + 1.9, Math.max(z0, z1) + 0.12, 'baranda', false);
    };
    glassRail(PX0, PZ0, PX0, PZ1); glassRail(PX1, PZ0, PX1, PZ1); glassRail(PX0, PZ0, PX1, PZ0);
    glassRail(PX0, PZ1, SG[0], PZ1); glassRail(SG[1], PZ1, PX1, PZ1);
    // escalera de acero desde el suelo (sur) hasta la plataforma, con barandas de vidrio
    const sz0 = PZ1 + 10.5, sz1 = PZ1, nS = 27;
    for (let k = 0; k < nS; k++) {
      const za = sz0 + (sz1 - sz0) * k / nS, zb = sz0 + (sz1 - sz0) * (k + 1) / nS, y = y0 + (pY - y0) * (k + 1) / nS;
      dark.box(SG[0] + 0.05, y - 0.05, Math.min(za, zb), SG[1] - 0.05, y, Math.max(za, zb) + 0.04);
    }
    col.addRamp(SG[0], SG[1], sz1, sz0, y0 - 0.2, z => y0 + (pY - y0) * Math.min(1, Math.max(0, (sz0 - z) / (sz0 - sz1))), 'escalera', true);
    {
      const len = Math.hypot(sz0 - sz1, pY - y0), ang = Math.atan2(pY - y0, sz0 - sz1);
      const Qs = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(1, 0, 0), ang);
      for (const x of SG) {
        M4.compose(new THREE.Vector3(x, (y0 + pY) / 2 - 0.15, (sz0 + sz1) / 2), Qs, new THREE.Vector3(1, 1, 1)); dark.geometry(new THREE.BoxGeometry(0.1, 0.32, len), M4);   // zanca
        M4.compose(new THREE.Vector3(x, (y0 + pY) / 2 + 0.52, (sz0 + sz1) / 2), Qs, new THREE.Vector3(1, 1, 1)); railG.geometry(new THREE.BoxGeometry(0.04, 1.0, len), M4); // vidrio
        M4.compose(new THREE.Vector3(x, (y0 + pY) / 2 + 1.06, (sz0 + sz1) / 2), Qs, new THREE.Vector3(1, 1, 1)); metal.geometry(new THREE.BoxGeometry(0.07, 0.07, len), M4); // pasamanos
        col.addRamp(x - 0.12, x + 0.12, sz1, sz0, y0, z => y0 + (pY - y0) * Math.min(1, Math.max(0, (sz0 - z) / (sz0 - sz1))) + 1.9, 'baranda', false);
      }
    }
    // cubierta curva de chapa sobre la parte alta de los anillos (con vuelo hacia el sur, como en la foto 110318)
    {
      const z0s = RINGS[0] - 1.5, z1s = PZ1 + 3, shell = new THREE.CylinderGeometry(ringR + 0.25, ringR + 0.25, z1s - z0s, 40, 1, true, -Math.PI * 0.30, Math.PI * 0.60);
      shell.rotateX(-Math.PI / 2); shell.translate(ringX, rc, (z0s + z1s) / 2); shellB.geometry(shell, new THREE.Matrix4());
    }
    // materiales
    const grayM = new THREE.MeshStandardMaterial({ color: 0xa9a8a2, roughness: 0.8 });
    const metalM = new THREE.MeshStandardMaterial({ color: 0x9c9fa1, roughness: 0.45, metalness: 0.55 });
    const ringM = new THREE.MeshStandardMaterial({ color: 0x8f969b, roughness: 0.4, metalness: 0.7 });
    const darkM = new THREE.MeshStandardMaterial({ color: 0x2c3034, roughness: 0.6, metalness: 0.4 });
    g.add(mesh(tan, materials.tan), mesh(gray, grayM), mesh(white, materials.white), mesh(glass, materials.glass), mesh(mull, materials.whiteMetal),
      mesh(slab, materials.white), mesh(railG, materials.glassRail, { cast: false }), mesh(metal, metalM), mesh(dark, darkM), mesh(ringB, ringM),
      mesh(shellB, new THREE.MeshStandardMaterial({ color: 0x8e9397, roughness: 0.5, metalness: 0.5, side: THREE.DoubleSide })));   // V4.3: cubierta curva del mirador
    const rotulo = textTexture(['CENTRO DE VISITANTES', 'MIRAFLORES'], { w: 1024, h: 256, color: '#f4efe4', font: 'bold 80px Segoe UI, Arial', key: 'cvm' });
    const rs = new THREE.Mesh(new THREE.PlaneGeometry(14, 3.5), new THREE.MeshStandardMaterial({ map: rotulo, transparent: true, roughness: 0.6 }));
    rs.position.set(T.x1 + 0.06, y0 + 16, (T.z0 + T.z1) / 2); rs.rotation.y = Math.PI / 2; g.add(rs);
    info(g, 'Centro de Visitantes de Miraflores', 'Bloque de piedra con ventanal en arco, muro cortina y terrazas-mirador apiladas hacia las esclusas bajo una gran cubierta plana. Pulse E en la entrada sur (planta baja) para subir a la terraza superior o bajar de ella.');
    const topY = terraceTop[terraceTop.length - 1];
    g.userData.elevator = { ground: new THREE.Vector3(112 + VCO.dx, y0, R.z1 + 4 + VCO.dz), top: new THREE.Vector3(TX + 3.0 + VCO.dx, topY, (R.z0 + R.z1) / 2 + VCO.dz) };
    g.position.set(VCO.dx, 0, VCO.dz);
    group.add(g); selectables.push(g);
    group.userData.elevator = g.userData.elevator;
  }

  // ---------------------------------------------------------------- Casetas sobre los muros laterales
  {
    const wb = new MeshBatch(), rb = [], bb = new MeshBatch();
    const spots = [[-1, -300], [1, -250], [-1, -120], [1, 120], [-1, 200], [1, 310], [-1, 330], [1, -380]];
    const roofGeo = hipRoof(2.8, 3.2, 0.9, 0.35, 0.15);
    for (const [s, z] of spots) {
      const x = s * (DIM.sideOuter - 1.9), t = wallTop(z);
      wb.box(x - 1.3, t, z - 1.5, x + 1.3, t + 2.6, z + 1.5);
      bb.box(x - 1.33, t, z - 1.53, x + 1.33, t + 0.5, z + 1.53, ['px', 'nx', 'pz', 'nz']);   // V2: zócalo azul (fotos 110320, 115231)
      col.addBox(x - 1.3, t, z - 1.5, x + 1.3, t + 2.6, z + 1.5, 'caseta', false);
      const r = roofGeo.clone(); r.translate(x, t + 2.6, z); rb.push(r);
    }
    const walls = mesh(wb, materials.stucco); group.add(walls, mesh(bb, materials.blue));
    const roofs = new THREE.Mesh(mergeGeos(rb), materials.roof); roofs.castShadow = true; group.add(roofs);
    info(walls, 'Caseta de operador', 'Pequeña caseta de servicio sobre el coronamiento del muro lateral.');
  }

  // ---------------------------------------------------------------- Faros en los extremos de los muros guía
  for (const zEnd of [Z.centerNorth + 6, Z.centerSouth - 6]) {
    const t = wallTop(zEnd), g = new THREE.Group();
    const b = new MeshBatch(); b.box(-3.2, t, zEnd - 3, 3.2, t + 3.4, zEnd + 3);
    const r = hipRoof(6.4, 6, 1.6, 0.5, 0.1); r.translate(0, t + 3.4, zEnd);
    const lamp = new THREE.Mesh(new THREE.CylinderGeometry(0.35, 0.35, 1.0, 10), materials.lampGlow); lamp.position.set(0, t + 5.6, zEnd);
    g.add(mesh(b, materials.stucco), new THREE.Mesh(r, materials.roof), lamp);
    col.addBox(-3.2, t, zEnd - 3, 3.2, t + 3.4, zEnd + 3, 'faro', false);
    info(g, 'Muro guía central', 'Extremo del muro guía de aproximación, con su caseta y luz de señalización.');
    group.add(g); selectables.push(g);
  }

  // ---------------------------------------------------------------- V4 · Vertedero de Miraflores (represa de concreto)
  // Planta: OSM "Miraflores Dam" (way 69545432, 140 m), al ESTE de la entrada norte; V4 corrige la orientación (la V3 lo
  // dibujaba espejado). Sección según USACE/WES Technical Report 2-667 (1965): "gravity ogee section with crest at
  // elevation 38.67 [ft], composed of eight 45-ft-wide bays with vertical-lift gates"; el paramento aguas abajo termina
  // en un radio de 38 pies tangente a un plano horizontal a −15 pies ("No stilling basin is provided", 1962).
  // Imagen satelital del 2025-06-30: 7 pilas intermedias a ~17,5 m con una caseta oscura de izado del lado del lago,
  // puente de servicio claro de ~6 m sobre el eje y estribo este con estructuras. [EST]: altura de las compuertas
  // (corona ~18,8 m; la lámina 1 del informe muestra "EL 61.67"), casetas, pilas y cotas del puente de servicio.
  {
    const g = new THREE.Group(); g.name = 'Vertedero';
    const [ax, az] = SPILL.a, [bx, bz] = SPILL.b, L = Math.hypot(bx - ax, bz - az), ang = Math.atan2(bz - az, bx - ax);
    const conc = new MeshBatch(), steel = new MeshBatch(), deckB = new MeshBatch(), yel = new MeshBatch(), dark = new MeshBatch(), hut = new MeshBatch();
    const FT = 0.3048, nG = SPILL.gates, pitch = L / nG, bay = 45 * FT, crest = 38.67 * FT, toe = -15 * FT, gateTop = 61.67 * FT, top = SPILL.top, base = -8;
    const zc = -6;                                                                             // línea de compuertas (local)
    // perfil de cimacio: curva WES (carga de diseño ~5,5 m) → talud 0,7:1 → radio de 38 pies → plano a −15 pies
    const prof = [[zc, crest]];
    for (let i = 1; i <= 8; i++) { const d = 9.18 * i / 8; prof.push([zc + d, crest - 0.1176 * Math.pow(d, 1.85)]); }
    const R = 38 * FT, th = Math.atan(1 / 0.7), yS = toe + R * (1 - Math.cos(th)), dS = 9.18 + (crest - 0.1176 * Math.pow(9.18, 1.85) - yS) * 0.7;
    prof.push([zc + dS, yS]);
    for (let i = 1; i <= 6; i++) { const a = th * (1 - i / 6); prof.push([zc + dS + R * (Math.sin(th) - Math.sin(a)), toe + R * (1 - Math.cos(a))]); }
    const zToe = prof[prof.length - 1][0]; prof.push([zToe + 10, toe]);                      // plano horizontal (bajo el agua de cola)
    conc.box(-4, base, -10, L + 4, crest, zc);                                                 // cuerpo aguas arriba de la cresta
    for (let i = 0; i < prof.length - 1; i++) {
      const [z0, y0] = prof[i], [z1, y1] = prof[i + 1], ny = z1 - z0, nz = y0 - y1, l = Math.hypot(ny, nz);
      conc.quad([-4, y0, z0], [-4, y1, z1], [L + 4, y1, z1], [L + 4, y0, z0], [0, ny / l, nz / l], [0, z0], [0, z1], [L, z1], [L, z0]);
      conc.quad([-4, base, z0], [-4, base, z1], [-4, y1, z1], [-4, y0, z0], [-1, 0, 0], [z0, base], [z1, base], [z1, y1], [z0, y0]);
      conc.quad([L + 4, base, z1], [L + 4, base, z0], [L + 4, y0, z0], [L + 4, y1, z1], [1, 0, 0], [-z1, base], [-z0, base], [-z0, y0], [-z1, y1]);
    }
    // pilas (7 intermedias de ~3,8 m: paso 17,5 m − vano de 45 pies) y estribos, con tajamar redondeado hacia el lago
    for (let i = 0; i <= nG; i++) {
      const x = i * pitch, end = i === 0 || i === nG, w = end ? 4.5 : (pitch - bay) / 2;
      conc.box(x - w, base, -9.5, x + w, top - 0.7, 5);
      if (!end) conc.geometry(new THREE.CylinderGeometry(w, w, top - 0.7 - base, 12, 1, false, Math.PI / 2, Math.PI), new THREE.Matrix4().makeTranslation(x, (top - 0.7 + base) / 2, -9.5));
    }
    deckB.box(-5, top - 0.7, -3, L + 5, top, 3);                                                // puente de servicio (eje OSM)
    for (const z of [-2.95, 2.95]) yel.box(-5, top, z - 0.05, L + 5, top + 1.1, z + 0.05, ['pz', 'nz', 'py']);
    for (let i = 1; i < nG; i++) {                                                             // casetas de izado sobre las pilas
      const x = i * pitch;
      hut.box(x - 2.0, top - 0.7, -8.8, x + 2.0, top + 2.4, -3.1);
      dark.box(x - 2.2, top + 2.4, -9.0, x + 2.2, top + 2.75, -2.9);
    }
    for (let i = 0; i < nG; i++) {                                                             // compuertas de izaje vertical
      const xm = (i + 0.5) * pitch, x0 = xm - bay / 2 - 0.25, x1 = xm + bay / 2 + 0.25;
      steel.box(x0, crest, zc - 0.85, x1, gateTop, zc - 0.55);                                 // pantalla aguas arriba
      for (let y = crest + 0.5; y < gateTop - 0.2; y += 1.3) steel.box(x0 + 0.2, y, zc - 0.55, x1 - 0.2, y + 0.45, zc + 0.35, ['py', 'ny', 'pz']);  // vigas horizontales
      dark.box(x0 + 0.5, top - 0.7, -6.8, x1 - 0.5, top - 0.4, -4.4);                          // vigas de los polipastos bajo el puente
    }
    // estribo este: plataforma y caseta de mecanismos (bloque claro con estructuras en la imagen) [EST]
    conc.box(L + 5, base, -14, L + 19, top - 0.1, 8);
    hut.box(L + 8, top - 0.1, -11, L + 16, top + 3.8, -3); dark.box(L + 7.6, top + 3.8, -11.4, L + 16.4, top + 4.2, -2.6);
    for (const [b, m] of [[conc, materials.wall], [steel, materials.steel], [deckB, materials.deck], [yel, materials.yellowRail], [hut, materials.cream], [dark, materials.roofGray]]) g.add(mesh(b, m));
    g.position.set(ax, 0, az); g.rotation.y = -ang;
    col.addSegment(ax, az, bx, bz, 6, -6, top, 'vertedero', true);
    const ux = (bx - ax) / L, uz = (bz - az) / L, nx = uz, nz = -ux;          // normal hacia el lago (−z local)
    for (const o of [-2.95, 2.95]) col.addSegment(ax - nx * o - ux * 5, az - nz * o - uz * 5, bx - nx * o + ux * 5, bz - nz * o + uz * 5, 0.2, top, top + 1.1, 'vertedero', false);
    col.addSegment(bx + ux * 5, bz + uz * 5, bx + ux * 19, bz + uz * 19, 22, -6, top - 0.1, 'vertedero', true);
    info(g, 'Vertedero de Miraflores', 'Represa de gravedad de 140 m con perfil de cimacio (cresta a 38,67 pies) y 8 vanos de 45 pies con compuertas de izaje vertical (USACE 1965), terminada en 1917. Regula el nivel del Lago Miraflores (16,5 m) y descarga por la poza y el cauce de salida hacia el Pacífico. Posición y orientación: OpenStreetMap e imagen satelital del 2025-06-30. Casetas y cotas del puente de servicio estimadas.');
    group.add(g); selectables.push(g);
  }

  // ---------------------------------------------------------------- V3 · Teatro IMAX (abierto en feb-2019) y explanada
  // Volumen curvo color arena (sala) con vestíbulo de vidrio hacia el este, pilono "IMAX", terraza en la cubierta; al
  // norte, escalinata con paneles de vidrio oscuro; al este, carpas blancas. Huellas: OSM + imagen satelital 2025-06-30;
  // alzados: foto aérea oficial 2023-05-30 y foto ACP 2025-04-24. Alturas [EST].
  {
    const g = new THREE.Group(); g.name = 'IMAX';
    const y0 = GROUND.upper;
    const sand = new MeshBatch(), glassB = new MeshBatch(), mull = new MeshBatch(), white = new MeshBatch(), solar = new MeshBatch(), rail = new MeshBatch(), gray = new MeshBatch(), tents = new MeshBatch();
    const solidBox = (b, x0, ya, z0, x1, yb, z1, tag = 'imax', walk = false) => { b.box(x0, ya, z0, x1, yb, z1); col.addBox(x0, ya, z0, x1, yb, z1, tag, walk); };
    const L = { x0: 110, x1: 143, z0: 13, z1: 40, h: 15.5 };            // vestíbulo
    const A = { cx: 125.5, cz: 51, r: 17.5, h: 22 };                     // sala: medio tambor hacia el sur
    solidBox(sand, L.x0, y0, L.z0, 125, y0 + L.h, L.z1);
    glassB.box(125, y0, L.z0 + 0.3, L.x1 - 0.3, y0 + L.h - 1.2, L.z1);
    col.addBox(125, y0, L.z0, L.x1, y0 + L.h, L.z1, 'imax', false);
    for (let z = L.z0 + 0.3; z <= L.z1 + 0.01; z += 2.25) mull.box(L.x1 - 0.35, y0, z - 0.06, L.x1 - 0.2, y0 + L.h - 1.2, z + 0.06);
    for (let x = 125; x <= L.x1; x += 2.25) mull.box(x - 0.06, y0, L.z0 + 0.15, x + 0.06, y0 + L.h - 1.2, L.z0 + 0.3);
    for (let y = y0 + 3.6; y < y0 + L.h - 1.5; y += 3.6) { mull.box(L.x1 - 0.4, y - 0.08, L.z0 + 0.3, L.x1 - 0.2, y + 0.08, L.z1); mull.box(125, y - 0.08, L.z0 + 0.15, L.x1 - 0.3, y + 0.08, L.z0 + 0.35); }
    white.box(L.x0 - 0.6, y0 + L.h - 1.2, L.z0 - 1.2, L.x1 + 1.2, y0 + L.h, L.z1);                                     // losa de cubierta en voladizo
    sand.box(124.6, y0, L.z0 - 0.4, 125.4, y0 + L.h + 0.3, L.z0 + 1.2);                                                 // marco
    white.box(L.x1, y0 + 2.9, L.z0 + 4, L.x1 + 2.2, y0 + 3.4, L.z1 - 1);                                                // marquesina de la entrada
    rail.box(L.x0, y0 + L.h, L.z0 - 1.2, L.x0 + 0.05, y0 + L.h + 1.1, L.z1, ['px', 'nx']); rail.box(L.x1 + 1.15, y0 + L.h, L.z0 - 1.2, L.x1 + 1.2, y0 + L.h + 1.1, L.z1, ['px', 'nx']);
    rail.box(L.x0, y0 + L.h, L.z0 - 1.25, L.x1 + 1.2, y0 + L.h + 1.1, L.z0 - 1.2, ['pz', 'nz']);
    gray.box(130, y0 + L.h, 20, 138, y0 + L.h + 2.2, 30); gray.box(114, y0 + L.h, 18, 120, y0 + L.h + 1.6, 26);           // equipos en la cubierta
    solidBox(sand, L.x1 - 2.2, y0, L.z1 - 0.2, L.x1 + 1.3, y0 + 21, L.z1 + 3.2);                                        // pilono "IMAX"
    // sala: caja + medio cilindro
    solidBox(sand, 108, y0, L.z1, 143, y0 + A.h, A.cz);
    const seg = 28;
    for (let i = 0; i < seg; i++) {
      const a0 = Math.PI * i / seg, a1 = Math.PI * (i + 1) / seg;
      const p0 = [A.cx + A.r * Math.cos(a0), A.cz + A.r * Math.sin(a0)], p1 = [A.cx + A.r * Math.cos(a1), A.cz + A.r * Math.sin(a1)];
      const nx = Math.cos((a0 + a1) / 2), nz = Math.sin((a0 + a1) / 2);
      sand.quad([p0[0], y0, p0[1]], [p1[0], y0, p1[1]], [p1[0], y0 + A.h, p1[1]], [p0[0], y0 + A.h, p0[1]], [nx, 0, nz], [A.r * a1, y0], [A.r * a0, y0], [A.r * a0, y0 + A.h], [A.r * a1, y0 + A.h]);
      gray.tri([A.cx, y0 + A.h + 0.6, A.cz], [p1[0], y0 + A.h, p1[1]], [p0[0], y0 + A.h, p0[1]], [0, 1, 0], [A.cx, -A.cz], [p1[0], -p1[1]], [p0[0], -p0[1]]);
      col.addSegment(p0[0], p0[1], p1[0], p1[1], 0.6, y0, y0 + A.h, 'imax', false);
    }
    gray.box(108, y0 + A.h, L.z1, 143, y0 + A.h + 0.6, A.cz);
    // escalinata con paneles de vidrio oscuro (al norte del vestíbulo; retícula visible en la imagen satelital)
    const S = { x0: 111, x1: 141, z0: -6.5, z1: 7.5, n: 5, rise: 1.3 };
    for (let k = 0; k < S.n; k++) {
      const zA = S.z1 - (S.z1 - S.z0) * (k + 1) / S.n, zB = S.z1 - (S.z1 - S.z0) * k / S.n, y = y0 + S.rise * (k + 1);
      sand.box(S.x0, y0, zA, S.x1, y, zB, ['px', 'nx', 'pz', 'nz', 'py']);
      for (let x = S.x0 + 1; x < S.x1 - 4; x += 4.2) solar.box(x, y + 0.01, zA + 0.4, x + 3.6, y + 0.08, zB - 0.4, ['py']);
      col.addBox(S.x0, y0, zA, S.x1, y, zB, 'escalinata', true);
    }
    // carpas blancas (cubiertas tensadas piramidales) junto a la entrada
    for (let z = -6; z < 30; z += 8.5) {
      const cx = 148, cz = z + 4, hw = 4.1, yb = y0 + 3.2, yt = y0 + 5.4;
      const c = [[cx - hw, cz - hw], [cx + hw, cz - hw], [cx + hw, cz + hw], [cx - hw, cz + hw]];
      for (let i = 0; i < 4; i++) { const a = c[i], b = c[(i + 1) % 4]; tents.tri([b[0], yb, b[1]], [a[0], yb, a[1]], [cx, yt, cz], [0, 1, 0], [0, 0], [1, 0], [0.5, 1]); }
      for (const [px, pz] of c) gray.box(px - 0.05, y0, pz - 0.05, px + 0.05, yb, pz + 0.05, ['px', 'nx', 'pz', 'nz']);
    }
    for (const [b, m, o] of [[sand, materials.sand], [glassB, materials.curtain], [mull, materials.mullion], [white, materials.white], [solar, materials.solar], [rail, materials.glassRail, { cast: false }], [gray, materials.roofLight], [tents, materials.tensile]]) g.add(mesh(b, m, o));
    // rótulos: "IMAX" vertical en el pilono y logotipo del Canal sobre la entrada
    const imaxT = textTexture(['IMAX'], { w: 512, h: 128, color: '#5a4a35', font: 'bold 104px Segoe UI, Arial', key: 'imax' });
    const sI = new THREE.Mesh(new THREE.PlaneGeometry(9, 2.25), new THREE.MeshStandardMaterial({ map: imaxT, transparent: true, roughness: 0.8 }));
    sI.position.set(L.x1 + 1.32, y0 + 12, L.z1 + 1.5); sI.rotation.set(0, Math.PI / 2, Math.PI / 2); g.add(sI);
    const logo = new THREE.Mesh(new THREE.PlaneGeometry(6, 6), new THREE.MeshStandardMaterial({ map: logoTexture(), transparent: true, roughness: 0.6, polygonOffset: true, polygonOffsetFactor: -4 }));
    logo.position.set(L.x1 + 2.25, y0 + 3.15, (L.z0 + L.z1) / 2 + 2); logo.rotation.y = Math.PI / 2; g.add(logo);
    info(g, 'Teatro IMAX del Canal de Panamá', 'Inaugurado en febrero de 2019, con unas 500 butacas (sitio oficial). Sala de volumen curvo color arena y vestíbulo acristalado; al norte, la escalinata con paneles de vidrio que sube hacia el Centro de Visitantes. Alturas estimadas a partir de fotografías.');
    group.add(g); selectables.push(g);
  }

  // ---------------------------------------------------------------- V3 · Edificios auxiliares del entorno (OpenStreetMap)
  // Huellas reales de OSM; altura estimada por tipo y tamaño (o niveles OSM); color de cubierta tomado de la imagen
  // satelital (teja roja, metal claro, gris o azul). Los rectangulares con teja llevan techo a cuatro aguas.
  {
    const walls = new MeshBatch(), wallsW = new MeshBatch(), roofsR = [], flatR = new MeshBatch(), flatL = new MeshBatch(), flatG = new MeshBatch(), flatB = new MeshBatch(), tanks = [], plinth = new MeshBatch();
    const flatBy = { 1: flatR, 2: flatL, 3: flatG, 4: flatB, 0: flatG };
    let nCol = 0;
    for (const b of BUILDINGS) {
      const pts = b.pts; if (pts.length < 3) continue;
      const cx = pts.reduce((s, p) => s + p[0], 0) / pts.length, cz = pts.reduce((s, p) => s + p[1], 0) / pts.length;
      if (inLockZone(cx, cz, 4)) continue;
      // V5.0: el piso apoya en la plataforma nivelada (terrain.js); zócalo de concreto hasta el punto más bajo; las fachadas
      // se texturan desde el piso (las ventanas ya no quedan cortadas por el terreno)
      const hs = pts.map(p => terrainAt(p[0], p[1])); hs.push(terrainAt(cx, cz));
      { const bb = b.box || [Math.min(...pts.map(p => p[0])), Math.min(...pts.map(p => p[1])), Math.max(...pts.map(p => p[0])), Math.max(...pts.map(p => p[1]))]; for (let x = bb[0] + 1; x < bb[2]; x += 2) for (let z = bb[1] + 1; z < bb[3]; z += 2) if (pointInPoly(x, z, pts)) hs.push(terrainAt(x, z)); }
      const floor = Math.max(...hs) + 0.12, base = Math.max(Math.min(...hs) - 0.6, floor - 8), top = floor + b.h;   // zócalo de 8 m como máximo
      b.floor = floor; b.base = base;
      const T = new THREE.Matrix4().makeTranslation(0, floor, 0);
      if (b.tank) {
        let A = 0; for (let i = 0; i < pts.length; i++) { const p = pts[i], q = pts[(i + 1) % pts.length]; A += p[0] * q[1] - q[0] * p[1]; }
        const r = Math.sqrt(Math.abs(A) / 2 / Math.PI), cyl = new THREE.CylinderGeometry(r, r, top - base, 28, 1); cyl.translate(cx, (top + base) / 2, cz);
        const dome = new THREE.SphereGeometry(r, 28, 8, 0, Math.PI * 2, 0, Math.PI / 2); dome.scale(1, 0.18, 1); dome.translate(cx, top, cz);
        tanks.push(cyl.toNonIndexed(), dome.toNonIndexed()); continue;
      }
      // rectángulo de área mínima
      let best = null;
      for (let i = 0; i < pts.length; i++) {
        const p = pts[i], q = pts[(i + 1) % pts.length], a = Math.atan2(q[1] - p[1], q[0] - p[0]), ca = Math.cos(a), sa = Math.sin(a);
        let u0 = 1e9, u1 = -1e9, v0 = 1e9, v1 = -1e9;
        for (const [x, z] of pts) { const u = x * ca + z * sa, v = -x * sa + z * ca; u0 = Math.min(u0, u); u1 = Math.max(u1, u); v0 = Math.min(v0, v); v1 = Math.max(v1, v); }
        const area = (u1 - u0) * (v1 - v0);
        if (!best || area < best.area) best = { area, a, u0, u1, v0, v1 };
      }
      let pa = 0; for (let i = 0; i < pts.length; i++) { const p = pts[i], q = pts[(i + 1) % pts.length]; pa += p[0] * q[1] - q[0] * p[1]; } pa = Math.abs(pa) / 2;
      const wallB = b.roof === 1 ? walls : wallsW;
      if (pa / best.area > 0.82) {
        const { a, u0, u1, v0, v1 } = best, ca = Math.cos(a), sa = Math.sin(a);
        const W = u1 - u0, D = v1 - v0, um = (u0 + u1) / 2, vm = (v0 + v1) / 2, X = um * ca - vm * sa, Zc = um * sa + vm * ca;
        const M = new THREE.Matrix4().compose(new THREE.Vector3(X, 0, Zc), new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), -a), new THREE.Vector3(1, 1, 1));
        const lb = new MeshBatch(); lb.box(-W / 2, 0, -D / 2, W / 2, b.h, D / 2, ['px', 'nx', 'pz', 'nz']);
        wallB.geometry(lb.build(), new THREE.Matrix4().multiplyMatrices(T, M));
        const pb = new MeshBatch(); pb.box(-W / 2 - 0.1, base - floor, -D / 2 - 0.1, W / 2 + 0.1, 0.3, D / 2 + 0.1, ['px', 'nx', 'pz', 'nz', 'py']); plinth.geometry(pb.build(), new THREE.Matrix4().multiplyMatrices(T, M));
        if (b.roof === 1) { const r = hipRoof(W, D, Math.min(W, D) * 0.28, 0.6, 0.12); r.rotateY(-a); r.translate(X, top, Zc); roofsR.push(r); }
        else { const sb = new MeshBatch(); sb.box(-W / 2 - 0.15, top, -D / 2 - 0.15, W / 2 + 0.15, top + 0.5, D / 2 + 0.15); flatBy[b.roof].geometry(sb.build(), M); }
        if (nCol < 900 && Math.hypot(cx, cz) < 1400) {
          const lx = W >= D ? W : D, ang2 = W >= D ? a : a + Math.PI / 2, th = W >= D ? D : W;
          col.addSegment(X - Math.cos(ang2) * lx / 2, Zc - Math.sin(ang2) * lx / 2, X + Math.cos(ang2) * lx / 2, Zc + Math.sin(ang2) * lx / 2, th, base, top, 'edificio', true); nCol++;
        }
      } else {
        { const sb = new MeshBatch(), tb = new MeshBatch(); polyPrism(sb, tb, pts, 0, b.h); wallB.geometry(sb.build(), T); flatBy[b.roof].geometry(tb.build(), T); }
        { const sb = new MeshBatch(), tb = new MeshBatch(), c = [cx, cz], P = pts.map(p => { const dx = p[0] - c[0], dz = p[1] - c[1], l = Math.hypot(dx, dz) || 1; return [p[0] + dx / l * 0.1, p[1] + dz / l * 0.1]; }); polyPrism(sb, tb, P, base - floor, 0.3); plinth.geometry(sb.build(), T); }
        if (nCol < 900 && Math.hypot(cx, cz) < 1400) { const bb = b.box; col.addBox(bb[0] + 0.5, base, bb[1] + 0.5, bb[2] - 0.5, top, bb[3] - 0.5, 'edificio', true); nCol++; }
      }
    }
    const fac = facade({ key: 'auxiliar', w: 128, h: 128, wall: '#ece3cc', glass: '#2b363c', cols: 1, rows: 1, frame: '#f5f1e6' });
    const facW = facade({ key: 'auxiliarB', w: 128, h: 128, wall: '#d9dad6', glass: '#2b363c', cols: 1, rows: 1, frame: '#eeeeea' });
    // V4: la V3 repetía la textura cada metro (una ventana por metro: aspecto de bloque de apartamentos). Ahora una ventana
    // por crujía de ~3,2 m y planta de ~3,4 m en los edificios con teja (oficinas y viviendas de la antigua Zona del Canal)
    // y ventanas espaciadas en los galpones y talleres de cubierta metálica.
    fac.repeat.set(1 / 3.2, 1 / 3.4); facW.repeat.set(1 / 7.5, 1 / 4.6);
    const wm = new THREE.MeshStandardMaterial({ map: fac, roughness: 0.9 }), wmW = new THREE.MeshStandardMaterial({ map: facW, roughness: 0.85 });
    const add = (m, name) => { m.name = name; m.castShadow = true; m.receiveShadow = true; m.matrixAutoUpdate = false; m.updateMatrix(); group.add(m); return m; };
    const texInfo = 'Huella real tomada de OpenStreetMap; altura estimada y color de cubierta según la imagen satelital de 2025.';
    if (walls.pos.length) info(add(new THREE.Mesh(walls.build(), wm), 'edificios auxiliares'), 'Edificio del entorno', texInfo);
    if (wallsW.pos.length) info(add(new THREE.Mesh(wallsW.build(), wmW), 'edificios auxiliares (claros)'), 'Edificio del entorno', texInfo);
    if (roofsR.length) add(new THREE.Mesh(mergeGeos(roofsR), materials.roof), 'techos de teja');
    for (const [b, m, n] of [[flatR, materials.roof, 'cubiertas rojas'], [flatL, materials.roofLight, 'cubiertas claras'], [flatG, materials.roofGray, 'cubiertas grises'], [flatB, materials.roofBlue, 'cubiertas azules']]) if (b.pos.length) add(new THREE.Mesh(b.build(), m), n);
    if (tanks.length) info(add(new THREE.Mesh(mergeGeos(tanks), materials.tankWhite), 'tanques'), 'Tanques de almacenamiento', 'Huella según OpenStreetMap; altura estimada.');
    if (plinth.pos.length) info(add(new THREE.Mesh(plinth.build(), materials.deck), 'zócalos de edificios'), 'Zócalo de concreto', 'V5.0: base de concreto que apoya el edificio en la plataforma nivelada del terreno.');
  }

  // ---------------------------------------------------------------- V4.2 · Corozal Oeste: Edificio 721 (ACP, División de Ingeniería)
  // Huella OSM (way 450670209) e identificación por la dirección pública (ver data/corozal.js). Dos plantas, muros crema,
  // ventanas corridas, techo oscuro a cuatro aguas con aleros y entrada techada; alturas y pendientes [EST].
  {
    const E = EDIFICIO_721, g = new THREE.Group(); g.name = 'Edificio 721';
    const hs = E.huella.map(([x, z]) => terrainAt(x, z)), base = Math.min(...hs) - 0.3, H = E.alturaMuros;
    const walls = new MeshBatch(), win = new MeshBatch(), trim = new MeshBatch(), roofs = [], roofsD = [], flat = new MeshBatch();
    for (const b of E.bloques) {
      const [u0, u1] = b.u, [v0, v1] = b.v;
      walls.box(u0, 0, v0, u1, H, v1, ['px', 'nx', 'pz', 'nz']);
      for (const y of [1.05, 4.75]) {                                   // ventanas corridas en cada planta
        win.box(u0 + 0.8, y, v0 - 0.02, u1 - 0.8, y + 1.4, v0, ['nz']); win.box(u0 + 0.8, y, v1, u1 - 0.8, y + 1.4, v1 + 0.02, ['pz']);
        win.box(u0 - 0.02, y, v0 + 0.8, u0, y + 1.4, v1 - 0.8, ['nx']); win.box(u1, y, v0 + 0.8, u1 + 0.02, y + 1.4, v1 - 0.8, ['px']);
        for (let u = u0 + 0.8; u <= u1 - 0.8 + 1e-6; u += 2.4) for (const vv of [v0 - 0.05, v1 + 0.03]) trim.box(u - 0.05, y, vv, u + 0.05, y + 1.4, vv + 0.02);
      }
      trim.box(u0 - 0.05, 3.55, v0 - 0.05, u1 + 0.05, 3.75, v1 + 0.05, ['px', 'nx', 'pz', 'nz']);   // faja entre plantas
      if (b.techo === 'plano') { flat.box(u0 - 0.3, H, v0, u1 + 0.3, H + 0.45, v1); continue; }
      const r = hipRoof(u1 - u0, v1 - v0, E.techo.alzado, E.techo.alero, 0.2); r.translate((u0 + u1) / 2, H, (v0 + v1) / 2); (b.techo === 'teja' ? roofs : roofsD).push(r);
    }
    const P = E.porche;                                                  // entrada techada: losa sobre pilares
    trim.box(P.u[0] - 0.4, 3.2, P.v[0] - 0.4, P.u[1] + 0.4, 3.55, P.v[1]);
    for (const u of [P.u[0], P.u[1]]) trim.box(u - 0.18, 0, P.v[0] - 0.18, u + 0.18, 3.2, P.v[0] + 0.18);
    const cream = new THREE.MeshStandardMaterial({ color: 0xe8dfc6, roughness: 0.85 }), dark = new THREE.MeshStandardMaterial({ color: 0x6b3a2c, roughness: 0.8 });   // teja rojo oscuro (anexo)
    const glassM = new THREE.MeshStandardMaterial({ color: 0x1f2a31, roughness: 0.15, metalness: 0.4 }), whiteM = new THREE.MeshStandardMaterial({ color: 0xf2f0ea, roughness: 0.6 });
    for (const [b, m] of [[walls, cream], [win, glassM], [trim, whiteM]]) g.add(mesh(b, m));
    const rm = new THREE.Mesh(mergeGeos(roofs), materials.roof); rm.castShadow = true; rm.receiveShadow = true; g.add(rm);
    const rd = new THREE.Mesh(mergeGeos(roofsD), dark); rd.castShadow = true; rd.receiveShadow = true; g.add(rd);
    g.add(mesh(flat, whiteM));
    g.position.set(E.origen[0], base, E.origen[1]); g.rotation.y = E.yaw;
    for (const b of E.bloques) col.addOBB({ px: E.origen[0], pz: E.origen[1], yaw: E.yaw, lx0: b.u[0], lx1: b.u[1], lz0: b.v[0], lz1: b.v[1], y0: base, y1: base + H, tag: 'edificio', walk: true });
    info(g, 'Edificio 721 · Autoridad del Canal de Panamá (Corozal Oeste)', 'División de Ingeniería de la ACP, Calle Veranera, Corozal Oeste (dirección pública). Huella según OpenStreetMap; cubiertas según la imagen satelital (teja terracota, azotea clara y anexo con teja rojo oscuro); dos plantas y ventanas corridas según una foto pública del exterior. Alturas estimadas; sin interiores.');
    group.add(g); selectables.push(g);
  }

  // ---------------------------------------------------------------- Perfil lejano de la ciudad de Panamá (aprox.)
  {
    const rnd = mulberry32(99);
    const b = new MeshBatch();
    for (let i = 0; i < 46; i++) {
      const x = 3300 + rnd() * 2600, z = 4300 + rnd() * 2200, w = 22 + rnd() * 30, dd = 22 + rnd() * 30, h = 60 + Math.pow(rnd(), 1.6) * 230;
      const base = 6;
      b.box(x - w / 2, base, z - dd / 2, x + w / 2, base + h, z + dd / 2, ['px', 'nx', 'pz', 'nz', 'py']);
    }
    const mat = new THREE.MeshStandardMaterial({ map: facade({ key: 'torres', w: 256, h: 512, wall: '#9aa3a8', glass: '#3d4d58', cols: 4, rows: 12, frame: '#aab3b8' }), roughness: 0.4, metalness: 0.4 });
    mat.map.repeat.set(1 / 24, 1 / 48);
    const city = new THREE.Mesh(b.build(), mat); city.name = 'ciudad'; group.add(city);
  }

  return { group, selectables };
}

function mergeGeos(list) {
  const b = new MeshBatch(); const I = new THREE.Matrix4();
  for (const g of list) b.geometry(g, I);
  return b.build();
}
