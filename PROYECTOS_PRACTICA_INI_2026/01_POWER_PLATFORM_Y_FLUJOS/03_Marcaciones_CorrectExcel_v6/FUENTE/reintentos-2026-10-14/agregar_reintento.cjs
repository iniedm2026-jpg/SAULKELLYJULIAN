const fs = require("fs"), crypto = require("crypto");
const [src, out] = process.argv.slice(2);
const d = JSON.parse(fs.readFileSync(src, "utf8"));
const OK_X = ["Succeeded", "Failed", "TimedOut"];
const OK_R = ["Succeeded", "Skipped"];
const done = [];
(function walk(o) {
  if (!o || typeof o !== "object") return;
  if (o.actions && typeof o.actions === "object" && !Array.isArray(o.actions)) {
    const acts = o.actions;
    const targets = Object.keys(acts).filter(k => k.startsWith("Update_a_row") && acts[k].type === "OpenApiConnection" && acts[k].inputs?.host?.operationId === "PatchItem");
    for (const x of targets) {
      const delay = `Delay_15min_${x}`, retry = `${x}_Reintento`;
      if (acts[delay] || acts[retry]) throw new Error("Ya existe " + delay + " o " + retry);
      // Redirigir dependientes de X para que también esperen al reintento
      for (const [n, a] of Object.entries(acts)) {
        if (a.runAfter && x in a.runAfter) {
          const st = a.runAfter[x];
          if (!st.includes("Succeeded")) throw new Error(`${n} depende de ${x} con ${st}`);
          a.runAfter[x] = [...new Set([...st, "Failed", "TimedOut"])].filter(s => OK_X.includes(s) || st.includes(s));
          a.runAfter[retry] = [...new Set(["Succeeded", ...st.filter(s => s === "Skipped"), "Skipped"])];
        }
      }
      acts[delay] = {
        runAfter: { [x]: ["Failed", "TimedOut"] },
        metadata: { operationMetadataId: crypto.randomUUID() },
        type: "Wait",
        inputs: { interval: { count: 15, unit: "Minute" } },
      };
      const copy = JSON.parse(JSON.stringify(acts[x]));
      copy.runAfter = { [delay]: ["Succeeded"] };
      if (copy.metadata?.operationMetadataId) copy.metadata.operationMetadataId = crypto.randomUUID();
      acts[retry] = copy;
      done.push(x);
    }
  }
  for (const v of Object.values(o)) walk(v);
})(d);
fs.writeFileSync(out, JSON.stringify(d, null, 2));
console.log("Acciones con reintento:", done.length);
