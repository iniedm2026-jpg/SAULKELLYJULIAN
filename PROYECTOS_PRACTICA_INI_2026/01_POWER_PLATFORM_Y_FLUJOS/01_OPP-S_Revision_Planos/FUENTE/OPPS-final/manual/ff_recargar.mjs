// Recarga la app en la pestaña de Firefox y espera a que haya controles.
import { conectarFirefox } from "./bidi.mjs";
const b = await conectarFirefox();
const p = await b.pestana();
await b.send("browsingContext.reload", { context: p.context, wait: "complete" }).catch(e => console.log("reload:", e.message));
const t0 = Date.now(); let n = 0;
while (Date.now() - t0 < 80000) { try { n = await b.evalApp(`document.querySelectorAll('[data-control-name]').length`) || 0; } catch { n = 0; } if (n > 20) break; await new Promise(s => setTimeout(s, 3000)); }
console.log("controles:", n, "s:", Math.round((Date.now() - t0) / 1000));
await new Promise(s => setTimeout(s, 4000));
await b.captura("capturas/_estado_ff.png");
await b.cerrar();
