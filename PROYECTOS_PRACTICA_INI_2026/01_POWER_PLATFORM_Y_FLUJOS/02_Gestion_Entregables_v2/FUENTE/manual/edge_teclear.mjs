// Escribe texto tecla por tecla en el elemento con foco de la copia de Edge (para buscadores que reaccionan a teclas).
import { conectarEdge } from "./cdp.mjs";
const b = await conectarEdge();
const texto = process.argv[2];
if (process.argv[3] === "limpiar") {
  for (let i = 0; i < 40; i++) { await b.send("Input.dispatchKeyEvent", { type: "keyDown", key: "Backspace", code: "Backspace", windowsVirtualKeyCode: 8 }); await b.send("Input.dispatchKeyEvent", { type: "keyUp", key: "Backspace", code: "Backspace", windowsVirtualKeyCode: 8 }); }
}
for (const ch of texto) {
  await b.send("Input.dispatchKeyEvent", { type: "keyDown", key: ch, text: ch, unmodifiedText: ch });
  await b.send("Input.dispatchKeyEvent", { type: "keyUp", key: ch });
  await new Promise(s => setTimeout(s, 60));
}
await new Promise(s => setTimeout(s, 5000));
console.log(await b.evalApp(`[...document.querySelectorAll('[role=option]')].map(x => x.innerText.trim().replace(/\s+/g,' ')).join(' | ')`));
b.cerrar();
