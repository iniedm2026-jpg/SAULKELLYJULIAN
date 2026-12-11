// node teclear.mjs "texto" : escribe tecla por tecla (keyDown/char/keyUp) en el elemento con foco.
import { conectarEdge } from "./cdp.mjs";
const b = await conectarEdge();
for (const ch of process.argv[2]) {
  if (ch === "\b") { await b.send("Input.dispatchKeyEvent", { type: "keyDown", key: "Backspace", code: "Backspace", windowsVirtualKeyCode: 8 }); await b.send("Input.dispatchKeyEvent", { type: "keyUp", key: "Backspace", code: "Backspace", windowsVirtualKeyCode: 8 }); continue; }
  await b.send("Input.dispatchKeyEvent", { type: "keyDown", key: ch, text: ch, unmodifiedText: ch });
  await b.send("Input.dispatchKeyEvent", { type: "keyUp", key: ch });
  await new Promise(s => setTimeout(s, 120));
}
await new Promise(s => setTimeout(s, 4000));
await b.captura("capturas/_crear2.png");
console.log(await b.evalApp(`[...document.querySelectorAll("[role=option]")].filter(x => x.getBoundingClientRect().width > 0).map(x => x.innerText.trim().slice(0,70)).slice(0,12).join(" | ")`));
b.cerrar();
