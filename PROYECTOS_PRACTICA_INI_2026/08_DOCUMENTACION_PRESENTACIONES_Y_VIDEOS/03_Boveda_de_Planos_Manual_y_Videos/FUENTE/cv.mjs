// Pasos sobre una pestaña del Edge 9222 elegida por texto de URL (TAB=...). Coordenadas CSS.
// node cv.mjs "shot:a.png" "clic:x,y" "dbl:x,y" "mover:x,y" "tecla:Ctrl+A" "texto:hola" "espera:ms" "eval:js" "frente"
import fs from "node:fs";
const filtro = process.env.TAB || "DAHdWgyY2AA";
const t = (await (await fetch("http://127.0.0.1:9222/json/list")).json()).find(x => x.type === "page" && (filtro.startsWith("=") ? x.url === filtro.slice(1) : x.url.includes(filtro)));
if (!t) { console.log("no hay pestaña con", filtro); process.exit(1); }
const ws = new WebSocket(t.webSocketDebuggerUrl); await new Promise(ok => ws.onopen = ok);
let id = 0; const pend = new Map(); const ev = [];
ws.onmessage = m => { const d = JSON.parse(m.data); if (d.id && pend.has(d.id)) { pend.get(d.id)(d); pend.delete(d.id); } else if (d.method) ev.push(d); };
const send = (method, params = {}) => new Promise(ok => { const i = ++id; pend.set(i, ok); ws.send(JSON.stringify({ id: i, method, params })); });
const dormir = ms => new Promise(s => setTimeout(s, ms));
await send("Page.enable"); await send("DOM.enable");
const evalv = async e => { const r = await send("Runtime.evaluate", { expression: e, returnByValue: true, awaitPromise: true }); return r.result?.exceptionDetails ? "ERR " + JSON.stringify(r.result.exceptionDetails).slice(0, 300) : r.result?.result?.value; };
const raton = async (tipo, x, y, n = 1) => send("Input.dispatchMouseEvent", { type: tipo, x, y, button: "left", clickCount: n });
const TECLAS = { Enter: [13, "Enter"], Escape: [27, "Escape"], Delete: [46, "Delete"], Backspace: [8, "Backspace"], Tab: [9, "Tab"], ArrowDown: [40, "ArrowDown"], ArrowUp: [38, "ArrowUp"], ArrowLeft: [37, "ArrowLeft"], ArrowRight: [39, "ArrowRight"], PageDown: [34, "PageDown"], PageUp: [33, "PageUp"], Home: [36, "Home"], End: [35, "End"] };
async function tecla(combo) {
  const partes = combo.split("+"); const k = partes.pop();
  let mod = 0; if (partes.includes("Alt")) mod |= 1; if (partes.includes("Ctrl")) mod |= 2; if (partes.includes("Shift")) mod |= 8;
  let code, key, text;
  if (TECLAS[k]) [code, key] = TECLAS[k]; else { key = k.length === 1 ? k.toLowerCase() : k; code = k.toUpperCase().charCodeAt(0); text = mod & 2 ? undefined : k; }
  const base = { modifiers: mod, windowsVirtualKeyCode: code, key, code: k.length === 1 ? "Key" + k.toUpperCase() : key };
  const cmds = mod & 2 ? ({ c: ["copy"], v: ["paste"], x: ["cut"] })[key] : undefined;
  await send("Input.dispatchKeyEvent", { type: text ? "keyDown" : "rawKeyDown", ...base, ...(text ? { text } : {}), ...(cmds && process.env.CMDS ? { commands: cmds } : {}) });
  await send("Input.dispatchKeyEvent", { type: "keyUp", ...base });
}
for (const p of process.argv.slice(2)) {
  const i = p.indexOf(":"); const acc = i < 0 ? p : p.slice(0, i); const arg = i < 0 ? "" : p.slice(i + 1);
  if (acc === "frente") await send("Page.bringToFront");
  else if (acc === "shot") { const r = await send("Page.captureScreenshot", { format: "png" }); fs.writeFileSync(arg, Buffer.from(r.result.data, "base64")); console.log("captura", arg); }
  else if (acc === "clic" || acc === "dbl" || acc === "mover") {
    const [x, y] = arg.split(",").map(Number);
    await send("Input.dispatchMouseEvent", { type: "mouseMoved", x, y }); await dormir(250);
    if (acc !== "mover") { await raton("mousePressed", x, y, 1); await raton("mouseReleased", x, y, 1); }
    if (acc === "dbl") { await dormir(80); await raton("mousePressed", x, y, 2); await raton("mouseReleased", x, y, 2); }
    console.log(acc, x, y);
  }
  else if (acc === "arrastrar") { const [x1, y1, x2, y2] = arg.split(",").map(Number); await send("Input.dispatchMouseEvent", { type: "mouseMoved", x: x1, y: y1 }); await raton("mousePressed", x1, y1); for (let s = 1; s <= 12; s++) { await send("Input.dispatchMouseEvent", { type: "mouseMoved", x: x1 + (x2 - x1) * s / 12, y: y1 + (y2 - y1) * s / 12, buttons: 1 }); await dormir(40); } await raton("mouseReleased", x2, y2); console.log("arrastre"); }
  else if (acc === "tecla") { await tecla(arg); console.log("tecla", arg); }
  else if (acc === "texto") { await send("Input.insertText", { text: arg }); console.log("texto", arg.length); }
  else if (acc === "espera") await dormir(Number(arg));
  else if (acc === "eval") console.log(JSON.stringify(await evalv(arg)));
  else if (acc === "evalf") console.log(JSON.stringify(await evalv(fs.readFileSync(arg, "utf8"))));
  else if (acc === "subir") { // subir:<ruta>|<x,y del botón que abre el selector>
    const [ruta, xy] = arg.split("|"); const [x, y] = xy.split(",").map(Number);
    await send("Page.setInterceptFileChooserDialog", { enabled: true });
    await send("Input.dispatchMouseEvent", { type: "mouseMoved", x, y }); await raton("mousePressed", x, y); await raton("mouseReleased", x, y);
    for (let k = 0; k < 40 && !ev.some(e => e.method === "Page.fileChooserOpened"); k++) await dormir(250);
    const fc = ev.find(e => e.method === "Page.fileChooserOpened");
    if (!fc) console.log("no se abrió el selector");
    else { const r = await send("DOM.setFileInputFiles", { files: ruta.split(";"), backendNodeId: fc.params.backendNodeId }); console.log("archivos enviados", JSON.stringify(r.error || "ok")); }
    await send("Page.setInterceptFileChooserDialog", { enabled: false });
  }
}
ws.close(); process.exit(0);
