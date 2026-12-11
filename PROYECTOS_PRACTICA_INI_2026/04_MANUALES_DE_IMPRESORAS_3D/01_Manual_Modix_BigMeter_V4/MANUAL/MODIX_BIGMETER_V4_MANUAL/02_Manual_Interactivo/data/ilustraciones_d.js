/* Ilustraciones educativas propias (prefijo d-) para los capítulos de mantenimiento 21–29.
   Diagramas esquemáticos, no a escala. Se basan en la documentación de Modix citada en cada capítulo.
   Colores: currentColor para trazos y textos; variables del tema con valor de respaldo. */

/* Husillo de bolas vs varilla roscada vs guía lineal */
MDX.ilus('d-husillo-guia-varilla', '<svg viewBox="0 0 760 300" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Comparación entre husillo de bolas, varilla roscada y guía lineal" font-family="inherit" font-size="13">' +
  '<g fill="none" stroke="currentColor" stroke-width="2">' +
  '<rect x="8" y="8" width="240" height="250" rx="10" stroke-opacity=".35"/><rect x="260" y="8" width="240" height="250" rx="10" stroke-opacity=".35"/><rect x="512" y="8" width="240" height="250" rx="10" stroke-opacity=".35"/>' +
  /* husillo de bolas */
  '<path d="M28 140 h200"/><path d="M28 120 h200"/>' +
  '<path d="M36 120 q6 10 0 20 M52 120 q6 10 0 20 M68 120 q6 10 0 20 M164 120 q6 10 0 20 M180 120 q6 10 0 20 M196 120 q6 10 0 20 M212 120 q6 10 0 20"/>' +
  '<rect x="84" y="96" width="72" height="68" rx="6" fill="var(--surface-2,#e9ecef)" fill-opacity=".6"/>' +
  '</g>' +
  '<g fill="var(--brand,#C71924)"><circle cx="96" cy="118" r="5"/><circle cx="110" cy="118" r="5"/><circle cx="124" cy="118" r="5"/><circle cx="138" cy="118" r="5"/><circle cx="96" cy="142" r="5"/><circle cx="110" cy="142" r="5"/><circle cx="124" cy="142" r="5"/><circle cx="138" cy="142" r="5"/></g>' +
  '<g fill="currentColor"><text x="128" y="34" text-anchor="middle" font-weight="700">Husillo de bolas</text><text x="128" y="52" text-anchor="middle" font-size="12">(eje Z de la BIG-Meter V4)</text>' +
  '<text x="120" y="186" text-anchor="middle" font-size="12">Tuerca de bolas</text><text x="128" y="214" text-anchor="middle" font-size="12">Bolas que ruedan y recirculan</text><text x="128" y="232" text-anchor="middle" font-size="12">Convierte giro en desplazamiento</text></g>' +
  /* varilla roscada */
  '<g fill="none" stroke="currentColor" stroke-width="2"><path d="M280 120 l10 20 l10 -20 l10 20 l10 -20 l10 20 l10 -20 l10 20 l10 -20 l10 20 l10 -20 l10 20 l10 -20 l10 20 l10 -20 l10 20 l10 -20 l10 20 l10 -20 l10 20 l10 -20"/><path d="M280 120 h200 M280 140 h200" stroke-opacity=".4"/>' +
  '<rect x="344" y="100" width="72" height="60" rx="4" fill="var(--surface-2,#e9ecef)" fill-opacity=".6"/></g>' +
  '<g fill="currentColor"><text x="380" y="34" text-anchor="middle" font-weight="700">Varilla roscada / trapezoidal</text><text x="380" y="52" text-anchor="middle" font-size="12">(NO se usa en el eje Z de la V4)</text>' +
  '<text x="380" y="186" text-anchor="middle" font-size="12">Tuerca maciza</text><text x="380" y="214" text-anchor="middle" font-size="12">Contacto por deslizamiento</text><text x="380" y="232" text-anchor="middle" font-size="12">Mayor fricción y desgaste</text></g>' +
  /* guía lineal */
  '<g fill="none" stroke="currentColor" stroke-width="2"><rect x="532" y="136" width="200" height="22" rx="3"/><rect x="582" y="104" width="100" height="40" rx="5" fill="var(--surface-2,#e9ecef)" fill-opacity=".6"/>' +
  '<path d="M582 112 h-8 v24 h8 M682 112 h8 v24 h-8" stroke="var(--ok,#1A7F45)"/></g>' +
  '<g fill="var(--brand,#C71924)"><circle cx="596" cy="140" r="4"/><circle cx="610" cy="140" r="4"/><circle cx="654" cy="140" r="4"/><circle cx="668" cy="140" r="4"/></g>' +
  '<path d="M552 92 h-14 m14 0 l-6 -5 m6 5 l-6 5 M712 92 h14 m-14 0 l6 -5 m-6 5 l6 5" stroke="currentColor" stroke-width="2" fill="none"/>' +
  '<g fill="currentColor"><text x="632" y="34" text-anchor="middle" font-weight="700">Guía lineal</text><text x="632" y="52" text-anchor="middle" font-size="12">(HIWIN MGW9H en X e Y)</text>' +
  '<text x="632" y="186" text-anchor="middle" font-size="12">Carro (bloque) con bolas</text><text x="632" y="204" text-anchor="middle" font-size="12">sobre un riel fijo</text><text x="632" y="222" text-anchor="middle" font-size="12">Guía el movimiento;</text><text x="632" y="240" text-anchor="middle" font-size="12">no lo produce</text></g>' +
  '<text x="380" y="288" text-anchor="middle" fill="currentColor" font-size="12" opacity=".75">Ilustración educativa, no a escala.</text></svg>');

