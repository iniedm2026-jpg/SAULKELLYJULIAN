import { conectarFirefox } from "./bidi.mjs";
const b = await conectarFirefox();
try { console.log("url:", (await b.evalPag("location.href")).slice(0, 150)); console.log("título:", await b.evalPag("document.title")); } finally { await b.cerrar(); }
