// Combobox clásico en la vista previa: abre, escribe la búsqueda tecla por tecla y elige la opción que contiene el texto indicado.
import { conectarEdge } from "./cdp.mjs";
const [ctl, busca, elige] = process.argv.slice(2);
const b = await conectarEdge();
const dormir = ms => new Promise(s => setTimeout(s, ms));
const r = await b.rect(ctl);
// Clic en el área de texto del combobox.
await b.clicXY(r.x + 200, r.y + r.h / 2);
await dormir(1200);
// Seleccionar todo y borrar lo que haya.
await b.send("Input.dispatchKeyEvent", { type: "rawKeyDown", key: "a", code: "KeyA", windowsVirtualKeyCode: 65, modifiers: 2 });
await b.send("Input.dispatchKeyEvent", { type: "keyUp", key: "a", code: "KeyA", windowsVirtualKeyCode: 65, modifiers: 2 });
await b.send("Input.dispatchKeyEvent", { type: "rawKeyDown", key: "Backspace", code: "Backspace", windowsVirtualKeyCode: 8 });
await b.send("Input.dispatchKeyEvent", { type: "keyUp", key: "Backspace", code: "Backspace", windowsVirtualKeyCode: 8 });
await dormir(500);
for (const ch of busca) { await b.send("Input.dispatchKeyEvent", { type: "keyDown", key: ch, text: ch, unmodifiedText: ch }); await b.send("Input.dispatchKeyEvent", { type: "keyUp", key: ch }); await dormir(80); }
await dormir(5000);
const ops = JSON.parse(await b.evalApp(`JSON.stringify([...document.querySelectorAll('[role=option]')].filter(function (x) { return x.getBoundingClientRect().width > 0; }).map(function (x) { var k = x.getBoundingClientRect(); return [k.x + k.width / 2, k.y + k.height / 2, x.textContent.trim().replace(/\s+/g, ' ').slice(0, 90)]; }))`) || "[]");
console.log("opciones:", ops.map(o => o[2]).join(" | "));
const op = ops.find(o => o[2].includes(elige));
if (!op) { console.log("NO ENCONTRADA:", elige); b.cerrar(); process.exit(0); }
const o = await b.offsetApp();
await b.clicXY(op[0] + o.x, op[1] + o.y);
await dormir(1500);
console.log("elegida:", op[2]);
b.cerrar();
