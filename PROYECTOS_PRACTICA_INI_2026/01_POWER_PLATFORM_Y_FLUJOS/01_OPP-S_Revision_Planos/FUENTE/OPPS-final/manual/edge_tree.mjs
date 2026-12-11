import { conectarEdge } from "./cdp.mjs";
const b = await conectarEdge();
const { frameTree } = await b.send("Page.getFrameTree");
const rec = (n, d) => { console.log(" ".repeat(d * 2) + n.frame.id.slice(0, 8) + " " + n.frame.url.slice(0, 120)); (n.childFrames || []).forEach(c => rec(c, d + 1)); };
rec(frameTree, 0);
const muestra = await b.evalApp(`(() => { const e = [...document.querySelectorAll('*')].find(x => x.childElementCount === 0 && (x.textContent||'').trim() === 'Crear nuevo proyecto'); if (!e) return 'no: ' + document.title + ' ' + document.body.innerText.slice(0,200); let p = e, out = []; for (let i = 0; i < 8 && p; i++) { out.push(p.tagName + ' ' + [...p.attributes].map(a => a.name + '=' + String(a.value).slice(0,40)).join(' ')); p = p.parentElement; } return out.join('\n'); })()`);
console.log(muestra);
b.cerrar();
