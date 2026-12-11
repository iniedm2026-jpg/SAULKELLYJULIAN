// Comprueba en el editor real que «Luz estroboscópica» aparece en la carpeta Alarma y que se coloca bien. No guarda nada.
import { conectarFirefox } from "./bidi.mjs";
const b = await conectarFirefox();
const esperar = ms => new Promise(s => setTimeout(s, ms));
const hasta = async (fn, ms, paso = 1500) => { const t0 = Date.now(); while (Date.now() - t0 < ms) { const v = await fn(); if (v) return v; await esperar(paso); } return null; };
const clicTexto = async (control, re) => {
  const i = await b.evalApp(`[...document.querySelectorAll('[data-control-name="${control}"]')].filter(x => x.getBoundingClientRect().width > 0).findIndex(x => ${re}.test(x.innerText.trim()))`);
  if (i < 0) return null;
  await b.evalApp(`[...document.querySelectorAll('[data-control-name="${control}"]')].filter(x => x.getBoundingClientRect().width > 0)[${i}].scrollIntoView({block: 'center'})`);
  await esperar(700);
  return b.clicJS(control, i);
};
try {
  await b.send("browsingContext.activate", { context: (await b.pestana()).context });
  await esperar(1000);
  const volver = await b.evalApp(`(() => { const e = [...document.querySelectorAll('[data-control-name]')].find(x => x.getBoundingClientRect().width > 0 && x.innerText.trim() === 'Volver al inicio'); return e ? e.getAttribute('data-control-name') : null; })()`);
  console.log("volver:", volver, JSON.stringify(await b.clicJS(volver)));
  await hasta(() => b.evalApp(`[...document.querySelectorAll('[data-control-name="btnAdjuntosInicio"]')].some(x => x.getBoundingClientRect().width > 0)`), 30000);
  await esperar(3000);
  const idx = await b.evalApp(`[...document.querySelectorAll('[data-control-name="btnAdjuntosInicio"]')].filter(x => x.getBoundingClientRect().width > 0).findIndex(x => { let p = x; for (let k = 0; k < 25 && p; k++) { p = p.parentElement; if (p && /Planta de prueba manual/.test(p.innerText) && !/CH341A/.test(p.innerText)) return true; } return false; })`);
  console.log("tarjeta prueba:", idx, JSON.stringify(await b.clicJS("btnAdjuntosInicio", idx)));
  await hasta(() => b.evalApp(`[...document.querySelectorAll('[data-control-name="Button2"]')].some(x => x.getBoundingClientRect().width > 0)`), 30000);
  await esperar(2000);
  console.log("editar:", JSON.stringify(await b.clicJS("Button2", 0)));
  console.log("editor:", await hasta(() => b.evalApp(`[...document.querySelectorAll('[data-control-name="lblSimNom_3"]')].some(x => x.getBoundingClientRect().width > 0)`), 60000));
  await esperar(8000);
  console.log("carpetas:", await b.evalApp(`[...document.querySelectorAll('[data-control-name="lblSimNom_3"]')].filter(x => x.getBoundingClientRect().width > 0).map(x => x.innerText.trim()).join(' | ')`));
  console.log("abrir Alarma:", JSON.stringify(await clicTexto("lblSimNom_3", "/^Alarma \(/")));
  await esperar(2500);
  console.log("elegir:", JSON.stringify(await clicTexto("lblSimNom_3", "/Luz estrobosc/")));
  await esperar(1500);
  // tocar el plano: centro del lienzo (pasillo del plano de ejemplo)
  const c = await b.evalApp(`(() => { const e = [...document.querySelectorAll('[data-control-name]')].filter(x => /^(imgEditor|imgLienzo|penTrazos|imgPlano|htmlLienzo)/i.test(x.getAttribute('data-control-name')) && x.getBoundingClientRect().width > 300)[0]; if (!e) return null; const r = e.getBoundingClientRect(); return {n: e.getAttribute('data-control-name'), x: r.x + r.width * 0.62, y: r.y + r.height * 0.55}; })()`);
  console.log("lienzo:", JSON.stringify(c));
  if (c) { await b.clicJSxy(c.x, c.y); await esperar(3500); }
  await clicTexto("lblSimNom_3", "/Luz estrobosc/");
  await esperar(1500);
  await b.captura("capturas/dxf_05_editor.png");
} finally { await b.cerrar(); }
