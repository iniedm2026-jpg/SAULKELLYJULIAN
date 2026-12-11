// Actualiza la guía de uso embebida (asset "guia.html") con la organización de la versión 5.5 y las novedades
// anteriores (5.2–5.4).
export function actualizarGuia(html) {
  const cambios = [];
  const rep = (a, b, id) => { if (!html.includes(a)) throw new Error('Guía: no se encontró el texto para "' + id + '"'); html = html.replace(a, b); cambios.push(id); };
  rep('(versión 5.0)</h1>', '(versión 5.5)</h1>', 'titulo');
  rep('<h2>Novedades de la versión 5.0', `<h2>Versión 5.5 — el pasamanos en el centro</h2>
<ul>
<li><strong>Inicio en el pasamanos</strong>: la aplicación abre directamente el mecanismo MG 57 con su modelo CAD completo, sin barcos ni locomotoras. Barra inferior: <em>Bajar / Subir pasamanos</em>, <em>Pausar</em>, <em>Vistas</em>, <em>Piezas</em>, <em>Desarmar / Armar</em>, <em>Ver en plano</em> y <em>Ver esclusas completas</em>. Los controles técnicos originales están en <em>Controles técnicos</em>.</li>
<li><strong>Plano incluido</strong>: el PDF 5184-0002-M-(0001-0014) va dentro de la aplicación. Al seleccionar una pieza, <em>Ver en plano</em> abre su hoja centrada en la llamada (globo y línea guía), en su vista de detalle o en su fila de la lista de partes. <em>Volver al modelo</em> conserva la selección.</li>
<li><strong>Esclusas completas</strong>: experiencia aparte con los dos barcos esperando fuera de las cámaras — el portacontenedores en el extremo superior (noroeste, lado del Puente Centenario, vía este) y el crucero en el extremo inferior (sureste, hacia Miraflores, vía oeste). Un solo tránsito a la vez en este simulador. Controles: elegir barco, iniciar tránsito, pausar / continuar, reiniciar, vista y <em>Volver al pasamanos</em>; el mando manual por conjunto queda en <em>Avanzado</em>.</li>
<li><strong>Entorno regional</strong>: Puente Centenario a unos 2,8 km aguas arriba y esclusas de Miraflores a unos 2,6 km aguas abajo, con orientación geográfica real (brújula). Son referencias visuales con detalle reducido.</li>
<li><strong>Escalera de la hoja</strong>: se conserva la geometría CAD original; se guarda bajando sobre la hoja con los barandales plegados.</li>
</ul>
<h2>Novedades de las versiones 5.2 a 5.4</h2>
<ul>
<li><strong>Disposición del plano</strong>: dos vías (oeste y este) separadas por la isla central, seis conjuntos de compuertas por vía (MG 50 a MG 73). El pasamanos detallado es el de la hoja MG 57 (vía oeste) y su gemela MG 56.</li>
<li><strong>Paso peatonal y bloqueos</strong>: antes de retirar el paso se enciende la baliza roja; después se guarda la escalera y se baja el pasamanos. Las hojas no se mueven si la escalera o el pasamanos no están recogidos y quietos, ni abren con desnivel (tolerancia 5 cm).</li>
<li><strong>Piezas y líneas</strong>: catálogo del plano 5184-0002 con buscador, selección múltiple, enfoque, ficha, modos de líneas del desarme, visibilidad de piezas y separación.</li>
<li><strong>Tutorial</strong> por módulos para PC y gafas; <strong>cámara libre</strong> ajustable; torre de control, consola y acceso a las salas por la escotilla de la isla.</li>
</ul>
<h2>Novedades de la versión 5.0`, 'novedades');
  // 5.8.3: las fotos y videos de referencia van dentro del HTML
  rep('Los videos de referencia están en la carpeta <code>referencias</code>, junto al HTML.', 'Las fotos y videos de referencia van dentro del HTML.', 'referencias');
  rep('Mantén juntos el HTML y la carpeta <code>referencias</code>.', 'Basta con el archivo HTML: las fotos y videos de referencia van dentro.', 'referencias2');
  rep('Entorno de esclusa genérico', 'Entorno de las esclusas de Pedro Miguel (representación aproximada a partir del plano, de fotografías y de coordenadas de OpenStreetMap; ver Documentacion)', 'entorno');
  return { html, cambios };
}
