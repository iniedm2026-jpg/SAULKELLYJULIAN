// APP="OPP-S" node preview.mjs  -> trae al frente la pestaña de Studio de esa app, pulsa "Preview the app" (F5) y guarda capturas/_estado.png.
// Solo vista previa: no guarda, no publica, no edita.
import { conectarEdge } from "./cdp.mjs";
const b = await conectarEdge();
await b.send("Page.bringToFront");
await new Promise(s => setTimeout(s, 1500));
const r = await b.evalApp(`(() => { const e = [...document.querySelectorAll('button,[role=button]')].find(x => /^Preview the app/.test(x.getAttribute('aria-label') || '') && x.getBoundingClientRect().width > 0); if (!e) return null; const k = e.getBoundingClientRect(); return {x: k.x + k.width/2, y: k.y + k.height/2}; })()`);
if (!r) { console.log("ya en vista previa o sin botón"); }
else { const o = await b.offsetApp(); await b.clicXY(r.x + o.x, r.y + o.y); console.log("vista previa"); await new Promise(s => setTimeout(s, 8000)); }
await b.captura("D:/ClaudeTemp/PresentacionViernes/capturas/_estado.png");
b.cerrar();
