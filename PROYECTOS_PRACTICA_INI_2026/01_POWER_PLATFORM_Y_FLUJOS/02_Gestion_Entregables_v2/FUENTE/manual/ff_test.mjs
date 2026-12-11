const ws = new WebSocket("ws://127.0.0.1:9223/session");
const t = setTimeout(() => { console.log("sin respuesta"); process.exit(1); }, 15000);
ws.onopen = () => { console.log("abierto"); ws.send(JSON.stringify({ id: 1, method: "session.new", params: { capabilities: {} } })); };
ws.onerror = e => { console.log("error ws", e.message); };
ws.onmessage = m => { console.log("resp:", m.data.slice(0, 300)); const d = JSON.parse(m.data); if (d.id === 1 && d.type !== "error") ws.send(JSON.stringify({ id: 2, method: "session.end", params: {} })); else { clearTimeout(t); process.exit(0); } if (d.id === 2) { clearTimeout(t); process.exit(0); } };
