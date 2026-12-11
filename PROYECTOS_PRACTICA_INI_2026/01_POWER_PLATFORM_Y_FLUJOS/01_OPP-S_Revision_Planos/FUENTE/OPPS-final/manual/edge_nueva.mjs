const v = await (await fetch("http://127.0.0.1:9222/json/version")).json();
const ws = new WebSocket(v.webSocketDebuggerUrl);
await new Promise(ok => ws.onopen = ok);
ws.send(JSON.stringify({ id: 1, method: "Target.createTarget", params: { url: "https://apps.powerapps.com/play/e/9abd7fc3-6832-e290-b7fb-b9274ab38415/a/de1315a7-d3c1-4c5d-9a23-28e31de2af5c?tenantId=e9d094df-e4a7-405f-aeaf-13ec2fb28cef" } }));
ws.onmessage = m => { console.log(m.data.slice(0, 200)); ws.close(); };
