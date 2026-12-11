// Genera el catálogo Conjunto → subpieza → instancias a partir del plano y del modelo.
// Uso: node generar_catalogo.mjs <PASAMANOS_NUEVA_VERSION.html original> [carpeta de salida de la documentación]
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { PLANO, ITEMS, SUBITEMS, OBSERVACIONES_PLANO } from './plano_5184-0002.mjs';
import { REGLAS, GRUPOS_EXTRA } from './correspondencias.mjs';

const aqui = path.dirname(fileURLToPath(import.meta.url));
const htmlPath = process.argv[2] || path.resolve(aqui, '../../../PASAMANOS_NUEVA_VERSION_5.1.2/PASAMANOS_NUEVA_VERSION.html');
const docDir = process.argv[3] || path.resolve(aqui, '../../Documentacion');

function leerAsset(html, ruta) {
  const tag = `data-path="${ruta}"`;
  const i = html.indexOf(tag);
  if (i < 0) throw new Error('No se encuentra ' + ruta + ' en el HTML');
  const a = html.indexOf('>', i) + 1, b = html.indexOf('</script>', a);
  return Buffer.from(html.slice(a, b).trim(), 'base64').toString('utf8');
}

const html = fs.readFileSync(htmlPath, 'utf8');
const comps = JSON.parse(leerAsset(html, 'data/components.json')).components;
const byKey = new Map(comps.map(c => [c.inventorKey, c]));
const norm = c => ({ key: c.inventorKey, name: c.inventorName, pn: c.partNumber || '', desc: c.description || '', type: c.nodeType });
// raíz de cada pieza = la ocurrencia de primer nivel (topAssembly); los ancestros válidos comparten esa raíz
const raizPorNombre = new Map(comps.filter(c => c.inventorName === c.topAssembly).map(c => [c.inventorName, c]));
const ancestros = c => { const segs = c.inventorKey.split(':'); const out = []; for (let i = 1; i < segs.length; i++) { const a = byKey.get(segs.slice(0, i).join(':')); if (a && a.topAssembly === c.topAssembly && a.nodeType === 'assembly') out.push(norm(a)); } return out.reverse(); };
const partes = comps.filter(c => c.nodeType === 'part' && c.hasGeometry).map(c => ({ ...norm(c), anc: ancestros(c), root: raizPorNombre.get(c.topAssembly)?.inventorKey, kb: c.kinematicBody }));
const raiz = new Map([...raizPorNombre.values()].map(c => [c.inventorKey, norm(c)]));
const asignada = new Map(); // key -> id de nodo
const partesDeRaiz = k => partes.filter(p => p.root === k);
const etiquetaParte = p => (p.desc && !/^\d{5} /.test(p.desc) && p.desc !== p.pn ? p.desc + ' · ' : '') + p.name;

function tomar(lista, idNodo) { const out = []; for (const p of lista) if (!asignada.has(p.key)) { asignada.set(p.key, idNodo); out.push(p); } return out; }

function instanciasDe(grupos, code, labelFn) {
  const n = grupos.length;
  return grupos.map((g, i) => ({ id: `${code}#${i + 1}`, label: labelFn ? labelFn(g, i, n) : `${code} · ${i + 1}/${n}`, model: g.label, keys: g.parts.map(p => p.key) })).filter(x => x.keys.length);
}

function resolverItem(id, regla) {
  // 1) ocurrencias del ítem
  let grupos = [];
  if (regla.claim) {
    // un ítem que reclama piezas puede compartirlas con el conjunto que las contiene (p. ej. el 27 dentro del 22)
    const ps = partes.filter(regla.claim);
    ps.forEach(p => { if (!asignada.has(p.key)) asignada.set(p.key, id); });
    grupos = ps.map(p => ({ label: p.name + (p.anc.length ? ' (en ' + p.anc[0].name + ')' : ''), parts: [p] }));
  } else {
    const roots = [...raiz.values()].filter(r => regla.roots.test(r.name) && (!regla.rootFilter || regla.rootFilter(r)));
    roots.sort((a, b) => a.name.localeCompare(b.name, 'es', { numeric: true }));
    grupos = roots.map(r => ({ label: r.name, root: r.key, parts: partesDeRaiz(r.key).filter(p => !asignada.has(p.key)) }));
    if (regla.merge && grupos.length > 1) grupos = [{ label: grupos.map(g => g.label).join(' + '), roots: grupos.map(g => g.root), parts: grupos.flatMap(g => g.parts) }];
    if (regla.by === 'part') grupos = grupos.flatMap(g => g.parts.map(p => ({ label: p.name + ' (en ' + g.label + ')', parts: [p] })));
    grupos.forEach(g => tomar(g.parts, id));
  }
  return grupos;
}

