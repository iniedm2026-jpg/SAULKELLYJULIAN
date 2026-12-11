// Completa el nombre, captura la vista previa y crea el símbolo oficial.
import { conectarFirefox } from "./bidi.mjs";
const b = await conectarFirefox();
const esperar = ms => new Promise(s => setTimeout(s, ms));
const texto = n => b.evalApp(`(() => { const e = [...document.querySelectorAll('[data-control-name="${n}"]')].find(x => x.getBoundingClientRect().width > 0); return e ? e.innerText.trim() : null; })()`);
const hasta = async (fn, ms, paso = 1500) => { const t0 = Date.now(); while (Date.now() - t0 < ms) { const v = await fn(); if (v) return v; await esperar(paso); } return null; };
const verA = n => b.evalApp(`(() => { const e = [...document.querySelectorAll('[data-control-name="${n}"]')].find(x => x.getBoundingClientRect().width > 0); if (e) e.scrollIntoView({block: 'center'}); return !!e; })()`);
try {
  await b.send("browsingContext.activate", { context: (await b.pestana()).context });
  await esperar(1500);
  console.log("nombre:", await b.evalApp(`(() => {
    const i = document.querySelector('[data-control-name="txtOfiNombre"] input'); if (!i) return null;
    i.focus(); const set = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set; set.call(i, ${JSON.stringify(process.argv[2] || "Luz estroboscópica")});
    i.dispatchEvent(new Event('input', { bubbles: true })); i.dispatchEvent(new Event('change', { bubbles: true })); i.blur();
    return i.value; })()`));
  await esperar(1500);
  await verA("lblOfiTit"); await esperar(1200);
  await b.captura("capturas/dxf_02_resultado_arriba.png");
  await verA("lblOfiMsg"); await esperar(1500);
  await b.captura("capturas/dxf_03_vista_previa.png");
  if (process.argv[3] === "crear") {
    console.log("crear:", JSON.stringify(await b.clicJS("btnOfiGuardar")));
    console.log("msg:", await hasta(async () => { const t = await texto("lblOfiMsg"); return t && /Guardado|guardado|Ya hay|No se/.test(t) ? t : null; }, 60000));
    await esperar(2500);
    await b.captura("capturas/dxf_04_creado.png");
  }
} finally { await b.cerrar(); }
