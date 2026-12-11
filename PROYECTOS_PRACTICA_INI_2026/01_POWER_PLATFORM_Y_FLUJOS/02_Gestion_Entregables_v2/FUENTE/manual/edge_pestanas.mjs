// Cierra las pestañas restauradas de la copia del perfil (incluida la de Studio, para no tocar la edición del usuario) y deja una sola con la app.
const URL = "https://apps.powerapps.com/play/e/9abd7fc3-6832-e290-b7fb-b9274ab38415/a/3d28b61a-4e7b-4830-a461-8f3e474c3913?tenantId=e9d094df-e4a7-405f-aeaf-13ec2fb28cef";
const lista = (await (await fetch("http://127.0.0.1:9222/json/list")).json()).filter(t => t.type === "page");
const nueva = await (await fetch("http://127.0.0.1:9222/json/new?" + encodeURIComponent(URL), { method: "PUT" })).json();
for (const t of lista) { await fetch(`http://127.0.0.1:9222/json/close/${t.id}`); console.log("cerrada:", t.url.slice(0, 90)); }
await new Promise(s => setTimeout(s, 20000));
const fin = (await (await fetch("http://127.0.0.1:9222/json/list")).json()).filter(t => t.type === "page");
console.log("abiertas:", fin.map(t => t.url.slice(0, 130)));
