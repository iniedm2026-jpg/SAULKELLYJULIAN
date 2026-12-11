// Diferencias entre el respaldo y la definición nueva: acciones agregadas, quitadas y cambiadas (con la ruta).
import fs from "node:fs";
const A = "D:/ClaudeTemp/OPPS-final/pp6/flujos_antes", N = "D:/ClaudeTemp/OPPS-final/pp6/flujos_nuevos";
const plano = (acts, ruta = "", out = {}) => {
  for (const [k, v] of Object.entries(acts || {})) {
    const { actions, else: els, ...resto } = v; out[ruta + k] = JSON.stringify(resto);
    plano(actions, ruta + k + "/", out); if (els) plano(els.actions, ruta + k + "/else/", out);
  } return out;
};
for (const n of process.argv.slice(2)) {
  const fa = fs.readdirSync(A).find(x => x.startsWith(n + "__"));
  const a = plano(JSON.parse(fs.readFileSync(`${A}/${fa}`, "utf8")).definition.actions);
  const b = plano(JSON.parse(fs.readFileSync(`${N}/${n}.json`, "utf8")).definition.actions);
  console.log("=====", n);
  for (const k of Object.keys(b)) if (!(k in a)) console.log("  +", k);
  for (const k of Object.keys(a)) if (!(k in b)) console.log("  -", k);
  for (const k of Object.keys(a)) if (k in b && a[k] !== b[k]) {
    const x = JSON.parse(a[k]), y = JSON.parse(b[k]);
    const dif = [];
    if (JSON.stringify(x.runAfter) !== JSON.stringify(y.runAfter)) dif.push(`runAfter ${JSON.stringify(x.runAfter)} -> ${JSON.stringify(y.runAfter)}`);
    const pa = x.inputs?.parameters || {}, pb = y.inputs?.parameters || {};
    for (const p of new Set([...Object.keys(pa), ...Object.keys(pb)])) if (JSON.stringify(pa[p]) !== JSON.stringify(pb[p])) dif.push(`param ${p}`);
    if (!x.inputs?.parameters && JSON.stringify(x.inputs) !== JSON.stringify(y.inputs)) dif.push("inputs");
    console.log("  ~", k, "|", dif.join("; "));
  }
}