function construirNodo(item, regla) {
  const id = item.code;
  const grupos = resolverItem(id, regla);
  const nodo = {
    id, code: item.code, name: item.name, tipo: 'conjunto', q2: item.q2 ?? null, q1: item.q1 ?? null, hoja: item.hoja || null,
    desc: item.desc || null, nota: [item.nota, regla.nota].filter(Boolean).join(' ') || null, criterio: regla.criterio || null,
    instancias: instanciasDe(grupos, id), hijos: [],
  };
  nodo.qModelo = nodo.instancias.length;
  // 2) subpiezas
  const subsPlano = SUBITEMS[item.code] || [];
  const tomadas = new Set();
  for (const s of regla.subs || []) {
    const sp = subsPlano.find(x => x.code === s.code) || { code: s.code, name: s.name || s.code, q: null };
    const hid = `${id}/${s.code}`;
    const sgrupos = [];
    grupos.forEach((g, gi) => {
      const cand = g.parts.filter(p => !tomadas.has(p.key) && s.match(p));
      if (!cand.length) return;
      if (s.by === 'root') { sgrupos.push({ label: g.label, parts: cand }); }
      else if (s.by === 'asm') {
        const porAsm = new Map();
        for (const p of cand) { const a = p.anc.find(a => s.asm.test(a.name)); if (!a) continue; if (!porAsm.has(a.key)) porAsm.set(a.key, { label: a.name, parts: [] }); porAsm.get(a.key).parts.push(p); }
        sgrupos.push(...porAsm.values());
      } else cand.forEach(p => sgrupos.push({ label: p.name, parts: [p] }));
    });
    sgrupos.forEach(g => g.parts.forEach(p => tomadas.add(p.key)));
    const combinados = s.code.split('–');
    const qComb = combinados.length > 1 ? combinados.map(c => (subsPlano.find(x => x.code === c) || {}).q).reduce((a, b) => (a ?? 0) + (b ?? 0), 0) : (sp.q ?? null);
    const hijo = { id: hid, code: s.code, cubre: combinados, name: sp.name, tipo: 'subpieza', q: qComb, qTotal: qComb != null && item.q2 != null ? qComb * item.q2 : null, desc: sp.desc || null, criterio: s.criterio || null, nota: s.nota || null, ref: !!s.ref, instancias: instanciasDe(sgrupos, hid), hijos: [] };
    hijo.qModelo = hijo.instancias.length;
    nodo.hijos.push(hijo);
  }
  // subpiezas del plano sin correspondencia en el modelo
  for (const sp of subsPlano) {
    if (nodo.hijos.some(h => (h.cubre || [h.code]).includes(sp.code))) continue;
    nodo.hijos.push({ id: `${id}/${sp.code}`, code: sp.code, name: sp.name, tipo: 'subpieza', q: sp.q ?? null, qTotal: sp.q != null && item.q2 != null ? sp.q * item.q2 : null, desc: sp.desc || null, criterio: null, nota: 'No identificada de forma independiente en el modelo.', instancias: [], hijos: [], qModelo: 0, sinModelo: true });
  }
  // 3) resto de piezas del conjunto sin código en el plano (solo si el conjunto tiene subpiezas)
  if (subsPlano.length || (regla.subs && regla.subs.length)) {
    const resto = grupos.flatMap(g => g.parts).filter(p => !tomadas.has(p.key));
    if (resto.length) {
      const porTipo = new Map();
      for (const p of resto) { const k = (p.pn || p.name).replace(/_MIR1?$/, '').replace(/_CPY$/, ''); if (!porTipo.has(k)) porTipo.set(k, []); porTipo.get(k).push(p); }
      const otras = { id: `${id}/otras`, code: '', name: 'Otras piezas del modelo (sin código en el plano)', tipo: 'grupo', instancias: [], hijos: [], nota: 'Piezas del modelo de Inventor dentro de este conjunto que el plano no lista por separado o que no se pueden identificar con certeza.' };
      [...porTipo.entries()].sort((a, b) => a[0].localeCompare(b[0], 'es')).forEach(([k, ps], i) => {
        const d = ps.map(p => p.desc).find(d => d && d.replace(/_MIR1?$/, '') !== k);
        otras.hijos.push({ id: `${id}/otras/${i + 1}`, code: '', name: d ? `${d} (${k})` : k, modelo: k, tipo: 'modelo', instancias: ps.map((p, j) => ({ id: `${id}/otras/${i + 1}#${j + 1}`, label: `${j + 1}/${ps.length}`, model: p.name, keys: [p.key] })), hijos: [], qModelo: ps.length });
      });
      otras.qModelo = resto.length;
      nodo.hijos.push(otras);
    }
  }
  // orden de las subpiezas por código del plano
  const orden = c => { const m = /^(\d+)([A-Z]?)/.exec(c || ''); return m ? +m[1] * 100 + (m[2] ? m[2].charCodeAt(0) - 64 : 0) : 1e6; };
  nodo.hijos.sort((a, b) => (a.tipo === 'grupo') - (b.tipo === 'grupo') || orden(a.code) - orden(b.code));
  return nodo;
}

