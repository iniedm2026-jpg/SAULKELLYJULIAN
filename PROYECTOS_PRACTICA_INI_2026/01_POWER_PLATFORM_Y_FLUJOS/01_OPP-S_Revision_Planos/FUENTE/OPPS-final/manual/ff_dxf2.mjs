// Prueba real PP-18 (ya en «Símbolos del editor»): nuevo símbolo oficial desde un .dxf. Uso: node ff_dxf2.mjs <ruta.dxf> <nombre>
import { conectarFirefox } from "./bidi.mjs";
const [DXF, NOMBRE] = process.argv.slice(2);
const b = await conectarFirefox();
const esperar = ms => new Promise(s => setTimeout(s, ms));
const visible = n => b.evalApp(`[...document.querySelectorAll('[data-control-name="${n}"]')].some(x => x.getBoundingClientRect().width > 0)`).catch(() => false);
const texto = n => b.evalApp(`(() => { const e = [...document.querySelectorAll('[data-control-name="${n}"]')].find(x => x.getBoundingClientRect().width > 0); return e ? e.innerText.trim() : null; })()`);
const hasta = async (fn, ms, paso = 1500) => { const t0 = Date.now(); while (Date.now() - t0 < ms) { const v = await fn(); if (v) return v; await esperar(paso); } return null; };
try {
  await b.send("browsingContext.activate", { context: (await b.pestana()).context });
  await esperar(1500);
  for (let i = 0; i < 3 && !(await visible("txtOfiNombre")); i++) { await b.clicJS("btnNuevoOficialSim"); await hasta(() => visible("txtOfiNombre"), 8000, 800); }
  console.log("formulario oficial:", await visible("txtOfiNombre"));
  console.log("ayuda:", await texto("lblOfiAyuda"));
  await b.clicJS("txtOfiNombre");
  await esperar(500);
  const acc = [];
  for (const ch of NOMBRE) acc.push({ type: "keyDown", value: ch }, { type: "keyUp", value: ch });
  acc.push({ type: "keyDown", value: "\uE004" }, { type: "keyUp", value: "\uE004" });   // Tab: confirma el texto
  await b.send("input.performActions", { context: (await b.pestana()).context, actions: [{ type: "key", id: "teclado", actions: acc }] });
  await esperar(800);
  console.log("nombre:", await b.evalApp(`document.querySelector('[data-control-name="txtOfiNombre"] input')?.value`));
  const grupos = await b.evalApp(`[...document.querySelectorAll('[data-control-name="lblOfiGrupoNom"]')].filter(x => x.getBoundingClientRect().width > 0).map(x => x.innerText.trim())`);
  console.log("grupos:", JSON.stringify(grupos));
  const idx = grupos.findIndex(g => g === "Alarma");
  if (idx >= 0) await b.clicJS("lblOfiGrupoNom", idx);
  await esperar(1500);
  await b.archivos("DataCardValueOfiArch", [DXF]);
  await esperar(2000);
  console.log("msg 1:", await texto("lblOfiMsg"));
  await b.captura("capturas/dxf_01_convirtiendo.png");
  const fin = await hasta(async () => { const t = await texto("lblOfiMsg"); return t && !/Convirtiendo/.test(t) ? t : null; }, 150000, 2000);
  console.log("msg final:", fin);
  await esperar(2500);
  await b.captura("capturas/dxf_02_resultado_arriba.png");
} finally { await b.cerrar(); }
