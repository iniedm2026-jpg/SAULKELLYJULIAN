// Cambia el prefijo de asunto [OPPS] -> [ESI] y deja en todos los correos el enlace vigente de la app OPP-S.
import fs from "node:fs";
import path from "node:path";

const ORIGEN = "D:/FLUJOS OPPS/backup final/flujos";
const DESTINO = process.argv[2];
export const ENLACE_APP = "https://apps.powerapps.com/play/e/9abd7fc3-6832-e290-b7fb-b9274ab38415/a/de1315a7-d3c1-4c5d-9a23-28e31de2af5c?tenantId=e9d094df-e4a7-405f-aeaf-13ec2fb28cef&hint=2f329e50-62df-4be8-b5a8-5a0b2d672141&sourcetime=1793037381608";
const ENLACE_HTML = ENLACE_APP.replace(/&/g, "&amp;");
const FLUJOS = [
  "OPPScreateFolderProy__2d9882a8-baf7-4f4b-b873-23247cb1ed29.json",
  "OPPScreateEncargado__681ed372-775d-4c8c-ad2e-dec6a32d3890.json",
  "OPPSfinalizarRevisión__1723d498-bdcf-4ad0-a94c-20ee0e73fa8e.json",
  "OPPSconsolidadoPDF__620d373f-4f78-4880-94f1-d8001e3dda4f.json",
];
// Botón "Abrir la aplicación OPP-S" (tabla de una celda: Outlook respeta bgcolor y el padding del td).
export const BOTON = `<table role="presentation" cellpadding="0" cellspacing="0" border="0" style="border-collapse:collapse;margin-top:15px;">
    <tbody><tr>
        <td align="center" bgcolor="#003e6b" style="background-color:#003e6b;padding:10px 24px;border:1px solid #d9d9d9;">
            <a href="${ENLACE_HTML}" target="_blank" style="color:#ffffff;font-weight:bold;text-decoration:none;">Abrir la aplicación OPP-S</a>
        </td>
    </tr>
</tbody></table>`;
const FRAGMENTO_DANADO = `        <td style="padding:10px;border:1px solid #d9d9d@{outputs('Get_item_Supervisor_1')?['body/Encargado/DisplayName']}
    &lt;/tr&gt;


&lt;tr&gt;
        &lt;td style=">
            @{outputs('Get_item_Supervisor_1')?['body/Encargado/DisplayName']}
        </td>
        <td style="padding:10px;border:1px solid #d9d9d9;">


    </td></tr><tr>`;
const FRAGMENTO_REPARADO = `        <td style="padding:10px;border:1px solid #d9d9d9;">@{outputs('Get_item_Supervisor_1')?['body/Encargado/DisplayName']}
        </td>
    </tr>

    <tr>
        <td style="padding:10px;border:1px solid #d9d9d9;">
            Especialista OPP-S
        </td>
        <td style="padding:10px;border:1px solid #d9d9d9;">@{outputs('Get_item_EncargadoOPPS_1')?['body/Encargado/DisplayName']}
        </td>
    </tr>

    <tr>`;
// Párrafo con el enlace, para los correos que no lo tuvieran.
const PARRAFO = `<p>\nPuede consultar el detalle y dar seguimiento en la aplicación OPP-S: <a href="${ENLACE_HTML}" style="color:#003e6b; font-weight:bold;">Acceder a la aplicación OPP-S</a>\n</p>\n\n`;

