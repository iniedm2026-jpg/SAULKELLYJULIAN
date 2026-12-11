import { conectarEdge } from "./cdp.mjs";
const b = await conectarEdge();
console.log(await b.evalPag(`[...document.querySelectorAll('[role=button],button,[aria-label]')].filter(x=>{const r=x.getBoundingClientRect();return r.y>50&&r.y<100&&r.width>0&&r.x>1300}).map(x=>(x.getAttribute('aria-label')||x.title||x.innerText||'').trim()+' @'+Math.round(x.getBoundingClientRect().x)+','+Math.round(x.getBoundingClientRect().y)).join(' | ')`));
b.cerrar();
