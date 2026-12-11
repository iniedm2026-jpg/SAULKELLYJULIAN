import { conectarFirefox } from "./bidi.mjs";
const b = await conectarFirefox();
try {
  const c = await b.arbol();
  console.log(c.map(x => x.url.slice(0, 120) + " | hijos " + (x.children || []).length).join("\n"));
  await b.captura("capturas/_estado_ff.png");
} finally { await b.cerrar(); }