// Ajustes de OPPScreateFolderProy que no son de correo (el flujo se publica de todos modos).
function ajustesCrearProyecto(a) {
  const cambiar = (accion, clave, antes, despues) => {
    const p = a[accion].inputs.parameters;
    if (p[clave] !== antes) throw new Error(`OPPScreateFolderProy ${accion}.${clave}: valor inesperado ${p[clave]}`);
    p[clave] = despues;
    return { accion, campo: clave, antes, despues };
  };
  // Delay + Get_files_(properties_only) + For_each: buscaban la carpeta con la hora de Panamá un minuto
  // después, pero se crea con la hora UTC, así que fallaban siempre (404) y la ejecución quedaba "Failed".
  // No se corrige la ruta: si el For_each corriera, volvería a modificar el PDF todavía 'Pendiente' y
  // OPPScreateMultiples lo convertiría otra vez con Adobe. El ProyID de cada archivo ya lo asigna
  // OPPSpreCreateMultiples (y el de la carpeta, Update_file_properties).
  for (const n of ["Delay", "Get_files_(properties_only)", "For_each"]) {
    if (!a[n]) throw new Error(`OPPScreateFolderProy: falta la acción ${n}`);
    delete a[n];
  }
  for (const [n, x] of Object.entries(a))
    for (const dep of Object.keys(x.runAfter || {}))
      if (!a[dep]) throw new Error(`OPPScreateFolderProy: ${n} depende de ${dep}, que ya no existe`);
  const salida = [
    { accion: "Delay, Get_files_(properties_only), For_each", campo: "acciones", antes: "fallaban siempre (404)", despues: "eliminadas" },
    // Recibido_OPPS con la fecha de Panamá (con UTC, de 19:00 a 23:59 quedaba el día siguiente).
    cambiar("Create_item", "item/Recibido_OPPS",
      "@formatDateTime(\r\n    utcNow(),\r\n    'yyyy-MM-dd'\r\n)",
      "@formatDateTime(convertFromUtc(utcNow(), 'SA Pacific Standard Time'), 'yyyy-MM-dd')"),
  ];
  // El correo muestra la fecha guardada en SharePoint (dd/MM/yyyy), sin depender del formato que envía la app.
  const p = a["Send_an_email_(V2)"].inputs.parameters;
  const antes = "@{triggerBody()?['text_5']}";
  if (p["emailMessage/Body"].split(antes).length !== 2) throw new Error("OPPScreateFolderProy: la fecha del correo no aparece una sola vez");
  const despues = "@{if(empty(outputs('Create_item')?['body/Fecha_vencimiento']), triggerBody()?['text_5'], formatDateTime(outputs('Create_item')?['body/Fecha_vencimiento'], 'dd/MM/yyyy'))}";
  p["emailMessage/Body"] = p["emailMessage/Body"].replace(antes, despues);
  salida.push({ accion: "Send_an_email_(V2)", campo: "emailMessage/Body (Fecha de Vencimiento)", antes, despues });
  return salida;
}

// OPPSfinalizarRevisión escribía "Pendiente de nueva aprobación posterior a rechazo", que no es opción de
// Estado. Se escribe la opción definida (la app ya acepta las dos variantes en todas sus fórmulas).
function estadoValido(acciones) {
  const antes = "Pendiente de nueva aprobación posterior a rechazo";
  const despues = "Pendiente de aprobación posterior a rechazo";
  const hallados = [];
  (function recorrer(acc, ruta) {
    for (const [nombre, a] of Object.entries(acc || {})) {
      const p = a.inputs?.parameters;
      if (p && p["item/Estado/Value"] === antes) { p["item/Estado/Value"] = despues; hallados.push(ruta + nombre); }
      recorrer(a.actions, ruta + nombre + "/");
      if (a.else) recorrer(a.else.actions, ruta + nombre + "(no)/");
    }
  })(acciones, "");
  if (hallados.length !== 1) throw new Error(`OPPSfinalizarRevisión: se esperaba 1 escritura del estado y hay ${hallados.length}`);
  return { accion: hallados[0], campo: "item/Estado/Value", antes, despues };
}

