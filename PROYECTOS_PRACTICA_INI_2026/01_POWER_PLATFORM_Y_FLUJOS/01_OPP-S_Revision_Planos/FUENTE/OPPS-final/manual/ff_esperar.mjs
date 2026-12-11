// Espera (hasta 85 s) a que la app cargue en Firefox (controles en el marco) y captura.
import { conectarFirefox } from "./bidi.mjs";
const b = await conectarFirefox();
const t0 = Date.now(); let n = 0, url = "";
while (Date.now() - t0 < 85000) {
  try { url = (await b.pestana()).url; n = await b.evalApp(`document.querySelectorAll('[data-control-name]').length`) || 0; } catch { n = 0; }
  if (n > 20) break;
  await new Promise(s => setTimeout(s, 3000));
}
console.log("controles:", n, "s:", Math.round((Date.now() - t0) / 1000), url.slice(0, 90));
await b.captura("capturas/_estado_ff.png");
await b.cerrar();
