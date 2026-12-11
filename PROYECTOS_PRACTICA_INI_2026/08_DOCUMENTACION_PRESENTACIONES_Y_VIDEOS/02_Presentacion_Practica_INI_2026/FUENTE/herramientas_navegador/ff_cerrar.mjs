import { conectarFirefox } from "file:///D:/ClaudeTemp/Entregables/manual/bidi.mjs";
const b = await conectarFirefox(9224);
try { await b.send("browser.close", {}); console.log("Firefox aparte cerrado"); } catch (e) { console.log("error:", e.message); }
process.exit(0);
