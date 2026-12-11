// node ff_ver.mjs Control [indice] [bloque] [captura] : desplaza el contenedor hasta mostrar el control y captura.
import { conectarFirefox } from "./bidi.mjs";
const b = await conectarFirefox();
const [n, i = "0", bloque = "start", cap] = process.argv.slice(2);
console.log(await b.evalApp(`(() => { const e = [...document.querySelectorAll('[data-control-name="${n}"]')].filter(x => x.getBoundingClientRect().width > 0)[${i}]; if (!e) return 'no'; e.scrollIntoView({ block: '${bloque}' }); const k = e.getBoundingClientRect(); return Math.round(k.x) + ',' + Math.round(k.y); })()`));
await new Promise(s => setTimeout(s, 1500));
if (cap) { await b.captura(`capturas/${cap}.png`); console.log("captura", cap); }
await b.cerrar();
