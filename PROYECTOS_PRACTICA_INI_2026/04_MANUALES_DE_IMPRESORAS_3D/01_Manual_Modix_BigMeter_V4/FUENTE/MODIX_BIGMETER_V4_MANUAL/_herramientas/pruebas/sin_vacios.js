// Recorre todas las vistas y busca marcadores de imagen pendiente, recuadros vacíos o enlaces fuera de la carpeta web.
const rutas = ['#/', '#/indice', ...MDX.caps.map(c => '#/cap/' + c.id), '#/guias', '#/diagnostico', '#/comandos', '#/componentes', '#/materiales', '#/defectos', '#/calendario', '#/bitacora',
  '#/verificar', '#/videos', '#/fotos', '#/referencias', '#/herramientas-galeria', '#/descargas', '#/checklists', '#/acerca', '#/asistente?q=lubricar%20husillos'];
const mal = [];
for (const r of rutas) {
  location.hash = r; await dormir(260);
  const m = document.getElementById('main');
  const t = m.innerText;
  if (/fotograf[ií]a institucional pendiente|imagen pendiente|foto pendiente|no requiere imagen|no existe material oficial|No se pudo mostrar/i.test(t) || /bNo indicadob/.test(t)) mal.push(r + ' texto');
  if (m.querySelector('.pending, .noimg, .t-img.none')) mal.push(r + ' recuadro');
  m.querySelectorAll('a[href^="../"]').forEach(a => mal.push(r + ' enlace ' + a.getAttribute('href')));
  m.querySelectorAll('img').forEach(i => { if (!i.getAttribute('src')) mal.push(r + ' img sin src'); });
}
// todos los pasos de todas las guías
let pasos = 0;
for (const g of MDX.guias) {
  location.hash = '#/guia/' + g.id; await dormir(220);
  for (let k = 0; k < 40; k++) {
    const st = document.getElementById('gpStage'); pasos++;
    if (st.querySelector('.noimg') || /no requiere imagen/.test(st.innerText)) mal.push('guía ' + g.id + ' paso ' + (k + 1));
    const nx = document.getElementById('gpNext'); if (!nx || nx.disabled) break; nx.click(); await dormir(40);
  }
}
// fichas de defectos
for (const d of MDX.defectos) { location.hash = '#/defectos?d=' + d.id; await dormir(200); const mb = document.querySelector('.modal'); if (mb && mb.querySelector('.pending')) mal.push('defecto ' + d.id); document.querySelectorAll('.modal-backdrop').forEach(x => x.remove()); }
return { rutas: rutas.length, pasosRevisados: pasos, defectos: MDX.defectos.length, problemas: mal };
