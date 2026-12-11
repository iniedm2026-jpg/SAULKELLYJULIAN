import { conectarEdge } from "./cdp.mjs";
const b = await conectarEdge();
console.log("controles:", await b.evalApp(`document.querySelectorAll('[data-control-name]').length`));
console.log("crear:", JSON.stringify(await b.rect("btnActualizarInicio_2")));
console.log("combo:", JSON.stringify(await b.rect("Combobox2")));
b.cerrar();
