import { conectarEdge } from "./cdp.mjs";
const b = await conectarEdge();
const { frameTree } = await b.send("Page.getFrameTree");
const rec = (n, d) => { console.log(" ".repeat(d * 2) + n.frame.id.slice(0, 8) + " " + n.frame.url.slice(0, 120)); (n.childFrames || []).forEach(c => rec(c, d + 1)); };
rec(frameTree, 0);
const { targetInfos } = await b.send("Target.getTargets");
console.log("targets iframe:", targetInfos.filter(t => t.type === "iframe").map(t => t.url.slice(0, 100)));
b.cerrar();