/* Ubicación y nombres de los cuatro husillos / motores Z (vista superior) */
MDX.ilus('d-husillos-ubicacion', '<svg viewBox="0 0 560 400" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Vista superior con la ubicación de los cuatro husillos del eje Z" font-family="inherit" font-size="13">' +
  '<rect x="60" y="40" width="440" height="290" rx="6" fill="none" stroke="currentColor" stroke-width="3"/>' +
  '<rect x="110" y="80" width="340" height="210" rx="4" fill="var(--surface-2,#e9ecef)" fill-opacity=".55" stroke="currentColor" stroke-opacity=".5"/>' +
  '<text x="280" y="180" text-anchor="middle" fill="currentColor" font-weight="700">Cama (tres placas)</text><text x="280" y="200" text-anchor="middle" fill="currentColor" font-size="12">vista desde arriba</text>' +
  '<g fill="var(--brand,#C71924)"><circle cx="85" cy="65" r="13"/><circle cx="475" cy="65" r="13"/><circle cx="85" cy="305" r="13"/><circle cx="475" cy="305" r="13"/></g>' +
  '<g fill="#fff" font-weight="700" text-anchor="middle" font-size="11"><text x="85" y="69">Z1</text><text x="475" y="69">Z4</text><text x="85" y="309">Z2</text><text x="475" y="309">Z3</text></g>' +
  '<g fill="currentColor" font-size="12"><text x="105" y="30">Atrás izquierda · cable Z-B-L</text><text x="455" y="30" text-anchor="end">Atrás derecha · cable Z-B-R</text>' +
  '<text x="105" y="352">Frente izquierda · cable Z-F-L</text><text x="455" y="352" text-anchor="end">Frente derecha · cable Z-F-R</text></g>' +
  '<path d="M280 362 v26 m0 0 l-7 -9 m7 9 l7 -9" stroke="currentColor" stroke-width="2" fill="none"/>' +
  '<text x="296" y="384" fill="currentColor" font-weight="700">FRENTE (puertas y pantalla)</text>' +
  '<text x="280" y="396" text-anchor="middle" fill="currentColor" font-size="10" opacity=".7"> </text></svg>');

