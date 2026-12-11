import { conectarEdge } from "./cdp.mjs";
const b = await conectarEdge();
await b.clicXY(1582, 70);
await new Promise(s => setTimeout(s, 8000));
await b.captura("capturas/_estado_edge.png");
b.cerrar();
