// Lista los botones de la barra superior de Studio (para encontrar "Play"/vista previa) en la pestaña APP.
import { conectarEdge } from "./cdp.mjs";
const b = await conectarEdge();
await b.send("Page.bringToFront");
await new Promise(s => setTimeout(s, 1500));
const r = await b.evalApp(`(() => {
  const out = [];
  const visita = (raiz) => {
    for (const e of raiz.querySelectorAll('*')) {
      if (e.shadowRoot) visita(e.shadowRoot);
      const k = e.getBoundingClientRect();
      if (k.y < 0 || k.y > 90 || k.width < 8 || k.width > 400) continue;
      const l = e.getAttribute('aria-label') || e.getAttribute('title') || '';
      if (l && (e.tagName === 'BUTTON' || e.getAttribute('role') === 'button' || e.getAttribute('role') === 'menuitem')) out.push(l.slice(0,40) + ' @' + Math.round(k.x + k.width/2) + ',' + Math.round(k.y + k.height/2));
    }
  };
  visita(document);
  return out.join(' | ');
})()`);
console.log(r);
console.log("viewport", JSON.stringify(await b.evalPag("({w: innerWidth, h: innerHeight, dpr: devicePixelRatio})")));
b.cerrar();
