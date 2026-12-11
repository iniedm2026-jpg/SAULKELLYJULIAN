import { conectarFirefox } from "./bidi.mjs";
const b = await conectarFirefox();
try {
  console.log(await b.evalApp(`[...document.querySelectorAll('[data-control-name]')].filter(x => x.getBoundingClientRect().width > 0 && /^(Alarma \(|Video \(|Control de acceso \()/.test(x.innerText.trim())).map(x => x.getAttribute('data-control-name') + ' = ' + x.innerText.trim().slice(0, 30)).join(' | ')`));
  console.log(await b.evalApp(`[...new Set([...document.querySelectorAll('[data-control-name]')].map(x => x.getAttribute('data-control-name')).filter(n => /Sim|Carp|Lienzo|Editor|img/i.test(n)))].join(', ')`));
} finally { await b.cerrar(); }
