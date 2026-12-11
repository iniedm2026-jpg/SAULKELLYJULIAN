import { conectarFirefox } from "./bidi.mjs";
const b = await conectarFirefox();
try {
  const r = await b.evalApp(`JSON.stringify([...document.querySelectorAll('[data-control-name]')].filter(x => x.getBoundingClientRect().width > 0 && x.innerText && x.innerText.indexOf('Alarma (') === 0).map(x => x.getAttribute('data-control-name')))`);
  console.log("con Alarma:", r);
  const t = await b.evalApp(`JSON.stringify([...new Set([...document.querySelectorAll('[data-control-name]')].map(x => x.getAttribute('data-control-name')))].filter(n => n.indexOf('_3') > 0).slice(0, 200))`);
  console.log("controles _3:", t);
} finally { await b.cerrar(); }