const informe = [];
fs.mkdirSync(DESTINO, { recursive: true });
for (const archivo of FLUJOS) {
  const snap = JSON.parse(fs.readFileSync(path.join(ORIGEN, archivo), "utf8"));
  const cambios = [];
  (function recorrer(acciones, ruta) {
    for (const [nombre, a] of Object.entries(acciones || {})) {
      const p = a.inputs?.parameters;
      if (a.inputs?.host?.operationId === "SendEmailV2" && p) {
        const asunto0 = p["emailMessage/Subject"];
        if (!/^\[OPPS\]/.test(asunto0)) throw new Error(`${archivo} ${nombre}: asunto sin [OPPS]: ${asunto0}`);
        p["emailMessage/Subject"] = asunto0.replace(/^\[OPPS\]/, "[ESI]");
        const cuerpo0 = p["emailMessage/Body"];
        const re = /https:\/\/apps\.powerapps\.com\/play\/e\/9abd7fc3-6832-e290-b7fb-b9274ab38415\/a\/[0-9a-f-]+\?[^"'\s<]*/g;
        const previos = cuerpo0.match(re) || [];
        let cuerpo = cuerpo0.replace(re, ENLACE_HTML);
        let agregado = false;
        if (!previos.length) {
          const ancla = cuerpo.lastIndexOf("<p>\nAtentamente");
          cuerpo = ancla >= 0 ? cuerpo.slice(0, ancla) + PARRAFO + cuerpo.slice(ancla) : cuerpo + "\n" + PARRAFO;
          agregado = true;
        }
        // Botón visible (compatible con Outlook) justo después del párrafo del enlace.
        const ancla = "Acceder a la aplicación OPPS</a>\n</p>";
        const nAncla = cuerpo.split(ancla).length - 1;
        if (nAncla !== 1) throw new Error(`${archivo} ${nombre}: el párrafo del enlace aparece ${nAncla} veces`);
        cuerpo = cuerpo.replace(ancla, ancla + "\n\n" + BOTON);
        // Color de borde inválido (#d9cd9d9) en la celda de Descripción.
        const malos = cuerpo.split("#d9cd9d9").length - 1;
        cuerpo = cuerpo.split("#d9cd9d9").join("#d9d9d9");
        // Tabla de responsables dañada (solo en el correo de la rama No de OPPSfinalizarRevisión).
        let reparado = false;
        if (cuerpo.includes(FRAGMENTO_DANADO)) { cuerpo = cuerpo.replace(FRAGMENTO_DANADO, FRAGMENTO_REPARADO); reparado = true; }
        p["emailMessage/Body"] = cuerpo;
        cambios.push({ accion: ruta + nombre, asuntoAntes: asunto0.slice(0, 80), asuntoDespues: p["emailMessage/Subject"].slice(0, 80), enlacesReemplazados: previos.length, enlacesAntes: [...new Set(previos.map(x => x.split("/a/")[1].slice(0, 36)))], parrafoAgregado: agregado, botonAgregado: true, coloresCorregidos: malos, tablaReparada: reparado });
      }
      recorrer(a.actions, ruta + nombre + "/");
      if (a.else) recorrer(a.else.actions, ruta + nombre + "(no)/");
      for (const [c, v] of Object.entries(a.cases || {})) recorrer(v.actions, `${ruta}${nombre}[${c}]/`);
      if (a.default) recorrer(a.default.actions, ruta + nombre + "[pred]/");
    }
  })(snap.definition.actions, "");
  if (archivo.startsWith("OPPScreateFolderProy__")) cambios.push(...ajustesCrearProyecto(snap.definition.actions));
  if (archivo.startsWith("OPPSfinalizarRevisión__")) cambios.push(estadoValido(snap.definition.actions));
  const texto = JSON.stringify(snap.definition);
  if (texto.includes("[OPPS]")) throw new Error(`${archivo}: quedó un [OPPS] sin cambiar`);
  if (/\/a\/8d040485/.test(texto)) throw new Error(`${archivo}: quedó un enlace a la app anterior`);
  if (texto.includes("&lt;tr&gt;") || texto.includes("#d9cd9d9")) throw new Error(`${archivo}: quedó HTML dañado`);
  fs.writeFileSync(path.join(DESTINO, archivo), JSON.stringify(snap, null, 2));
  informe.push({ flujo: snap.displayName, archivo, correos: cambios });
}
fs.writeFileSync(path.join(DESTINO, "_cambios_correos.json"), JSON.stringify(informe, null, 2));
for (const f of informe) for (const c of f.correos) console.log(c.campo
  ? `${f.flujo} | ${c.accion} | ${c.campo} -> ${c.despues}`
  : `${f.flujo} | ${c.accion} | ${c.asuntoDespues} | enlaces reemplazados: ${c.enlacesReemplazados} (${c.enlacesAntes.join(", ")}) | botón: ${c.botonAgregado} | colores corregidos: ${c.coloresCorregidos} | tabla reparada: ${c.tablaReparada}`);
