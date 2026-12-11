// Ejecuta pasos simples en Firefox: node ff_paso.mjs "clic:Combobox2" "espera:1500" "opcion:Completado" "captura:archivo.png" "info"
import { conectarFirefox } from "./bidi.mjs";
const b = await conectarFirefox();
const dormir = ms => new Promise(s => setTimeout(s, ms));
for (const p of process.argv.slice(2)) {
  const [acc, ...resto] = p.split(":"); const arg = resto.join(":");
  if (acc === "clic") { const [n, i] = arg.split("#"); console.log("clic", n, JSON.stringify(await b.clic(n, Number(i || 0)))); }
  else if (acc === "espera") await dormir(Number(arg));
  else if (acc === "opcion") {
    const r = await b.evalApp(`(() => { const e = [...document.querySelectorAll('[role=option], [role=menuitem], li')].find(x => x.innerText && x.innerText.trim() === ${JSON.stringify(arg)} && x.getBoundingClientRect().width > 0); if (!e) return null; const k = e.getBoundingClientRect(); return {x:k.x+k.width/2, y:k.y+k.height/2}; })()`);
    if (!r) { console.log("opción no encontrada:", arg); continue; }
    const o = await b.offsetApp(); await b.clicXY(r.x + o.x, r.y + o.y); console.log("opción", arg);
  }
  else if (acc === "captura") console.log("captura", await b.captura(arg));
  else if (acc === "info") {
    console.log(await b.evalApp(`(document.querySelector('[data-control-name="lblEstadoInicio_1"]')||{}).innerText`));
    console.log("tarjetas:", await b.evalApp(`[...document.querySelectorAll('[data-control-name="Title2"]')].map(x => x.innerText.trim() + ' / ' + ((x.closest('[data-control-name="ctnTarjetaInicio"]')||document).querySelector('[data-control-name="Subtitle3_4"]')||{}).innerText).join(' || ')`));
  }
  else if (acc === "opciones") console.log(await b.evalApp(`[...document.querySelectorAll('[role=option]')].map(x => x.innerText.trim()).join(' | ')`));
}
await b.cerrar();
