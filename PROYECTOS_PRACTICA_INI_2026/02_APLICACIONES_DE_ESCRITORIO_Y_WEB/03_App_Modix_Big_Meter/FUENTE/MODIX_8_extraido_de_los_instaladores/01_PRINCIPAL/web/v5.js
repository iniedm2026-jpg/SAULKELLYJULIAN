'use strict';
const studio={camera:null,cameraBusy:false,heightmap:null,events:[],refreshing:false,mode:'live'};
function bedDeviation(x,y){const m=studio.heightmap;if(!m)return null;const fx=Math.max(0,Math.min(m.nx-1,(x-m.x0)/m.dx)),fy=Math.max(0,Math.min(m.ny-1,(y-m.y0)/m.dy)),i=Math.min(Math.floor(fx),Math.max(0,m.nx-2)),j=Math.min(Math.floor(fy),Math.max(0,m.ny-2)),ii=Math.min(i+1,m.nx-1),jj=Math.min(j+1,m.ny-1),values=[m.grid[j][i],m.grid[j][ii],m.grid[jj][i],m.grid[jj][ii]];if(values.some(v=>v===null))return null;const tx=fx-i,ty=fy-j;return (1-ty)*((1-tx)*values[0]+tx*values[1])+ty*((1-tx)*values[2]+tx*values[3])}
function warpedPoint(p){if(!$('warpBed')?.checked)return p;const dz=bedDeviation(p[0],p[1]);return dz===null?p:[p[0],p[1],p[2]+dz*Number($('warpFactor').value)]}
// USB frames are captured by the main Windows process, independently of browser timers.
async function detectCameras(){const el=$('webcamList'),selected=el.value;el.replaceChildren();for(let i=0;i<16;i++)el.add(new Option(`Cámara USB ${i}${i===0?' · predeterminada':''}`,String(i)));el.value=selected||String(state.config.camera_index||0)}
async function startWebcam(){studio.camera=await post('/api/camera/start',{index:Number($('webcamList').value)});await post('/api/settings',{camera_index:Number($('webcamList').value)});toast('Abriendo la cámara USB de esta computadora…');cameraNativeTick()}
async function stopWebcam(){studio.camera=await post('/api/camera/stop');renderCamera()}
function renderCamera(){const img=$('ipCamera'),video=$('webcamVideo'),hint=$('cameraPlaceholder');video.hidden=true;
 const c=studio.camera,live=!!c?.live;img.hidden=!live;hint.hidden=live;
 if(!live){hint.textContent=c?.error||(c?.running?'Esperando imagen de la cámara USB…':'Activa la cámara USB conectada a la PC principal.');img.removeAttribute('src')}
 $('webcamState').textContent=live?'● USB en directo':c?.running?'Conectando…':'Apagada';
}
async function cameraNativeTick(){if(studio.cameraBusy)return;studio.cameraBusy=true;
 try{studio.camera=await get('/api/camera/status');renderCamera();if(studio.camera.live){const r=await fetch('/api/camera.jpg?t='+Date.now(),{cache:'no-store'});if(!r.ok)throw Error('Sin fotograma');const blob=await r.blob(),url=URL.createObjectURL(blob),img=$('ipCamera'),prev=img.dataset.objectUrl;img.src=url;img.dataset.objectUrl=url;if(prev)URL.revokeObjectURL(prev)}}catch(e){studio.camera={live:false,running:false,error:'Sin respuesta de la cámara principal'};renderCamera();console.warn('Cámara USB',e)}finally{studio.cameraBusy=false}
}
function drawHeightmap(){const m=studio.heightmap,cv=$('bedMapCanvas');if(!cv)return;const {ctx:c,w,h}=setupCanvas(cv);c.fillStyle='#141116';c.fillRect(0,0,w,h);c.font='13px Segoe UI';
 if(!m){c.fillStyle='#b9afb2';c.textAlign='center';c.fillText('Importa heightmap.csv o descárgalo desde Duet',w/2,h/2);return}
 const unit=Math.min((w-80)/Math.max(m.nx,1),(h-60)/Math.max(m.ny,1)),x=(w-unit*m.nx)/2,y=22,span=Math.max(.001,m.max-m.min);
 for(let j=0;j<m.ny;j++)for(let i=0;i<m.nx;i++){const v=m.grid[j][i];c.fillStyle=v===null?'#4b4347':`hsl(${220-(v-m.min)/span*220} 70% 52%)`;c.fillRect(x+i*unit,y+(m.ny-1-j)*unit,unit-1,unit-1);if(unit>42&&v!==null){c.fillStyle='#fff';c.textAlign='center';c.fillText(v.toFixed(3),x+(i+.5)*unit,y+(m.ny-j-.5)*unit+4)}}
 c.fillStyle='#c4b7bc';c.textAlign='left';c.fillText(`X → · Y ↑     Azul: ${m.min.toFixed(3)} mm     Rojo: ${m.max.toFixed(3)} mm`,12,h-12)
}
function renderAdvanced(){const m=studio.heightmap;$('bedMapSummary').textContent=m?`${m.name} · ${m.nx} × ${m.ny} puntos · Diferencia ${m.range.toFixed(3)} mm · Media ${m.mean.toFixed(3)} mm · σ ${m.std.toFixed(3)} mm`:'Sin mapa de cama cargado';
 $('journalRows').innerHTML=studio.events.length?studio.events.map(e=>{const s=e.snapshot||{};return `<tr><td>${esc(e.time)}</td><td><b>${esc(e.kind)}</b><br>${esc(e.message)}</td><td>${esc(s.file||'—')}</td><td>${esc(s.line??'—')} / ${esc(s.position??'—')}</td><td>${esc(s.layer??s.estimated_layer??'—')}</td><td><code>${esc(s.text||'')}</code></td></tr>`}).join(''):'<tr><td colspan="6">Los eventos aparecerán cuando conectes Duet.</td></tr>';
 drawHeightmap();
}
async function advancedTick(){if(studio.refreshing)return;studio.refreshing=true;try{const r=await get('/api/advanced');studio.heightmap=r.heightmap;studio.events=r.events;if(state.page==='advanced')renderAdvanced()}catch(e){console.warn(e)}finally{studio.refreshing=false}}
function wireV5(){
 const nav=document.createElement('button');nav.className='nav';nav.dataset.page='advanced';nav.innerHTML='<span>▦</span> Cama y registros';$('nav').append(nav);nav.onclick=()=>navigate('advanced');
 const section=document.createElement('section');section.id='page-advanced';section.className='page';section.innerHTML=`
 <div class="page-intro"><div><span class="section-tag">DIAGNÓSTICO Y CONTINUIDAD</span><h2>Información para decidir.</h2><p>Mapa de cama, incidencias de impresión y puntos de referencia del G-code.</p></div><a class="btn primary" href="/api/events/csv">↓ Exportar eventos CSV</a></div>
 <article class="card"><div class="card-heading"><div><span class="overline">SUPERFICIE MEDIDA</span><h3>Mapa de altura de la cama</h3></div><div class="button-group"><button class="btn outline" id="fetchBedMap">↓ Obtener de Duet</button><button class="btn primary" id="openBedMap">Abrir heightmap.csv</button><input id="bedMapFile" type="file" hidden accept=".csv"></div></div><canvas id="bedMapCanvas" style="width:100%;height:350px"></canvas><p class="muted" id="bedMapSummary"></p><p class="muted">Lectura de mediciones; no modifica la compensación ni calibra la máquina.</p></article>
 <article class="card" style="margin-top:20px"><div class="card-heading"><div><span class="overline">REFERENCIAS PARA RECUPERACIÓN MANUAL</span><h3>Último estado y copia de Duet</h3></div></div><p class="muted">Se guarda un punto de referencia cada 4 segundos mientras hay trabajo activo. La línea corresponde al byte reportado por Duet y puede incluir movimientos encolados. La recuperación se revisa con el operador y el firmware.</p><div class="button-group"><button class="btn outline" id="backupResurrect">Obtener copia de resurrect.g</button><a href="/api/recovery/download" class="btn primary">↓ Descargar paquete de recuperación</a></div></article>
 <article class="card" style="margin-top:20px"><div class="card-heading"><div><span class="overline">REGISTRO PERSISTENTE</span><h3>Eventos y contexto del archivo</h3></div></div><div class="journal-scroll"><table class="journal-table"><thead><tr><th>Fecha</th><th>Evento</th><th>Archivo</th><th>Línea / byte</th><th>Capa</th><th>G-code</th></tr></thead><tbody id="journalRows"></tbody></table></div><p class="muted">La línea se identifica cuando coinciden nombre y tamaño del archivo. Los registros se conservan entre sesiones.</p></article>`;
 document.querySelector('main.content').append(section);
 $('openBedMap').onclick=()=>$('bedMapFile').click();$('bedMapFile').onchange=()=>run(async()=>{const f=$('bedMapFile').files[0];if(!f)return;const r=await post('/api/heightmap/load',{name:f.name,text:await f.text()});studio.heightmap=r.heightmap;renderAdvanced();toast('Mapa de cama cargado')});
 $('fetchBedMap').onclick=()=>run(async()=>{const r=await post('/api/heightmap/fetch');studio.heightmap=r.heightmap;renderAdvanced();toast('Mapa leído de Duet')});
 $('backupResurrect').onclick=()=>run(async()=>{await post('/api/recovery/capture');toast('Copia guardada. Ya puedes descargar el paquete de recuperación.')});
 $('cameraAuto').checked=!!state.config.camera_autostart;
 $('cameraAuto').onchange=()=>run(async()=>{const r=await post('/api/settings',{camera_autostart:$('cameraAuto').checked});state.config=r.config;toast('Preferencia de inicio USB guardada')});
 $('viewMode').onchange=()=>{studio.mode=$('viewMode').value;drawLiveLayers()};
 $('ghostModel').onchange=drawLiveLayers;
 $('warpBed').onchange=drawLiveLayers;$('warpFactor').oninput=drawLiveLayers;
 window.addEventListener('resize',()=>{if(state.page==='advanced')drawHeightmap()});advancedTick();cameraNativeTick();setInterval(advancedTick,3000);setInterval(cameraNativeTick,300)
}
init();
