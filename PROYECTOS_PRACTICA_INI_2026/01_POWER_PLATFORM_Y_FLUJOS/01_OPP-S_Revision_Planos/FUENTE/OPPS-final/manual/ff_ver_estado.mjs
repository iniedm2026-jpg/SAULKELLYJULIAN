import { conectarFirefox } from "./bidi.mjs";
const b = await conectarFirefox();
try {
  console.log("título:", await b.evalPag("document.title"));
  console.log("grupos:", await b.evalApp(`[...document.querySelectorAll('[data-control-name="lblOfiGrupoNom"]')].map(x => JSON.stringify(x.innerText) + (x.getBoundingClientRect().width > 0 ? '' : '(oculto)')).join(' | ')`));
  console.log("nombre:", await b.evalApp(`(() => { const e = document.querySelector('[data-control-name="txtOfiNombre"] input, [data-control-name="txtOfiNombre"] textarea'); return e ? e.value : null; })()`));
  await b.captura("capturas/_estado_ff.png");
} finally { await b.cerrar(); }
