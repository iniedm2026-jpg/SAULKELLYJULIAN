// Descarga la miniatura pública (hqdefault) de cada video de data/videos.js a assets/img/videos/<id>.jpg.
// Solo imágenes JPEG de i.ytimg.com; no descarga videos. Uso: node descargar_miniaturas.mjs [--forzar]
import { readFileSync, writeFileSync, existsSync, mkdirSync, readdirSync, rmSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import vm from 'node:vm';

const AQUI = dirname(fileURLToPath(import.meta.url));
const APP = join(AQUI, '..', '02_Manual_Interactivo');
const ctx = { console }; ctx.window = ctx; vm.createContext(ctx);
for (const f of ['_base.js', 'videos.js']) vm.runInContext(readFileSync(join(APP, 'data', f), 'utf8'), ctx);
const ids = ctx.MDX.videos.map((v) => v.id);
const DIR = join(APP, 'assets', 'img', 'videos');
mkdirSync(DIR, { recursive: true });
for (const f of readdirSync(DIR)) if (!ids.includes(f.replace(/\.jpg$/, ''))) rmSync(join(DIR, f)); // sobrantes
let ok = 0; const mal = [];
for (const id of ids) {
  if (!/^[\w-]{11}$/.test(id)) { mal.push(id + ' (id inválido)'); continue; }
  const dest = join(DIR, id + '.jpg');
  if (existsSync(dest) && !process.argv.includes('--forzar')) { ok++; continue; }
  try {
    const r = await fetch(`https://i.ytimg.com/vi/${id}/hqdefault.jpg`, { headers: { 'User-Agent': 'Mozilla/5.0 (manual-tecnico)' } });
    const b = Buffer.from(await r.arrayBuffer());
    if (!r.ok || b[0] !== 0xff || b[1] !== 0xd8 || b.length > 400000) { mal.push(id + ' (HTTP ' + r.status + ')'); continue; }
    writeFileSync(dest, b); ok++;
  } catch (e) { mal.push(id + ' (' + e.message + ')'); }
}
console.log(`Miniaturas: ${ok} de ${ids.length}.` + (mal.length ? ' Fallaron: ' + mal.join(', ') : ''));
