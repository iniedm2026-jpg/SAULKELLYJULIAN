import { conectarEdge } from "./cdp.mjs";
const b = await conectarEdge();
await b.send("Page.bringToFront");
const { targetInfos } = await b.send("Target.getTargets");
console.log(targetInfos.filter(t => t.type === "iframe").map(t => t.url.slice(0, 110)).join("\n"));
console.log("viewport:", JSON.stringify(await b.evalPag("({w: innerWidth, h: innerHeight})")));
await b.captura("capturas/_estado_edge.png");
b.cerrar();
