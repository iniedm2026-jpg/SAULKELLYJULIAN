import { conectarEdge } from "./cdp.mjs";
const b = await conectarEdge();
console.log(await b.evalApp(`(() => { const e = [...document.querySelectorAll('[data-control-name="${process.argv[2]}"]')].find(x => x.getBoundingClientRect().width > 0); if (!e) return 'no'; e.scrollIntoView({block: '${process.argv[3] || "center"}'}); return 'ok'; })()`));
b.cerrar();
