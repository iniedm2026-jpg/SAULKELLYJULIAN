// Grabación breve del tránsito completo del crucero (vía oeste, subida) en el modo «Ver esclusas completas»:
// preparación de los pasos peatonales, nivelación del agua, apertura, entrada, cierre, salida y restitución, con el
// portacontenedores esperando en el extremo superior. Genera fotogramas con una cámara que acompaña cada etapa y los
// codifica en MP4 con ffmpeg (en el PATH o en PM_FFMPEG); los rótulos se dibujan con Python y Pillow (PM_PYTHON).
// Uso (desde fuente\):  node pruebas\grabar_secuencia.mjs [url del HTML] [archivo .mp4]
import path from 'node:path';
import fs from 'node:fs';
import os from 'node:os';
import { spawnSync } from 'node:child_process';
import { pathToFileURL } from 'node:url';
import { launch } from '../herramientas/cdp.mjs';

const url = process.argv[2] || pathToFileURL(path.resolve('..', 'PASAMANOS_PEDRO_MIGUEL.html')).href;
const salida = path.resolve(process.argv[3] || path.resolve('..', 'Capturas', 'transito_crucero_via_oeste.mp4'));
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'pm-video-'));
const W = 1280, H = 720;
const b = await launch({ width: W, height: H });
await b.goto(url);
await b.waitFor('window.PM && PM.modo && PM.modo.actual === "pasamanos" && PM.region && PM.region.listo', 240000);
await b.eval(`PM.tutorial.cerrarInvitacion && PM.tutorial.cerrarInvitacion(); PM.modo.entrarEsclusas()`); await b.sleep(3000);
await b.eval(`PM.op.cmd.elegirBarco('crucero'); PM.op.cmd.multiplicador(30); __sim.motion.speed = 2; PM.op.cmd.transito('crucero')`);
// cámara: junto a la compuerta cuyo paso se está maniobrando; si no, acompañando al barco
await b.eval(`window.__vcam = function(){
  const O=PM.op,B=O.barcos.O,c=O.c,V=O.vias.O;
  const g=O.GS.find(g=>{const k=V.conj[g];return k.tarea||Math.abs(k.esc-k.escObj)>1e-6||(k.detallado&&__sim.motion.dir!==0)});
  if(g){const x=c.xs[g];return [[x+16,9,-24],[x+3,-1,-6]];}
  const y=O.nivelEn('O',B.x);return [[B.x-B.dir*170,y+110,-150],[B.x+B.dir*50,y,10]];
}; 0`);
const frames = []; const t0 = Date.now();
for (let i = 0; i < 2600; i++) {
  const st = await b.eval(`(()=>{const O=PM.op,e=PM.ui.estadoTransito();return {fin:!!(O.auto&&O.auto.pasos[O.auto.paso].fin),corto:e.corto,largo:e.largo,v:O.barco.v/0.514444,mult:O.mult}})()`);
  const data = await b.eval(`(()=>{const T=__sim.THREE,S=__sim,F=S.lock.frame;const [pl,tl]=__vcam();const cam=new T.PerspectiveCamera(55,${W}/${H},0.5,9000);
    const p=new T.Vector3(...pl).applyMatrix4(F),t=new T.Vector3(...tl).applyMatrix4(F);cam.position.copy(p);cam.lookAt(t);cam.updateMatrixWorld();
    const gl=S.three.gl;gl.render(S.three.scene,cam);return gl.domElement.toDataURL('image/jpeg',0.85);})()`);
  const n = String(frames.length).padStart(5, '0');
  fs.writeFileSync(path.join(tmp, `f${n}.jpg`), Buffer.from(data.split(',')[1], 'base64'));
  frames.push({ n, ...st });
  if (st.fin) break;
  await b.sleep(110);
}
await b.close();
fs.writeFileSync(path.join(tmp, 'rotulos.json'), JSON.stringify(frames));
console.log(`${frames.length} fotogramas en ${((Date.now() - t0) / 1000).toFixed(0)} s`);
const py = [
  'import json,os,sys',
  'from PIL import Image,ImageDraw,ImageFont',
  "d=sys.argv[1]; fr=json.load(open(os.path.join(d,'rotulos.json'),encoding='utf-8'))",
  "f1=ImageFont.truetype(r'C:/Windows/Fonts/segoeuib.ttf',28); f2=ImageFont.truetype(r'C:/Windows/Fonts/segoeui.ttf',19)",
  'for x in fr:',
  "    p=os.path.join(d,'f'+x['n']+'.jpg'); im=Image.open(p).convert('RGB'); g=ImageDraw.Draw(im,'RGBA')",
  '    g.rectangle([0,im.height-78,im.width,im.height],fill=(10,20,28,215))',
  "    g.text((22,im.height-70),x['corto'],font=f1,fill=(232,183,100))",
  "    g.text((22,im.height-32),x['largo'][:115]+' · crucero %.1f kn · tiempo x%d' % (x['v'],x['mult']),font=f2,fill=(205,220,228))",
  "    g.text((im.width-260,14),'Esclusas de Pedro Miguel',font=f2,fill=(255,255,255))",
  '    im.save(p,quality=90)',
].join('\n');
fs.writeFileSync(path.join(tmp, 'rotular.py'), py);
const pyExe = process.env.PM_PYTHON || 'python';
let r = spawnSync(pyExe, ['-I', path.join(tmp, 'rotular.py'), tmp], { encoding: 'utf8' });
if (r.status !== 0) console.log('Rótulos no aplicados:', (r.stderr || '').slice(0, 300));
fs.mkdirSync(path.dirname(salida), { recursive: true });
r = spawnSync(process.env.PM_FFMPEG || 'ffmpeg', ['-y', '-v', 'error', '-framerate', '12', '-i', path.join(tmp, 'f%05d.jpg'), '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '25', '-movflags', '+faststart', salida], { encoding: 'utf8' });
if (r.status !== 0) { console.log('ffmpeg falló:', (r.stderr || '').slice(0, 400)); process.exit(1); }
fs.rmSync(tmp, { recursive: true, force: true });
console.log(`Vídeo: ${salida} · ${(fs.statSync(salida).size / 1048576).toFixed(1)} MB · ${(frames.length / 12).toFixed(0)} s`);
