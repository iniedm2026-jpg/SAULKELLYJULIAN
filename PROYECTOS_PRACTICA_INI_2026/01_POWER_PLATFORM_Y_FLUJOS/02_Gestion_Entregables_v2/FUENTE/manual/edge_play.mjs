// Entra en vista previa de Studio (botón "Preview the app") y toma una captura.
import { conectarEdge } from "./cdp.mjs";
const b = await conectarEdge();
await b.send("Page.bringToFront");
const r = await b.evalApp(`(() => { const e = [...document.querySelectorAll('button')].find(x => /^Preview the app/.test(x.getAttribute('aria-label') || '')); const k = e.getBoundingClientRect(); return {x: k.x + k.width/2, y: k.y + k.height/2}; })()`);
const o = await b.offsetApp();
await b.clicXY(r.x + o.x, r.y + o.y);
await new Promise(s => setTimeout(s, 8000));
await b.captura("capturas/_estado_edge.png");
console.log("controles visibles:", await b.evalApp(`[...document.querySelectorAll('[data-control-name]')].filter(x => x.getBoundingClientRect().width > 0).length`));
b.cerrar();
