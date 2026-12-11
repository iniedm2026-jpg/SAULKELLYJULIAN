import { getAccessToken } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
const id = process.argv[2];
const r = await fetch(`https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple/environments/9abd7fc3-6832-e290-b7fb-b9274ab38415/flows/${id}?api-version=2016-11-01`, { method: "DELETE", headers: { Authorization: `Bearer ${await getAccessToken()}` } });
console.log("borrar", id, r.status);
