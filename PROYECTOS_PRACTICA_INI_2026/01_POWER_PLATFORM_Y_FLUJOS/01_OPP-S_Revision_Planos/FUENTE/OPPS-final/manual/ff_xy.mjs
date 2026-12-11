// node ff_xy.mjs x,y [x,y ...] : clics sintéticos en coordenadas de la PÁGINA (se restan los 48 px de la barra).
import { conectarFirefox } from "./bidi.mjs";
const b = await conectarFirefox();
const o = await b.offsetApp();
for (const p of process.argv.slice(2)) {
  if (p.startsWith("espera")) { await new Promise(s => setTimeout(s, Number(p.split(":")[1]))); continue; }
  const [x, y] = p.split(",").map(Number);
  console.log(p, await b.clicJSxy(x - o.x, y - o.y));
  await new Promise(s => setTimeout(s, 900));
}
await b.cerrar();
