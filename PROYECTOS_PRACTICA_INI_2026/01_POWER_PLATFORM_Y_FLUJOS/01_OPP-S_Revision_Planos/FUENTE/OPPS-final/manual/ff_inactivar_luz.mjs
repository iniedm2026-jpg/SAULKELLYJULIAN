// Deja inactivo el símbolo de prueba «Luz estroboscópica» (grupo Alarma) y captura el resultado.
import { conectarFirefox } from "./bidi.mjs";
const b = await conectarFirefox();
const esperar = ms => new Promise(s => setTimeout(s, ms));
const hasta = async (fn, ms, paso = 1500) => { const t0 = Date.now(); while (Date.now() - t0 < ms) { const v = await fn(); if (v) return v; await esperar(paso); } return null; };
const indice = (c, txt) => b.evalApp(`[...document.querySelectorAll('[data-control-name="${c}"]')].filter(x => x.getBoundingClientRect().width > 0).findIndex(x => x.innerText.indexOf(${JSON.stringify(txt)}) >= 0)`);
const texto = n => b.evalApp(`(() => { const e = [...document.querySelectorAll('[data-control-name="${n}"]')].find(x => x.getBoundingClientRect().width > 0); return e ? e.innerText.trim() : null; })()`);
try {
  await b.send("browsingContext.activate", { context: (await b.pestana()).context });
  await b.clicJS("btnSimbolosInicio");
  await hasta(() => b.evalApp(`!!document.querySelector('[data-control-name="btnNuevoOficialSim"]')`), 40000);
  await esperar(4000);
  const tab = await b.evalApp(`(() => { const e = [...document.querySelectorAll('[data-control-name]')].find(x => x.getBoundingClientRect().width > 0 && x.innerText.trim() === 'Grupos y símbolos oficiales'); return e ? e.getAttribute('data-control-name') : null; })()`);
  console.log("pestaña:", tab, JSON.stringify(await b.clicJS(tab)));
  await esperar(2500);
  let i = await indice("lblSimArbolNom", "Luz estrobosc");
  if (i < 0) { const g = await indice("lblSimArbolNom", "Alarma ("); console.log("abrir Alarma:", JSON.stringify(await b.clicJS("lblSimArbolNom", g))); await esperar(2500); i = await indice("lblSimArbolNom", "Luz estrobosc"); }
  await b.evalApp(`[...document.querySelectorAll('[data-control-name="lblSimArbolNom"]')].filter(x => x.getBoundingClientRect().width > 0)[${i}].scrollIntoView({block: 'center'})`);
  await esperar(800);
  console.log("símbolo:", i, JSON.stringify(await b.clicJS("lblSimArbolNom", i)));
  await esperar(3000);
  console.log("título:", await texto("lblOfiTit"));
  if (!/Luz estrobosc/.test(await texto("lblOfiTit") || "")) throw new Error("no se abrió el símbolo correcto");
  await b.clicJS("btnOfiInactivo"); await esperar(1200);
  await b.clicJS("btnOfiGuardar");
  console.log("msg:", await hasta(async () => { const t = await texto("lblOfiMsg"); return t && /Guardado/.test(t) ? t : null; }, 60000));
  await esperar(2500);
  await b.captura("capturas/dxf_06_inactivo.png");
} finally { await b.cerrar(); }