/* Conjunto de una esquina del eje Z */
MDX.ilus('d-conjunto-z', '<svg viewBox="0 0 560 420" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Componentes de una esquina del eje Z" font-family="inherit" font-size="12.5">' +
  '<g fill="none" stroke="currentColor" stroke-width="2">' +
  '<rect x="120" y="20" width="18" height="380" fill="var(--surface-2,#e9ecef)" fill-opacity=".5"/>' + /* perfil / guía Z */
  '<path d="M214 40 V350" stroke-width="6" stroke-opacity=".55"/>' + /* husillo */
  '<rect x="192" y="26" width="44" height="16" rx="3"/>' + /* rodamiento superior */
  '<rect x="186" y="170" width="56" height="40" rx="4" fill="var(--surface-2,#e9ecef)"/>' + /* tuerca */
  '<path d="M138 178 h48 M138 202 h48"/>' + /* soporte medio */
  '<rect x="192" y="328" width="44" height="14" rx="3"/><rect x="192" y="370" width="44" height="14" rx="3"/>' + /* rodamientos inferiores */
  '<ellipse cx="214" cy="356" rx="30" ry="7"/>' + /* engranaje grande */
  '<rect x="330" y="350" width="60" height="50" rx="4"/>' + /* motor */
  '<ellipse cx="360" cy="344" rx="12" ry="4"/>' + /* polea motor */
  '<path d="M214 349 L360 340 M214 363 L360 348" stroke="var(--brand,#C71924)"/>' + /* correa */
  '</g>' +
  '<g fill="currentColor">' +
  '<text x="245" y="38">Rodamiento de soporte superior</text>' +
  '<text x="250" y="186">Tuerca de bolas (no desmontar)</text><text x="250" y="202">unida al soporte medio de la cama</text>' +
  '<text x="250" y="110">Husillo de bolas TBI SFU1204</text><text x="250" y="126">(Ø 12 mm, paso 4 mm)</text>' +
  '<text x="20" y="250">Guía / perfil Z</text>' +
  '<text x="250" y="300">Rodamientos de soporte inferiores</text><text x="250" y="316">y engranaje grande del husillo</text>' +
  '<text x="400" y="372">Motor NEMA 23</text><text x="400" y="388">con polea de 20 dientes</text>' +
  '<text x="262" y="337" fill="var(--brand,#C71924)">Correa GT2 cerrada de 200 mm</text></g>' +
  '<text x="280" y="414" text-anchor="middle" fill="currentColor" font-size="11" opacity=".75">Ilustración educativa, no a escala. Componentes según la guía de ensamblaje del eje Z de Modix.</text></svg>');

/* Lubricación de un husillo de bolas */
MDX.ilus('d-lubricacion-husillo', '<svg viewBox="0 0 520 360" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Distribución controlada del aceite en un husillo de bolas" font-family="inherit" font-size="13">' +
  '<g fill="none" stroke="currentColor" stroke-width="2"><path d="M160 20 V330" stroke-width="7" stroke-opacity=".5"/>' +
  '<rect x="128" y="150" width="64" height="44" rx="5" fill="var(--surface-2,#e9ecef)"/>' +
  '<path d="M250 70 V290 M250 70 l-8 12 m8 -12 l8 12 M250 290 l-8 -12 m8 12 l8 -12"/></g>' +
  '<g fill="var(--info,#1F5FA8)"><path d="M120 134 q6 -12 12 0 a6 6 0 1 1 -12 0z"/><path d="M200 134 q6 -12 12 0 a6 6 0 1 1 -12 0z"/><path d="M160 126 q6 -12 12 0 a6 6 0 1 1 -12 0z"/></g>' +
  '<g fill="currentColor"><text x="270" y="60" font-weight="700">1. Limpiar el husillo</text><text x="270" y="78" font-size="12">aceite viejo, polvo y residuos</text>' +
  '<text x="270" y="130" font-weight="700">2. Pocas gotas en la unión</text><text x="270" y="148" font-size="12">tuerca – husillo</text>' +
  '<text x="270" y="200" font-weight="700">3. Recorrido completo de Z</text><text x="270" y="218" font-size="12">subir y bajar la cama para repartir</text>' +
  '<text x="270" y="270" font-weight="700">4. Retirar el exceso</text><text x="270" y="288" font-size="12">en los extremos superior e inferior</text></g>' +
  '<text x="260" y="350" text-anchor="middle" fill="currentColor" font-size="11" opacity=".75">Ilustración educativa basada en la guía «Maintenance» de Modix. Aceite: Mobil Vactra Oil No. 2 SLC.</text></svg>');

