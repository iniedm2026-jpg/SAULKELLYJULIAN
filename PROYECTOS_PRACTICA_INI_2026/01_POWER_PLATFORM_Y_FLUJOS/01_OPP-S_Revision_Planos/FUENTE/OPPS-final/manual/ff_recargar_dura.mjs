import { conectarFirefox } from "./bidi.mjs";
const b = await conectarFirefox();
try {
  const p = await b.pestana();
  await b.send("browsingContext.activate", { context: p.context });
  await b.send("browsingContext.reload", { context: p.context, wait: "complete" }).catch(e => console.log("reload:", e.message));
  const t0 = Date.now(); let n = 0;
  while (Date.now() - t0 < 90000) { n = await b.evalApp(`document.querySelectorAll('[data-control-name="btnSimbolosInicio"]').length`).catch(() => 0); if (n > 0) break; await new Promise(s => setTimeout(s, 3000)); }
  await new Promise(s => setTimeout(s, 6000));
  console.log("inicio listo:", n);
  console.log("símbolos:", JSON.stringify(await b.clicJS("btnSimbolosInicio")));
  const t1 = Date.now();
  while (Date.now() - t1 < 40000) { if (await b.evalApp(`!!document.querySelector('[data-control-name="btnNuevoOficialSim"]')`).catch(() => false)) break; await new Promise(s => setTimeout(s, 1500)); }
  await new Promise(s => setTimeout(s, 5000));
  console.log("ayuda:", (await b.evalApp(`(() => { const e = document.querySelector('[data-control-name="lblOfiAyuda"]'); return e ? e.innerText.slice(0, 60) : '(oculta)'; })()`)));
} finally { await b.cerrar(); }
