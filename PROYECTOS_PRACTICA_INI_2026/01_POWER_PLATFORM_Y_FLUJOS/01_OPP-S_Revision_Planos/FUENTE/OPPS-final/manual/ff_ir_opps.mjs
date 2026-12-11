import { conectarFirefox } from "./bidi.mjs";
const b = await conectarFirefox();
try {
  await b.navegar("https://apps.powerapps.com/play/e/9abd7fc3-6832-e290-b7fb-b9274ab38415/a/de1315a7-d3c1-4c5d-9a23-28e31de2af5c?tenantId=e9d094df-e4a7-405f-aeaf-13ec2fb28cef");
  const t0 = Date.now(); let n = 0;
  while (Date.now() - t0 < 90000) { n = await b.evalApp(`document.querySelectorAll('[data-control-name]').length`).catch(() => 0); if (n > 20) break; await new Promise(s => setTimeout(s, 3000)); }
  console.log("título:", await b.evalPag("document.title"), "| controles:", n);
  await new Promise(s => setTimeout(s, 4000));
  await b.captura("capturas/_estado_ff.png");
} finally { await b.cerrar(); }
