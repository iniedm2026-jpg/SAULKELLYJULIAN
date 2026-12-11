// Genera MANIFIESTO.json (tamaño y huella SHA-256 de cada archivo de la entrega).
// Uso (desde fuente\):  node herramientas\manifiesto.mjs
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';

const raiz = path.resolve('..');
const archivos = [];
(function recorrer(dir) {
  for (const e of fs.readdirSync(dir, { withFileTypes: true }).sort((a, b) => a.name.localeCompare(b.name))) {
    const p = path.join(dir, e.name);
    if (e.isDirectory()) { if (e.name === 'node_modules') continue; recorrer(p); continue; }
    if (path.relative(raiz, p) === 'MANIFIESTO.json') continue;
    const datos = fs.readFileSync(p);
    archivos.push({ archivo: path.relative(raiz, p).split(path.sep).join('/'), bytes: datos.length, sha256: crypto.createHash('sha256').update(datos).digest('hex') });
  }
})(raiz);
const manifiesto = { producto: 'Simulador del pasamanos de Pedro Miguel', version: '5.8.4', generado: new Date().toISOString(), archivos };
fs.writeFileSync(path.join(raiz, 'MANIFIESTO.json'), JSON.stringify(manifiesto, null, 2));
console.log(`MANIFIESTO.json: ${archivos.length} archivos`);
