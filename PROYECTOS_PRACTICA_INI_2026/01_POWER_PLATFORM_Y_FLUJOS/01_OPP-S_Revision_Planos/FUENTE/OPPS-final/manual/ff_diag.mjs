import { conectarFirefox } from "./bidi.mjs";
const b = await conectarFirefox();
try {
  const arbol = await b.send("browsingContext.getTree", {});
  console.log("pestañas:", arbol.contexts.map(c => c.url.slice(0, 90)).join("\n         "));
  const p = await b.pestana(); console.log("usa:", p.url.slice(0, 90));
  console.log("btnNuevoOficialSim:", JSON.stringify(await b.rect("btnNuevoOficialSim")));
  console.log("clic:", JSON.stringify(await b.clicJS("btnNuevoOficialSim")));
  await new Promise(s => setTimeout(s, 3000));
  console.log("lblOfiTit visible:", await b.evalApp(`[...document.querySelectorAll('[data-control-name="lblOfiTit"]')].map(x => x.getBoundingClientRect().width + ':' + x.innerText.trim()).join('|')`));
  console.log("txtOfiNombre:", await b.evalApp(`[...document.querySelectorAll('[data-control-name="txtOfiNombre"]')].map(x => x.getBoundingClientRect().width).join('|')`));
  await b.captura("capturas/_estado_ff.png");
} finally { await b.cerrar(); }
