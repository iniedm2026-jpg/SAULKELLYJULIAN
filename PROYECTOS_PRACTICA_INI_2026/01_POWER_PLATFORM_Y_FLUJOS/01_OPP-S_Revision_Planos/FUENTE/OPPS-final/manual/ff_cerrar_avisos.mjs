import { conectarFirefox } from "./bidi.mjs";
const b = await conectarFirefox();
const r = await b.evalPag(`(() => { const bs = [...document.querySelectorAll('button,[role=button]')].filter(x => { const k = x.getBoundingClientRect(); return k.width > 0 && k.width < 60 && /close|cerrar|dismiss|descartar/i.test((x.getAttribute('aria-label')||x.title||'')); }); bs.forEach(x => x.click()); return bs.map(x => x.getAttribute('aria-label')); })()`);
console.log(JSON.stringify(r));
await b.cerrar();
