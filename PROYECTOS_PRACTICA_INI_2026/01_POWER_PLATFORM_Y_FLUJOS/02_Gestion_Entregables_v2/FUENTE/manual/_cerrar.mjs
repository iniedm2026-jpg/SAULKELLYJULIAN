const v = await (await fetch("http://127.0.0.1:9222/json/version")).json();
const ws = new WebSocket(v.webSocketDebuggerUrl); await new Promise(ok => ws.onopen = ok);
ws.send(JSON.stringify({ id: 1, method: "Browser.close" })); await new Promise(s => setTimeout(s, 1500)); console.log("cerrada");
