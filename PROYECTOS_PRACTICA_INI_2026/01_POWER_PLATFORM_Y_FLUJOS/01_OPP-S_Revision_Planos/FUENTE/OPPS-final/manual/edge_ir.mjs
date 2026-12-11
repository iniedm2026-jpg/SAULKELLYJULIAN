// node edge_ir.mjs <url> : lleva la pestaña de la ventana de depuración (9222) a la URL y muestra adónde llegó.
import { conectarEdge } from "./cdp.mjs";
const b = await conectarEdge();
await b.evalPag(`location.href = ${JSON.stringify(process.argv[2])}`).catch(() => {});
await new Promise(s => setTimeout(s, 25000));
console.log("url:", (await b.evalPag("location.href")).slice(0, 140));
console.log("titulo:", await b.evalPag("document.title"));
await b.captura("capturas/_estado_edge.png");
b.cerrar();
