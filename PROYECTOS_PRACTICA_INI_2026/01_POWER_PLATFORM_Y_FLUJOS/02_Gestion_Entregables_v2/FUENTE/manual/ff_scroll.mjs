// Lleva al inicio (o al final) el contenedor con desplazamiento que contiene el control indicado.
import { conectarFirefox } from "./bidi.mjs";
const b = await conectarFirefox();
try {
  console.log(await b.evalApp(`(() => { let e = document.querySelector('[data-control-name="${process.argv[2]}"]'); let n = 0; while (e) { if (e.scrollHeight > e.clientHeight + 4 && getComputedStyle(e).overflowY !== 'visible') { e.scrollTop = ${process.argv[3] === "fin" ? "e.scrollHeight" : "0"}; n++; } e = e.parentElement; } return n; })()`));
} finally { await b.cerrar(); }