/* Lubricación de una guía lineal */
MDX.ilus('d-lubricacion-guia', '<svg viewBox="0 0 560 230" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Lubricación de una guía lineal" font-family="inherit" font-size="13">' +
  '<g fill="none" stroke="currentColor" stroke-width="2"><rect x="30" y="120" width="500" height="24" rx="3"/>' +
  '<rect x="220" y="88" width="110" height="40" rx="5" fill="var(--surface-2,#e9ecef)"/>' +
  '<path d="M20 120 v24 M540 120 v24" stroke="var(--brand,#C71924)" stroke-width="5"/>' +
  '<path d="M170 70 h210 m-210 0 l10 -7 m-10 7 l10 7 m200 -7 l-10 -7 m10 7 l-10 7"/></g>' +
  '<g fill="var(--info,#1F5FA8)"><path d="M80 106 q5 -10 10 0 a5 5 0 1 1 -10 0z"/><path d="M130 106 q5 -10 10 0 a5 5 0 1 1 -10 0z"/><path d="M400 106 q5 -10 10 0 a5 5 0 1 1 -10 0z"/><path d="M460 106 q5 -10 10 0 a5 5 0 1 1 -10 0z"/></g>' +
  '<g fill="currentColor"><text x="275" y="56" text-anchor="middle">Mover el carro de extremo a extremo</text>' +
  '<text x="275" y="170" text-anchor="middle">Riel HIWIN MGW9H con unas gotas de aceite a lo largo</text>' +
  '<text x="30" y="196" font-size="12" fill="var(--brand,#C71924)">Topes del riel colocados: el carro no debe salirse (perdería sus bolas).</text></g>' +
  '<text x="280" y="222" text-anchor="middle" fill="currentColor" font-size="11" opacity=".75">Ilustración educativa basada en la guía «Maintenance» de Modix.</text></svg>');

/* Prueba de igual tensión de las correas X */
MDX.ilus('d-flecha-correa', '<svg viewBox="0 0 560 280" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Prueba de flecha de una correa X con una carga de 500 g" font-family="inherit" font-size="13">' +
  '<g fill="none" stroke="currentColor" stroke-width="2"><rect x="20" y="40" width="520" height="16" rx="3" stroke-opacity=".5"/>' +
  '<circle cx="50" cy="72" r="16"/><circle cx="510" cy="72" r="16"/>' +
  '<path d="M50 88 L280 150 L510 88" stroke="var(--brand,#C71924)" stroke-width="3"/>' +
  '<path d="M280 150 v18 q0 10 -8 10" /><rect x="252" y="180" width="56" height="44" rx="6" fill="var(--surface-2,#e9ecef)"/>' +
  '<path d="M330 88 v62 m0 -62 l-6 9 m6 -9 l6 9 m-6 53 l-6 -9 m6 9 l6 -9" stroke="var(--info,#1F5FA8)"/></g>' +
  '<g fill="currentColor"><text x="280" y="207" text-anchor="middle" font-weight="700">≈ 500 g</text>' +
  '<text x="342" y="118" fill="var(--info,#1F5FA8)" font-weight="700">30–45 mm</text>' +
  '<text x="20" y="30" font-size="12">Perfil de referencia (o soporte de montaje)</text>' +
  '<text x="20" y="250" font-size="12">Eje Y en el centro de la impresora. Colgar la carga del centro de cada correa X con el gancho.</text>' +
  '<text x="20" y="268" font-size="12">La flecha debe ser similar en la correa delantera y en la trasera.</text></g></svg>');

