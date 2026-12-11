// node src_img.mjs Control : SVG (decodificado) de la imagen del control.
import { conectarEdge } from "./cdp.mjs";
const b = await conectarEdge();
const sel = `[data-control-name="${process.argv[2]}"] img`;
const s = await b.evalApp(`(() => { const i = [...document.querySelectorAll(${JSON.stringify(sel)})].map(x => x.src).find(x => x.startsWith('data:')); return i || ''; })()`);
console.log(decodeURIComponent(s.replace(/^data:image\/svg\+xml;utf8,/, "")));
b.cerrar();
