import { conectarEdge } from "./cdp.mjs";
const b = await conectarEdge();
const { executionContextId } = await b.send("Page.createIsolatedWorld", { frameId: "05A6FD2A".length ? (await b.send("Page.getFrameTree")).frameTree.childFrames.find(c => /authoring/.test(c.frame.url)).frame.id : "", worldName: "cap2" });
const r = await b.send("Runtime.evaluate", { contextId: executionContextId, returnByValue: true, expression: `document.title + ' | ' + document.querySelectorAll('*').length + ' | ' + document.querySelectorAll('[data-control-name]').length + ' | ' + (document.body ? document.body.innerText.slice(0, 300) : 'sin body')` });
console.log(JSON.stringify(r).slice(0, 800));
b.cerrar();
