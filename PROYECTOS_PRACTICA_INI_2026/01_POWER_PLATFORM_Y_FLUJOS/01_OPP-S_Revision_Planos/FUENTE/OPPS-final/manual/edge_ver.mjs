// node edge_ver.mjs Control [indice] : desplaza el contenedor hasta mostrar el control (Edge, vista previa).
import { conectarEdge } from "./cdp.mjs";
const b = await conectarEdge();
const [n, i = "0"] = process.argv.slice(2);
console.log(await b.evalApp(`(() => { const e = [...document.querySelectorAll('[data-control-name="${n}"]')].filter(x => x.getBoundingClientRect().width > 0)[${i}]; if (!e) return 'no'; e.scrollIntoView({ block: 'center' }); const k = e.getBoundingClientRect(); return Math.round(k.x) + ',' + Math.round(k.y); })()`));
b.cerrar();
