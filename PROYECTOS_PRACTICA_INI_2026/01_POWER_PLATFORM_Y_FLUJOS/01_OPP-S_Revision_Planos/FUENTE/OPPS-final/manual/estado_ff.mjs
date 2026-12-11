import { conectarFirefox } from "./bidi.mjs";
const b = await conectarFirefox();
const c = await b.arbol();
console.log(c.map(x => x.url.slice(0, 100) + " | hijos " + (x.children || []).length).join("\n"));
await b.captura("capturas/_estado_ff.png");
await b.cerrar();
