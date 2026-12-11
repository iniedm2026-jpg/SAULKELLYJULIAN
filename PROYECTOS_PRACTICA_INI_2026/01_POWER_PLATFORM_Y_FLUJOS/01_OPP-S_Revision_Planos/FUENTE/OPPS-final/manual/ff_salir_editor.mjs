import { conectarFirefox } from "./bidi.mjs";
const b = await conectarFirefox();
const esperar = ms => new Promise(s => setTimeout(s, ms));
try {
  await b.send("browsingContext.activate", { context: (await b.pestana()).context });
  console.log("formas:", await b.evalApp(`document.querySelector('[data-control-name="lblFormasTit_3"]')?.innerText.trim()`));
  console.log("inicio:", JSON.stringify(await b.clicJS("btnInicioImg_3")));
  await esperar(5000);
  console.log("en inicio:", await b.evalApp(`[...document.querySelectorAll('[data-control-name="btnSimbolosInicio"]')].some(x => x.getBoundingClientRect().width > 0)`));
} finally { await b.cerrar(); }
