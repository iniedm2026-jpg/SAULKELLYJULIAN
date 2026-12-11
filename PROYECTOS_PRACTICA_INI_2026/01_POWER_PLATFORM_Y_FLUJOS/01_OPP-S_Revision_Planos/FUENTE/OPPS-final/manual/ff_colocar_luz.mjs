import { conectarFirefox } from "./bidi.mjs";
const b = await conectarFirefox();
const esperar = ms => new Promise(s => setTimeout(s, ms));
const clicTexto = async (control, prefijo) => {
  const i = await b.evalApp(`[...document.querySelectorAll('[data-control-name="${control}"]')].filter(x => x.getBoundingClientRect().width > 0).findIndex(x => x.innerText.indexOf(${JSON.stringify(prefijo)}) >= 0)`);
  if (i < 0) return "no está: " + prefijo;
  await b.evalApp(`[...document.querySelectorAll('[data-control-name="${control}"]')].filter(x => x.getBoundingClientRect().width > 0)[${i}].scrollIntoView({block: 'center'})`);
  await esperar(800);
  return JSON.stringify(await b.clicJS(control, i));
};
try {
  await b.send("browsingContext.activate", { context: (await b.pestana()).context });
  await esperar(800);
  console.log("carpeta:", await clicTexto("lblSimCarpeta_3", "Alarma ("));
  await esperar(2500);
  console.log("símbolos Alarma:", await b.evalApp(`[...document.querySelectorAll('[data-control-name="lblSimNom_3"]')].filter(x => x.getBoundingClientRect().width > 0).map(x => x.innerText.trim()).join(' | ')`));
  console.log("elegir:", await clicTexto("lblSimNom_3", "Luz estrobosc"));
  await esperar(1500);
  const c = await b.evalApp(`(() => { const e = document.querySelector('[data-control-name="imgLienzo_3"]'); const r = e.getBoundingClientRect(); return {x: r.x + r.width * 0.66, y: r.y + r.height * 0.62}; })()`);
  console.log("toque:", JSON.stringify(await b.clicJSxy(c.x, c.y)));
  await esperar(4000);
  console.log("estado:", await b.evalApp(`document.querySelector('[data-control-name="lblEstado_3"]')?.innerText.trim()`));
  console.log("formas:", await b.evalApp(`document.querySelector('[data-control-name="lblFormasTit_3"]')?.innerText.trim()`));
  await clicTexto("lblSimNom_3", "Luz estrobosc");
  await esperar(1500);
  await b.captura("capturas/dxf_05_editor.png");
} finally { await b.cerrar(); }
