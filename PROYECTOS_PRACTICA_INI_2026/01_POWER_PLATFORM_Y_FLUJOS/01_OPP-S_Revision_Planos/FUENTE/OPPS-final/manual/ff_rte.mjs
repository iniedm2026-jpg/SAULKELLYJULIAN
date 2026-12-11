// Escribe en el editor de texto enriquecido (iframe de CKEditor) y adjunta un archivo con input.setFiles.
// node ff_rte.mjs "texto" [ControlAdjuntos=ruta]
import { conectarFirefox } from "./bidi.mjs";
const b = await conectarFirefox();
const texto = process.argv[2];
const app = await b.marcoApp();
const t = await b.arbol();
const plano = []; const rec = l => l.forEach(x => { plano.push(x); rec(x.children || []); }); rec(t);
const hijos = plano.filter(x => x.parent === app.context || (app.children || []).some(c => c.context === x.context));
const cand = (await b.send("browsingContext.getTree", { root: app.context })).contexts[0].children || [];
console.log("subcontextos:", cand.map(c => c.url.slice(0, 40)).join(" | "));
if (texto) {
  for (const c of cand) {
    const r = await b.send("script.evaluate", { target: { context: c.context }, awaitPromise: false, resultOwnership: "none",
      expression: `(() => { const bd = document.body; if (!bd || !bd.isContentEditable) return 'no editable'; bd.focus(); document.execCommand('selectAll'); document.execCommand('insertText', false, ${JSON.stringify(texto)}); bd.dispatchEvent(new Event('input', {bubbles:true})); bd.dispatchEvent(new KeyboardEvent('keyup', {bubbles:true, key:'a'})); return 'ok ' + bd.innerText.slice(0, 60); })()` });
    console.log(c.url.slice(0, 30), JSON.stringify(r.result?.value));
  }
}
const adj = process.argv[3];
if (adj) {
  const [ctl, ruta] = adj.split("=");
  const r = await b.send("script.evaluate", { target: { context: app.context }, awaitPromise: false, resultOwnership: "root",
    expression: `document.querySelector('[data-control-name="${ctl}"] input[type=file]')` });
  console.log("nodo:", r.result?.type, r.result?.sharedId);
  await b.send("input.setFiles", { context: app.context, element: { sharedId: r.result.sharedId }, files: [ruta] });
  console.log("adjuntado", ruta);
}
await b.cerrar();
