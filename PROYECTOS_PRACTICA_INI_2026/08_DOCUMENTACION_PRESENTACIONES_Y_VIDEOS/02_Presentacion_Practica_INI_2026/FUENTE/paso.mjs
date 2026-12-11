// Pasos en el navegador (edge = Studio en vista previa, ff = Firefox). Solo clics de navegación y capturas.
// node paso.mjs edge "clic:btnX#0" "espera:2000" "captura:nombre" "opcion:Texto" "info" "tecla:texto" "rect:ctrl"
import { conectarEdge } from "./cdp.mjs";
import { conectarFirefox } from "./bidi.mjs";
const nav = process.argv[2];
const b = nav === "ff" ? await conectarFirefox() : await conectarEdge();
const dormir = ms => new Promise(s => setTimeout(s, ms));
// Zona de la app (sin la barra de Studio / Power Apps).
async function zona() {
  if (nav === "ff") {
    const r = await b.evalPag(`(() => { const f = [...document.querySelectorAll('iframe')].find(x => x.getBoundingClientRect().width > 300); const k = f.getBoundingClientRect(); return {x:k.x, y:k.y, width:k.width, height:k.height}; })()`);
    return r;
  }
  const r = await b.evalApp(`(() => { const e = [...document.querySelectorAll('[data-control-name]')].filter(x => x.getBoundingClientRect().width > 0).sort((a, c) => c.getBoundingClientRect().width * c.getBoundingClientRect().height - a.getBoundingClientRect().width * a.getBoundingClientRect().height)[0]; const k = e.getBoundingClientRect(); return {x:k.x, y:k.y, width:k.width, height:k.height}; })()`);
  const o = await b.offsetApp();
  return { x: Math.max(0, r.x + o.x - 4), y: Math.max(0, r.y + o.y - 4), width: r.width + 8, height: r.height + 8 };
}
for (const p of process.argv.slice(3)) {
  const [acc, ...resto] = p.split(":"); const arg = resto.join(":");
  if (acc === "clic") { const [n, i] = arg.split("#"); console.log("clic", n, JSON.stringify(await b.clic(n, Number(i || 0)))); }
  else if (acc === "xy") { const [x, y] = arg.split(",").map(Number); await b.clicXY(x, y); console.log("xy", x, y); }
  else if (acc === "espera") await dormir(Number(arg));
  else if (acc === "opcion") {
    const r = await b.evalApp(`(() => { const e = [...document.querySelectorAll('[role=option], [role=menuitem], [role=menuitemradio], li')].find(x => x.innerText && x.innerText.trim() === ${JSON.stringify(arg)} && x.getBoundingClientRect().width > 0); if (!e) return null; const k = e.getBoundingClientRect(); return {x:k.x+k.width/2, y:k.y+k.height/2}; })()`);
    if (!r) { console.log("opción no encontrada:", arg); continue; }
    if (nav === "ff") await b.clicJSxy(r.x, r.y);
    else { const o = await b.offsetApp(); await b.clicXY(r.x + o.x, r.y + o.y); }
    console.log("opción", arg);
  }
  else if (acc === "opciones") console.log(await b.evalApp(`[...document.querySelectorAll('[role=option]')].map(x => x.innerText.trim()).join(' | ')`));
  else if (acc === "captura") { const z = await zona(); console.log("captura", await b.captura(`D:/ClaudeTemp/PresentacionViernes/capturas/${arg}.png`, z), JSON.stringify(z)); }
  else if (acc === "pantalla") console.log("pantalla", await b.captura(`D:/ClaudeTemp/PresentacionViernes/capturas/${arg}.png`));
  else if (acc === "rect") { const [n, i] = arg.split("#"); console.log(n, JSON.stringify(await b.rect(n, Number(i || 0)))); }
  else if (acc === "visibles") console.log(await b.evalApp(`[...new Set([...document.querySelectorAll('[data-control-name]')].filter(x => x.getBoundingClientRect().width > 0).map(x => x.getAttribute('data-control-name')))].join(' ')`));
  else if (acc === "escribir") {
    // escribir:Control#i=texto  (clic en el control y escribe)
    const [ctl, texto] = [arg.slice(0, arg.indexOf("=")), arg.slice(arg.indexOf("=") + 1)];
    const [n, i] = ctl.split("#");
    if (nav === "ff") {
      const ok = await b.evalApp(`(() => { const c = [...document.querySelectorAll('[data-control-name="${n}"]')].filter(x => x.getBoundingClientRect().width > 0)[${Number(i || 0)}]; const e = c && (c.matches('input,textarea') ? c : c.querySelector('input:not([type=file]),textarea,[contenteditable=true]')); if (!e) return false; e.focus(); if (e.isContentEditable) { document.execCommand('insertText', false, ${JSON.stringify(texto)}); return true; } const p = Object.getPrototypeOf(e); Object.getOwnPropertyDescriptor(p, 'value').set.call(e, ${JSON.stringify(texto)}); e.dispatchEvent(new Event('input', {bubbles:true})); e.dispatchEvent(new Event('change', {bubbles:true})); return true; })()`);
      console.log("escribir", n, ok);
    } else {
      await b.clic(n, Number(i || 0)); await dormir(400); await b.escribir(texto); console.log("escribir", n);
    }
  }
  else if (acc === "escribirfoco") {
    if (nav === "ff") console.log("escribirfoco", await b.evalApp(`(() => { const e = document.activeElement; if (!e || !('value' in e)) return false; const p = Object.getPrototypeOf(e); Object.getOwnPropertyDescriptor(p, 'value').set.call(e, ${JSON.stringify(arg)}); e.dispatchEvent(new Event('input', {bubbles:true})); e.dispatchEvent(new KeyboardEvent('keyup', {bubbles:true, key:'a'})); e.dispatchEvent(new Event('change', {bubbles:true})); return true; })()`));
    else { await b.escribir(arg); console.log("escribirfoco"); }
  }
  else if (acc === "opcionxy") {
    // opcionxy:texto  -> clic en el elemento visible cuyo texto es exactamente ese
    const r = await b.evalApp(`(() => { const e = [...document.querySelectorAll('[role=option], li, div, span')].filter(x => x.childElementCount === 0 && (x.innerText||'').trim() === ${JSON.stringify(arg)} && x.getBoundingClientRect().width > 0).pop(); if (!e) return null; const k = e.getBoundingClientRect(); return {x:k.x+k.width/2, y:k.y+k.height/2}; })()`);
    if (!r) { console.log("no encontrado:", arg); continue; }
    if (nav === "ff") await b.clicJSxy(r.x, r.y); else { const o = await b.offsetApp(); await b.clicXY(r.x + o.x, r.y + o.y); }
    console.log("opcionxy", arg);
  }
  else if (acc === "tecla") {
    if (nav === "ff") await b.evalApp(`(() => { const e = document.activeElement; for (const t of ['keydown','keypress','keyup']) e.dispatchEvent(new KeyboardEvent(t, {key:'${arg}', code:'${arg}', keyCode: ${arg === "Enter" ? 13 : 9}, which: ${arg === "Enter" ? 13 : 9}, bubbles:true})); return true; })()`);
    else await b.tecla(arg);
    console.log("tecla", arg);
  }
  else if (acc === "archivos") { const [n, rutas] = arg.split("="); await b.archivos(n, rutas.split("|")); console.log("archivos", n, rutas); }
  else if (acc === "texto") console.log(await b.evalApp(`document.body.innerText.slice(0, ${Number(arg) || 1500})`));
}
b.cerrar && await b.cerrar();
