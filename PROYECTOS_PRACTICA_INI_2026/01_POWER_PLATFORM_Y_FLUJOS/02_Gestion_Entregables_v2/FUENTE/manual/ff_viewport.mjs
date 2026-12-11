import { conectarFirefox } from "./bidi.mjs";
const b = await conectarFirefox();
try { await b.viewport(Number(process.argv[2]), Number(process.argv[3])); console.log("ok"); } finally { await b.cerrar(); }
