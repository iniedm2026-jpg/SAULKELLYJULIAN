// node pegar_svg.mjs <archivo.svg> : pega el código del SVG en txtOfiSvg y sale del cuadro (OnChange convierte).
import fs from "node:fs";
import { conectarEdge } from "./cdp.mjs";
const b = await conectarEdge();
const svg = fs.readFileSync(process.argv[2], "utf8");
await b.clic("txtOfiSvg");
await new Promise(s => setTimeout(s, 500));
await b.escribir(svg);
await new Promise(s => setTimeout(s, 800));
await b.clic("lblOfiAyuda");
console.log("pegado", svg.length, "caracteres");
b.cerrar();
