// V4.3 · Remolcador genérico (Cocolí asiste a los buques neopanamax con remolcadores, no con locomotoras: ACP).
// V5.0 · Reconstruido según la referencia 10 del paquete (perfil lateral: casco azul con arrufo pronunciado hacia la proa,
// defensa negra corrida en la regala y defensa cilíndrica a proa, obra viva oscura, caseta blanca con barandas, puente
// elevado con ventanas grandes, mástil con radar y antenas) y fotos públicas de remolcadores de puerto. Es un modelo
// genérico de ~32 × 12 m: sin logotipos, sin escudos ni rotulación oficial; nombre ficticio.
// Ejes locales: x = manga (estribor +x), y = arriba (y = 0,3 es la flotación), z = eslora con la PROA hacia −z.
import * as THREE from 'three';
import { MeshBatch } from './geom.js';
import { textTexture } from './textures.js';

const L = 32, B = 12, WL = 0.3;
const TUG_NAMES = ['PUNTA CULEBRA', 'CERRO ANCÓN', 'RÍO GRANDE', 'ISLA NAOS', 'CHIVA CHIVA', 'LOS RÍOS'];
const ss = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
// u ∈ [0,1] de popa (u = 0, z = +L/2) a proa (u = 1, z = −L/2)
const zOf = u => L / 2 - u * L;
const deckY = z => sheer(Math.min(1, Math.max(0, (L / 2 - z) / L))) - 0.35;   // cota de la cubierta en z
// semimanga en la cubierta: popa ancha y redondeada, proa en elipse
const halfDeck = u => B / 2 * (u < 0.08 ? 0.80 + 0.20 * Math.sin(u / 0.08 * Math.PI / 2) : u > 0.55 ? Math.sqrt(Math.max(0, 1 - Math.pow((u - 0.55) / 0.45, 2))) : 1);
// cota de la regala (arrufo): 2,4 m a popa, 2,7 en el centro, 4,1 en la roda
const sheer = u => 2.4 + 0.3 * ss(0, 0.5, u) + 1.4 * Math.pow(ss(0.45, 1, u), 1.6);
// fondo: quilla a −3,9 m (con la flotación en 0,3), popa levantada para los propulsores
const keel = u => -3.9 + 1.6 * (1 - ss(0, 0.3, u)) + 2.4 * ss(0.75, 1, u);

