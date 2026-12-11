// Prueba el flujo diario en una copia temporal: desplaza "hoy", no escribe en SharePoint y envía los correos solo a un buzón.
import { getAccessToken } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
import { construir, CONEXIONES_FLUJO } from "./flujo_diario.mjs";

const ENV = "9abd7fc3-6832-e290-b7fb-b9274ab38415";
const B = `https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple/environments/${ENV}/flows`;
const desplazar = Number(process.argv[2] || 0);
const correo = process.argv[3] || "caejaen@pancanal.com";
const enviar = process.argv[4] === "enviar";
const sleep = ms => new Promise(r => setTimeout(r, ms));
const call = async (method, url, body) => {
  const token = await getAccessToken();
  const r = await fetch(`${url}${url.includes("?") ? "&" : "?"}api-version=2016-11-01`, { method, headers: { Authorization: `Bearer ${token}`, "Content-Type": "application/json" }, body: body ? JSON.stringify(body) : undefined });
  const t = await r.text(); let j; try { j = t ? JSON.parse(t) : null; } catch { j = t; }
  return { status: r.status, body: j };
};

const def = construir({ desplazarDias: desplazar, soloCorreo: correo, prefijoPrueba: "[PRUEBA] " });
// Sin escrituras en SharePoint durante la prueba.
const cambio = def.actions.Para_cada_proyecto.actions.Tiene_fecha_de_vencimiento.actions.Cambio_desde_la_ultima_ejecucion;
cambio.actions.Actualizar_dias_faltantes = { type: "Compose", runAfter: {}, inputs: "@concat('(prueba) Dias_Faltantes = ', string(outputs('Dias_faltantes')))" };
if (!enviar) {
  const envio = cambio.actions.Corresponde_aviso.actions.Hay_destinatarios.actions;
  const prm = envio.Enviar_aviso.inputs.parameters;
  envio.Enviar_aviso = { type: "Compose", runAfter: {}, inputs: { para: prm["emailMessage/To"], cc: prm["emailMessage/Cc"], asunto: "@outputs('Asunto_e_importancia')?['asunto']", importancia: "@outputs('Asunto_e_importancia')?['importancia']", cuerpo: prm["emailMessage/Body"] } };
}
// FALSO=k: agrega un proyecto ficticio (solo en esta prueba) creado hace k días con 7 días de plazo
// y sin actualizar desde entonces (Dias_Faltantes = "7"): k = 1 es lo normal; k > 1 simula ejecuciones perdidas.
if (process.env.FALSO) {
  const k = Number(process.env.FALSO) || 1;
  const hoyPa = new Date(Date.now() - 5 * 3600e3);
  const iso = d => d.toISOString().slice(0, 10);
  const venc = new Date(hoyPa.getTime() + (7 - k + desplazar) * 86400e3);
  const falso = {
    ID: 999, No: "Prueba ficticia_Conceptual_x", Descripcion: "Proyecto ficticio de la prueba", Estado: { Value: "En revisión" },
    ConceptualFinal: { Value: "Conceptual" }, Dias_Faltantes: "7", Fecha_vencimiento: iso(venc),
    Created: new Date(Date.now() - k * 86400e3).toISOString(),
    Supervisor_OPPS: { Id: 6 }, Encargado_OPPS: { Id: 6 }, Encargado_INI: { Id: 1 },
    Supervisor_OPPS_x003a__x0020_Ema: { Id: 6, Value: "est-kreyes@pancanal.com" },
    Encargado_OPPS_x003a__x0020_Emai: { Id: 6, Value: "est-kreyes@pancanal.com" },
    Encargado_INI_x003a__x0020_Email: { Id: 1, Value: "caejaen@pancanal.com" },
  };
  def.actions.Para_cada_proyecto.foreach = `@union(outputs('Obtener_proyectos_activos')?['body/value'], createArray(json('${JSON.stringify(falso).replace(/'/g, "''")}')))`;
}
const c = await call("POST", B, { properties: { displayName: `TEMP_prueba_dias_${desplazar}`, definition: def, connectionReferences: CONEXIONES_FLUJO, state: "Started" } });
if (c.status >= 300) { console.log("Error al crear:", c.status, JSON.stringify(c.body).slice(0, 1500)); process.exit(1); }
const id = c.body.name;
try {
  const d = await call("POST", `${B}/${id}/triggers/Recurrencia_diaria/run`);
  if (d.status >= 300) throw new Error("No se pudo ejecutar: " + JSON.stringify(d.body).slice(0, 500));
  let run;
  for (let i = 0; i < 100; i++) { await sleep(3000); run = ((await call("GET", `${B}/${id}/runs?$top=1`)).body?.value || [])[0]; if (run && run.properties.status !== "Running") break; }
  console.log(`Desplazamiento ${desplazar} día(s) | ejecución: ${run?.properties.status}`);
  const rep = async accion => ((await call("GET", `${B}/${id}/runs/${run.name}/actions/${accion}/repetitions`)).body?.value || []);
  const salida = async r => { if (!r.properties.outputsLink) return null; const x = JSON.parse(await (await fetch(r.properties.outputsLink.uri)).text()); return x && typeof x === "object" && "body" in x ? x.body : x; };
  const datos = await rep("Datos_proyecto");
  for (const r of datos) {
    const idx = r.name;
    const o = await salida(r);
    if (process.env.CRUDO) console.log("CRUDO", JSON.stringify(o).slice(0, 400));
    const buscar = async accion => { const x = (await rep(accion)).find(y => y.name === idx); return x ? { estado: x.properties.status, salida: await salida(x) } : null; };
    const dias = await buscar("Dias_faltantes"), trans = await buscar("Dias_transcurridos"), tipo = await buscar("Tipo_de_aviso"), env = await buscar("Enviar_aviso");
    if (env?.salida?.cuerpo) { const fs = await import("node:fs"); fs.mkdirSync("D:/ClaudeTemp/OPPS-final/pruebas_correo", { recursive: true }); fs.writeFileSync(`D:/ClaudeTemp/OPPS-final/pruebas_correo/aviso_${tipo.salida}_${o.id}.html`, `<meta charset="utf-8"><div style="font-family:Segoe UI,Arial;font-size:14px;max-width:820px;margin:16px">` + `<p style="color:#555">Para: ${env.salida.para} | CC: ${env.salida.cc ?? "(sin CC)"} | Importancia: ${env.salida.importancia}<br><b>${env.salida.asunto}</b></p><hr>` + env.salida.cuerpo + "</div>"); delete env.salida.cuerpo; }
    console.log(`  #${o?.id} ${o?.nombre} [${o?.estado}] guardado=${o?.diasGuardados} | faltan=${dias?.salida} | transcurridos=${trans?.salida} | aviso=${JSON.stringify(tipo?.salida ?? "-")} | envío=${env ? env.estado + " " + JSON.stringify(env.salida ?? "").slice(0, 220) : "-"}`);
  }
  if (run?.properties.status !== "Succeeded") {
    const acts = (await call("GET", `${B}/${id}/runs/${run.name}/actions`)).body?.value || [];
    for (const a of acts.filter(a => a.properties.status === "Failed")) console.log("  FALLÓ:", a.name, JSON.stringify(a.properties.error || a.properties.code || "").slice(0, 400));
    for (const accion of ["Datos_proyecto", "Fecha_vencimiento", "Fecha_inicio", "Dias_transcurridos", "Dias_faltantes", "Tipo_de_aviso", "Destinatarios_principales", "Destinatarios_en_copia", "Asunto_e_importancia", "Mensaje_aviso", "Enviar_aviso"]) {
      for (const r of await rep(accion)) if (r.properties.status === "Failed") { const o = await salida(r); console.log("  FALLÓ en", accion, r.name, JSON.stringify(r.properties.error || o).slice(0, 600)); }
    }
  }
} finally {
  await call("DELETE", `${B}/${id}`);
}
