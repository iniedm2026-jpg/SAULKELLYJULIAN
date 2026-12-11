/* Crucero, locomotoras de remolque («mulas»), vías con cremallera y cables.
   - Crucero (fotos IMG-0070 a 0078 y videos WA0073/WA0075): eslora 285 m, manga 32,2 m, calado 7,8 m (proporciones
     de un crucero Panamax; dimensiones aproximadas). Casco azul marino muy oscuro, franja blanca con botes salvavidas
     naranja, superestructura blanca con unas diez cubiertas de balcones, puente con alerones, chimenea y radomos a popa.
     No reproduce rótulos ni nombres.
   - Locomotoras (fotos IMG-0037, 0042, 0043, 0058 y video WA0040): acero inoxidable, cabina alta desplazada hacia un
     extremo con visera y equipo de aire en el techo, capó largo con rejillas, capó corto, barandas en los extremos,
     escaleras en las esquinas, defensas amarillas redondas y bastidor gris.
   - Vías (fotos IMG-0054, 0057, 0061, 0068): vía de remolque con cremallera central junto a cada paramento y vía de
     retorno en los muros laterales; siguen el coronamiento, incluida la rampa aguas abajo de las compuertas inferiores.
   El crucero y las locomotoras se mueven según el estado de PM.op (velocidad del crucero en nudos). */
