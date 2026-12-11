'use strict';
/* V4 enhancements. This file is loaded after app.js, same browser JS global lexical scope. */
const v4={camStream:null,camTimer:null,camSending:false,camId:null,remote:null,lastLayers:0,layerIndex:0,started:false,angle:0,zoom:1};
function basename(p){return String(p||'').split(/[\\/]/).pop().toLowerCase()}
function matchingJob(){const s=state.device||{},gc=state.gcode;if(!s.connected||!s.file||!gc)return false;
 const bases=[state.gcodeRemote,state.uploadedFilename,state.file].map(basename);
 return bases.includes(basename(s.file))&&gc.bytes===s.size;
}
function desiredLayer(){const s=state.device||{},gc=state.gcode;
 if(!gc?.z_layers?.length)return 0;
 let fromDevice=s.layer??s.estimated_layer;
 if(fromDevice!=null && Number.isFinite(Number(fromDevice)))return Math.max(0,Math.min(gc.z_layers.length-1,Math.round(Number(fromDevice))-1));
 if(matchingJob()&&Number.isFinite(s.position)){
   const arr=gc.layer_offsets||[];let low=0,high=arr.length;
   while(low<high){let mid=(low+high)>>1;if(arr[mid][0]<=s.position)low=mid+1;else high=mid;}
   return Math.max(0,Math.min(gc.z_layers.length-1,low-1));
 }
 return gc.z_layers.length-1;
}
function updateLiveLayers(){const gc=state.gcode,s=state.device||{},slider=$('liveLayerSlider');if(!slider)return;
 const n=gc?.z_layers?.length||0;slider.max=Math.max(0,n-1);slider.disabled=!n;
 if($('autoFollowLayers').checked&&studio.mode==='live'){slider.value=matchingJob()?desiredLayer():Math.max(0,n-1)}
 v4.layerIndex=Math.max(0,Math.min(n-1,Number(slider.value)||0));
 $('liveLayerValue').textContent=n?`${v4.layerIndex+1} / ${n}`:'—';
 const verified=matchingJob(),label=$('layerMatch'),note=$('layerNote');
 if(!gc){label.textContent='Sin diseño cargado';note.textContent='Pulsa «Cargar diseño del trabajo activo» para obtener el G-code de Duet. Si no hay trabajo, importa un G-code.';}
 else if(verified){label.textContent='● Seguimiento sincronizado';note.textContent=`Diseño: ${basename(s.file)}. Líneas procesadas estimadas a partir de los bytes reportados por Duet; la capa del firmware tiene prioridad.`;}
 else{label.textContent='Vista previa local';note.textContent='El diseño cargado no está verificado contra el trabajo activo. No se pintan trazos como impresos hasta confirmar nombre y tamaño del G-code.';}
 drawLiveLayers();
}
function drawLiveLayers(){if(state.page!=='monitor')return;const cv=$('liveLayerCanvas');if(!cv)return;
 const {ctx,w,h}=setupCanvas(cv),gc=state.gcode;
 ctx.fillStyle='#1d1011';ctx.fillRect(0,0,w,h);
 if(!gc?.segments?.length){ctx.fillStyle='#d5bec0';ctx.textAlign='center';ctx.font='600 15px Segoe UI';ctx.fillText('Sin trayectorias para visualizar',w/2,h*.46);ctx.font='13px Segoe UI';ctx.fillStyle='#aa8689';ctx.fillText('Cargar G-code activo o laminar una pieza',w/2,h*.55);ctx.textAlign='left';return;}
 const bed=state.config?.plate||[980,1000,1000],b=gc.bounds||[[0,0,0],[bed[0],bed[1],20]],lo=b[0],hi=b[1];
 const sx=Math.max(10,hi[0]-lo[0]),sy=Math.max(10,hi[1]-lo[1]),sz=Math.max(1,hi[2]-lo[2]);
 // Orthographic isometric projection fitted to the model, not a false physical-camera view.
 const cx=(lo[0]+hi[0])/2,cy=(lo[1]+hi[1])/2;
 const map0=p=>{p=warpedPoint(p);let x=p[0]-cx,y=p[1]-cy,ang=v4.angle,c=Math.cos(ang),sn=Math.sin(ang);let X=x*c-y*sn,Y=x*sn+y*c;return [X*.82-Y*.82,X*.40+Y*.40-(p[2]-lo[2])*.75]};
 let corners=[];for(const x of [lo[0],hi[0]])for(const y of [lo[1],hi[1]])for(const z of [lo[2],hi[2]])corners.push(map0([x,y,z]));
 const ux=corners.map(p=>p[0]),uy=corners.map(p=>p[1]),xx=Math.min(...ux),yy=Math.min(...uy);
 const sc=Math.min((w-55)/Math.max(10,Math.max(...ux)-xx),(h-62)/Math.max(10,Math.max(...uy)-yy),8)*v4.zoom;
 const xc=w/2-(xx+Math.max(...ux))/2*sc,yc=h/2-(yy+Math.max(...uy))/2*sc;
 const map=p=>[xc+map0(p)[0]*sc,yc+map0(p)[1]*sc];
 const maxZ=gc.z_layers?.[v4.layerIndex]??Infinity;
 // Use the G-code file position only when the file and its size match the Duet job.
 const printed=matchingJob(),position=printed?Number(state.device.position):null;
 const selectedZ=maxZ;
 const colByTool=['#f9737f','#b8acff','#ffb56b','#fc96b3'];
 const selected=gc.segments.filter(s=>studio.mode==='full'||$('ghostModel').checked||Math.max(s[2],s[5])<=maxZ+.001);
 ctx.lineWidth=1.25;
 let last=null;
 for(const seg of selected){const z=Math.max(seg[2],seg[5]),same=Math.abs(z-selectedZ)<.015;
   const within=z<=maxZ+.001;
   const done=studio.mode==='live'&&printed&&Number.isFinite(position)&&seg[6]<=position;
   const base=colByTool[Math.abs(seg[7]||0)%colByTool.length];
   const visible=studio.mode==='full'||(studio.mode==='manual'?within:(printed?done:within));
   if(!visible&&!$('ghostModel').checked)continue;
   ctx.strokeStyle=visible?(studio.mode==='live'&&printed?'#ff555e':`hsl(${(gc.z_layers.indexOf(z)*37+8)%360} 75% 65%)`):'#6a5d62';
   ctx.globalAlpha=visible?(same?1:.7):.20;
   const a=map([seg[0],seg[1],seg[2]]),b=map([seg[3],seg[4],seg[5]]);
   ctx.beginPath();ctx.moveTo(...a);ctx.lineTo(...b);ctx.stroke();
   if(done&&same)last=b;
 }
 ctx.globalAlpha=1;
 if(last){ctx.fillStyle='#eef9d1';ctx.strokeStyle='#cb1223';ctx.lineWidth=2.5;ctx.beginPath();ctx.arc(...last,5,0,Math.PI*2);ctx.fill();ctx.stroke()}
 ctx.fillStyle='#c0989c';ctx.font='12px Segoe UI';ctx.fillText(`Capa ${v4.layerIndex+1} · Z ${f(selectedZ,2)} mm · ${selected.length.toLocaleString('es-PA')} trazos muestreados`,12,21);
 ctx.fillText(`Pieza en el área de trabajo ${bed[0]} × ${bed[1]} mm`,12,h-12);
 const axes=state.device.axes||[],coords=['X','Y','Z'].map(k=>{const axis=axes.find(a=>a.axis===k);return axis?.userPosition});
 if(state.device.connected&&coords.every(Number.isFinite)){const point=map(coords);ctx.fillStyle='#fff1c4';ctx.strokeStyle='#ed233c';ctx.lineWidth=2;ctx.beginPath();ctx.arc(...point,6,0,Math.PI*2);ctx.fill();ctx.stroke();ctx.fillStyle='#ffe6ec';ctx.fillText('Boquilla · posición Duet',point[0]+10,point[1]-9)}

}
async function legacy_detectCameras(){const selector=$('webcamList');if(!navigator.mediaDevices?.enumerateDevices){selector.innerHTML='<option>Cámara no disponible en este navegador</option>';return}
 try{const devices=(await navigator.mediaDevices.enumerateDevices()).filter(d=>d.kind==='videoinput');
  const prev=selector.value;selector.replaceChildren();
  if(!devices.length){selector.add(new Option('Sin cámara detectada',''));return}
  for(const [i,d] of devices.entries())selector.add(new Option(d.label||'Cámara '+(i+1),d.deviceId));
  if([...selector.options].some(o=>o.value===prev))selector.value=prev;
 }catch(e){console.warn('Cámara:',e)}
}
async function legacy_startWebcam(){if(!navigator.mediaDevices?.getUserMedia)throw Error('Abre la aplicación desde http://127.0.0.1. La cámara USB requiere permiso del navegador.');
 await stopWebcam();const id=$('webcamList').value;
 let stream;
 try{stream=await navigator.mediaDevices.getUserMedia({audio:false,video:id?{deviceId:{exact:id},width:{ideal:640},height:{ideal:360}}:{width:{ideal:640},height:{ideal:360}}});}
 catch(e){if(id)stream=await navigator.mediaDevices.getUserMedia({audio:false,video:true});else throw e}
 v4.camStream=stream;$('webcamVideo').srcObject=stream;
 await $('webcamVideo').play();renderCamera();await detectCameras();
 $('webcamState').textContent='● Cámara USB activa';toast('Cámara conectada. Ahora puede verse también en el visor LAN.');
 v4.camTimer=setInterval(captureWebcam,450);captureWebcam();
}
async function captureWebcam(){if(!v4.camStream||v4.camSending)return;const video=$('webcamVideo'),canvas=$('captureCanvas');
 if(video.readyState<2)return;v4.camSending=true;
 try{const ctx=canvas.getContext('2d');ctx.drawImage(video,0,0,canvas.width,canvas.height);
  const blob=await new Promise(resolve=>canvas.toBlob(resolve,'image/jpeg',.60));
  if(blob&&blob.size<=700000&&v4.camStream)await post('/api/camera/frame',{},blob);
 }catch(e){console.warn('Fotograma:',e)}finally{v4.camSending=false}
}
async function legacy_stopWebcam(){if(v4.camTimer){clearInterval(v4.camTimer);v4.camTimer=null;}
 if(v4.camStream){for(const track of v4.camStream.getTracks())track.stop();v4.camStream=null}
 $('webcamVideo').srcObject=null;$('webcamState').textContent='Apagada';renderCamera();
}
function renderRemote(info){v4.remote=info;const open=!!info?.enabled;
 $('remoteLinkWrap').hidden=!open;$('startRemote').disabled=open;$('stopRemote').disabled=!open;
 $('remoteInfo').textContent=open?'Visor activo en la red local. Comparte el enlace solo con personas autorizadas.':'Visor desactivado. Solo se habilita desde esta computadora.';
 $('remoteLink').value=open?info.url:'';
}
function wireV4(){if(v4.started)return;v4.started=true;
 const canvas=$('liveLayerCanvas');let dragging=false,lastX=0;
 canvas.addEventListener('pointerdown',e=>{dragging=true;lastX=e.clientX;canvas.setPointerCapture(e.pointerId)});
 canvas.addEventListener('pointerup',()=>dragging=false);
 canvas.addEventListener('pointercancel',()=>dragging=false);
 canvas.addEventListener('pointermove',e=>{if(dragging){v4.angle+=(e.clientX-lastX)*.012;lastX=e.clientX;drawLiveLayers()}});
 canvas.addEventListener('wheel',e=>{e.preventDefault();v4.zoom=Math.max(.35,Math.min(5,v4.zoom*(e.deltaY>0?.9:1.1)));drawLiveLayers()},{passive:false});
 $('layerRotateLeft').onclick=()=>{v4.angle-=.35;drawLiveLayers()};
 $('layerRotateRight').onclick=()=>{v4.angle+=.35;drawLiveLayers()};
 $('layerZoomIn').onclick=()=>{v4.zoom=Math.min(5,v4.zoom*1.25);drawLiveLayers()};
 $('layerZoomOut').onclick=()=>{v4.zoom=Math.max(.35,v4.zoom*.8);drawLiveLayers()};
 $('layerViewReset').onclick=()=>{v4.angle=0;v4.zoom=1;drawLiveLayers()};
 $('quickConnectIP').onclick=()=>run(async()=>{const host=$('quickHost').value.trim();if(!host)return toast('Introduce la IP de la Modix.',true);$('host').value=host;await connect()});
 $('quickHost').addEventListener('keydown',e=>{if(e.key==='Enter')$('quickConnectIP').click()});
 $('btnSyncLayers').onclick=()=>run(async()=>{if(!state.device.connected)return toast('Conecta la impresora primero.',true);const r=await post('/api/fetchjob');if(r.started)toast('Descargando el archivo de la impresión para mostrar las capas…')});
 $('btnOpenLayerView').onclick=()=>navigate('files');
 $('liveLayerSlider').oninput=()=>{studio.mode='manual';$('viewMode').value='manual';$('autoFollowLayers').checked=false;v4.layerIndex=Number($('liveLayerSlider').value);updateLiveLayers()};
 $('autoFollowLayers').onchange=()=>{if($('autoFollowLayers').checked){studio.mode='live';$('viewMode').value='live'}updateLiveLayers()};
 $('startWebcam').onclick=()=>run(startWebcam);
 $('stopWebcam').onclick=()=>run(async()=>{await stopWebcam();toast('Cámara USB detenida.')});
 $('webcamList').onclick=()=>{if(!v4.camStream)detectCameras()};
 $('startRemote').onclick=()=>run(async()=>{const yes=await modal('Compartir visor en red local','La otra PC podrá ver el estado de la impresora, el diseño y la cámara USB. No podrá enviar comandos. Úsalo únicamente en tu red privada.');if(!yes)return;renderRemote(await post('/api/remote/start'));toast('Visor remoto activado. Copia el enlace.');});
 $('stopRemote').onclick=()=>run(async()=>{renderRemote(await post('/api/remote/stop'));toast('Visor remoto desactivado; el enlace anterior ya no funciona.')});
 $('copyRemote').onclick=()=>run(async()=>{const text=$('remoteLink').value;try{await navigator.clipboard.writeText(text)}catch{$('remoteLink').select();document.execCommand('copy')}toast('Enlace copiado. Pégalo en el navegador de la segunda PC.');});
 document.querySelectorAll('[data-tune]').forEach(btn=>btn.onclick=()=>run(async()=>{
   if(!state.device.connected)return toast('Conecta la impresora para ajustar.',true);
   const kind=btn.dataset.tune,id={speed:'tuneSpeed',flow:'tuneFlow',fan:'tuneFan',nozzle_temp:'tuneTemp'}[kind];
   const val=Number($(id).value),labels={speed:'Velocidad',flow:'Flujo',fan:'Ventilador de pieza',nozzle_temp:'Temperatura de la boquilla activa'};
   if(!Number.isFinite(val))throw Error('Introduce un número válido.');
   const suffix=kind==='nozzle_temp'?'°C':'%';
   const yes=await modal('Confirmar ajuste en la Modix',`${labels[kind]}: ${val}${suffix}. Se enviará un comando a Duet y puede afectar el resultado o la seguridad de la impresión. Verifica el material y la máquina.`);
   if(!yes)return;
   await post('/api/tune',{kind,value:val,confirm:true});toast('Comando recibido por Duet. Comprueba el valor en el firmware.');
 }));
 get('/api/remote').then(renderRemote).catch(e=>console.warn(e));
 detectCameras();
}
