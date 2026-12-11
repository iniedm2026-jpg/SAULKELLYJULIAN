import { conectarEdge } from "./cdp.mjs";
const b = await conectarEdge();
console.log("url:", (await b.evalPag("location.href")).slice(0, 120));
await b.captura("capturas/_estado_edge.png");
b.cerrar();
