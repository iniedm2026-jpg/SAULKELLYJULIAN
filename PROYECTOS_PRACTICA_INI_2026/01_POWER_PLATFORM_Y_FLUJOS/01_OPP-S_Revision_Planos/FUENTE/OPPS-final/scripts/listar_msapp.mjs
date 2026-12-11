import fs from "node:fs";
import { leerZip } from "./zip.mjs";
const a = leerZip(fs.readFileSync(process.argv[2]));
for (const [n, b] of Object.entries(a)) console.log(n, b.length);
