// Prueba (flujo temporal que se borra; no escribe en SharePoint): HTML → zip (Office Script de OPP-S) → PDF (Adobe) → PNG (Adobe).
import fs from "node:fs";
import { ejecutarTemporal } from "file:///D:/ClaudeTemp/FLUJOS-OPPS/herramientas/flujo_temporal.mjs";
const html = fs.readFileSync(process.argv[2] || "prueba.html", "utf8");
const pageSize = process.argv[3] || "Default";
const ref = {
  shared_excelonlinebusiness: { connectionName: "df0114f64b134220b68d852d0c62100b", source: "Embedded", id: "/providers/Microsoft.PowerApps/apis/shared_excelonlinebusiness", tier: "NotSpecified" },
  shared_adobepdftools: { connectionName: "shared-adobepdftools-adad3d28-c233-4055-8b03-778077d2d5c8", source: "Embedded", id: "/providers/Microsoft.PowerApps/apis/shared_adobepdftools", tier: "NotSpecified" },
};
const op = (api, id, parameters, runAfter) => ({ type: "OpenApiConnection", runAfter, inputs: { parameters, host: { apiId: `/providers/Microsoft.PowerApps/apis/${api}`, connectionName: api, operationId: id }, authentication: "@parameters('$authentication')" } });
const r = await ejecutarTemporal({ nombre: "OBS_prueba_adobe", connectionReferences: ref,
  actions: {
    Html: { type: "Compose", runAfter: {}, inputs: html },
    Zip: op("shared_excelonlinebusiness", "RunScriptProd", { source: "sites/pancanal.sharepoint.com,958fd4c5-f244-4af4-8724-92c90c061583,d6f2ad4d-5bb3-4c05-a3bf-b7c9e2e819e1",
      drive: "b!xdSPlUTy9EqHJJLJDAYVg02t8tazWwVMo7-3yeLoGeEMx9oW7kagRZ3xSV1gxQUW", file: "016BTY2DEGWSKR7LEIHZBZVWJ3RR2UEYML",
      scriptId: "ms-officescript%3A%2F%2Fonedrive_business_itemlink%2F01ZI33NMDBFJLRQZPONJBZV6ZFDWUYTWIJ", "ScriptParameters/htmlBase64": "@base64(outputs('Html'))" }, { Html: ["Succeeded"] }),
    Pdf: op("shared_adobepdftools", "CreatePDFFromStaticHtml", { pageSize, inputFileName: "calendario.zip",
      "InputFile0/body": "@json(concat('{\"$content-type\":\"application/zip\",\"$content\":\"', body('Zip')?['result'], '\"}'))", includeHeaderFooter: false, "x-region-value": "-ue1" }, { Zip: ["Succeeded"] }),
    Png: op("shared_adobepdftools", "ExportPDFToImage", { inputFileName: "calendario.pdf", targetFormat: "PNG",
      "InputFile0/body": "@json(concat('{\"$content-type\":\"application/pdf\",\"$content\":\"', body('Pdf')?['fileContent'], '\"}'))", "x-region-value": "-ue1" }, { Pdf: ["Succeeded"] }),
  },
  resultado: { zipErr: "@if(equals(actions('Zip')?['status'],'Succeeded'), '', string(outputs('Zip')))", pdfErr: "@if(equals(actions('Pdf')?['status'],'Succeeded'), '', string(outputs('Pdf')))",
    pngErr: "@if(equals(actions('Png')?['status'],'Succeeded'), '', string(outputs('Png')))",
    pdf: "@body('Pdf')?['fileContent']", png: "@body('Png')?['fileContent']", pngName: "@body('Png')?['fileName']", pngType: "@body('Png')?['fileContentType']" } });
const s = r.salida || {};
console.log("estado", r.estado, "| zipErr", (s.zipErr || "").slice(0, 300), "| pdfErr", (s.pdfErr || "").slice(0, 300), "| pngErr", (s.pngErr || "").slice(0, 300));
console.log("png:", s.pngName, s.pngType);
const sal = process.argv[4] || "salida";
if (s.pdf) fs.writeFileSync(`${sal}.pdf`, Buffer.from(s.pdf, "base64"));
if (s.png) fs.writeFileSync(`${sal}.${(s.pngType || "").includes("zip") ? "zip" : "png"}`, Buffer.from(s.png, "base64"));
