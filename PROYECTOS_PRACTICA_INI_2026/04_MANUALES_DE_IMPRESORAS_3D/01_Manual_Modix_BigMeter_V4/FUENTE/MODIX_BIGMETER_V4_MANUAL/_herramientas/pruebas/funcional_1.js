// Pruebas funcionales del manual (se evalúa dentro de la página con evaluar_en_navegador.mjs).
const R = {}; const $ = (s, el) => (el || document).querySelector(s); const $$ = (s, el) => [...(el || document).querySelectorAll(s)];
const ir = async (h, ms = 350) => { location.hash = h; await dormir(ms); };
const ok = (k, v, det) => { R[k] = v ? 'OK' : 'FALLA' + (det ? ': ' + det : ''); };
const descargas = []; const dl0 = MDX.download; MDX.download = (n, c, t) => { descargas.push({ n, len: String(c).length, c: String(c).slice(0, 400) }); };
try {
  // 1. Buscador
  const b1 = MDX.search('sinfines'), b2 = MDX.search('no sale filamento'), b3 = MDX.search('ZC0'), b4 = MDX.search('m18'), b5 = MDX.search('cama desnivelada'), b6 = MDX.search('nozzle'), b7 = MDX.search('calibracion bltouch');
  ok('buscador_sinonimo_sinfines', b1.some((r) => /husillo/i.test(r.t)), b1.slice(0, 2).map((r) => r.t).join('|'));
  ok('buscador_no_sale_filamento', b2.some((r) => /no sale filamento/i.test(r.t)), b2.slice(0, 2).map((r) => r.t).join('|'));
  ok('buscador_ZC0', b3.length > 0 && b3.some((r) => /ZC0/.test(r.t + r.k)), b3.slice(0, 2).map((r) => r.t).join('|'));
  ok('buscador_M18', b4.some((r) => /^M18 /.test(r.t)));
  ok('buscador_sin_acentos', b7.some((r) => /BLTouch/i.test(r.t)));
  ok('buscador_ingles_nozzle', b6.some((r) => /boquilla/i.test(r.t)), b6.slice(0, 2).map((r) => r.t).join('|'));
  R.buscador_grupos_cama = [...new Set(b5.map((r) => r.g))].join(', ');
  // Paleta Ctrl+K
  document.dispatchEvent(new KeyboardEvent('keydown', { key: 'k', ctrlKey: true, bubbles: true })); await dormir(200);
  const inp = $('.cmdk input'); ok('ctrlK_abre', !!inp);
  if (inp) { inp.value = 'lubricar husillos'; inp.dispatchEvent(new Event('input', { bubbles: true })); await dormir(250); const items = $$('#cmdkRes .cmdk-item'); ok('ctrlK_resultados', items.length > 3, items.length); ok('ctrlK_resaltado', !!$('#cmdkRes mark'));
    inp.dispatchEvent(new KeyboardEvent('keydown', { key: 'ArrowDown', bubbles: true })); inp.dispatchEvent(new KeyboardEvent('keydown', { key: 'Enter', bubbles: true })); await dormir(400); ok('ctrlK_enter_navega', location.hash !== '#/' && !$('.cmdk'), location.hash); }
  // 2. Guía: avanzar y retroceder
  await ir('#/guia/cargar-t1', 500);
  const c0 = ($('#gpCount') || {}).textContent; $('#gpNext').click(); await dormir(150); $('#gpNext').click(); await dormir(150); const c2 = $('#gpCount').textContent; $('#gpPrev').click(); await dormir(150); const c1 = $('#gpCount').textContent;
  ok('guia_avanza_retrocede', c0 !== c2 && c1 !== c2, [c0, c2, c1].join(' → '));
  document.dispatchEvent(new KeyboardEvent('keydown', { key: 'ArrowRight', bubbles: true })); await dormir(150); R.guia_teclado = $('#gpCount').textContent;
  // 3. Diagnóstico
  await ir('#/diagnostico/no-sale-filamento', 400);
  let pasos = 0; while ($('[data-op]') && pasos < 12) { $('[data-op="0"]').click(); await dormir(80); pasos++; }
  ok('diagnostico_llega_a_final', !!$('.dg-end'), 'pasos ' + pasos); const fin1 = ($('.dg-end h3') || {}).textContent;
  $('#dgBack').click(); await dormir(100); ok('diagnostico_atras', !!$('[data-op]'));
  $('#dgReset').click(); await dormir(100); ok('diagnostico_reiniciar', /Pregunta 1/.test($('#dgc').textContent)); R.diagnostico_fin = fin1;
  // 4. Comandos y copiar
  await ir('#/comandos/M119', 400);
  ok('comando_ficha', /M119/.test(($('.gc-top code') || {}).textContent || ''));
  const cb = $('[data-copy]'); if (cb) { cb.click(); await dormir(300); } ok('copiar_feedback', !!$('.toast') || /Copiado/i.test(cb ? cb.textContent : ''), ($('.toast') || {}).textContent);
  ok('comando_aviso_no_envia', /no envía comandos/i.test(document.body.textContent));
  // 5. Calendario: registrar
  localStorage.removeItem('mdx.mant.reg');
  await ir('#/calendario', 500);
  const a = MDX.mants.find((x) => x.dias); const btn = $('[data-reg="' + a.id + '"]'); btn.click(); await dormir(200);
  const fecha = MDX.addDays(MDX.today(), -10); $('#rf').value = fecha; $('#rr').value = 'Técnico de prueba'; $('#rok').click(); await dormir(300);
  const e = MDX.mantEstado(a); ok('calendario_registra_y_calcula', e.last && e.last.fecha === fecha && e.prox === MDX.addDays(fecha, a.dias), JSON.stringify({ prox: e.prox, txt: e.txt, dias: a.dias }));
  R.calendario_estado_fila = ($('#a-' + a.id + ' .st') || {}).textContent;
  $('#cCsv').click(); await dormir(100); ok('calendario_csv', descargas.some((d) => /Calendario_Mantenimiento/.test(d.n) && d.len > 1000));
  $('#cBk').click(); await dormir(100); ok('calendario_respaldo_json', descargas.some((d) => /Respaldo_Manual_Modix/.test(d.n) && /mant\.reg/.test(d.c)));
  // 6. Bitácora
  localStorage.removeItem('mdx.bitacora');
  await ir('#/bitacora', 400);
  const f = $('#bf'); f.fecha.value = MDX.today(); f.tipo.value = 'Lubricación'; f.comp.value = 'Husillos de bolas'; f.resp.value = 'Operador de prueba'; f.desc.value = 'Prueba automática de registro'; f.accion.value = 'Lubricación con Mobil Vactra No. 2 SLC';
  f.requestSubmit(); await dormir(250); ok('bitacora_guarda', $$('#bl tbody tr').length === 1);
  $('[data-ed]').click(); await dormir(100); f.desc.value = 'Prueba automática editada'; f.requestSubmit(); await dormir(200); ok('bitacora_edita', /editada/.test($('#bl').textContent));
  f.fecha.value = MDX.today(); f.resp.value = 'Operador 2'; f.desc.value = 'Segundo registro'; f.requestSubmit(); await dormir(200);
  $$('[data-rm]')[0].click(); await dormir(200); const conf = $('.modal-backdrop .btn.primary, .modal-backdrop .btn.danger'); ok('bitacora_confirma_eliminar', !!conf); if (conf) { conf.click(); await dormir(200); } ok('bitacora_elimina', $$('#bl tbody tr').length === 1, $$('#bl tbody tr').length);
  $('#bCsv').click(); await dormir(100); ok('bitacora_csv', descargas.some((d) => /Bitacora_Modix/.test(d.n)));
  // 7. Datos por verificar
  await ir('#/verificar', 400);
  const v0 = MDX.vers[0]; const chk = $('[data-rev="' + v0.id + '"]'); chk.click(); await dormir(150); const val = $('[data-val="' + v0.id + '"]'); val.value = 'Valor de prueba'; val.dispatchEvent(new Event('change', { bubbles: true })); await dormir(100);
  ok('verificar_guarda', (MDX.store.get('ver.estado', {})[v0.id] || {}).val === 'Valor de prueba');
  // 8. Tema
  const t = []; for (let i = 0; i < 3; i++) { $('#themeBtn').click(); await dormir(80); t.push(document.documentElement.getAttribute('data-theme') || 'auto'); }
  ok('tema_ciclo', t.join(',') === 'light,dark,auto', t.join(','));
  // 9. Video y QR
  const vid = MDX.videos[0].id; await ir('#/videos?v=' + vid, 600);
  const mv = $('.modal-backdrop'); ok('video_modal', !!mv); ok('video_sin_iframe_hasta_pulsar', mv && !mv.querySelector('iframe')); ok('video_qr', mv && !!mv.querySelector('.qr svg')); ok('video_enlace_youtube', mv && !!mv.querySelector('a[href="https://www.youtube.com/watch?v=' + vid + '"]'));
  if (mv) { mv.querySelector('[data-close]').click(); await dormir(150); }
  // 10. Imagen ampliable (lightbox)
  await ir('#/cap/mant-husillos', 600);
  const img = $('#main figure img[data-k]'); if (img) { img.click(); await dormir(200); } ok('lightbox_abre', !!$('.lightbox'));
  if ($('.lightbox')) { const t1 = $('.lb-title').textContent; document.dispatchEvent(new KeyboardEvent('keydown', { key: 'ArrowRight', bubbles: true })); await dormir(120); R.lightbox_siguiente = t1 !== $('.lb-title').textContent ? 'OK' : 'una sola imagen'; document.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape', bubbles: true })); await dormir(100); ok('lightbox_cierra', !$('.lightbox')); }
  // 11. Componentes
  await ir('#/componentes', 500); $('.hotspot').click(); await dormir(200); ok('componente_panel', $('#cp h3') && $('#cp h3').textContent.length > 3, ($('#cp h3') || {}).textContent);
  // 12. Materiales: comparar
  await ir('#/materiales', 400); const cm = $$('[data-cmp]'); cm[0].click(); await dormir(80); $$('[data-cmp]')[1].click(); await dormir(150); ok('materiales_compara', !!$('#mcmp table'));
  // 13. Defectos
  await ir('#/defectos?d=' + MDX.defectos[0].id, 500); ok('defecto_modal', !!$('.modal-backdrop')); const mb = $('.modal-backdrop [data-close]'); if (mb) mb.click(); await dormir(100);
  // 14. Simulaciones
  await ir('#/cap/dwc', 600); const dwc = $('.dwc'); ok('sim_dwc', !!dwc && /SIMULACIÓN EDUCATIVA/.test(document.body.textContent));
  if (dwc) { $$('.dwc-nav button')[1].click(); await dormir(80); const di = $('#dwcIn'); di.value = 'M115'; di.dispatchEvent(new KeyboardEvent('keydown', { key: 'Enter', bubbles: true })); await dormir(100); ok('sim_dwc_consola_no_envia', /No enviado/.test(($('#dwcLog') || {}).textContent || '')); }
  await ir('#/cap/calibracion', 600); ok('sim_malla', !!$('.hm-grid'));
  await ir('#/cap/modos-idex', 600); ok('sim_idex', !!$('#ia-beam'));
  await ir('#/cap/finales', 600); ok('sim_finales_M119', !!$('#m119out table'));
  // 15. Asistente
  await ir('#/asistente?q=' + encodeURIComponent('¿Cómo se lubrican los husillos?'), 600); ok('asistente_responde', $$('.msg.bot').length >= 1 && /husillo/i.test($$('.msg.bot').pop().textContent));
  // 16. Marcadores e historial
  await ir('#/cap/idex', 500); const bm = $('[data-bm]'); bm.click(); await dormir(100); await ir('#/marcadores', 300); ok('marcador_guardado', /IDEX/i.test($('#main').textContent)); await ir('#/historial', 300); ok('historial', $$('#main a[href^="#/"]').length > 3);
  // 17. Menú lateral: filtro
  const fl = $('#sidebar input'); if (fl) { fl.value = 'husillo'; fl.dispatchEvent(new Event('input', { bubbles: true })); await dormir(150); R.menu_filtro_visibles = $$('#sidebar a').filter((a) => a.offsetParent).length; }
  // 18. Ruta inexistente
  await ir('#/no-existe', 200); ok('ruta_inexistente_controlada', /no existe/i.test($('#main').textContent));
  // datos para la recarga
  localStorage.setItem('mdx.qa.marca', JSON.stringify('persistencia'));
  R.descargas = descargas.map((d) => d.n);
} catch (err) { R.EXCEPCION = String(err && err.stack || err).slice(0, 500); }
MDX.download = dl0;
return R;