function hullGeometry() {
  const S = 40, K = 12, pos = [], col = [], idx = [];
  const blue = [0.07, 0.17, 0.38], dark = [0.03, 0.03, 0.035], white = [0.85, 0.85, 0.83];
  for (let i = 0; i <= S; i++) {
    const u = i / S, z = zOf(u), hd = halfDeck(u), yT = sheer(u), yK = keel(u);
    for (let k = 0; k <= 2 * K; k++) {
      const s = k / (2 * K), side = s < 0.5 ? -1 : 1, v = s < 0.5 ? 1 - s * 2 : (s - 0.5) * 2;   // v: 0 = quilla, 1 = regala
      const y = yK + (yT - yK) * v;
      // sección: pantoque redondeado y abanico (flare) a proa
      const bil = Math.sin(Math.min(1, v * 1.6) * Math.PI / 2), flare = u > 0.6 ? 1 - 0.18 * (1 - v) * ss(0.6, 1, u) : 1;
      const x = side * hd * (0.18 + 0.82 * bil) * flare;
      pos.push(x, y, z);
      col.push(...(y < WL - 0.1 ? dark : y > yT - 0.12 ? white : blue));
    }
  }
  const R = 2 * K + 1;
  for (let i = 0; i < S; i++) for (let k = 0; k < 2 * K; k++) { const a = i * R + k, b = a + 1, c = a + R, d = c + 1; idx.push(a, b, c, b, d, c); }
  // espejo de popa (cierre en u = 0)
  const n0 = pos.length / 3; pos.push(0, (keel(0) + sheer(0)) / 2, L / 2); col.push(...blue);
  for (let k = 0; k < 2 * K; k++) idx.push(n0, k + 1, k);
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  g.setIndex(idx); g.computeVertexNormals();
  return g;
}
// contorno de la regala (perímetro en planta a la cota del arrufo), de popa-babor por la proa a popa-estribor
function sheerLine(off = 0, dy = 0) {
  const pts = [];
  for (let i = 0; i <= 40; i++) { const u = i / 40; pts.push(new THREE.Vector3(-(halfDeck(u) + off), sheer(u) + dy, zOf(u))); }
  for (let i = 40; i >= 0; i--) { const u = i / 40; pts.push(new THREE.Vector3(halfDeck(u) + off, sheer(u) + dy, zOf(u))); }
  return pts;
}
// textura de espuma para la estela (lienzo propio)
let foamTex = null;
function foam() {
  if (foamTex) return foamTex;
  const c = document.createElement('canvas'); c.width = 128; c.height = 256; const x = c.getContext('2d');
  const gr = x.createLinearGradient(0, 0, 0, 256); gr.addColorStop(0, 'rgba(255,255,255,0.95)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
  x.fillStyle = gr; x.fillRect(0, 0, 128, 256);
  x.globalCompositeOperation = 'destination-in';
  for (let i = 0; i < 900; i++) { x.fillStyle = `rgba(255,255,255,${0.3 + Math.random() * 0.7})`; const r = 1 + Math.random() * 4; x.beginPath(); x.arc(64 + (Math.random() - 0.5) * 128 * (0.3 + Math.random()), Math.random() * 256, r, 0, 7); x.fill(); }
  foamTex = new THREE.CanvasTexture(c); foamTex.colorSpace = THREE.SRGBColorSpace; return foamTex;
}

let nTug = 0;
export function createTug(materials) {
  const g = new THREE.Group(); g.name = 'remolcador';
  const body = new THREE.Group(); g.add(body);                     // cuerpo que cabecea y balancea (la estela no)
  const id = nTug++, name = TUG_NAMES[id % TUG_NAMES.length];
  const white = new MeshBatch(), dark = new MeshBatch(), glass = new MeshBatch(), red = new MeshBatch(), grey = new MeshBatch(), deck = new MeshBatch(), rail = new MeshBatch(), orange = new MeshBatch();
  // casco
  const hull = new THREE.Mesh(hullGeometry(), new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.5, metalness: 0.25, side: THREE.DoubleSide }));
  hull.castShadow = true; hull.receiveShadow = true; body.add(hull);
  // cubierta (franjas entre bandas, siguiendo el arrufo) y amurada baja a proa
  for (let i = 0; i < 40; i++) {
    const ua = i / 40, ub = (i + 1) / 40, za = zOf(ua), zb = zOf(ub), wa = halfDeck(ua) - 0.15, wb = halfDeck(ub) - 0.15, ya = sheer(ua) - 0.35, yb = sheer(ub) - 0.35;
    deck.quad([-wa, ya, za], [wa, ya, za], [wb, yb, zb], [-wb, yb, zb], [0, 1, 0], [-wa, za], [wa, za], [wb, zb], [-wb, zb]);
  }
  // defensas: banda cilíndrica corrida en la regala y defensa gruesa a proa (caucho negro)
  const rubber = new THREE.MeshStandardMaterial({ color: 0x121212, roughness: 0.95 });
  const fender = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(sheerLine(0.25, -0.45)), 160, 0.42, 10, false), rubber); fender.castShadow = true; body.add(fender);
  { const bow = []; for (let a = -1; a <= 1.001; a += 0.1) { const u = 1 - 0.13 * Math.abs(a); bow.push(new THREE.Vector3(Math.sign(a) * (halfDeck(u) + 0.35), 1.2, zOf(u) - 0.35)); }
    const bf = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(bow), 40, 0.7, 12, false), rubber); bf.castShadow = true; body.add(bf); }
  { const st = []; for (let a = -1; a <= 1.001; a += 0.1) st.push(new THREE.Vector3(a * B / 2 * 0.78, 1.4, L / 2 + 0.35 - Math.abs(a) * 0.6));
    const sf = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(st), 30, 0.5, 10, false), rubber); body.add(sf); }
  // caseta principal (blanca), cubierta superior con baranda, puente elevado con ventanas corridas y visera
  const yD = deckY(4.4);                                                  // cubierta principal en la caseta (su punto más bajo)
  white.box(-3.9, yD, -5.6, 3.9, yD + 2.7, 4.4);                         // caseta (acomodación y cámara de máquinas)
  white.box(-4.3, yD + 2.7, -6.0, 4.3, yD + 2.9, 4.8);                   // cubierta superior (con alero)
  white.box(-3.2, yD + 2.9, -4.6, 3.2, yD + 5.5, -0.8);                  // puente de gobierno
  white.box(-3.6, yD + 5.5, -5.1, 3.6, yD + 5.7, -0.4);                  // techo del puente con visera
  for (const [x0, x1, z0, z1] of [[-3.22, 3.22, -4.62, -4.58], [-3.22, -3.18, -4.4, -1.0], [3.18, 3.22, -4.4, -1.0], [-3.0, 3.0, -0.82, -0.78]]) glass.box(x0, yD + 3.8, z0, x1, yD + 5.2, z1);
  for (let x = -2.4; x <= 2.41; x += 1.6) white.box(x - 0.06, yD + 3.8, -4.66, x + 0.06, yD + 5.2, -4.6);   // parteluces del frente
  for (const x of [-3.95, 3.95]) for (let z = -4.6; z < 3.8; z += 2.2) glass.box(x - 0.02, yD + 1.3, z, x + 0.02, yD + 2.1, z + 0.9);   // ventanas de la caseta
  dark.box(-0.7, yD, 4.38, 0.7, yD + 2.1, 4.42);                         // puerta de popa
  // chimeneas gemelas a popa del puente (blancas con remate negro)
  for (const x of [-2.2, 2.2]) { white.box(x - 0.7, yD + 2.9, 1.2, x + 0.7, yD + 5.2, 3.0); dark.box(x - 0.72, yD + 5.2, 1.18, x + 0.72, yD + 5.6, 3.02); }
  // barandas: cubierta superior (perímetro) y techo del puente
  const railRect = (x0, x1, z0, z1, y, h = 1.0, step = 1.2) => {
    for (const [ax, az, bx, bz] of [[x0, z0, x1, z0], [x1, z0, x1, z1], [x1, z1, x0, z1], [x0, z1, x0, z0]]) {
      const len = Math.hypot(bx - ax, bz - az), n = Math.max(1, Math.round(len / step));
      for (let i = 0; i <= n; i++) { const x = ax + (bx - ax) * i / n, z = az + (bz - az) * i / n; rail.box(x - 0.03, y, z - 0.03, x + 0.03, y + h, z + 0.03); }
      rail.box(Math.min(ax, bx) - 0.03, y + h - 0.05, Math.min(az, bz) - 0.03, Math.max(ax, bx) + 0.03, y + h, Math.max(az, bz) + 0.03);
      rail.box(Math.min(ax, bx) - 0.02, y + h / 2, Math.min(az, bz) - 0.02, Math.max(ax, bx) + 0.02, y + h / 2 + 0.04, Math.max(az, bz) + 0.02);
    }
  };
  railRect(-4.2, 4.2, -5.9, 4.7, yD + 2.9); railRect(-3.5, 3.5, -5.0, -0.5, yD + 5.7, 0.9);
  // escaleras exteriores (babor y estribor) de la cubierta principal a la superior
  for (const s of [-1, 1]) for (let k = 0; k < 9; k++) rail.box(s * 4.0 - 0.35, yD + 0.3 * k, 3.4 - k * 0.28, s * 4.0 + 0.35, yD + 0.3 * k + 0.05, 3.15 - k * 0.28);
  // mástil con radar, antenas y luces de navegación
  rail.box(-0.12, yD + 5.7, -2.9, 0.12, yD + 10.8, -2.6); rail.box(-1.6, yD + 8.6, -2.85, 1.6, yD + 8.75, -2.65);   // palo y cruceta
  const radar = new THREE.Mesh(new THREE.BoxGeometry(3.6, 0.22, 0.4), materials.black); radar.position.set(0, yD + 6.3, -2.2); body.add(radar);
  for (const x of [-1.4, 1.2]) rail.box(x - 0.02, yD + 8.75, -2.78, x + 0.02, yD + 11.6, -2.74);                   // antenas de látigo
  const dome = new THREE.Mesh(new THREE.SphereGeometry(0.35, 12, 8), materials.white); dome.position.set(1.8, yD + 6.0, -1.2); body.add(dome);
  const lamp = (c, x, y, z, r = 0.12) => { const m = new THREE.Mesh(new THREE.SphereGeometry(r, 8, 6), new THREE.MeshStandardMaterial({ color: c, emissive: c, emissiveIntensity: 1.6 })); m.position.set(x, y, z); body.add(m); };
  lamp(0xffffff, 0, yD + 10.9, -2.75); lamp(0xffffff, 0, yD + 9.6, -2.75); lamp(0xd02020, -3.65, yD + 5.0, -3.2); lamp(0x20c050, 3.65, yD + 5.0, -3.2); lamp(0xffd27a, 0, yD + 5.9, -4.9, 0.18);
  // equipos de cubierta: chigre de proa, bitas, gancho de remolque y aros salvavidas
  { const y = deckY(-9.4); red.box(-1.6, y, -11.5, 1.6, y + 1.3 + (deckY(-11.5) - y), -9.4); grey.box(-1.1, y + 0.3, -11.9, 1.1, y + 1.2 + (deckY(-11.9) - y), -9.0); }
  for (const x of [-0.9, 0.9]) { const y = deckY(-13.1); grey.box(x - 0.25, y, -13.6, x + 0.25, deckY(-13.6) + 1.0, -13.1); }                         // bitas de proa (staple)
  for (const x of [-3.6, 3.6]) grey.box(x - 0.3, deckY(11.8), 11.2, x + 0.3, deckY(11.2) + 0.9, 11.8);
  red.box(-1.2, deckY(9.6), 8.0, 1.2, deckY(8.0) + 1.2, 9.6);                                                                  // chigre de popa
  for (const [x, z] of [[-4.0, -2.8], [4.0, -2.8], [-4.0, 2.2], [4.0, 2.2]]) {
    const ring = new THREE.Mesh(new THREE.TorusGeometry(0.36, 0.09, 8, 18), new THREE.MeshStandardMaterial({ color: 0xe8571c, roughness: 0.6 }));
    ring.position.set(x + Math.sign(x) * 0.06, yD + 1.7, z); ring.rotation.y = Math.PI / 2; body.add(ring);
  }
  const add = (b, m, cast = true) => { if (!b.pos.length) return; const me = new THREE.Mesh(b.build(), m); me.castShadow = cast; me.receiveShadow = true; body.add(me); };
  add(white, materials.white); add(dark, materials.black); add(glass, materials.glass); add(rail, materials.whiteMetal);
  add(red, new THREE.MeshStandardMaterial({ color: 0xa52a20, roughness: 0.55, metalness: 0.2 })); add(grey, new THREE.MeshStandardMaterial({ color: 0x5c6166, roughness: 0.5, metalness: 0.5 }));
  add(deck, new THREE.MeshStandardMaterial({ color: 0x6a4a3a, roughness: 0.85 }), false);
  // nombre ficticio a ambos lados de la proa
  const nm = new THREE.MeshBasicMaterial({ map: textTexture([name], { w: 512, h: 64, color: '#f2f2ee', font: 'bold 44px Arial', key: 'tug:' + name }), transparent: true });
  for (const s of [-1, 1]) { const p = new THREE.Mesh(new THREE.PlaneGeometry(5.4, 0.7), nm); const u = 0.72; p.position.set(s * (halfDeck(u) * 0.97 + 0.02), sheer(u) - 1.2, zOf(u)); p.rotation.y = s * (Math.PI / 2 + 0.25); body.add(p); }
  // estela (popa) y bigote de proa: planos de espuma sobre el agua cuya opacidad depende de la velocidad
  const wakeMat = new THREE.MeshBasicMaterial({ map: foam(), transparent: true, opacity: 0, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 });
  const wake = new THREE.Mesh(new THREE.PlaneGeometry(10, 34), wakeMat); wake.rotation.x = -Math.PI / 2; wake.position.set(0, WL + 0.06, L / 2 + 16); g.add(wake);
  const bowW = new THREE.Mesh(new THREE.PlaneGeometry(B + 4, 6), wakeMat.clone()); bowW.rotation.x = -Math.PI / 2; bowW.rotation.z = Math.PI; bowW.position.set(0, WL + 0.07, -L / 2 + 1.5); g.add(bowW);
  const info = { title: `Remolcador «${name}»`, text: 'Remolcador genérico de unos 32 m (nombre ficticio). En las esclusas neopanamax (Cocolí y Agua Clara) los buques entran asistidos por remolcadores, uno a proa y otro a popa; no se usan locomotoras.' };
  g.traverse(o => { o.userData.info = info; });
  g.userData.kind = 'remolcador';
  // animación: balanceo y cabeceo suaves, asiento según la velocidad y estela
  const ph = Math.random() * 10;
  g.userData.animate = (time, speed) => {
    const v = Math.min(1, Math.abs(speed) / 4);
    body.rotation.z = 0.012 * Math.sin(time * 0.9 + ph) + 0.006 * Math.sin(time * 2.1 + ph);
    body.rotation.x = 0.008 * Math.sin(time * 0.7 + ph * 1.3) - 0.02 * v;            // la proa sube con la marcha
    body.position.y = 0.06 * Math.sin(time * 1.1 + ph);
    wakeMat.opacity = 0.75 * v; bowW.material.opacity = 0.6 * v;
    wake.visible = bowW.visible = v > 0.02;
  };
  g.userData.dims = { L, B };
  return g;
}
