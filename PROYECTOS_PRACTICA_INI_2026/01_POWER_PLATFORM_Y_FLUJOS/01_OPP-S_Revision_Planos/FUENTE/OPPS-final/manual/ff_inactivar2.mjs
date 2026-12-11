import { conectarFirefox } from "./bidi.mjs";
const b = await conectarFirefox();
const esperar = ms => new Promise(s => setTimeout(s, ms));
const ver = n => b.evalApp(`(() => { const e = [...document.querySelectorAll('[data-control-name="${n}"]')].find(x => x.getBoundingClientRect().width > 0); if (e) e.scrollIntoView({block: 'center'}); return !!e; })()`);
const texto = n => b.evalApp(`(() => { const e = [...document.querySelectorAll('[data-control-name="${n}"]')].find(x => x.getBoundingClientRect().width > 0); return e ? e.innerText.trim() : null; })()`);
try {
  await b.send("browsingContext.activate", { context: (await b.pestana()).context });
  if (!/Luz estrobosc/.test(await texto("lblOfiTit") || "")) throw new Error("el formulario no tiene «Luz estroboscópica»");
  await ver("btnOfiInactivo"); await esperar(1200);
  console.log("inactivo:", JSON.stringify(await b.clicJS("btnOfiInactivo"))); await esperar(1500);
  await ver("btnOfiGuardar"); await esperar(1200);
  console.log("guardar:", JSON.stringify(await b.clicJS("btnOfiGuardar")));
  let m = null; for (let k = 0; k < 30 && !/Guardado/.test(m || ""); k++) { await esperar(2000); m = await texto("lblOfiMsg"); }
  console.log("msg:", m);
  await esperar(2000);
  await b.captura("capturas/dxf_06_inactivo.png");
} finally { await b.cerrar(); }
