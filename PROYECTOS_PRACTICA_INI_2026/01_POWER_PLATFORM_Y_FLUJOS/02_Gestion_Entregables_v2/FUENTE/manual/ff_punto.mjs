// Nombre de los controles de la app que están en un punto de la pantalla (coordenadas de la página).
import { conectarFirefox } from "./bidi.mjs";
const b = await conectarFirefox();
try {
  const o = await b.offsetApp();
  const [x, y] = process.argv.slice(2).map(Number);
  console.log(await b.evalApp(`[...document.querySelectorAll('[data-control-name]')].filter(e => { const k = e.getBoundingClientRect(); return k.width > 0 && ${x - o.x} >= k.x && ${x - o.x} <= k.x + k.width && ${y - o.y} >= k.y && ${y - o.y} <= k.y + k.height; }).map(e => e.getAttribute('data-control-name')).join(' > ')`));
} finally { await b.cerrar(); }
