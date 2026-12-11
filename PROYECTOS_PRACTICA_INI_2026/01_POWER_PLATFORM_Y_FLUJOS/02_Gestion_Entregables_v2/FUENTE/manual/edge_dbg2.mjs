import { conectarEdge } from "./cdp.mjs";
const b = await conectarEdge();
const r = await b.evalApp(`JSON.stringify([...document.querySelectorAll('*')].filter(function (x) { return x.children.length === 0 && x.textContent && x.textContent.indexOf('Kelly') >= 0; }).slice(0, 10).map(function (x) { var k = x.getBoundingClientRect(); return [x.tagName, x.getAttribute('role'), Math.round(k.x), Math.round(k.y), Math.round(k.width), Math.round(k.height), x.textContent.trim().slice(0, 70)]; }))`);
console.log(r);
b.cerrar();
