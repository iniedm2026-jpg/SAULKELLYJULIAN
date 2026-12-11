// node rueda.mjs x y dy [captura] : gira la rueda del mouse sobre (x, y) y, si se indica, captura la zona de la app.
import { conectarEdge } from "./cdp.mjs";
const b = await conectarEdge();
const [x, y, dy] = process.argv.slice(2, 5).map(Number);
await b.send("Input.dispatchMouseEvent", { type: "mouseMoved", x, y });
await b.send("Input.dispatchMouseEvent", { type: "mouseWheel", x, y, deltaX: 0, deltaY: dy });
await new Promise(s => setTimeout(s, 1500));
if (process.argv[5]) { await b.captura(`capturas/${process.argv[5]}.png`, { x: 0, y: 98.5, width: 1919, height: 947 }); console.log("captura", process.argv[5]); }
b.cerrar();
