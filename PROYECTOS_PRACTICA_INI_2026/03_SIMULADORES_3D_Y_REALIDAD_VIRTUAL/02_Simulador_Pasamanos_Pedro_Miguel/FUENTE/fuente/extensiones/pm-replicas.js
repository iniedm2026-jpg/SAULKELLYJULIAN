/* Una sola geometría CAD para las 24 hojas. Las réplicas usan el mismo solver,
   sin referencias a selección, visibilidad de piezas ni desarme de la principal.
   En el modo pasamanos la hoja MG 57 se dibuja siempre con su CAD completo (S.machine) y solo se dibuja la réplica de
   su gemela MG 56 (R.filtro), con los cilindros de ambas; en el modo esclusas se ven las 24 hojas. */
(function(){
  'use strict';
  const PM=window.PM, R=PM.replicas={listo:false,batches:[],hojas:[]};
  let T,S,c,C,A,root0,solver,nodes,ref,Fi;
  const mat4=()=>new T.Matrix4(), mirror=()=>mat4().makeScale(1,1,-1);
  function merged(items){
    let nv=0,ni=0;for(const it of items){nv+=it.geo.attributes.position.count;ni+=it.geo.index?it.geo.index.count:it.geo.attributes.position.count;}
    const p=new Float32Array(nv*3),n=new Float32Array(nv*3),co=new Float32Array(nv*3),ix=new Uint32Array(ni),v=new T.Vector3(),nn=new T.Vector3();let vo=0,io=0;
    for(const it of items){const g=it.geo,at=g.attributes.position,no=g.attributes.normal,normal=new T.Matrix3().getNormalMatrix(it.matrix);
      for(let j=0;j<at.count;j++){v.fromBufferAttribute(at,j).applyMatrix4(it.matrix);p.set(v.toArray(),(vo+j)*3);if(no)nn.fromBufferAttribute(no,j).applyMatrix3(normal).normalize();else nn.set(0,1,0);n.set(nn.toArray(),(vo+j)*3);co.set(it.color.toArray(),(vo+j)*3);}
      const count=g.index?g.index.count:at.count;for(let j=0;j<count;j++)ix[io++]=vo+(g.index?g.index.getX(j):j);vo+=at.count;
    }
    const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(p,3));g.setAttribute('normal',new T.BufferAttribute(n,3));g.setAttribute('color',new T.BufferAttribute(co,3));g.setIndex(new T.BufferAttribute(ix,1));g.computeBoundingSphere();return g;
  }
  function reflected(g){const out=g.clone();out.applyMatrix4(mirror());const ix=out.index.array;for(let j=0;j<ix.length;j+=3){const x=ix[j+1];ix[j+1]=ix[j+2];ix[j+2]=x;}return out;}
  function distant(g,cell,aristas){
    const a=g.attributes.position,no=g.attributes.normal,cl=g.attributes.color,map=new Map(),ids=new Uint32Array(a.count),p=[],n=[],co=[],counts=[];
    for(let i=0;i<a.count;i++){
      const x=a.getX(i),y=a.getY(i),z=a.getZ(i),key=[Math.round(x/cell),Math.round(y/cell),Math.round(z/cell),Math.round(cl.getX(i)*12),Math.round(cl.getY(i)*12),Math.round(cl.getZ(i)*12)].concat(aristas?[Math.round(no.getX(i)*3),Math.round(no.getY(i)*3),Math.round(no.getZ(i)*3)]:[]).join(',');
      let j=map.get(key);if(j==null){j=counts.length;map.set(key,j);p.push(0,0,0);n.push(0,0,0);co.push(cl.getX(i),cl.getY(i),cl.getZ(i));counts.push(0);}ids[i]=j;counts[j]++;p[j*3]+=x;p[j*3+1]+=y;p[j*3+2]+=z;n[j*3]+=no.getX(i);n[j*3+1]+=no.getY(i);n[j*3+2]+=no.getZ(i);
    }
    const ix=[];for(let i=0;i<g.index.count;i+=3){const a=ids[g.index.getX(i)],b=ids[g.index.getX(i+1)],c=ids[g.index.getX(i+2)];if(a!==b&&a!==c&&b!==c)ix.push(a,b,c);}
    counts.forEach((c,j)=>{for(let k=0;k<3;k++)p[j*3+k]/=c;const l=Math.hypot(n[j*3],n[j*3+1],n[j*3+2])||1;for(let k=0;k<3;k++)n[j*3+k]/=l;});
    const out=new T.BufferGeometry();out.setAttribute('position',new T.Float32BufferAttribute(p,3));out.setAttribute('normal',new T.Float32BufferAttribute(n,3));out.setAttribute('color',new T.Float32BufferAttribute(co,3));out.setIndex(ix);out.computeBoundingSphere();return out;
  }
  function pose(e){
    solver._last=null;const st=solver.solve(solver.cylFromMaster(e)),out={FIXED:root0.clone()};
    for(const [body,node] of Object.entries(nodes)){
      const m=solver.bodyMotion(st,body),rest=node.rest.clone();
      if(body==='CYL_ROD')rest.addScaledVector(R.rodDir,m.slide*.01);else rest.y+=m.t[1]*.01,rest.z+=m.t[0]*.01;
      out[body]=mat4().compose(rest,new T.Quaternion().setFromAxisAngle(new T.Vector3(1,0,0),-(m.a||0)),new T.Vector3(1,1,1));
      if(body!=='CYL_ROD')out[body].premultiply(root0);
    }
    out.CYL_ROD.premultiply(out.CYL_BODY);return out;
  }
  // ---- Accionamiento de las hojas: cilindro hidráulico de conexión directa, uno por hoja (modernización del Canal:
  // cilindros de 15,7 in de diámetro interior y vástago de 9,5 in). El muñón, con anillo cardánico y pasadores verticales
  // en soportes anclados al techo y al piso, va en una cámara dentro del muro detrás del fondo del nicho; el cilindro sale
  // por la abertura del paramento y el vástago termina en el ojo que trae el CAD de la hoja («rod eye»), donde gira sobre
  // su pasador vertical. Posición del muñón y de la cámara: pm-disposicion (D.cilindro).
  const CIL={rCamisa:.25,rVastago:.12,atras:.45,frente:5.4};
  function construirCilindros(parent){
    const std=o=>new T.MeshStandardMaterial(Object.assign({roughness:.45,metalness:.7},o));
    const mats={camisa:std({color:'#4e5a60',roughness:.55}),cromo:std({color:'#d5dde1',metalness:.95,roughness:.15}),acero:std({color:'#3d4447',roughness:.6})};
    const cyl=(r,l,y0=0,seg=24)=>{const g=new T.CylinderGeometry(r,r,l,seg);g.translate(0,y0+l/2,0);return g;};
    const n=c.hojas.length,inst=(geo,mat,nombre)=>{const m=new T.InstancedMesh(geo,mat,n);m.name=nombre;m.instanceMatrix.setUsage(T.DynamicDrawUsage);m.frustumCulled=false;m.castShadow=true;m.receiveShadow=true;m.userData.noCollide=true;m.raycast=()=>{};parent.add(m);return m;};
    const L=CIL.atras+CIL.frente,rc=CIL.rCamisa;
    // cabezas: tapa trasera, brida de la cabeza con su corona de pernos y prensaestopas por donde sale el vástago
    const cabezas=[cyl(rc+.035,.3,0),cyl(rc+.05,.1,L-.42),cyl(rc+.05,.1,L-.2),cyl(.19,.12,L)];
    for(let k=0;k<16;k++){const a=k/16*Math.PI*2,b=cyl(.022,.36,L-.44,8);b.translate(Math.cos(a)*(rc+.025),0,Math.sin(a)*(rc+.025));cabezas.push(b);}
    // anillo cardánico con los muñones horizontales que lo unen a la camisa
    const anillo=new T.TorusGeometry(rc+.1,.06,10,32);anillo.rotateX(Math.PI/2);const cardan=[anillo];
    for(const sg of [-1,1]){const p=new T.CylinderGeometry(.075,.075,.14,14);p.rotateX(Math.PI/2);p.translate(0,0,sg*(rc+.06));cardan.push(p);}
    R.cil={
      camisa:inst(cyl(rc,L),mats.camisa,'PM_CILINDRO_CAMISA'),
      tapas:inst(unirGeo(cabezas),mats.acero,'PM_CILINDRO_CABEZAS'),
      vastago:inst(cyl(CIL.rVastago,1),mats.cromo,'PM_CILINDRO_VASTAGO'),
      cuello:inst(cyl(.15,.26),mats.acero,'PM_CILINDRO_CABEZA_VASTAGO'),
      cardan:inst(unirGeo(cardan),mats.acero,'PM_CILINDRO_ANILLO_CARDANICO')
    };
    R.actuadores=c.hojas.map(h=>({hoja:h.id,A:h.cil.A.slice(),sE:h.cil.sE,carrera:h.cil.carrera,retraido:h.cil.retraido,extendido:h.cil.extendido}));
    // soportes del muñón dentro de la cámara: cajas de rodamiento en el techo y en el piso, pasadores verticales y placas
    // de anclaje (fijos; el anillo cardánico gira entre los dos pasadores)
    const geos=[],rv=PM.disp.CIL.revest;
    for(const h of c.hojas){const [x,y,z]=h.cil.A,cv=h.cil.cav,yT=cv.y1-rv,yP=cv.y0+rv;
      for(const [yb,sg] of [[yT,-1],[yP,1]]){
        const pl=new T.BoxGeometry(.8,.03,.8);pl.translate(x,yb+sg*.015,z);geos.push(pl);
        const cj=new T.BoxGeometry(.46,.13,.46);cj.translate(x,yb+sg*.095,z);geos.push(cj);
        for(const [dx,dz] of [[-.33,-.33],[.33,-.33],[-.33,.33],[.33,.33]]){const b=new T.CylinderGeometry(.025,.025,.06,8);b.translate(x+dx,yb+sg*.045,z+dz);geos.push(b);}
        const yIni=yb+sg*.16,yFin=y-sg*(rc+.08);const largo=Math.abs(yFin-yIni);const pin=new T.CylinderGeometry(.07,.07,largo,14);pin.translate(x,(yIni+yFin)/2,z);geos.push(pin);
      }}
    const sop=new T.Mesh(unirGeo(geos),mats.acero);sop.name='PM_CILINDRO_SOPORTES_MUÑON';sop.castShadow=true;sop.receiveShadow=true;sop.userData.noCollide=true;sop.raycast=()=>{};parent.add(sop);R.cil.soportes=sop;
  }
  function unirGeo(lista){const l=lista.map(g=>g.index?g.toNonIndexed():g);let n=0;for(const g of l)n+=g.attributes.position.count;const p=new Float32Array(n*3),nr=new Float32Array(n*3);let o=0;for(const g of l){p.set(g.attributes.position.array,o);nr.set(g.attributes.normal.array,o);o+=g.attributes.position.array.length;}const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(p,3));g.setAttribute('normal',new T.BufferAttribute(nr,3));return g;}
  function actualizarCilindros(moves){
    const up=new T.Vector3(0,1,0),one=new T.Vector3(1,1,1),q=new T.Quaternion(),m=mat4(),O=PM.disp.OJO,cero=mat4().makeScale(0,0,0);
    c.hojas.forEach((h,i)=>{
      // en el modo pasamanos solo se dibujan los cilindros de las hojas visibles (R.filtro)
      if(R.filtro&&!R.filtro(h)){for(const k of ['camisa','tapas','vastago','cuello','cardan'])R.cil[k].setMatrixAt(i,cero);return;}
      const a=R.actuadores[i],H=moves.get(h.id).H,A=new T.Vector3(...a.A),B=new T.Vector3(O.w,O.y,a.sE).applyMatrix4(H),d=B.clone().sub(A),L=d.length();d.normalize();q.setFromUnitVectors(up,d);
      const base=A.clone().addScaledVector(d,-CIL.atras),frente=A.clone().addScaledVector(d,CIL.frente),punta=B.clone().addScaledVector(d,-.11);
      R.cil.camisa.setMatrixAt(i,m.compose(base,q,one));R.cil.tapas.setMatrixAt(i,m.compose(base,q,one));
      R.cil.vastago.setMatrixAt(i,m.compose(frente.clone().addScaledVector(d,-.4),q,new T.Vector3(1,Math.max(.05,punta.distanceTo(frente)+.4),1)));
      R.cil.cuello.setMatrixAt(i,m.compose(punta.clone().addScaledVector(d,-.26),q,one));R.cil.cardan.setMatrixAt(i,m.compose(A,q,one));
      a.B=B.toArray();a.longitud=L;
    });
    for(const k of ['camisa','tapas','vastago','cuello','cardan'])R.cil[k].instanceMatrix.needsUpdate=true;
  }
  R.construir=function(three,sim,layout,parent,cp){
    T=three;S=sim;c=layout;C=cp;
    Fi=S.lock.frame.clone().invert();ref=c.hojas.find(h=>h.id==='MG57');
    R.hojas=c.hojas.filter(h=>h.id!=='MG57');
    R.visuales=c.hojas;
    root0=S.machine.root.matrixWorld.clone();
    A=C.matrizHoja(ref,0).invert().multiply(Fi);
    nodes={};for(const [body,node] of Object.entries(S.machine.kin))nodes[body]={rest:node.userData.rest.clone()};
    solver=new S.machine.mech.constructor(S.machine.mech.K);
    R.rodDir=new T.Vector3(0,solver.B0[1]-solver.A[1],solver.B0[0]-solver.A[0]).normalize();
    const restPose=pose(1), buckets=new Map();
    S.machine.root.updateMatrixWorld(true);
    const initialBodies={};for(const [k,m] of Object.entries(restPose))initialBodies[k]=A.clone().multiply(m).invert();
    for(const m of S.machine.meshes){
      if(m.userData.pmStairCAD)continue; // la escalera CAD se añade abajo por grupos rígidos (simplificada)
      let body='FIXED';let node=m.parent;while(node&&node!==S.machine.root){if(node.name.startsWith('KIN_')&&node.userData.pmStair==null&&S.machine.kin[node.name.slice(4)]){body=node.name.slice(4);break;}node=node.parent;}
      if(m.userData.pmStair!=null)body='ESC_'+m.userData.pmStair;
      const material=m.userData.origMaterial||m.material,metal=(material.metalness||0)>.4, key=body+'_'+metal;
      if(!buckets.has(key))buckets.set(key,{body,metal,items:[],onlyFasteners:true});
      if(m.userData.part?.userData.collection!=='FASTENERS')buckets.get(key).onlyFasteners=false;
      // geometría completa (nivel 0): el último nivel de algunas piezas grandes es una caja de pocos triángulos; el
      // detalle reducido se genera aparte para la distancia
      const set=S.lod.sets.get(S.lod.baseOf.get(m.geometry)||m.geometry),geo=set?set.levels[0]:m.geometry;
      buckets.get(key).items.push({geo,matrix:A.clone().multiply(m.matrixWorld),color:(material.color||new T.Color('#888888')).clone()});
    }
    // escalera de las réplicas: la del CAD por grupos rígidos (mismo movimiento) y por material (mismo acabado que la del
    // CAD: pintura amarilla mate y acero galvanizado), simplificada por agrupación de vértices de 0,6 cm cerca y de 4 cm a
    // distancia sin fundir caras de distinta orientación (aristas vivas)
    const E=PM.disp.escalera;
    if(E){PM.disp.ponerEscalera(0);E.parte.updateMatrixWorld(true);
      for(const gr of E.grupos){const porMat=new Map();gr.node.traverse(m=>{if(m.isMesh){const material=m.material;if(!porMat.has(material))porMat.set(material,[]);porMat.get(material).push({geo:m.geometry,matrix:A.clone().multiply(m.matrixWorld),color:(material.color||new T.Color('#9aa1ab')).clone()});}});
        let j=0;for(const [material,items] of porMat)buckets.set('ESCC_'+gr.i+'_'+(j++),{body:'ESCC_'+gr.i,metal:material.metalness>.4,metalness:material.metalness,roughness:material.roughness,items,onlyFasteners:false,celda:.006,celdaLejos:.04,aristas:true});}}
    R.triangulos=0;R.triangulosLejos=0;
    for(const bucket of buckets.values()){
      let geo=merged(bucket.items);if(bucket.celda)geo=distant(geo,bucket.celda,bucket.aristas);R.triangulos+=geo.index.count/3;
      const material=new T.MeshStandardMaterial({vertexColors:true,metalness:bucket.metalness??(bucket.metal ? .7 : .15),roughness:bucket.roughness??(bucket.metal ? .42 : .65)});
      const far=distant(geo,bucket.celdaLejos||(bucket.onlyFasteners ? .06 : bucket.body==='FIXED' ? .045 : .018),bucket.aristas);R.triangulosLejos+=far.index.count/3;
      for(const sig of [-1,1]){
        const hojas=R.visuales.filter(h=>h.sig===sig),mesh=new T.InstancedMesh(sig>0?reflected(geo):geo,material,hojas.length);
        mesh.name='PM_CAD_'+bucket.body+'_'+(sig>0?'R':'L')+'_'+(bucket.metal?'METAL':'PINTURA');mesh.userData.noCollide=true;mesh.userData.pmReplica=true;
        mesh.instanceMatrix.setUsage(T.DynamicDrawUsage);mesh.frustumCulled=false;mesh.castShadow=false;mesh.receiveShadow=true;mesh.raycast=()=>{};parent.add(mesh);
        const farMesh=new T.InstancedMesh(sig>0?reflected(far):far,material,hojas.length);farMesh.name=mesh.name+'_DISTANCIA';farMesh.userData={noCollide:true,pmReplica:true};farMesh.instanceMatrix.setUsage(T.DynamicDrawUsage);farMesh.frustumCulled=false;farMesh.raycast=()=>{};farMesh.receiveShadow=true;parent.add(farMesh);
        R.batches.push({mesh,farMesh,hojas,sig,body:bucket.body,invRest:initialBodies[bucket.body]});
      }
    }
    // La parte sumergida prolonga el mismo panel CAD de todas las hojas.
    const texCanvas=document.createElement('canvas');texCanvas.width=128;texCanvas.height=256;const ctx=texCanvas.getContext('2d');ctx.fillStyle='#424540';ctx.fillRect(0,0,128,256);
    for(let y=0;y<256;y+=20){ctx.fillStyle='#53574f';ctx.fillRect(0,y,128,3);ctx.fillStyle='#2e332d';ctx.fillRect(0,y+3,128,2);}for(let x=0;x<128;x+=24){ctx.fillStyle='#343a33';ctx.fillRect(x,0,2,256);}
    const tex=new T.CanvasTexture(texCanvas);tex.colorSpace=T.SRGBColorSpace;
    const mat=new T.MeshStandardMaterial({map:tex,roughness:.8,metalness:.35});
    for(const sig of [-1,1])for(const upper of [true,false]){
      // Mismo conjunto superior; la chapa sumergida termina en el umbral de cada extremo.
      const bottom=upper?PM.disp.P.umbral+.04:PM.disp.P.fondo+.3,yt=-2.48;
      // Chapa de aguas arriba y cuerpo de la hoja; por aguas abajo el entramado queda a la vista: vigas horizontales,
      // diafragmas verticales, poste de quicio (redondo, con el pivote inferior) y poste de busco, dentro del mismo
      // espesor que la viga superior del CAD (s de −1,68 a 0,86 m).
      const H=yt-bottom,ym=(bottom+yt)/2;
      const lower=new T.BoxGeometry(c.L-.15,H,2.06);lower.translate(c.L/2,ym,-.17);
      const hojas=c.hojas.filter(h=>h.sig===sig&&(['G1','G2'].includes(h.conjunto)===upper)),mesh=new T.InstancedMesh(sig>0?reflected(lower):lower,mat,hojas.length);
      mesh.name='PM_CAD_PANEL_INFERIOR_'+sig+'_'+upper;mesh.userData.noCollide=true;mesh.frustumCulled=false;mesh.raycast=()=>{};mesh.receiveShadow=true;parent.add(mesh);R.batches.push({mesh,hojas,sig,body:'LOWER'});
      const piezas=[],acero=new T.Color('#3b403a'),poste=new T.Color('#4a4f48'),pieza=(g,col)=>piezas.push({geo:g,matrix:mat4(),color:col});
      for(let y=yt-.55;y>bottom+.25;y-=1.85){const g=new T.BoxGeometry(c.L-.7,.16,.5);g.translate(c.L/2,y,-1.43);pieza(g,acero);}
      for(let w=1.25;w<c.L-1;w+=2.35){const g=new T.BoxGeometry(.1,H,.46);g.translate(w,ym,-1.43);pieza(g,acero);}
      {const g=new T.CylinderGeometry(.42,.42,H,18);g.translate(.42,ym,-.25);pieza(g,poste);}
      {const g=new T.BoxGeometry(.46,H,2.1);g.translate(c.L-.3,ym,-.2);pieza(g,poste);}
      {const g=new T.SphereGeometry(.4,16,8,0,Math.PI*2,Math.PI/2,Math.PI/2);g.translate(.42,bottom,-.25);pieza(g,poste);}
      const entramado=merged(piezas),mEnt=new T.InstancedMesh(sig>0?reflected(entramado):entramado,new T.MeshStandardMaterial({vertexColors:true,roughness:.75,metalness:.4}),hojas.length);
      mEnt.name='PM_CAD_ENTRAMADO_HOJA_'+sig+'_'+upper;mEnt.userData.noCollide=true;mEnt.frustumCulled=false;mEnt.raycast=()=>{};mEnt.receiveShadow=true;parent.add(mEnt);R.batches.push({mesh:mEnt,hojas,sig,body:'LOWER'});
    }
    // Superficies del recorrido a pie de cada hoja (invisibles): descanso, los nueve peldaños de la escalera del CAD
    // (alturas y posiciones medidas sobre el ensamblaje de la escalera colocado en la hoja), plataforma del pie y pasarela,
    // con barreras a los costados de la escalera y de la pasarela (los pasamanos levantados). Solo están activas con el
    // paso habilitado.
    R.nav=[];
    const PELDANOS=[[1.532,1.483],[1.788,1.307],[2.043,1.131],[2.30,.955],[2.555,.779],[2.81,.602],[3.066,.426],[3.322,.250],[3.578,.074]];
    for(const h of c.hojas){
      const pieces=[],caja=(w0,w1,y0,y1,s0,s1)=>{const g=new T.BoxGeometry(w1-w0,y1-y0,s1-s0);g.translate((w0+w1)/2,(y0+y1)/2,(s0+s1)/2);pieces.push({geo:g,matrix:mat4(),color:new T.Color()});};
      caja(.80,1.40,1.61,1.675,-.225,.495);                                 // descanso (sobre el coronamiento, 20 cm más alto)
      for(const [w,y] of PELDANOS)caja(w-.135,w+.135,y-.06,y,-.225,.485);
      caja(3.68,5.40,-.01,.09,-.35,.51);                                    // plataforma del pie
      caja(5.40,c.L+.2,.035,.105,-.32,.48);                                 // pasarela
      for(const sz of [-.415,.645])caja(.8,3.7,-.1,2.6,sz-.03,sz+.03);        // costados de la escalera
      for(const sz of [-.40,.56])caja(3.95,c.L+.2,.1,1.25,sz-.03,sz+.03);     // costados de la pasarela
      const g=merged(pieces);if(h.sig>0)g.applyMatrix4(mirror());
      const mesh=new T.Mesh(g,new T.MeshBasicMaterial({visible:false}));mesh.name='PM_PASO_CAMINABLE_'+h.id;mesh.userData={solid:true,walkable:true,pmNav:true,userVisible:true};mesh.matrixAutoUpdate=false;mesh.matrix.copy(C.matrizHoja(h,0));parent.add(mesh);R.nav.push({h,mesh});
    }
    construirCilindros(parent);
    R.listo=true;R.actualizar();
  };
  R.actualizar=function(){
    if(!R.listo)return;
    const cad=PM.herramientas();S.machine.root.visible=cad;
    if(S.twin.root)S.twin.root.visible=false;
    if(!PM.op.pasoHabilitado(PM.op.conj('O','G2')))for(const mesh of S.nav?.meshes||[])mesh.visible=false;
    if(S.leafLOD)for(const l of S.leafLOD.leaves)if(l.key!=='original')l.group.visible=false;
    const camera=S.three.camera.getWorldPosition(new T.Vector3()).applyMatrix4(Fi),nearDist=PM.st().quality==='BAJA'?25:45;
    const filtro=R.filtro,signature=cad+'|'+(filtro?'f':'t')+'|'+c.hojas.map(h=>{const k=PM.op.conj(h.via,h.conjunto);return [k.a,k.esc,k.detallado?PM.op.pasMain():k.pas,k.luz,Math.hypot(camera.x-h.xh,camera.z-h.zh,camera.y)<nearDist?1:0].join(',');}).join('|');
    if(R.signature===signature)return;R.signature=signature;
    const poses=new Map(),moves=new Map(),M=mirror();
    for(const h of c.hojas){const k=PM.op.conj(h.via,h.conjunto),e=k.detallado?PM.op.pasMain():k.pas,key=e.toFixed(7);if(!poses.has(key))poses.set(key,pose(e));moves.set(h.id,{k,pose:poses.get(key),H:C.matrizHoja(h,C.anguloHoja(h,k.a))});}
    for(const b of R.batches){let near=0,far=0;
      b.hojas.forEach((h,i)=>{if(h.id==='MG57'&&cad&&b.body!=='LOWER')return;if(filtro&&!filtro(h))return;const q=moves.get(h.id);let motion=mat4();
        if(b.body.startsWith('ESCC_'))motion=PM.disp.escalera.matriz(PM.disp.escalera.grupos[+b.body.slice(5)],1-q.k.esc);
        else if(b.body!=='LOWER')motion=A.clone().multiply(q.pose[b.body]).multiply(b.invRest);
        if(b.sig>0)motion.premultiply(M).multiply(M);
        const matrix=q.H.clone().multiply(motion),distance=Math.hypot(camera.x-h.xh,camera.z-h.zh,camera.y);
        if(b.farMesh&&distance>nearDist)b.farMesh.setMatrixAt(far++,matrix);else b.mesh.setMatrixAt(near++,matrix);
      });b.mesh.count=near;b.mesh.instanceMatrix.needsUpdate=true;if(b.farMesh){b.farMesh.count=far;b.farMesh.instanceMatrix.needsUpdate=true;}
    }
    // Las copias originales se sustituyen: no participan del desarme.
    if(S.twin.root)S.twin.root.visible=false;
    if(S.leafLOD){S.leafLOD.mode.twin='full';for(const l of S.leafLOD.leaves)if(l.key!=='original')l.group.visible=false;}
    const cols=S.world.colliders,walk=S.world.walkable;
    if(cols&&walk)for(const {h,mesh} of R.nav){const active=PM.op.pasoHabilitado(PM.op.conj(h.via,h.conjunto));for(const list of [cols,walk]){const i=list.indexOf(mesh);if(active&&i<0)list.push(mesh);else if(!active&&i>=0)list.splice(i,1);}mesh.visible=active;}
    actualizarCilindros(moves);
  };
})();
