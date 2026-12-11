import { getAccessToken } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
const ENV = "9abd7fc3-6832-e290-b7fb-b9274ab38415", ID = "620d373f-4f78-4880-94f1-d8001e3dda4f";
const tok = await getAccessToken(); const H = { headers: { Authorization: `Bearer ${tok}` } };
for (const run of process.argv.slice(2)) {
  const r = await (await fetch(`https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple/environments/${ENV}/flows/${ID}/runs/${run}?api-version=2016-11-01`, H)).json();
  const o = await (await fetch(r.properties.trigger.outputsLink.uri)).json();
  console.log(o.body.ID, o.body.Created, o.body["{FilenameWithExtension}"]);
}
