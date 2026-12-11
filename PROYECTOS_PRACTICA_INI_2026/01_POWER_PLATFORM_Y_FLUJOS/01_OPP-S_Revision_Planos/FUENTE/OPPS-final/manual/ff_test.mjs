import { conectarFirefox } from "./bidi.mjs";
const b = await conectarFirefox();
const p = await b.pestana();
console.log("ctx", p.context, (await b.marcoApp()).url.slice(0, 80));
const r = await b.rect("Combobox2");
console.log("rect", JSON.stringify(r));
// Prueba 1: acciones de puntero
await b.clicXY(r.x + r.w / 2, r.y + r.h / 2);
await new Promise(s => setTimeout(s, 1500));
console.log("listbox tras clic:", await b.evalApp(`document.querySelectorAll('[role=listbox],[role=option]').length`));
console.log("elemento en punto:", await b.evalApp(`(() => { const e = document.elementFromPoint(${r.w / 2 + (await b.evalApp(`document.querySelector('[data-control-name="Combobox2"]').getBoundingClientRect().x`))}, ${(await b.evalApp(`document.querySelector('[data-control-name="Combobox2"]').getBoundingClientRect().y`)) + r.h / 2}); return e ? e.tagName + ' ' + (e.className||'').toString().slice(0,80) + ' ' + (e.getAttribute('role')||'') : null; })()`));
await b.cerrar();
