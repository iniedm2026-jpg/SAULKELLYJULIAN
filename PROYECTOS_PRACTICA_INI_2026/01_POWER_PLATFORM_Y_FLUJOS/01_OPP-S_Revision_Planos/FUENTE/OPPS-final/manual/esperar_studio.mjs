// Espera (hasta 3 min) a que Studio termine de cargar la app: hay controles de la app en el marco de autoría.
import { conectarEdge } from "./cdp.mjs";
const b = await conectarEdge();
const t0 = Date.now();
let n = 0;
while (Date.now() - t0 < 180000) {
  try { n = await b.evalApp(`document.querySelectorAll('[data-control-name]').length`) || 0; } catch { n = 0; }
  if (n > 20) break;
  await new Promise(s => setTimeout(s, 3000));
}
console.log("controles:", n, "segundos:", Math.round((Date.now() - t0) / 1000));
await b.captura("capturas/_estado_edge.png");
b.cerrar();