/* Prisionero sobre la cara plana del eje */
MDX.ilus('d-polea-prisionero', '<svg viewBox="0 0 520 250" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Prisionero de la polea apretado sobre la cara plana del eje del motor" font-family="inherit" font-size="13">' +
  '<g fill="none" stroke="currentColor" stroke-width="2"><circle cx="140" cy="125" r="80" fill="var(--surface-2,#e9ecef)" fill-opacity=".5"/>' +
  '<path d="M110 85 A40 40 0 1 0 170 85 Z" fill="var(--surface,#fff)"/>' +
  '<rect x="128" y="20" width="24" height="64" fill="var(--brand,#C71924)" fill-opacity=".85" stroke="var(--brand,#C71924)"/>' +
  '<path d="M60 160 L40 200" stroke-opacity=".6"/></g>' +
  '<g fill="currentColor"><text x="240" y="50" font-weight="700">Prisionero (set screw)</text><text x="240" y="68" font-size="12">apretado contra la cara plana</text>' +
  '<text x="240" y="120" font-weight="700">Cara plana del eje del motor</text><text x="240" y="138" font-size="12">(eje en «D»)</text>' +
  '<text x="240" y="186" font-weight="700">Cuerpo de la polea</text><text x="240" y="204" font-size="12">20 dientes (GT2) en X, Y y Z</text>' +
  '<text x="20" y="240" font-size="11" opacity=".75">Ilustración educativa. Fijador de roscas azul opcional según Modix.</text></g></svg>');

/* Inspección externa vs trabajo interno */
MDX.ilus('d-niveles-electrico', '<svg viewBox="0 0 600 220" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Diferencia entre inspección externa y trabajo interno eléctrico" font-family="inherit" font-size="13">' +
  '<rect x="10" y="10" width="280" height="200" rx="10" fill="var(--ok,#1A7F45)" fill-opacity=".12" stroke="var(--ok,#1A7F45)" stroke-width="2"/>' +
  '<rect x="310" y="10" width="280" height="200" rx="10" fill="var(--danger,#B3121B)" fill-opacity=".10" stroke="var(--danger,#B3121B)" stroke-width="2"/>' +
  '<g fill="currentColor"><text x="150" y="38" text-anchor="middle" font-weight="700">Inspección externa · OPERADOR</text>' +
  '<text x="26" y="70">• Mirar y escuchar ventiladores</text><text x="26" y="94">• Rejillas y filtro visibles</text><text x="26" y="118">• Cables y cadenas sin daños</text><text x="26" y="142">• Olor a quemado, ruidos, mensajes</text><text x="26" y="166">• Sin abrir tapas ni tocar conectores</text>' +
  '<text x="450" y="38" text-anchor="middle" font-weight="700">Trabajo interno · TÉCNICO</text>' +
  '<text x="326" y="70">• Abrir la caja electrónica</text><text x="326" y="94">• Conectores, fusibles, bornes</text><text x="326" y="118">• Controlador de la cama (AC)</text><text x="326" y="142">• Siempre apagado y aislado de la red</text><text x="326" y="166">  (cinco cables o clavija de la PDU)</text></g>' +
  '<text x="300" y="204" text-anchor="middle" fill="currentColor" font-size="11" opacity=".75">El equipo se alimenta desde varias fuentes (etiqueta de Modix «powered by multiple sources»).</text></svg>');
