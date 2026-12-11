import { conectarFirefox } from "./bidi.mjs";
const b = await conectarFirefox();
await b.viewport(Number(process.argv[2]), Number(process.argv[3]));
await new Promise(s => setTimeout(s, 3000));
await b.captura("capturas/_estado_ff.png");
await b.cerrar();
console.log("ok");
