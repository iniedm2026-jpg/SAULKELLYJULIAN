import { conectarEdge } from "./cdp.mjs";
const b = await conectarEdge();
await b.send("Input.dispatchMouseEvent", { type: "mouseMoved", x: Number(process.argv[2] || 1200), y: Number(process.argv[3] || 1000) });
b.cerrar();