// Orden de resolución: primero los ítems que reclaman piezas dentro de otros conjuntos.
const ordenRes = [...ITEMS].sort((a, b) => (REGLAS[b.code]?.claim ? 1 : 0) - (REGLAS[a.code]?.claim ? 1 : 0));
const nodos = new Map();
// las subpiezas "ref" (27 dentro de 22/23) deben ver los pasadores: se resuelven los conjuntos antes de reclamar 27
const claimDiferido = new Set(['27']);
for (const it of ordenRes) { if (claimDiferido.has(it.code)) continue; const r = REGLAS[it.code]; if (!r) continue; nodos.set(it.code, construirNodo(it, r)); }
// 27 reclama pasadores que pueden estar ya "asignados" como referencia dentro de 22/23 (no se marcan como tomados allí)
for (const code of claimDiferido) { const it = ITEMS.find(i => i.code === code); nodos.set(code, construirNodo(it, REGLAS[code])); }
const lista = ITEMS.map(it => nodos.get(it.code) || { id: it.code, code: it.code, name: it.name, tipo: 'conjunto', q2: it.q2, q1: it.q1, hoja: it.hoja || null, desc: it.desc || null, nota: 'Sin correspondencia en el modelo.', instancias: [], hijos: [], qModelo: 0, sinModelo: true });

for (const g of GRUPOS_EXTRA) {
  const grupos = resolverItem(g.id, g);
  lista.push({ id: g.id, code: '', name: g.name, tipo: 'extra', q2: null, q1: null, nota: g.nota, instancias: instanciasDe(grupos, g.id, (x, i, n) => `${i + 1}/${n}`), hijos: [], qModelo: grupos.length });
}

const sinAsignar = partes.filter(p => !asignada.has(p.key)).map(p => ({ key: p.key, name: p.name, desc: p.desc }));
const catalogo = { version: 1, generado: new Date().toISOString(), plano: PLANO, observaciones: OBSERVACIONES_PLANO, partesModelo: partes.length, asignadas: asignada.size, sinAsignar, nodos: lista };
fs.writeFileSync(path.join(aqui, 'catalogo_piezas.json'), JSON.stringify(catalogo));

