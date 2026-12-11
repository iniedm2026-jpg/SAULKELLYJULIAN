// Coherencia física (5.8): pasamanos a ras de piso, escalera del CAD (descanso apoyado en el coronamiento, plataforma a
// la altura de la pasarela, carro del pie rodando por la base, recogida sin interpenetraciones con vóxeles de 1 cm,
// coronamiento macizo salvo la muesca de la arista), paso de todo lo que va sobre la hoja bajo el labio del nicho al abrirse, cilindros de las hojas con el muñón dentro del muro y el vástago en
// el ojo del CAD (sin choques en la apertura), fondo del nicho opaco, réplicas con el detalle completo, recorrido a pie
// con el mismo motor de colisiones de la aplicación (borde del muro, escalera por sus peldaños, costados de la pasarela)
// y visor del plano que termina de dibujar aunque se amplíe sin parar.
// Uso (desde fuente\):  node pruebas\fisica_e2e.mjs [url del HTML]
import path from 'node:path';
import { pathToFileURL } from 'node:url';
import { launch } from '../herramientas/cdp.mjs';

const url = process.argv[2] || pathToFileURL(path.resolve('..', 'PASAMANOS_PEDRO_MIGUEL.html')).href;
const res = []; const ok = (n, c, d = '') => { res.push({ n, c: !!c, d }); console.log(`${c ? 'OK  ' : 'FALLO'} ${n}${d ? ' · ' + d : ''}`); };

// utilidades que se cargan en la página: triángulos en coordenadas del mundo, vóxeles de superficie y comparación
const LIB = String.raw`
window.__sleep=ms=>new Promise(r=>setTimeout(r,ms));
window.__tris=function(obj){const T=__sim.THREE,out=[];obj.updateMatrixWorld(true);obj.traverse(m=>{if(!m.isMesh||!m.geometry||!m.geometry.attributes.position||!m.visible||m.isInstancedMesh)return;const g=m.geometry,P=g.attributes.position,I=g.index,M=m.matrixWorld,v=new T.Vector3();const get=i=>{v.fromBufferAttribute(P,i).applyMatrix4(M);return [v.x,v.y,v.z]};const n=I?I.count:P.count;for(let k=0;k<n;k+=3)out.push(get(I?I.getX(k):k),get(I?I.getX(k+1):k+1),get(I?I.getX(k+2):k+2))});return out};
window.__trisMalla=function(m){const T=__sim.THREE,out=[],P=m.geometry.attributes.position,I=m.geometry.index,v=new T.Vector3(),n=I?I.count:P.count;for(let k=0;k<n;k++){v.fromBufferAttribute(P,I?I.getX(k):k).applyMatrix4(m.matrixWorld);out.push([v.x,v.y,v.z])}return out};
window.__vox=function(tris,r,box){const S=new Set();const fuera=(A,B,C)=>box&&(Math.max(A[0],B[0],C[0])<box.min.x||Math.min(A[0],B[0],C[0])>box.max.x||Math.max(A[1],B[1],C[1])<box.min.y||Math.min(A[1],B[1],C[1])>box.max.y||Math.max(A[2],B[2],C[2])<box.min.z||Math.min(A[2],B[2],C[2])>box.max.z);
 const mid=(P,Q)=>[(P[0]+Q[0])/2,(P[1]+Q[1])/2,(P[2]+Q[2])/2];
 const tri=(A,B,C,d)=>{if(fuera(A,B,C))return;const e1=[B[0]-A[0],B[1]-A[1],B[2]-A[2]],e2=[C[0]-A[0],C[1]-A[1],C[2]-A[2]];const l1=Math.hypot(...e1),l2=Math.hypot(...e2),l3=Math.hypot(C[0]-B[0],C[1]-B[1],C[2]-B[2]);
  if(box&&Math.max(l1,l2,l3)>0.6&&d<40){const ab=mid(A,B),bc=mid(B,C),ca=mid(C,A);tri(A,ab,ca,d+1);tri(ab,B,bc,d+1);tri(ca,bc,C,d+1);tri(ab,bc,ca,d+1);return}
  const n1=Math.max(1,Math.ceil(l1/r*1.5)),n2=Math.max(1,Math.ceil(l2/r*1.5));
  for(let u=0;u<=n1;u++)for(let w=0;w<=n2;w++){const a=u/n1,b=w/n2;if(a+b>1)continue;const x=A[0]+a*e1[0]+b*e2[0],y=A[1]+a*e1[1]+b*e2[1],z=A[2]+a*e1[2]+b*e2[2];if(box&&(x<box.min.x||x>box.max.x||y<box.min.y||y>box.max.y||z<box.min.z||z>box.max.z))continue;S.add(Math.floor(x/r)+','+Math.floor(y/r)+','+Math.floor(z/r))}};
 for(let i=0;i<tris.length;i+=3)tri(tris[i],tris[i+1],tris[i+2],0);return S};
window.__cmp=function(A,B){let c=0;const [P,Q]=A.size<B.size?[A,B]:[B,A];for(const k of P)if(Q.has(k))c++;return c};
window.__walk=async function(start,dir,dist){const S=__sim,T=S.THREE,ph=S.physics,F=S.lock.frame;const d=new T.Vector3(...dir).transformDirection(F);d.y=0;d.normalize();
 const ch={pos:new T.Vector3(...start).applyMatrix4(F),vel:new T.Vector3(),onGround:false,crouch:false,grace:0};const listas=()=>[S.world.colliders||[],S.machine.meshes||[],(S.leafLOD&&S.leafLOD.meshes)||[]];
 let cands=ph.gather(ch.pos,listas(),3.2),tc=0;const dt=1/60,Fi=F.clone().invert(),traza=[];
 for(let i=0;i<Math.ceil(dist/1.45/dt)+60;i++){if(i%20==0)await __sleep(0);tc+=dt;if(tc>0.1){tc=0;cands=ph.gather(ch.pos,listas(),3.2)}for(let k=0;k<4;k++)ph.stepCharacter(ch,{dir:d,run:false,jump:false},dt/4,cands);if(i%10==0)traza.push(ch.pos.clone().applyMatrix4(Fi).toArray());if(ch.pos.y<-40)break}
 return {fin:ch.pos.clone().applyMatrix4(Fi).toArray(),suelo:ch.onGround,traza}};
0`;

