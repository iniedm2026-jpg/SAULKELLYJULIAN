// Cliente mínimo de Chrome DevTools Protocol (Edge) para recorrer la app y tomar capturas. Solo navega y lee.
// Uso como módulo: const b = await conectarEdge(); await b.captura("x.png"); await b.clic("btnX"); ...
import fs from "node:fs";

export async function conectarEdge(puerto = 9222) {
  const lista = await (await fetch(`http://127.0.0.1:${puerto}/json/list`)).json();
  const pag = lista.find(t => t.type === "page" && /make\.powerapps\.com\/.*canvas/.test(t.url))
    || lista.find(t => t.type === "page" && /apps\.powerapps\.com\/play/.test(t.url))
    || lista.find(t => t.type === "page" && /login\.microsoftonline\.com/.test(t.url))
    || lista.find(t => t.type === "page");
  const ws = new WebSocket(pag.webSocketDebuggerUrl);
  await new Promise((ok, mal) => { ws.onopen = ok; ws.onerror = mal; });
  let id = 0;
  const pend = new Map();
  const eventos = [];
  ws.onmessage = m => {
    const d = JSON.parse(m.data);
    if (d.id && pend.has(d.id)) { const { ok, mal } = pend.get(d.id); pend.delete(d.id); d.error ? mal(new Error(JSON.stringify(d.error))) : ok(d.result); }
    else if (d.method) eventos.push(d);
  };
  const send = (method, params = {}, sessionId) => new Promise((ok, mal) => {
    const i = ++id; pend.set(i, { ok, mal });
    ws.send(JSON.stringify({ id: i, method, params, ...(sessionId ? { sessionId } : {}) }));
  });
  await send("Page.enable");
  await send("Runtime.enable");
  await send("Target.setAutoAttach", { autoAttach: true, waitForDebuggerOnStart: false, flatten: true });

  // Marco de la app: iframe de runtime de Power Apps (fuera de proceso -> sesión propia).
  async function sesionApp() {
    const { targetInfos } = await send("Target.getTargets");
    const fr = targetInfos.filter(t => t.type === "iframe" && /^https:\/\/[^/?]*(runtime|authoring|apps\.powerapps)/i.test(t.url));
    for (const t of fr) {
      const ev = eventos.find(e => e.method === "Target.attachedToTarget" && e.params.targetInfo.targetId === t.targetId);
      if (ev) return ev.params.sessionId;
    }
    return null;
  }
  // Marco de la app dentro del mismo proceso (Studio: iframe "authoring"): mundo aislado en ese frame.
  let ctxApp = null;
  async function contextoApp() {
    if (ctxApp) return ctxApp;
    const { frameTree } = await send("Page.getFrameTree");
    const plano = [];
    const rec = n => { plano.push(n.frame); (n.childFrames || []).forEach(rec); };
    rec(frameTree);
    // Puede haber más de un marco de autoría (uno de precarga, vacío): se usa el que tiene controles de la app.
    const cand = plano.filter(x => /authoring|runtime-app|apps\.powerapps\.com\/play\/|player/i.test(x.url) && x.id !== frameTree.frame.id);
    let mejor = null, max = -1;
    for (const f of cand) {
      const { executionContextId } = await send("Page.createIsolatedWorld", { frameId: f.id, worldName: "capturas", grantUniveralAccess: true });
      const r = await send("Runtime.evaluate", { expression: "document.querySelectorAll('[data-control-name]').length", returnByValue: true, contextId: executionContextId });
      const n = r.result?.value ?? 0;
      if (n > max) { max = n; mejor = executionContextId; }
    }
    if (mejor === null) return null;
    ctxApp = mejor;
    return ctxApp;
  }
  async function evalApp(expr) {
    const s = await sesionApp();
    if (s) {
      const r = await send("Runtime.evaluate", { expression: expr, returnByValue: true, awaitPromise: true }, s);
      return r.result?.value;
    }
    const ctx = await contextoApp();
    const r = await send("Runtime.evaluate", { expression: expr, returnByValue: true, awaitPromise: true, ...(ctx ? { contextId: ctx } : {}) });
    return r.result?.value;
  }
  async function evalPag(expr) {
    const r = await send("Runtime.evaluate", { expression: expr, returnByValue: true, awaitPromise: true });
    return r.result?.value;
  }
  // Posición del iframe de la app dentro de la página.
  async function offsetApp() {
    return (await evalPag(`(() => { const f = [...document.querySelectorAll('iframe')].find(x => /powerapps|runtime|authoring/i.test(x.src) && x.getBoundingClientRect().width > 300); if (!f) return {x:0,y:0}; const r = f.getBoundingClientRect(); return {x:r.x, y:r.y}; })()`)) || { x: 0, y: 0 };
  }
  async function rect(nombre, indice = 0) {
    const r = await evalApp(`(() => { const e = [...document.querySelectorAll('[data-control-name="${nombre}"]')].filter(x => x.getBoundingClientRect().width > 0)[${indice}]; if (!e) return null; const b = e.getBoundingClientRect(); return {x:b.x, y:b.y, w:b.width, h:b.height}; })()`);
    if (!r) return null;
    const o = await offsetApp();
    return { x: r.x + o.x, y: r.y + o.y, w: r.w, h: r.h };
  }
  async function clicXY(x, y) {
    for (const type of ["mouseMoved", "mousePressed", "mouseReleased"])
      await send("Input.dispatchMouseEvent", { type, x, y, button: "left", clickCount: 1 });
  }
  async function clic(nombre, indice = 0) {
    const r = await rect(nombre, indice);
    if (!r) throw new Error(`no encontré ${nombre}[${indice}]`);
    await clicXY(r.x + r.w / 2, r.y + r.h / 2);
    return r;
  }
  async function captura(ruta, clip) {
    const p = { format: "png", captureBeyondViewport: false };
    if (clip) p.clip = { ...clip, scale: 1 };
    const { data } = await send("Page.captureScreenshot", p);
    fs.writeFileSync(ruta, Buffer.from(data, "base64"));
    return ruta;
  }
  async function escribir(texto) { await send("Input.insertText", { text: texto }); }
  async function tecla(nombre) {
    const k = { Enter: { key: "Enter", code: "Enter", windowsVirtualKeyCode: 13 }, Tab: { key: "Tab", code: "Tab", windowsVirtualKeyCode: 9 }, Escape: { key: "Escape", code: "Escape", windowsVirtualKeyCode: 27 } }[nombre];
    await send("Input.dispatchKeyEvent", { type: "keyDown", ...k });
    await send("Input.dispatchKeyEvent", { type: "keyUp", ...k });
  }
  // Archivos para un control de adjuntos: busca el input[type=file] dentro del control.
  async function archivos(nombre, rutas) {
    const s = await sesionApp();
    const ctx = s ? undefined : await contextoApp();
    const r = await send("Runtime.evaluate", { expression: `[...document.querySelectorAll('[data-control-name="${nombre}"] input[type=file]')][0] || null`, ...(ctx ? { contextId: ctx } : {}) }, s || undefined);
    if (!r.result?.objectId) throw new Error("sin input de archivo en " + nombre);
    await send("DOM.enable", {}, s || undefined);
    await send("DOM.setFileInputFiles", { files: rutas, objectId: r.result.objectId }, s || undefined);
  }
  return { send, evalApp, evalPag, rect, clic, clicXY, captura, offsetApp, sesionApp, escribir, tecla, archivos, cerrar: () => ws.close(), url: pag.url };
}
