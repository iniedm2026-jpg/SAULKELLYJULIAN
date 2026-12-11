// Cliente mínimo de WebDriver BiDi (Firefox) con la misma interfaz que cdp.mjs. Solo navega y lee.
import fs from "node:fs";

export async function conectarFirefox(puerto = 9223) {
  const ws = new WebSocket(`ws://127.0.0.1:${puerto}/session`);
  await new Promise((ok, mal) => { ws.onopen = ok; ws.onerror = mal; });
  let id = 0;
  const pend = new Map();
  ws.onmessage = m => {
    const d = JSON.parse(m.data);
    if (d.id && pend.has(d.id)) { const { ok, mal } = pend.get(d.id); pend.delete(d.id); d.type === "error" ? mal(new Error(`${d.error}: ${d.message}`)) : ok(d.result); }
  };
  const send = (method, params = {}) => new Promise((ok, mal) => {
    const i = ++id; pend.set(i, { ok, mal });
    ws.send(JSON.stringify({ id: i, method, params }));
  });
  await send("session.new", { capabilities: {} });
  // Firefox no cierra la sesión al cortarse la conexión: si el script falla, se cierra aquí.
  const fin = async e => { try { await send("session.end", {}); } catch {} if (e) { console.error(e); process.exit(1); } };
  process.on("uncaughtException", fin);
  process.on("unhandledRejection", fin);

  async function arbol() { return (await send("browsingContext.getTree", {})).contexts; }
  // Pestaña con la app (o la primera).
  async function pestana() {
    const c = await arbol();
    return (c.find(x => /powerapps/.test(x.url)) || c[0]);
  }
  async function marcoApp() {
    const p = await pestana();
    const plano = [];
    const rec = l => l.forEach(x => { plano.push(x); rec(x.children || []); });
    rec(p.children || []);
    return plano.find(x => /runtime|apps\.powerapps\.com\/.*(app|player)|powerapps/i.test(x.url) && x.url !== p.url) || plano[0] || p;
  }
  async function evalEn(context, expr) {
    const r = await send("script.evaluate", { expression: `JSON.stringify((() => { return ${expr}; })())`, target: { context }, awaitPromise: true, resultOwnership: "none" });
    if (r.type === "exception") throw new Error(r.exceptionDetails?.text || "excepción");
    const v = r.result?.value;
    return v === undefined || v === "undefined" ? undefined : JSON.parse(v);
  }
  const evalPag = async expr => evalEn((await pestana()).context, expr);
  const evalApp = async expr => evalEn((await marcoApp()).context, expr);
  async function offsetApp() {
    return (await evalPag(`(() => { const f = [...document.querySelectorAll('iframe')].find(x => x.getBoundingClientRect().width > 300); if (!f) return {x:0,y:0}; const r = f.getBoundingClientRect(); return {x:r.x, y:r.y}; })()`)) || { x: 0, y: 0 };
  }
  async function rect(nombre, indice = 0) {
    const r = await evalApp(`(() => { const e = [...document.querySelectorAll('[data-control-name="${nombre}"]')].filter(x => x.getBoundingClientRect().width > 0)[${indice}]; if (!e) return null; const b = e.getBoundingClientRect(); return {x:b.x, y:b.y, w:b.width, h:b.height}; })()`);
    if (!r) return null;
    const o = await offsetApp();
    return { x: r.x + o.x, y: r.y + o.y, w: r.w, h: r.h };
  }
  async function clicXY(x, y) {
    const p = await pestana();
    await send("input.performActions", { context: p.context, actions: [{ type: "pointer", id: "raton", parameters: { pointerType: "mouse" },
      actions: [{ type: "pointerMove", x: Math.round(x), y: Math.round(y), origin: "viewport" }, { type: "pointerDown", button: 0 }, { type: "pause", duration: 60 }, { type: "pointerUp", button: 0 }] }] });
  }
  // Clic sintético dentro del marco de la app sobre el elemento visible en el centro del control.
  async function clicJS(nombre, indice = 0, dx = 0.5, dy = 0.5) {
    return await evalApp(`(() => {
      const c = [...document.querySelectorAll('[data-control-name="${nombre}"]')].filter(x => x.getBoundingClientRect().width > 0)[${indice}];
      if (!c) return null;
      const k = c.getBoundingClientRect(); const x = k.x + k.width * ${dx}, y = k.y + k.height * ${dy};
      const e = document.elementFromPoint(x, y) || c;
      const o = { bubbles: true, cancelable: true, composed: true, clientX: x, clientY: y, view: window, button: 0, buttons: 1, pointerId: 1, pointerType: 'mouse', isPrimary: true };
      e.dispatchEvent(new PointerEvent('pointerover', o)); e.dispatchEvent(new PointerEvent('pointerenter', o)); e.dispatchEvent(new MouseEvent('mouseover', o));
      e.dispatchEvent(new PointerEvent('pointerdown', o)); e.dispatchEvent(new MouseEvent('mousedown', o));
      if (e.focus) e.focus();
      e.dispatchEvent(new PointerEvent('pointerup', { ...o, buttons: 0 })); e.dispatchEvent(new MouseEvent('mouseup', { ...o, buttons: 0 }));
      e.dispatchEvent(new MouseEvent('click', { ...o, buttons: 0 }));
      return { x: k.x, y: k.y, w: k.width, h: k.height, tag: e.tagName };
    })()`);
  }
  // Clic sintético en un punto (coordenadas del marco de la app).
  async function clicJSxy(x, y) {
    return await evalApp(`(() => {
      const e = document.elementFromPoint(${x}, ${y}); if (!e) return null;
      const o = { bubbles: true, cancelable: true, composed: true, clientX: ${x}, clientY: ${y}, view: window, button: 0, buttons: 1, pointerId: 1, pointerType: 'mouse', isPrimary: true };
      e.dispatchEvent(new PointerEvent('pointerover', o)); e.dispatchEvent(new MouseEvent('mouseover', o));
      e.dispatchEvent(new PointerEvent('pointerdown', o)); e.dispatchEvent(new MouseEvent('mousedown', o)); if (e.focus) e.focus();
      e.dispatchEvent(new PointerEvent('pointerup', { ...o, buttons: 0 })); e.dispatchEvent(new MouseEvent('mouseup', { ...o, buttons: 0 }));
      e.dispatchEvent(new MouseEvent('click', { ...o, buttons: 0 }));
      return e.tagName;
    })()`);
  }
  async function clic(nombre, indice = 0) {
    const r = await clicJS(nombre, indice);
    if (!r) throw new Error(`no encontré ${nombre}[${indice}]`);
    return r;
  }
  async function captura(ruta, clip) {
    const p = await pestana();
    const params = { context: p.context, origin: "viewport" };
    if (clip) params.clip = { type: "box", x: clip.x, y: clip.y, width: clip.width, height: clip.height };
    const { data } = await send("browsingContext.captureScreenshot", params);
    fs.writeFileSync(ruta, Buffer.from(data, "base64"));
    return ruta;
  }
  async function viewport(width, height) { const p = await pestana(); await send("browsingContext.setViewport", { context: p.context, viewport: { width, height } }); }
  async function navegar(url) { const p = await pestana(); await send("browsingContext.navigate", { context: p.context, url, wait: "complete" }); }
  // Archivos para un control de adjuntos (input[type=file] dentro del control): WebDriver BiDi input.setFiles.
  async function archivos(nombre, rutas) {
    const m = await marcoApp();
    const r = await send("script.evaluate", { expression: `[...document.querySelectorAll('[data-control-name="${nombre}"] input[type=file]')][0]`, target: { context: m.context }, awaitPromise: false, resultOwnership: "root" });
    if (!r.result?.sharedId) throw new Error("sin input de archivo en " + nombre);
    await send("input.setFiles", { context: m.context, element: { sharedId: r.result.sharedId }, files: rutas });
  }
  return { archivos, send, arbol, pestana, marcoApp, evalApp, evalPag, offsetApp, rect, clic, clicXY, clicJS, clicJSxy, captura, viewport, navegar, cerrar: async () => { try { await send("session.end", {}); } catch {} ws.close(); } };
}