(function () {
  'use strict';
  const PM = window.PM;
  const CR = (PM.crucero = { listo: false });
  let T, S, F, G, c, P;
  const mats = {};
  const LB = 285, BB = 30.4, CALADO = 7.8;
  CR.dim = { eslora: LB, manga: BB, calado: CALADO };

  function caja(lista, x0, x1, y0, y1, z0, z1) { const g = new T.BoxGeometry(x1 - x0, y1 - y0, z1 - z0); g.translate((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2); lista.push(g); return g; }
  function tubo(lista, a, b, r, seg = 8) { const A = new T.Vector3(...a), B = new T.Vector3(...b), d = B.clone().sub(A), L = d.length(); if (L < 1e-4) return; const g = new T.CylinderGeometry(r, r, L, seg, 1); g.applyQuaternion(new T.Quaternion().setFromUnitVectors(new T.Vector3(0, 1, 0), d.clone().normalize())); g.translate((A.x + B.x) / 2, (A.y + B.y) / 2, (A.z + B.z) / 2); lista.push(g); }
  function unir(lista) {
    let n = 0; const norm = lista.map(g => { const x = g.index ? g.toNonIndexed() : g; for (const k of Object.keys(x.attributes)) if (!['position', 'normal', 'uv'].includes(k)) x.deleteAttribute(k); if (!x.attributes.uv) x.setAttribute('uv', new T.BufferAttribute(new Float32Array(x.attributes.position.count * 2), 2)); if (!x.attributes.normal) x.computeVertexNormals(); n += x.attributes.position.count; return x; });
    const pos = new Float32Array(n * 3), nor = new Float32Array(n * 3), uv = new Float32Array(n * 2); let o = 0;
    for (const g of norm) { pos.set(g.attributes.position.array, o * 3); nor.set(g.attributes.normal.array, o * 3); uv.set(g.attributes.uv.array, o * 2); o += g.attributes.position.count; }
    const out = new T.BufferGeometry(); out.setAttribute('position', new T.BufferAttribute(pos, 3)); out.setAttribute('normal', new T.BufferAttribute(nor, 3)); out.setAttribute('uv', new T.BufferAttribute(uv, 2)); out.computeBoundingSphere(); out.computeBoundingBox(); return out;
  }
  function malla(geo, mat, padre, nombre) { const m = new T.Mesh(geo, mat); m.name = nombre || ''; m.castShadow = true; m.receiveShadow = true; m.userData.noCollide = true; m.raycast = () => {}; padre.add(m); return m; }

  function materiales() {
    const std = o => new T.MeshStandardMaterial(Object.assign({ roughness: 0.6, metalness: 0.1 }, o));
    Object.assign(mats, {
      casco: std({ color: '#dce0df', roughness: 0.45, metalness: 0.25 }),
      obraViva: std({ color: '#7e2a24', roughness: 0.7 }),
      blanco: std({ color: '#f3f3ef', roughness: 0.55 }),
      vidrio: std({ color: '#1d2a36', roughness: 0.15, metalness: 0.5 }),
      vidrioClaro: std({ color: '#5f7686', roughness: 0.1, metalness: 0.6 }),
      naranja: std({ color: '#e8681f', roughness: 0.5 }),
      azul: std({ color: '#244c77', roughness:.45 }),
      gris: std({ color: '#8d9398', roughness: 0.5, metalness: 0.5 }),
      negro: std({ color: '#1e2124', roughness: 0.6, metalness: 0.4 }),
      inox: std({ color: '#b9bec0', roughness: 0.3, metalness: 0.9 }),
      bastidor: std({ color: '#7d8389', roughness: 0.55, metalness: 0.5 }),
      amarillo: std({ color: '#e7b419', roughness: 0.45, metalness: 0.15 }),
      riel: std({ color: '#7b7d80', roughness: 0.35, metalness: 0.85 }),
      cremallera: std({ color: '#2c2d2f', roughness: 0.6, metalness: 0.7 }),
      canal: std({ color: '#3a3c3e', roughness: 0.8, metalness: 0.3 }),
      cable: std({ color: '#d8d2bf', roughness: 0.8, metalness: 0.1 }),
      rojo: new T.MeshBasicMaterial({ color: '#d1271c' }), verde: new T.MeshBasicMaterial({ color: '#2fb35a' }),
    });
  }

  // ------------------------------------------------------------------ crucero (marco del barco: +X proa, Y desde la flotación)
  function planta(L, B, recorteProa, recortePopa, cono) {
    const s = new T.Shape(), h = B / 2, popa = -L / 2 + recortePopa, proa = L / 2 - recorteProa;
    s.moveTo(popa + 2, -h); s.lineTo(proa - cono, -h); s.bezierCurveTo(proa - cono * 0.35, -h, proa - 1, -h * 0.3, proa, 0); s.bezierCurveTo(proa - 1, h * 0.3, proa - cono * 0.35, h, proa - cono, h);
    s.lineTo(popa + 2, h); s.quadraticCurveTo(popa, h, popa, h - 2); s.lineTo(popa, -h + 2); s.quadraticCurveTo(popa, -h, popa + 2, -h);
    return s;
  }
  function extruir(shape, y0, y1, seg = 12) { const g = new T.ExtrudeGeometry(shape, { depth: y1 - y0, bevelEnabled: false, curveSegments: seg }); g.rotateX(-Math.PI / 2); g.translate(0, y0, 0); return g; }
  function construirCrucero() {
    const grupoBarco = (CR.grupoBarco = new T.Group()); grupoBarco.name = 'PM_CRUCERO'; G.add(grupoBarco);
    const b = (CR.crucero = new T.Group()); b.name = 'PM_CRUCERO_CUERPO'; grupoBarco.add(b);
    const L = { casco: [], obraViva: [], blanco: [], vidrio: [], vidrioClaro: [], naranja: [], gris: [], negro: [], azul: [], amarillo: [] };
    const cascoS = planta(LB, BB, 0, 0, 62);
    L.obraViva.push(extruir(cascoS, -CALADO, -0.3));
    L.casco.push(extruir(cascoS, -0.3, 12.2));                                         // casco azul marino hasta la cubierta de paseo
    // franja blanca de la cubierta de botes (con los botes naranja bajo el voladizo)
    const franja = planta(LB - 18, BB - 1.2, 40, 6, 40);
    L.blanco.push(extruir(franja, 12.2, 13.0)); L.blanco.push(extruir(planta(LB - 18, BB + 0.8, 40, 6, 40), 16.6, 17.3));
    L.gris.push(extruir(planta(LB - 30, BB - 3.2, 46, 10, 40), 13.0, 16.6));
    for (const zs of [-1, 1]) for (let k = 0; k < 11; k++) { const x = -88 + k * 15.5; caja(L.naranja, x - 5, x + 5, 13.5, 16.0, zs * (BB / 2 - 1.6) - 1.2, zs * (BB / 2 - 1.6) + 1.2); }
    // cubiertas de camarotes con balcones (franjas de vidrio oscuro y forjados blancos)
    const nCub = 7, h0 = 17.3, hc = 2.85;
    for (let d = 0; d < nCub; d++) {
      const y = h0 + d * hc, recProa = 42 + d * 2.2, recPopa = 4 + d * 3.4;
      L.vidrio.push(extruir(planta(LB, BB - 1.4, recProa + 1, recPopa + 1, 30), y, y + hc - 0.55));
      L.blanco.push(extruir(planta(LB, BB, recProa, recPopa, 30), y + hc - 0.55, y + hc));
    }
    // separadores de balcones (aletas verticales) a ambos costados
    const yb0 = h0, yb1 = h0 + nCub * hc;
    for (const zs of [-1, 1]) for (let x = -LB / 2 + 8; x < LB / 2 - 50; x += 3.1) caja(L.blanco, x - 0.06, x + 0.06, yb0, yb1, zs * BB / 2 - 0.05, zs * BB / 2 + 0.05);
    // puente de mando con alerones y mirador acristalado en lo alto, chimenea y radomos a popa, mástil de proa
    const yTop = h0 + nCub * hc;
    caja(L.blanco, 60, 92, yTop - 5.6, yTop - 2.8, -16.0, 16.0);
    caja(L.vidrioClaro, 91.5, 92.2, yTop - 5.2, yTop - 3.2, -BB / 2 + 1, BB / 2 - 1);
    L.blanco.push(extruir(planta(70, BB - 6, 6, 4, 18), yTop, yTop + 3.4)); L.vidrioClaro.push(extruir(planta(70, BB - 6.6, 6.5, 4.5, 18), yTop + 0.4, yTop + 3.0));
    for (const g of L.blanco.slice(-1)) g.translate(50, 0, 0); for (const g of L.vidrioClaro.slice(-1)) g.translate(50, 0, 0);
    caja(L.blanco, -96, -60, yTop, yTop + 3, -BB / 2 + 3, BB / 2 - 3);
    const chim = new T.CylinderGeometry(4.5, 4.5, 12, 24); chim.scale(1.35, 1, 1); chim.translate(-55, yTop + 9, 0); L.amarillo.push(chim);
    caja(L.negro, -61.2, -48.8, yTop + 14.5, yTop + 15.7, -4.5, 4.5);
    for (const zs of [-1, 1]) { const r = new T.SphereGeometry(2.4, 16, 12); r.translate(-74, yTop + 6.2, zs * 5); L.blanco.push(r); tubo(L.gris, [-74, yTop + 3, zs * 5], [-74, yTop + 4.4, zs * 5], 0.5); }
    tubo(L.gris, [128, 12.2, 0], [128, 26, 0], 0.35); tubo(L.gris, [40, yTop + 3.4, 0], [40, yTop + 14, 0], 0.3);
    caja(L.blanco, 92, 135, 12.2, 13.0, -BB / 2 + 5, BB / 2 - 5);                       // castillo de proa
    for (const side of [-1,1]) {
      for (let y=3; y<=10; y+=2.3) for(let x=-125;x<95;x+=4.2) caja(L.vidrio,x-.55,x+.55,y-.22,y+.22,side*(BB/2-.08)-.025,side*(BB/2-.08)+.025);
      caja(L.azul,-128,92,17.2,17.8,side*(BB/2+.02)-.04,side*(BB/2+.02)+.04);
      for(let x=-85;x<80;x+=15.5){const boat=new T.SphereGeometry(1,12,8);boat.scale(5.1,1.25,1.4);boat.translate(x,14.8,side*(BB/2-.65));L.naranja.push(boat);}
      for(let j=0;j<3;j++) caja(L.blanco,-139+j*2,-112,18+j*3,18.4+j*3,side>0?0:-BB/2+1,side>0?BB/2-1:0);
    }
    // bitas / guías para los cables de las locomotoras (proa y popa, ambos costados)
    CR.guias = { proa: [[LB / 2 - 26, 7.2, -BB / 2], [LB / 2 - 26, 7.2, BB / 2]], popa: [[-LB / 2 + 14, 7.2, -BB / 2], [-LB / 2 + 14, 7.2, BB / 2]] };
    for (const [k, l] of Object.entries(L)) if (l.length) malla(unir(l), mats[k], b, 'PM_CRUCERO_' + k);
  }

  function construirContenedores() {
    const b=CR.contenedor=new T.Group();b.name='PM_PORTACONTENEDORES';CR.grupoBarco.add(b);
    const blue=new T.MeshStandardMaterial({color:'#174d7b',roughness:.55,metalness:.25});
    const red=new T.MeshStandardMaterial({color:'#86322e',roughness:.75});
    const deck=new T.MeshStandardMaterial({color:'#65696b',roughness:.8});
    const hull=planta(LB,32.0,0,0,45);
    malla(extruir(hull,-7.8,-.6),red,b,'PM_CARGA_OBRA_VIVA');
    malla(extruir(hull,-.6,10),blue,b,'PM_CARGA_CASCO');
    malla(extruir(planta(LB-2,31.5,0,0,43),10,10.3),deck,b,'PM_CARGA_CUBIERTA');
    const L={blanco:[],vidrio:[],gris:[],negro:[],amarillo:[]};
    for(let d=0;d<5;d++){
      const y=10.3+d*2.8; caja(L.blanco,-115,-87,y,y+2.8,-13.5,13.5);
      for(const side of [-1,1])for(let x=-112;x<-89;x+=4)caja(L.vidrio,x,x+2.5,y+1,y+2.1,side*13.52-.02,side*13.52+.02);
    }
    caja(L.blanco,-119,-83,24.3,25.2,-16,16);caja(L.vidrio,-86.9,-86.8,22,24,-12.5,12.5);
    caja(L.negro,-111,-101,25,32,-4,4);caja(L.amarillo,-111.1,-100.9,26,28,-4.1,4.1);
    tubo(L.gris,[-94,25.2,0],[-94,39,0],.22);tubo(L.gris,[-101,34,0],[-86,34,0],.09);
    for(const side of [-1,1]){tubo(L.blanco,[-137,11,side*12],[-119,11,side*14],.05);for(let x=-136;x<-120;x+=3)tubo(L.blanco,[x,10.2,side*13],[x,11.2,side*13],.04);}
    for(let x=100;x<130;x+=7)for(const z of [-5,5]){caja(L.gris,x,x+2,10.3,11,z-1,z+1);}
    for(const [k,arr] of Object.entries(L))if(arr.length)malla(unir(arr),mats[k],b,'PM_CARGA_'+k);
    const cv=document.createElement('canvas');cv.width=256;cv.height=128;const ctx=cv.getContext('2d');
    ctx.fillStyle='#b8b8b8';ctx.fillRect(0,0,256,128);for(let x=0;x<256;x+=8){ctx.fillStyle='#555';ctx.fillRect(x,3,2,122);ctx.fillStyle='#eee';ctx.fillRect(x+2,3,2,122);}
    const tex=new T.CanvasTexture(cv);tex.wrapS=tex.wrapT=T.RepeatWrapping;
    const containerMat=new T.MeshStandardMaterial({color:'white',bumpMap:tex,bumpScale:.07,roughness:.72,metalness:.15});
    const positions=[];for(let row=0;row<12;row++)for(let col=0;col<11;col++)for(let tier=0;tier<(row>9?3:4);tier++){
      // Castillos, pasillos y amuras quedan libres.
      const x=-75+row*13.0,z=(col-5)*2.48;if(x>82&&Math.abs(z)>10)continue;positions.push([x,11.65+tier*2.65,z]);
    }
    const inst=new T.InstancedMesh(new T.BoxGeometry(12.15,2.55,2.38),containerMat,positions.length);
    inst.name='PM_CONTENEDORES';inst.castShadow=true;inst.receiveShadow=true;inst.userData.noCollide=true;inst.raycast=()=>{};
    const colors=['#b9362d','#147c9f','#e9b324','#2e9b54','#d36b2a','#4b77c1','#e2d9bc'];const m=new T.Matrix4();
    positions.forEach((p,i)=>{m.makeTranslation(...p);inst.setMatrixAt(i,m);inst.setColorAt(i,new T.Color(colors[((i*2654435761)>>>0)%colors.length]));});
    b.add(inst);CR.contenedores=inst;
  }

  // ------------------------------------------------------------------ locomotora (marco: +X hacia la cabina, Y desde la cabeza del riel)
  function geoMula() {
    const L = { inox: [], bastidor: [], amarillo: [], negro: [], vidrio: [], rojo: [], verde: [] };
    const l = 16, w = 2.95, xc = 2.6;                                                   // cabina desplazada hacia +X
    caja(L.bastidor, -l / 2 + 0.6, l / 2 - 0.6, 0.55, 1.15, -w / 2 + 0.15, w / 2 - 0.15);  // bastidor
    for (const x of [-5.2, 5.2]) { caja(L.bastidor, x - 1.6, x + 1.6, 0.25, 0.75, -w / 2 + 0.3, w / 2 - 0.3); for (const dx of [-0.9, 0.9]) for (const z of [-0.75, 0.75]) { const r = new T.CylinderGeometry(0.42, 0.42, 0.14, 16); r.rotateX(Math.PI / 2); r.translate(x + dx, 0.42, z); L.negro.push(r); } }
    caja(L.inox, -l / 2 + 1.2, xc - 1.6, 1.15, 3.15, -w / 2 + 0.2, w / 2 - 0.2);           // capó largo
    for (let x = -l / 2 + 1.8; x < xc - 2.2; x += 1.0) for (const z of [-1, 1]) caja(L.negro, x - 0.32, x + 0.32, 2.45, 2.62, z * (w / 2 - 0.19) - 0.01, z * (w / 2 - 0.19) + 0.01);   // rejillas
    caja(L.inox, xc - 1.6, xc + 1.6, 1.15, 4.45, -w / 2 + 0.1, w / 2 - 0.1);               // cabina alta
    caja(L.inox, xc + 1.6, l / 2 - 1.2, 1.15, 2.85, -w / 2 + 0.2, w / 2 - 0.2);            // capó corto
    for (const z of [-1, 1]) { caja(L.vidrio, xc - 1.2, xc + 1.2, 3.25, 4.15, z * (w / 2 - 0.09) - 0.02, z * (w / 2 - 0.09) + 0.02); }
    caja(L.vidrio, xc + 1.59, xc + 1.62, 3.3, 4.1, -0.95, 0.95); caja(L.vidrio, xc - 1.62, xc - 1.59, 3.3, 4.1, -0.95, 0.95);
    caja(L.negro, xc + 1.6, xc + 2.3, 4.15, 4.22, -1.0, 1.0);                              // visera
    caja(L.inox, xc - 0.8, xc + 0.8, 4.45, 4.95, -0.75, 0.75);                             // equipo de aire en el techo
    for (const s of [-1, 1]) {                                                             // defensas amarillas y luces
      const xe = s > 0 ? l / 2 - 0.5 : -l / 2 + 0.5;
      for (const z of [-0.95, 0.95]) { const d = new T.CylinderGeometry(0.42, 0.42, 0.22, 18); d.rotateZ(Math.PI / 2); d.translate(xe + s * 0.45, 1.05, z); L.amarillo.push(d); tubo(L.bastidor, [xe, 1.05, z], [xe + s * 0.36, 1.05, z], 0.1, 8); }
      for (const z of [-0.55, 0.55]) caja(L.rojo, xe + s * 0.02, xe + s * 0.06, 2.45, 2.62, z - 0.08, z + 0.08);
      for (const z of [-w / 2 + 0.12, w / 2 - 0.12]) { tubo(L.inox, [s > 0 ? xc + 1.8 : -l / 2 + 1.4, (s > 0 ? 2.85 : 3.15) + 1.05, z], [xe - s * 0.2, (s > 0 ? 2.85 : 3.15) + 1.05, z], 0.03, 6); for (const x of [s > 0 ? l / 2 - 1.6 : -l / 2 + 1.6, s > 0 ? xc + 2.4 : -l / 2 + 3.2]) tubo(L.inox, [x, s > 0 ? 2.85 : 3.15, z], [x, (s > 0 ? 2.85 : 3.15) + 1.05, z], 0.03, 6); }
      for (const z of [-w / 2, w / 2]) for (let k = 0; k < 4; k++) caja(L.inox, xe - s * 0.25 - 0.25, xe - s * 0.25 + 0.25, 0.7 + k * 0.5, 0.74 + k * 0.5, z - 0.02, z + 0.02);
    }
    caja(L.verde, xc - 0.5, xc - 0.3, 4.95, 5.05, -0.1, 0.1);
    const tambor = new T.CylinderGeometry(0.55, 0.55, 2.0, 16); tambor.rotateX(Math.PI / 2); tambor.translate(-1.5, 1.6, 0); L.negro.push(tambor);
    const out = {}; for (const [k, l2] of Object.entries(L)) if (l2.length) out[k] = unir(l2);
    return out;
  }

  // ------------------------------------------------------------------ vías de remolque (con cremallera) y de retorno
  function construirVias() {
    const g = (CR.grupoVias = new T.Group()); g.name = 'PM_VIAS_REMOLQUE'; G.add(g);
    const L = { riel: [], cremallera: [], canal: [] };
    CR.vias = [
      { id: 'O-oeste', z: -c.hw - P.viaDist, lado: -1, via: 'O' },
      { id: 'O-isla', z: c.hw + P.viaDist, lado: 1, via: 'O' },
      { id: 'E-isla', z: c.iz1 - P.viaDist, lado: -1, via: 'E' },
      { id: 'E-este', z: c.z1E + P.viaDist, lado: 1, via: 'E' },
    ];
    const retorno = [-c.hw - 7.2, c.z1E + 7.2];
    const x0 = P.xMuroIni + 2, x1 = P.xMuroFin - 2, paso = 2;
    for (const z of [...CR.vias.map(v => v.z), ...retorno]) {
      const conCrem = !retorno.includes(z);
      for (let x = x0; x < x1; x += paso) {
        const xa = x, xb = Math.min(x1, x + paso), ya = PM.disp.yCorona(xa), yb = PM.disp.yCorona(xb);
        const seg = (lista, dz, ancho, alto, y0) => { const len = Math.hypot(xb - xa, yb - ya); const geo = new T.BoxGeometry(len, alto, ancho); geo.rotateZ(Math.atan2(yb - ya, xb - xa)); geo.translate((xa + xb) / 2, (ya + yb) / 2 + y0 + alto / 2, z + dz); lista.push(geo); };
        for (const dz of [-0.75, 0.75]) seg(L.riel, dz, 0.08, 0.16, -0.02);
        if (conCrem) { seg(L.cremallera, 0, 0.16, 0.13, -0.02); seg(L.canal, 0.38, 0.22, 0.02, 0); }
      }
    }
    for (const [k, l] of Object.entries(L)) malla(unir(l), mats[k], g, 'PM_VIAS_' + k).castShadow = false;
  }

  // ------------------------------------------------------------------ locomotoras instanciadas
  function construirMulas() {
    const g = (CR.grupoMulas = new T.Group()); g.name = 'PM_LOCOMOTORAS'; G.add(g);
    const geo = geoMula();
    CR.mulas = [];
    for (const v of CR.vias) for (const rol of ['proa', 'popa']) CR.mulas.push({ via: v, rol, x: 0, enganchada: false });
    CR.inst = {};
    for (const [k, gg] of Object.entries(geo)) { const m = new T.InstancedMesh(gg, mats[k], CR.mulas.length); m.instanceMatrix.setUsage(T.DynamicDrawUsage); m.castShadow = true; m.receiveShadow = true; m.frustumCulled = false; m.userData.noCollide = true; m.raycast = () => {}; m.name = 'PM_MULAS_' + k; g.add(m); CR.inst[k] = m; }
    // cables: dos tramos por locomotora (torno → rodillo del borde del muro → guía del crucero)
    const cil = new T.CylinderGeometry(0.035, 0.035, 1, 5, 1); cil.translate(0, 0.5, 0);
    CR.cables = new T.InstancedMesh(cil, mats.cable, 16); CR.cables.instanceMatrix.setUsage(T.DynamicDrawUsage); CR.cables.frustumCulled = false; CR.cables.userData.noCollide = true; CR.cables.raycast = () => {}; CR.cables.name = 'PM_CABLES'; g.add(CR.cables);
  }
  // posición sobre la vía: los dos bogies siguen el perfil (sin flotar ni hundirse); +X local hacia la cabina
  function matrizMula(x, z, haciaMas, out) {
    const yf = PM.disp.yCorona(x + 5.2) + 0.14, yb = PM.disp.yCorona(x - 5.2) + 0.14;
    const y = (yf + yb) / 2, pitch = Math.atan2(yf - yb, 10.4);
    out.makeRotationY(haciaMas ? 0 : Math.PI).premultiply(new T.Matrix4().makeRotationZ(pitch)).setPosition(x, y, z);
    return out;
  }
  CR.yMula = x => (PM.disp.yCorona(x + 5.2) + PM.disp.yCorona(x - 5.2)) / 2 + 0.14;

  // ------------------------------------------------------------------ movimiento coordinado con el crucero
  // En cada vía de la vía oeste trabajan dos locomotoras: la de proa (por delante de la proa) y la de popa (detrás de la
  // popa). Esperan en el extremo de entrada, se enganchan al llegar el crucero y sueltan el cable al final del muro.
  function rango(m, dir) {
    const xMin = P.xMuroIni + 9, xMax = P.xMuroFin - 9, sep = 20;
    const lider = m.rol === 'proa';
    if (dir < 0) return lider ? [xMin, xMax - sep] : [xMin + sep, xMax];
    return lider ? [xMin + sep, xMax] : [xMin, xMax - sep];
  }
  function objetivoMula(m, B) { const proa = B.x + B.dir * LB / 2, popa = B.x - B.dir * LB / 2; return m.rol === 'proa' ? proa + B.dir * 22 : popa - B.dir * 18; }
  CR.colocarEnEspera = function () {
    CR.mulas.forEach(m => { const B = PM.op.barcos[m.via.via]; if (m.rol === 'estacionada') return; const [a, b] = rango(m, B.dir); m.x = B.dir < 0 ? b : a; m.enganchada = false; });
  };
  function actualizar(dt) {
    const O = PM.op; if (!O.listo) return;
    for(const via of ['O','E']) {
      const B=O.barcos[via], model=CR.modelos[via];
      model.position.set(B.x,O.nivelEn(via,B.x),c.vias[via].centro);
      model.rotation.set(0,B.dir<0?Math.PI:0,0);model.updateMatrix();
    }
    CR.barco=CR.modelos[O.viaActiva];
    const m4 = new T.Matrix4(), q = new T.Matrix4();
    let ic = 0;
    CR.mulas.forEach((m, i) => {
      const B=O.barcos[m.via.via],dir=B.dir,model=CR.modelos[m.via.via];
      if (m.rol !== 'estacionada' && !O.pausado) {
        const [a, b] = rango(m, dir), obj = objetivoMula(m, B), objC = PM.clamp(obj, a, b);
        const enRango = obj >= a - 0.5 && obj <= b + 0.5;
        if (enRango && B.visible) m.x = objC;
        else { const v = Math.max(1.5, Math.abs(B.v) + 0.5) * O.mult * dt; m.x = Math.abs(objC - m.x) <= v ? objC : m.x + Math.sign(objC - m.x) * v; }
        m.enganchada = enRango && B.visible && Math.abs(m.x - obj) < 0.6;
      }
      const haciaMas = m.rol === 'estacionada' ? true : (dir < 0 ? m.rol === 'popa' : m.rol === 'proa');
      matrizMula(m.x, m.via.z, haciaMas, m4);
      for (const k of Object.keys(CR.inst)) CR.inst[k].setMatrixAt(i, m4);
      // cable: torno de la locomotora → rodillo en el borde del muro → guía del crucero
      if (m.rol !== 'estacionada') {
        const lado = m.via.lado < 0 ? 0 : 1;
        const gl = CR.guias[m.rol][dir < 0 ? 1 - lado : lado];
        const pG = new T.Vector3(...gl).applyMatrix4(model.matrix);
        const pT = new T.Vector3(m.x, CR.yMula(m.x) + 1.6, m.via.z - m.via.lado * 0.9);
        const zBorde = c.vias[m.via.via].zF[lado], xr = (m.x + pG.x) / 2;
        const pR = new T.Vector3(xr, PM.disp.yCorona(xr) + 0.12, zBorde);
        const tramos = m.enganchada ? [[pT, pR], [pR, pG]] : [[pT, pT], [pT, pT]];
        for (const [p0, p1] of tramos) {
          const d = p1.clone().sub(p0), L = d.length();
          if (L < 1e-3) q.makeScale(0, 0, 0); else q.compose(p0, new T.Quaternion().setFromUnitVectors(new T.Vector3(0, 1, 0), d.normalize()), new T.Vector3(1, L, 1));
          CR.cables.setMatrixAt(ic++, q);
        }
      }
    });
    for (const k of Object.keys(CR.inst)) CR.inst[k].instanceMatrix.needsUpdate = true;
    CR.cables.instanceMatrix.needsUpdate = true;
  }

  // ------------------------------------------------------------------ integración
  function construir() {
    T = PM.T(); S = PM.sim(); c = PM.disp.calcular(); P = PM.disp.P;
    F = S.lock.frame.clone();
    materiales();
    G = new T.Group(); G.name = 'PM_CRUCERO_Y_LOCOMOTORAS'; G.matrixAutoUpdate = false; G.matrix.copy(F); S.three.scene.add(G);
    CR.grupo = G;
    construirCrucero();
    construirContenedores();
    // Crucero en la vía oeste (espera en el extremo inferior); portacontenedores en la vía este (extremo superior).
    CR.modelos={O:CR.crucero,E:CR.contenedor};
    CR.barco=CR.crucero;
    construirVias();
    construirMulas();
    CR.colocarEnEspera();
    for(const model of Object.values(CR.modelos)) model.matrixAutoUpdate=false;
    CR.listo = true;
    PM.emit('cruceroListo');
  }
  PM.on('compuertasListas', () => { try { construir(); } catch (e) { console.error('[PM] crucero', e); } });
  PM.on('operacion', ev => { if (ev === 'inicial' && CR.listo) CR.colocarEnEspera(); });
  PM.alTick(dt => { if (CR.listo) actualizar(dt); });
})();