// parejas de la escalera articuladas o encajadas (pasadores, ruedas sobre la base, tubos telescópicos, vástago en su
// camisa): se admite más contacto (el recuento en el pasador varía al girar el cubo dentro de su rodamiento)
const ARTIC = /^(columna\|fijo|columna\|tramo|carro\|fijo|carro\|tramo|fijo\|postePie|fijo\|plataforma|plataforma\|postePie|plataforma\|tramo|posteSup\|tramo|baranda\|posteSup|baranda\|guiaBaranda|guiaBaranda\|postePie|guiaBaranda\|guiaHorizontal|guiaHorizontal\|pasamano|pasamano\|postePie|cilindro\|vastago|cilindro\|fijo|columna\|vastago|barra\|columna|barra\|postePie|barra\|fijo|barra\|cilindro|columna\|sincronizadora|posteSup\|sincronizadora|guiaBaranda\|plataforma)$/;
const b = await launch({ width: 1600, height: 900 });
const errores = []; b.on(m => { if (m.method === 'Runtime.exceptionThrown') errores.push(m.params.exceptionDetails.exception?.description || m.params.exceptionDetails.text); });
// ejecuta un bloque asíncrono largo en la página y espera su resultado (sin el límite de una sola evaluación)
async function largo(codigo, maxS = 900) {
  await b.eval(`window.__r=undefined;(async()=>{try{window.__r=JSON.stringify(await (async()=>{${codigo}})())}catch(e){window.__r=JSON.stringify({error:String(e&&e.stack||e)})}})();0`);
  for (let t = 0; t < maxS; t += 2) { await b.sleep(2000); const r = await b.eval('window.__r===undefined?null:window.__r'); if (r !== null) return JSON.parse(r); }
  throw new Error('tiempo agotado');
}
try {
  await b.goto(url);
  await b.waitFor('window.PM && PM.modo && PM.modo.actual === "pasamanos" && PM.replicas && PM.replicas.listo && PM.compuertas && PM.compuertas.listo', 240000);
  await b.sleep(2500);
  await b.eval(LIB);
  await b.eval(`PM.tutorial && PM.tutorial.cerrarInvitacion && PM.tutorial.cerrarInvitacion(); 0`);

  // ---- 1. pasamanos a ras de piso
  const pas = await largo(`const S=__sim,T=S.THREE;PM.op.cmd.prepararInspeccion();S.cmd.stop();S.cmd.set(0);await __sleep(2500);
    const rail=S.machine.parts.find(p=>/TUBO INOX 4X2X20 BP1_MIR1:1/.test(p.userData.inventorName||''));const b0=new T.Box3().setFromObject(rail);
    S.cmd.set(1);await __sleep(2500);const b1=new T.Box3().setFromObject(rail);return {abajo:b0.max.y,arriba:b1.max.y,min:S.machine.mech&&S.machine.mech.K&&S.machine.mech.K.sim?S.machine.mech.K.sim.cylinder_extension_min:null}`);
  ok('Pasamanos abajo a ras de la rejilla (parte superior del tubo)', pas.abajo < 0.095, `tubo a ${pas.abajo.toFixed(3)} m (arriba ${pas.arriba.toFixed(2)} m)`);

  // ---- 2. escalera del CAD (ensamblaje de la escalera y su mecanismo): colocación, recorrido y recogida sin
  //         interpenetraciones nuevas (vóxeles de 1 cm, descontado lo que ya se toca con la escalera desplegada)
  const esc = await largo(`const S=__sim,T=S.THREE,D=PM.disp,E=D.escalera,R=0.01,C=PM.compuertas,c=D.calcular(),h=c.hojas.find(x=>x.id==='MG57');
    const ARTIC=${ARTIC};const k=PM.op.conj('O','G2');const poner=t=>{k.esc=1-t;k.escObj=1-t;D.ponerEscalera(E.alfa*t);E.parte.updateMatrixWorld(true)};
    const Wi=S.lock.frame.clone().multiply(E.H).invert(),v=new T.Vector3();
    const puntos=re=>E.puntosPieza(re,3).map(p=>{p.applyMatrix4(Wi);return [p.x,p.y,p.z]});
    poner(0);
    // descanso apoyado en el coronamiento (esquinas de amortiguador) y plataforma del pie a la altura de la pasarela
    const amort=puntos(/Esquina de amortiguador/),plat=puntos(/30A Plataforma/);
    const top=C.labios.MG57.y1;let yAm=9,yPl=-9;for(const p of amort)yAm=Math.min(yAm,p[1]);for(const p of plat)yPl=Math.max(yPl,p[1]);
    // carro del pie: el eje del balancín rueda por la base (altura constante) a lo largo de la recogida
    const carro=[];for(let i=0;i<=10;i++){poner(i/10);const q=puntos(/Eje de Balanc/);let cy=0,cw=0;for(const p of q){cy+=p[1];cw+=p[0]}carro.push([cw/q.length,cy/q.length])}
    // entorno cercano (hoja, pasarela, coronamiento, maquinaria) y grupos de la escalera
    const stair=new Set();E.grupos.forEach(g=>g.node.traverse(o=>stair.add(o)));
    const REG=new T.Box3();for(const t of [0,0.5,1]){poner(t);E.grupos.forEach(g=>REG.union(new T.Box3().setFromObject(g.node)))}REG.expandByScalar(0.3);
    const nombre=m=>{let s='';for(let o=m;o&&!s;o=o.parent)s=(o.userData&&o.userData.inventorName)||o.name;return s};
    const env=[];S.three.scene.traverse(m=>{if(!m.isMesh||stair.has(m)||m.isInstancedMesh||!m.geometry)return;for(let o=m;o;o=o.parent)if(o.visible===false)return;if(m.material&&m.material.visible===false)return;if(/AGUA|PASO_CAMINABLE|BORDES/.test(m.name))return;if(!new T.Box3().setFromObject(m).intersectsBox(REG))return;env.push(m)});
    const EV=[];for(const m of env){EV.push([m,__vox(__tris(m),R,REG)]);await __sleep(0)}
    const medir=()=>{const G=E.grupos.map(g=>[g.nd.tipo,__vox(__tris(g.node),R)]);const par={},ent={};
      for(let i=0;i<G.length;i++){for(let j=i+1;j<G.length;j++){const n=__cmp(G[i][1],G[j][1]);if(n){const kk=[G[i][0],G[j][0]].sort().join('|');par[kk]=(par[kk]||0)+n}}
        for(const [m,V] of EV){const n=__cmp(G[i][1],V);if(n>5){const kk=G[i][0]+'|'+nombre(m);ent[kk]=(ent[kk]||0)+n}}}return {par,ent}};
    // contactos documentados con piezas del modelo de la hoja que cruzan la zona de la escalera (angular de 2" de la
    // pasarela, traviesa 6 x 4 del pasamanos, forro de la hoja y contrapesos): se admiten con un margen de 120 vóxeles
    const CONOCIDOS=/aisc_l_2_x_2|tubo_6x4x20|Extra Skin|Contrapeso/,conocidos=new Set();
    poner(0);const des=medir();const tray=[];
    for(let i=1;i<=10;i++){poner(i/10);const m=medir();
      for(const [kk,n] of Object.entries(m.ent)){const b0=des.ent[kk]||0,lim=CONOCIDOS.test(kk)?120:40;if(n>b0+lim)tray.push(i/10+':'+kk+' '+n+'('+b0+')');else if(n>b0+40)conocidos.add(kk.split('|')[1])}
      for(const [kk,n] of Object.entries(m.par)){const b0=des.par[kk]||0;if(n>b0+(ARTIC.test(kk)?160:40))tray.push(i/10+':'+kk+' '+n+'('+b0+')')}
      await __sleep(0)}
    // coronamiento: macizo salvo la muesca de la arista; el apoyo del descanso queda sobre el macizo
    const n=h.nicho,zl0=Math.min(h.zF,h.zF+h.sig*n.prof),zl1=Math.max(h.zF,h.zF+h.sig*n.prof),ar=p=>{let a=0;for(let i=0;i<p.length;i++){const u=p[i],w=p[(i+1)%p.length];a+=u[0]*w[1]-w[0]*u[1]}return a/2};
    const muesca=(n.labioX-n.x0)*(zl1-zl0)-C.labios.MG57.piezas.reduce((t,p)=>t+ar(p),0);
    poner(0);const Fi=S.lock.frame.clone().invert();let apoyo=0,apoyoMacizo=0;const porAm={};
    for(const am of ['corto','largo']){porAm[am]=0;for(const p of E.puntosPieza(new RegExp('Esquina de amortiguador '+am),2)){p.applyMatrix4(Fi);if(p.y<top+0.06){apoyo++;if(C.dentroLabio('MG57',p.x,top-0.02,p.z)){apoyoMacizo++;porAm[am]++}}}}
    k.esc=1;k.escObj=1;D.ponerEscalera(0);
    return {piezas:E.piezas,ocurr:E.ocurrencias,tris:E.trisTotal,trisOrig:E.trisOrig,grupos:E.grupos.map(g=>g.nd.tipo),yAm,yPl,top,carro,tray,muesca,apoyo,apoyoMacizo,porAm,conocidos:[...conocidos],phi:E.alfa*180/Math.PI,cil:E.L_GUARDADA-E.Lcil0}`);
  ok('Escalera: ensamblaje completo del CAD (Ensamble de Escalera y Barra de Baranda)', esc.piezas === 125 && esc.ocurr === 303 && esc.tris === esc.trisOrig, `${esc.piezas} piezas, ${esc.ocurr} ocurrencias, ${esc.tris.toLocaleString('es')} triángulos, ${esc.grupos.length} grupos móviles`);
  ok('Escalera desplegada: el descanso se apoya en el coronamiento con sus esquinas de amortiguador', Math.abs(esc.yAm - (esc.top + 0.03)) < 0.015 && esc.porAm.corto > 0 && esc.porAm.largo > 0, `amortiguadores a ${esc.yAm.toFixed(3)} m (corona ${esc.top.toFixed(3)} m más el remate del borde); apoyan en el macizo ${esc.apoyoMacizo} de ${esc.apoyo} puntos (corto ${esc.porAm.corto}, largo ${esc.porAm.largo}); el resto sobresale de la cara del muro o queda sobre el borde de la muesca`);
  ok('Escalera desplegada: la plataforma del pie a la altura de la pasarela', esc.yPl > 0.06 && esc.yPl < 0.13, `plataforma a ${esc.yPl.toFixed(3)} m (pasarela a 0,105 m)`);
  ok('Escalera recogiéndose: el carro del pie rueda por la base (altura constante) hacia la plataforma', esc.carro.every(p => Math.abs(p[1] - esc.carro[0][1]) < 0.002) && esc.carro[10][0] - esc.carro[0][0] > 0.9, `recorre ${(esc.carro[10][0] - esc.carro[0][0]).toFixed(2)} m a ${esc.carro[0][1].toFixed(3)} m de altura`);
  ok('Escalera recogiéndose: sin interferencias nuevas con la hoja, la pasarela, el coronamiento ni entre sus piezas (10 posiciones)', esc.tray.length === 0, esc.tray.slice(0, 4).join('; ') || `columna ${esc.phi.toFixed(0)}°, cilindro +${(esc.cil * 1000).toFixed(0)} mm${esc.conocidos.length ? '; contactos documentados con ' + esc.conocidos.join(', ') : ''}`);
  ok('Coronamiento macizo: solo la muesca de la arista por la que baja el tramo', esc.muesca > 0.02 && esc.muesca < 0.2, `muesca de ${esc.muesca.toFixed(3)} m² dentro del labio`);

  // ---- 3. al abrir la hoja, todo lo que va sobre ella pasa bajo el labio del nicho
  const lab = await largo(`const S=__sim,T=S.THREE,D=PM.disp,E=D.escalera,C=PM.compuertas,c=D.calcular(),h=c.hojas.find(x=>x.id==='MG57');
    PM.op.cmd.prepararInspeccion();S.cmd.stop();S.cmd.set(0);await __sleep(2500);PM.op.conj('O','G2').esc=0;D.ponerEscalera(E.alfa);E.parte.updateMatrixWorld(true);S.machine.root.updateMatrixWorld(true);
    const L0i=S.lock.frame.clone().multiply(C.matrizHoja(h,0)).invert();const pts=[];const v=new T.Vector3();
    const tomar=o=>o.traverse(m=>{if(!m.isMesh||m.isInstancedMesh)return;const P=m.geometry.attributes.position,st=Math.max(1,Math.floor(P.count/300));for(let i=0;i<P.count;i+=st){v.fromBufferAttribute(P,i).applyMatrix4(m.matrixWorld).applyMatrix4(L0i);pts.push([v.x,v.y,v.z])}});
    E.grupos.forEach(g=>tomar(g.node));S.machine.parts.forEach(p=>{if(p.visible!==false)tomar(p)});
    let golpes=0,maxY=-9;for(const p of pts)maxY=Math.max(maxY,p[1]);
    for(let i=0;i<=20;i++){const e=C.matrizHoja(h,C.anguloHoja(h,i/20)).elements;for(const [x,y,z] of pts){const X=e[0]*x+e[4]*y+e[8]*z+e[12],Z=e[2]*x+e[6]*y+e[10]*z+e[14];if(C.dentroLabio(h.id,X,y,Z))golpes++}}
    D.ponerEscalera(0);return {golpes,maxY,yLabio:D.P.yLabio,n:pts.length}`);
  ok('Hoja abriéndose: escalera recogida, barandas y postes plegados y pasamanos bajo el labio del nicho', lab.golpes === 0, `${lab.n} puntos, máximo ${lab.maxY.toFixed(2)} m, labio a ${lab.yLabio} m`);

  // ---- 4. cilindros de las hojas: muñón dentro del muro, vástago en el ojo del CAD, sin choques; fondo del nicho opaco
  const cil = await largo(`const S=__sim,T=S.THREE,R=PM.replicas,C=PM.compuertas,D=PM.disp,c=D.calcular(),O=D.OJO,Fi=S.lock.frame.clone().invert();
    const out=R.actuadores.map((a,i)=>{const h=c.hojas[i];const A=new T.Vector3(...a.A);const B0=new T.Vector3(O.w,O.y,a.sE).applyMatrix4(C.matrizHoja(h,0)),B1=new T.Vector3(O.w,O.y,a.sE).applyMatrix4(C.matrizHoja(h,C.anguloHoja(h,1)));
      const zB=h.zF+h.sig*h.nicho.prof,d=B0.clone().sub(A).normalize(),cabeza=5.52-(zB-A.z)/d.z;return {h:a.hoja,carrera:A.distanceTo(B0)-A.distanceTo(B1),retraido:A.distanceTo(B1),dentro:h.sig*(A.z-h.cil.zBack),central:D.dxCilindro(h)!==D.CIL.dx,cabeza}});
    const idx=c.hojas.findIndex(h=>h.id==='MG57');const k=PM.op.conj('O','G2');PM.op.cmd.prepararInspeccion();S.cmd.stop();S.cmd.set(0);await __sleep(2500);
    // pasador del ojo del CAD (MG 57, hoja cerrada) frente al extremo del vástago
    k.a=0;k.objetivo=0;await __sleep(1200);let pin=null;S.machine.parts.find(p=>p.name==='ASM_rod_eye_001').traverse(o=>{if(o.isMesh&&/_6_001$/.test(o.name))pin=o});
    const pc=new T.Box3().setFromObject(pin).getCenter(new T.Vector3()).applyMatrix4(Fi);const Bv=new T.Vector3(...R.actuadores[idx].B);const ojo=Math.hypot(pc.x-Bv.x,pc.z-Bv.z);
    let choques=[];const nombre=m=>{let s='';for(let o=m;o&&!s;o=o.parent)s=(o.userData&&o.userData.inventorName)||o.name;return s};
    for(const a of [0,0.25,0.5,0.75,1]){k.esc=0;k.escObj=0;k.pas=0;k.pasObj=0;k.a=a;k.objetivo=a;k.mov=0;await __sleep(1200);PM.disp.ponerEscalera(PM.disp.escalera.alfa);S.three.scene.updateMatrixWorld(true);
      const piezas=['camisa','tapas','vastago','cuello','cardan'].map(n=>{const im=R.cil[n],M=new T.Matrix4();im.getMatrixAt(idx,M);const m=new T.Mesh(im.geometry);m.matrixWorld.copy(im.parent.matrixWorld).multiply(M);return [n,m]});
      const REG=new T.Box3();piezas.forEach(([n,m])=>{m.geometry.computeBoundingBox();REG.union(m.geometry.boundingBox.clone().applyMatrix4(m.matrixWorld))});REG.expandByScalar(.2);
      const V=piezas.map(([n,m])=>[n,__vox(__trisMalla(m),.01,REG)]);
      const env=[];S.three.scene.traverse(m=>{if(!m.isMesh||m.isInstancedMesh||!m.geometry)return;for(let o=m;o;o=o.parent)if(o.visible===false)return;if(m.material&&m.material.visible===false)return;if(/AGUA|SOPORTES_MU/.test(m.name))return;if(new T.Box3().setFromObject(m).intersectsBox(REG))env.push(m)});
      for(const m of env){const ojoCAD=/Ocurrencia 25:223/.test(nombre(m));const EV=__vox(__tris(m),.01,REG);for(const [n,C2] of V){if(ojoCAD&&(n==='vastago'||n==='cuello'))continue;const x=__cmp(C2,EV);if(x>5)choques.push(a+':'+n+'|'+nombre(m)+' '+x)}await __sleep(0)}}
    // fondo del nicho opaco (MG 57 en el muro oeste y MG 56 en la isla central): rayos desde el nicho hacia el muro
    const malla=[];S.three.scene.traverse(m=>{if(!m.isMesh||m.isInstancedMesh||!m.geometry)return;for(let o=m;o;o=o.parent)if(o.visible===false)return;if(m.material&&m.material.visible===false)return;if(/AGUA|PASO_CAMINABLE|BORDES/.test(m.name))return;malla.push(m)});
    const rc=new T.Raycaster(),F=S.lock.frame;const fondo={};
    for(const id of ['MG57','MG56']){const h=c.hojas.find(x=>x.id===id),n=h.nicho,cv=h.cil.cav;let pared=0,abert=0,pasa=0;
      for(let x=n.x0+0.5;x<n.x1-0.4;x+=0.9)for(let y=-2.2;y<=1.0;y+=0.4){const enAb=x>cv.x0&&x<cv.x1&&y>cv.y0&&y<cv.y1;const o=new T.Vector3(x,y,h.cil.zBack-h.sig*0.6).applyMatrix4(F),d=new T.Vector3(0,0,h.sig).transformDirection(F);rc.set(o,d);rc.far=enAb?8:1.2;const r=[];for(const m of malla){m.updateMatrixWorld();T.Mesh.prototype.raycast.call(m,rc,r)}
        if(r.length){if(enAb)abert++;else pared++}else pasa++}
      fondo[id]={pared,abert,pasa}}
    k.a=0;k.objetivo=0;k.esc=1;k.escObj=1;k.pas=1;k.pasObj=1;S.cmd.set(1);return {out,choques,ojo,fondo}`);
  ok('Cilindros: uno por hoja (24), muñón dentro del muro detrás del fondo del nicho', cil.out.length === 24 && cil.out.every(o => o.dentro > 4), `muñón a ${Math.min(...cil.out.map(o => o.dentro)).toFixed(2)} m detrás del fondo del nicho`);
  const ext = cil.out.filter(o => !o.central), cen = cil.out.filter(o => o.central);
  ok('Cilindros: carrera entre cerrada y abierta (iguales en los muros exteriores; en el muro central, separados a lo largo del muro)', ext.length === 12 && cen.length === 12 && ext.every(o => Math.abs(o.carrera - 5.21) < 0.03) && cen.every(o => Math.abs(o.carrera - 5.02) < 0.03 || Math.abs(o.carrera - 5.38) < 0.03), `exteriores ${ext[0].carrera.toFixed(2)} m; muro central ${[...new Set(cen.map(o => o.carrera.toFixed(2)))].join(' y ')} m`);
  ok('Cilindros: la camisa, con su cabeza, queda dentro del muro (solo sale el vástago)', cil.out.every(o => o.cabeza < 0), `cabeza a ${(-Math.max(...cil.out.map(o => o.cabeza))).toFixed(2)} m o más detrás del fondo del nicho (hoja cerrada)`);
  ok('Cilindros: el vástago termina en el ojo del CAD de la hoja', cil.ojo < 0.02, `desvío ${(cil.ojo * 100).toFixed(1)} cm respecto al pasador del ojo`);
  ok('Cilindros: sin choques en la apertura (MG 57)', cil.choques.length === 0, cil.choques.slice(0, 4).join('; ') || 'cerrada, 1/4, media, 3/4 y abierta');
  ok('Fondo del nicho opaco con la abertura del cilindro (muro oeste e isla central)', Object.values(cil.fondo).every(f => f.pasa === 0 && f.pared > 20 && f.abert > 0), JSON.stringify(cil.fondo));

  // ---- 5. réplicas con el detalle completo y la escalera del CAD
  const rep = await b.eval(`(()=>{const R=PM.replicas,E=PM.disp.escalera;const esc=new Set(R.batches.filter(x=>/^ESCC_/.test(x.body)).map(x=>x.body));let full=0;for(const m of __sim.machine.meshes){if(m.userData.pmStairCAD)continue;const set=__sim.lod.sets.get(__sim.lod.baseOf.get(m.geometry)||m.geometry),g=set?set.levels[0]:m.geometry;full+=(g.index?g.index.count:g.attributes.position.count)/3}
    return {tri:R.triangulos,full,escGrupos:esc.size,grupos:E.grupos.length}})()`);
  ok('Réplicas: mecanismo con el detalle completo de cerca (sin cajas de pocos triángulos)', rep.tri >= rep.full, `${Math.round(rep.tri / 1000)} k triángulos por réplica (CAD ${Math.round(rep.full / 1000)} k)`);
  ok('Réplicas: escalera del CAD por grupos con el mismo movimiento', rep.escGrupos === rep.grupos, `${rep.escGrupos}/${rep.grupos} grupos`);

  // ---- 6. recorrido a pie (motor de colisiones de la aplicación) en los dos modos
  for (const modo of ['esclusas', 'pasamanos']) {
    const w = await largo(`const S=__sim,T=S.THREE,C=PM.compuertas,c=PM.disp.calcular(),h=c.hojas.find(x=>x.id==='MG57');
      if('${modo}'==='esclusas')PM.modo.entrarEsclusas();else PM.modo.entrarPasamanos();await __sleep(3000);
      const L=C.matrizHoja(h,0),Li=L.clone().invert(),lf=(w,y,s)=>new T.Vector3(w,y,s).applyMatrix4(L).toArray(),ld=(w,s)=>{const v=new T.Vector3(w,0,s).applyMatrix4(L).sub(new T.Vector3().applyMatrix4(L));return [v.x,0,v.z]},hoja=p=>new T.Vector3(...p).applyMatrix4(Li).toArray();
      const borde=await __walk([-80,2.2,-19.5],[0,0,1],7),borde2=await __walk([60,2.2,-19.5],[0,0,1],7);
      const baja=await __walk(lf(0.95,2.2,0),ld(1,0),5.5);const perfil=baja.traza.map(hoja);
      const sube=await __walk(lf(5.2,1.0,0),ld(-1,0),5.5);
      const ladoA=await __walk(lf(8,1.0,0),ld(0,1),3),ladoB=await __walk(lf(8,1.0,0),ld(0,-1),3),ladoEsc=await __walk(lf(2.6,1.5,0),ld(0,1),3);
      return {borde:[borde.fin,borde2.fin],baja:hoja(baja.fin),perfil,sube:hoja(sube.fin),lados:[hoja(ladoA.fin),hoja(ladoB.fin),hoja(ladoEsc.fin)]}`);
    // cada posición de la bajada está sobre una superficie real: descanso, uno de los nueve peldaños del CAD o la
    // plataforma (el cuerpo tiene 0,26 m de radio y se apoya en la superficie más alta que toca)
    const sup = [[1.1, 1.675, 0.3], [1.532, 1.483, .135], [1.788, 1.307, .135], [2.043, 1.131, .135], [2.30, .955, .135], [2.555, .779, .135], [2.81, .602, .135], [3.066, .426, .135], [3.322, .250, .135], [3.578, .074, .135], [4.54, .09, .86], [9, .105, 4]];
    const sobre = w.perfil.filter(p => p[0] > 1.2 && p[0] < 5.2).map(p => sup.some(([sw, sy, sm]) => Math.abs(p[1] - sy) < 0.04 && Math.abs(p[0] - sw) <= sm + 0.3));
    ok(`Recorrido (${modo}): el borde del muro de cámara impide caer al agua`, w.borde.every(p => p[1] > 1.2 && p[2] < -16.6), w.borde.map(p => p.map(v => v.toFixed(2)).join(',')).join(' | '));
    ok(`Recorrido (${modo}): la escalera se baja por sus peldaños hasta la pasarela`, w.baja[1] > 0.04 && w.baja[1] < 0.15 && w.baja[0] > 5 && sobre.every(Boolean), `fin w=${w.baja[0].toFixed(2)} y=${w.baja[1].toFixed(2)}`);
    ok(`Recorrido (${modo}): la escalera se sube hasta el coronamiento`, w.sube[1] > 1.4, `fin w=${w.sube[0].toFixed(2)} y=${w.sube[1].toFixed(2)}`);
    ok(`Recorrido (${modo}): los costados de la pasarela y de la escalera no se atraviesan`, w.lados.every(p => Math.abs(p[2]) < 0.7 && p[1] > -0.5), w.lados.map(p => `s=${p[2].toFixed(2)} y=${p[1].toFixed(2)}`).join(' | '));
  }

  // ---- 7. visor del plano: termina de dibujar aunque se amplíe sin parar
  await b.eval('PM.modo.entrarPasamanos()'); await b.sleep(1500);
  const pl = await largo(`const PL=PM.plano;await PL.verHoja(2);const capa=document.querySelector('.pm-plano-area'),r=capa.getBoundingClientRect();
    for(let i=0;i<25;i++){capa.dispatchEvent(new WheelEvent('wheel',{deltaY:i%2?-120:-60,clientX:r.left+r.width/2+i*5,clientY:r.top+r.height/2,bubbles:true,cancelable:true}));await __sleep(80)}
    const t=performance.now();let listo=false;for(let i=0;i<300;i++){const e=PL.estado();if(e.renderizado&&!e.dibujando){listo=true;break}await __sleep(100)}const ms=performance.now()-t;
    const sel=document.querySelector('.pm-plano-sel');sel.value='9';sel.dispatchEvent(new Event('change'));let p9=false;for(let i=0;i<300;i++){const e=PL.estado();if(e.renderizado&&!e.dibujando&&e.pagina===9){p9=true;break}await __sleep(100)}
    PL.cerrar();return {listo,ms,p9,opciones:sel.options.length}`);
  ok('Plano: dibuja la hoja aunque se amplíe sin parar', pl.listo, `${(pl.ms / 1000).toFixed(1)} s después del último giro de la rueda`);
  ok('Plano: cambia de hoja y la dibuja', pl.p9 && pl.opciones === 14, `${pl.opciones} hojas en la lista`);

  ok('Sin errores de JavaScript', errores.length === 0, errores.slice(0, 3).join(' | '));
} catch (e) { ok('Ejecución de la prueba', false, e.message); }
finally { await b.close(); }
const fallos = res.filter(r => !r.c).length;
console.log(`\n${res.length - fallos}/${res.length} comprobaciones correctas`);
process.exitCode = fallos ? 1 : 0;
