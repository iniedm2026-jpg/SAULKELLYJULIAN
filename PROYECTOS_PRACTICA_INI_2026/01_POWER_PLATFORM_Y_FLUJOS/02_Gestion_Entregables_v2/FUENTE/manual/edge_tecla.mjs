import { conectarEdge } from "./cdp.mjs";
const b = await conectarEdge();
const mapa = { ArrowDown: 40, Enter: 13, Escape: 27, Tab: 9, End: 35 };
for (const k of process.argv.slice(2)) {
  await b.send("Input.dispatchKeyEvent", { type: "rawKeyDown", key: k, code: k, windowsVirtualKeyCode: mapa[k] });
  await b.send("Input.dispatchKeyEvent", { type: "keyUp", key: k, code: k, windowsVirtualKeyCode: mapa[k] });
  await new Promise(s => setTimeout(s, 400));
}
await new Promise(s => setTimeout(s, 4000));
console.log(await b.evalApp(`JSON.stringify([...document.querySelectorAll('[role=option]')].map(function (x) { var k = x.getBoundingClientRect(); return [Math.round(k.x), Math.round(k.y), x.textContent.trim().replace(/\s+/g, ' ').slice(0, 80)]; }))`));
b.cerrar();
