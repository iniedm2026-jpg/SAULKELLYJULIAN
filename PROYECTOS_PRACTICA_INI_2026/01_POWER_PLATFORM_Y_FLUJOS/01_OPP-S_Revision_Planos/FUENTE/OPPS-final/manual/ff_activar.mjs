import { conectarFirefox } from "./bidi.mjs";
const b = await conectarFirefox();
try {
  const p = await b.pestana();
  await b.send("browsingContext.activate", { context: p.context });
  await new Promise(s => setTimeout(s, 2500));
  console.log("visible:", await b.evalPag("document.visibilityState"));
  console.log("lblOfiTit:", await b.evalApp(`[...document.querySelectorAll('[data-control-name="lblOfiTit"]')].map(x => x.getBoundingClientRect().width + ':' + x.innerText.trim()).join('|')`));
} finally { await b.cerrar(); }
