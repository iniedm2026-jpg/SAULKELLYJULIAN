// Genera 02_Manual_Interactivo/index.html y Manual-Modix-BigMeter-V4.html (idénticos) con la lista de scripts
// de datos en el orden correcto. Uso: node construir_index.mjs
import { readdirSync, writeFileSync, existsSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const AQUI = dirname(fileURLToPath(import.meta.url));
const APP = join(AQUI, '..', '02_Manual_Interactivo');
const DATA = join(APP, 'data');
const caps = readdirSync(join(DATA, 'caps')).filter((f) => f.endsWith('.js')).sort().map((f) => 'data/caps/' + f);
const ORDEN = ['photos.js', 'videos.js', 'guias.js', 'diagnostics.js', 'commands.js', 'components.js', 'maintenance.js', 'verify.js', 'materiales.js', 'defectos.js', 'herramientas.js', 'checklists.js'];
const resto = readdirSync(DATA).filter((f) => f.endsWith('.js') && f !== '_base.js');
const datos = [...ORDEN.filter((f) => resto.includes(f)), ...resto.filter((f) => !ORDEN.includes(f)).sort()].map((f) => 'data/' + f);
const faltan = ORDEN.filter((f) => !resto.includes(f));
const scripts = ['assets/js/vendor/qrcode.js', 'assets/js/icons.js', 'data/_base.js', ...caps, ...datos, 'assets/js/core.js', 'assets/js/views.js', 'assets/js/widgets.js', 'assets/js/asistente.js', 'assets/js/descargas.js'];
for (const s of scripts) if (!existsSync(join(APP, s))) { console.error('No existe: ' + s); process.exit(1); }

const html = `<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Manual interactivo · Modix BIG-Meter V4</title>
<meta name="description" content="Manual interactivo de operación, calibración y mantenimiento de la impresora 3D Modix BIG-Meter V4. División de Ingeniería, Autoridad del Canal de Panamá. Material de consulta interna.">
<meta name="robots" content="noindex, nofollow">
<meta name="theme-color" content="#151515">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; media-src 'self'; font-src 'self'; frame-src https://www.youtube-nocookie.com; connect-src 'none'; object-src 'none'; base-uri 'none'; form-action 'none'">
<link rel="icon" type="image/png" sizes="32x32" href="assets/img/logos/favicon-modix-32.png">
<link rel="icon" type="image/png" sizes="64x64" href="assets/img/logos/favicon-modix.png">
<link rel="apple-touch-icon" sizes="180x180" href="assets/img/logos/favicon-modix-180.png">
<link rel="stylesheet" href="assets/css/app.css">
<script>try { var t = JSON.parse(localStorage.getItem('mdx.tema')); if (t === 'light' || t === 'dark') document.documentElement.setAttribute('data-theme', t); } catch (e) {}</script>
</head>
<body>
<a class="skip" href="#main" onclick="document.getElementById('main').focus();return false;">Saltar al contenido</a>
<header class="topbar">
  <button class="icon-btn" id="menuBtn" data-ico="menu" aria-label="Abrir o cerrar el menú" aria-expanded="false" aria-controls="sidebar"></button>
  <a class="brand" href="#/" aria-label="Inicio del manual Modix BIG-Meter V4">
    <span class="brand-chip"><img src="assets/img/logos/logo-modix.png" alt="Modix" width="84" height="28"></span>
    <span class="brand-txt"><b>BIG-Meter V4 · Manual interactivo</b><span>División de Ingeniería · Uso interno</span></span>
  </a>
  <button class="tb-search" id="searchBtn" data-ico="search" aria-label="Buscar en el manual (Ctrl+K)"><span>Buscar en el manual…</span><kbd>Ctrl K</kbd></button>
  <div class="tb-right">
    <img class="acp-logo" src="assets/img/logos/logo-acp-blanco.png" alt="Autoridad del Canal de Panamá" width="142" height="30">
    <button class="icon-btn" id="themeBtn" aria-label="Cambiar tema"></button>
  </div>
</header>
<div class="read-progress" id="readProgress" aria-hidden="true"></div>
<nav class="sidebar" id="sidebar" aria-label="Contenido del manual"></nav>
<div class="scrim" id="scrim" aria-hidden="true"></div>
<main class="main" id="main" tabindex="-1">
  <noscript><div class="page"><div class="callout advertencia"><div><b class="sig">JAVASCRIPT DESACTIVADO</b><p>Este manual interactivo necesita JavaScript. Ábralo en un navegador actualizado (Edge, Chrome o Firefox) o consulte la guía resumida en PDF de la carpeta 05_PDF.</p></div></div></div></noscript>
</main>
${scripts.map((s) => `<script src="${s}"></script>`).join('\n')}
<script>
if (window.MDX && MDX.icon && MDX.render && MDX.caps && MDX.caps.length) {
  document.querySelectorAll('[data-ico]').forEach(function (e) { e.insertAdjacentHTML('afterbegin', MDX.icon(e.getAttribute('data-ico'))); });
} else { // el HTML se abrió sin sus carpetas assets/ y data/
  document.body.innerHTML = '<div style="max-width:720px;margin:40px auto;padding:20px;font:16px/1.55 Segoe UI,system-ui,sans-serif;color:#1B1D21"><h1 style="color:#C00000;font-size:1.5rem">Faltan los archivos del manual</h1><p>Este archivo HTML necesita las carpetas <b>assets</b> y <b>data</b> que lo acompañan. Descomprima el paquete completo (<b>MODIX_BIGMETER_V4_WEB_GitHubPages.zip</b>, o la carpeta <b>02_Manual_Interactivo</b> del paquete general) y abra <b>Manual-Modix-BigMeter-V4.html</b> desde esa carpeta, sin moverlo.</p></div>';
}
</script>
</body>
</html>
`;
writeFileSync(join(APP, 'index.html'), html, 'utf8');
writeFileSync(join(APP, 'Manual-Modix-BigMeter-V4.html'), html, 'utf8');
console.log(`index.html y Manual-Modix-BigMeter-V4.html: ${scripts.length} scripts (${caps.length} capítulos, ${datos.length} datos).` + (faltan.length ? ' Pendientes: ' + faltan.join(', ') : ''));
