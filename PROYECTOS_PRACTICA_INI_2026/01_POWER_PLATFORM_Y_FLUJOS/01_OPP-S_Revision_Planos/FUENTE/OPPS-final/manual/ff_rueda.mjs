// node ff_rueda.mjs x y dy [captura] : rueda del mouse en Firefox sobre (x, y) de la ventana y captura opcional.
import { conectarFirefox } from "./bidi.mjs";
const b = await conectarFirefox();
const p = await b.pestana();
const [x, y, dy] = process.argv.slice(2, 5).map(Number);
await b.send("input.performActions", { context: p.context, actions: [{ type: "wheel", id: "rueda", actions: [{ type: "scroll", x, y, deltaX: 0, deltaY: dy, origin: "viewport" }] }] });
await new Promise(s => setTimeout(s, 1500));
if (process.argv[5]) { await b.captura(`capturas/${process.argv[5]}.png`); console.log("captura", process.argv[5]); }
await b.cerrar();
