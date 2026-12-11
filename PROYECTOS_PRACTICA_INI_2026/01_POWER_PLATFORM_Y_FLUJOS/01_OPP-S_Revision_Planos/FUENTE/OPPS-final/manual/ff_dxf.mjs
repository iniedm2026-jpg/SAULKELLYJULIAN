// Prueba real de PP-18 en Firefox (Kelly, OPPS): nuevo símbolo oficial desde un .dxf de AutoCAD, con capturas.
// Uso: node ff_dxf.mjs <ruta.dxf>
import { conectarFirefox } from "./bidi.mjs";
const DXF = process.argv[2];
const b = await conectarFirefox();
const esperar = ms => new Promise(s => setTimeout(s, ms));
const texto = async n => b.evalApp(`(() => { const e = [...document.querySelectorAll('[data-control-name="${n}"]')].find(x => x.getBoundingClientRect().width > 0); return e ? e.innerText.trim() : null; })()`);
const hasta = async (fn, ms, paso = 1500) => { const t0 = Date.now(); while (Date.now() - t0 < ms) { const v = await fn(); if (v) return v; await esperar(paso); } return null; };
try {
  /*
  await b.send("browsingContext.reload", { context: p.context, wait: "complete" }).catch(e => console.log("reload:", e.message));
  */
  await esperar(5000);
  console.log("símbolos:", JSON.stringify(await b.clicJS("btnSimbolosInicio")));
  console.log("pantalla:", await hasta(() => b.evalApp(`!!document.querySelector('[data-control-name="btnNuevoOficialSim"]')`).catch(() => false), 40000));
  await esperar(4000);
  console.log("nuevo oficial:", JSON.stringify(await b.clicJS("btnNuevoOficialSim")));
  await esperar(2500);
  // Nombre
  await b.clicJS("txtOfiNombre");
  await esperar(400);
  const acciones = [];
  for (const ch of "Luz estroboscópica") acciones.push({ type: "keyDown", value: ch }, { type: "keyUp", value: ch });
  await b.send("input.performActions", { context: (await b.pestana()).context, actions: [{ type: "key", id: "teclado", actions: acciones }] });
  await esperar(800);
  // Grupo «Alarma»
  const idx = await b.evalApp(`[...document.querySelectorAll('[data-control-name="lblOfiGrupoNom"]')].filter(x => x.getBoundingClientRect().width > 0).findIndex(x => x.innerText.trim() === 'Alarma')`);
  console.log("grupo Alarma índice", idx, JSON.stringify(await b.clicJS("lblOfiGrupoNom", idx)));
  await esperar(1500);
  // Archivo .dxf
  await b.archivos("DataCardValueOfiArch", [DXF]);
  await esperar(2500);
  console.log("msg 1:", await texto("lblOfiMsg"));
  await b.captura("capturas/dxf_01_convirtiendo.png");
  const fin = await hasta(async () => { const t = await texto("lblOfiMsg"); return t && !/Convirtiendo/.test(t) ? t : null; }, 150000, 2000);
  console.log("msg final:", fin);
  await esperar(2500);
  await b.captura("capturas/dxf_02_resultado_arriba.png");
} finally { await b.cerrar(); }