// ---- Informe de control y relación plano-modelo para la documentación
const q = v => v == null ? '—' : String(v);
const CRIT = { descripcion: 'Descripción del modelo', nombre: 'Nombre en el modelo', especificacion: 'Especificación normalizada', seccion: 'Sección del tubo', composicion: 'Composición / cantidad' };
const filas = [['Codigo plano', 'Nombre en el plano', 'Nivel', 'Cant. M-0002', 'Cant. M-0001', 'Cant. modelo', 'Criterio', 'Objetos del modelo (ocurrencias de Inventor)', 'Observaciones']];
const csv = v => '"' + String(v ?? '').replace(/"/g, '""') + '"';
function fila(n, nivel, padre) {
  const modelos = n.instancias.map(i => i.model).filter(Boolean);
  const uniq = [...new Set(modelos)];
  filas.push([n.code || (padre ? padre + ' (otras)' : ''), n.name, nivel, n.tipo === 'conjunto' ? q(n.q2) : (n.q != null ? q(n.q) + ' por conjunto' + (n.qTotal != null ? ' (' + n.qTotal + ' en total)' : '') : '—'), n.tipo === 'conjunto' ? q(n.q1) : '', String(n.qModelo ?? 0), CRIT[n.criterio] || '', uniq.slice(0, 12).join(' | ') + (uniq.length > 12 ? ` | … (${uniq.length} en total)` : ''), [n.sinModelo ? 'Sin correspondencia en el modelo' : '', n.nota || ''].filter(Boolean).join(' ')]);
  for (const h of n.hijos) fila(h, nivel === 'Conjunto' ? (h.tipo === 'grupo' ? 'Grupo' : 'Subpieza') : 'Pieza del modelo', n.code);
}
lista.forEach(n => fila(n, n.tipo === 'extra' ? 'Grupo adicional' : 'Conjunto'));
fs.mkdirSync(docDir, { recursive: true });
fs.writeFileSync(path.join(docDir, 'RELACION_PLANO_MODELO.csv'), '﻿' + filas.map(f => f.map(csv).join(';')).join('\r\n'));

const resumen = [];
resumen.push(`Partes del modelo con geometría: ${partes.length} · asignadas: ${asignada.size} · sin asignar: ${sinAsignar.length}`);
for (const n of lista) {
  const dif = n.tipo === 'conjunto' && n.q2 != null && n.q2 !== n.qModelo ? `  (plano M-0002: ${n.q2})` : '';
  resumen.push(`${(n.code || n.id).padEnd(12)} ${n.name.padEnd(48)} modelo: ${String(n.qModelo).padStart(3)}${dif}`);
  for (const h of n.hijos) {
    const d2 = h.tipo === 'subpieza' && h.qTotal != null && h.qTotal !== h.qModelo ? `  (plano: ${h.q} x ${n.q2} = ${h.qTotal})` : '';
    resumen.push(`   ${(h.code || '·').padEnd(9)} ${h.name.slice(0, 60).padEnd(60)} modelo: ${String(h.qModelo).padStart(3)}${d2}`);
    if (h.tipo === 'grupo') for (const x of h.hijos) resumen.push(`        - ${x.name.slice(0, 70).padEnd(70)} ${x.qModelo}`);
  }
}
if (sinAsignar.length) { resumen.push('SIN ASIGNAR:'); sinAsignar.forEach(s => resumen.push('  ' + s.key + ' ' + s.name + ' ' + s.desc)); }
fs.writeFileSync(path.join(aqui, 'informe_catalogo.txt'), resumen.join('\n'));
fs.writeFileSync(path.join(docDir, 'RELACION_PLANO_MODELO_RESUMEN.txt'), '﻿' + [
  'RELACIÓN PLANO 5184-0002 → MODELO (resumen generado por fuente\\catalogo\\generar_catalogo.mjs)',
  'Cantidades: «plano: q x n = total» = cantidad por conjunto x número de conjuntos en la hoja M-0002; «modelo» = instancias identificadas en el modelo.',
  'La relación completa, con los objetos del modelo y el criterio de cada correspondencia, está en RELACION_PLANO_MODELO.csv.',
  '',
].concat(resumen).join('\r\n'));
console.log(resumen.slice(0, 3).join('\n'));
