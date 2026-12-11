// node ff_jsxy.mjs ctrl#i x,y [ctrl#i x,y ...] [captura:nombre] : elige un control (clic sintético) y toca el punto (x, y)
// de la ventana con un clic sintético dentro del marco de la app.
import { conectarFirefox } from "./bidi.mjs";
const b = await conectarFirefox();
const o = await b.offsetApp();
for (const a of process.argv.slice(2)) {
  if (a.startsWith("captura:")) { await new Promise(s => setTimeout(s, 2500)); await b.captura(`capturas/${a.slice(8)}.png`); console.log("captura", a.slice(8)); continue; }
  if (/^\d+,\d+$/.test(a)) { const [x, y] = a.split(",").map(Number); console.log("toque", a, await b.clicJSxy(x - o.x, y - o.y)); await new Promise(s => setTimeout(s, 2500)); continue; }
  const [n, i] = a.split("#"); console.log("clic", n, JSON.stringify(await b.clicJS(n, Number(i || 0)))); await new Promise(s => setTimeout(s, 1200));
}
await b.cerrar();
