// Abre una URL en una pestaña nueva de Firefox, toma captura y cierra la pestaña. node ff_abrir.mjs <url> <archivo.png>
import { conectarFirefox } from "./bidi.mjs";
const b = await conectarFirefox();
const { context } = await b.send("browsingContext.create", { type: "tab" });
try {
  await b.send("browsingContext.navigate", { context, url: process.argv[2], wait: "complete" }).catch(e => console.log("nav:", e.message));
  await new Promise(s => setTimeout(s, 12000));
  const t = await b.send("browsingContext.getTree", { root: context });
  console.log("url:", t.contexts[0].url.slice(0, 160));
  const { data } = await b.send("browsingContext.captureScreenshot", { context, origin: "viewport" });
  (await import("node:fs")).writeFileSync(process.argv[3], Buffer.from(data, "base64"));
} finally {
  await b.send("browsingContext.close", { context }).catch(() => {});
  await b.cerrar();
}
