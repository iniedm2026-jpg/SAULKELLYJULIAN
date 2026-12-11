// node ff_estado.mjs [captura.png]  -> se conecta por BiDi al Firefox aparte (puerto 9224), lista pestañas y captura la activa.
import { conectarFirefox } from "file:///D:/ClaudeTemp/Entregables/manual/bidi.mjs";
const b = await conectarFirefox(9224);
const t = await b.send("browsingContext.getTree", {});
for (const c of t.contexts) console.log("pestaña:", c.url.slice(0, 140));
if (process.argv[2]) {
  const { data } = await b.send("browsingContext.captureScreenshot", { context: t.contexts[0].context, origin: "viewport" });
  (await import("node:fs")).writeFileSync(process.argv[2], Buffer.from(data, "base64"));
}
await b.cerrar();
