// Reglas de correspondencia entre el plano 5184-0002 y el modelo de Inventor (data/components.json).
//
// Cada parte del modelo con geometría se asigna a una sola entrada. Criterios usados:
//   descripcion    la descripción guardada en el modelo (iProperties) coincide con el nombre del plano
//   nombre         el nombre o número de pieza del modelo identifica la pieza del plano
//   especificacion la especificación normalizada coincide (p. ej. tornillo 1/2-13 UNC - 3, McMaster 94748A917)
//   seccion        perfil de tubo con la misma sección que indica el plano (el modelo lo divide en tramos)
//   composicion    el ensamble del modelo contiene exactamente las piezas que lista el plano para ese conjunto
// Lo que no cumple ninguno de estos criterios queda en "Otras piezas del modelo (sin código en el plano)".
//
// Campos de una regla de ítem:
//   roots   expresión sobre el nombre de la ocurrencia de primer nivel (cada ocurrencia = una instancia)
//   claim   función sobre una parte: la reclama en cualquier parte del modelo (antes que las raíces)
//   by      'root' (por defecto) o 'part': cómo se forman las instancias del conjunto
//   merge   true: todas las ocurrencias forman una sola instancia
//   subs    reglas de subpiezas, en orden de procesamiento: { code, match(p), by: 'part'|'root'|'asm', asm, criterio, nota }

const rx = s => new RegExp(s);
const pn = re => p => re.test(p.pn);
const desc = re => p => re.test(p.desc || '');
const TUBO_6X4 = pn(/^17750 TUBO 6X4X/);

export const REGLAS = {
  '1': { roots: rx('^17750 ACOPLE(_MIR1)?:'), criterio: 'descripcion', nota: 'No confundir con el TUBO CONECTOR (35B, 22B, 23B): el acople de tubo une los tramos del barandal.' },
  '2': { roots: rx('^17750 TUBO INOX  MITER UP 4X2 BP TEST(_MIR1)?:'), criterio: 'descripcion' },
  '3': { roots: rx('^17750 TUBO INOX 4X2X20 BP1(_MIR1)?:'), criterio: 'descripcion' },
  '4': {
    roots: rx('^17750 BASE DE PASAMANOS CENTRAL BP:'), criterio: 'descripcion',
    subs: [
      { code: '4B', by: 'asm', asm: /^17750 BASE CENTRAL:/, match: () => true, criterio: 'nombre', nota: 'El modelo describe este subensamble como «Base de pasamanos central inferior».' },
      { code: 'M-0013/T', name: 'TORNILLERÍA DE LA BASE (6 tornillos de 1 x 3 UNC y 6 tuercas de 1 UNC)', match: pn(/^AS 2465 - Inch 1 /), criterio: 'especificacion', nota: 'Indicada en las vistas de M-0013, sin código en la lista de partes.' },
    ],
  },
  '5': { roots: rx('^BASE DE PASAMANOS BP:'), criterio: 'descripcion' },
  '6': {
    roots: rx('^17750 POSTE Sin Refuerzo:'), criterio: 'descripcion',
    subs: [
      { code: '6A', by: 'root', match: pn(/^poste 8|^POSTE 8|^Poste 8/), criterio: 'nombre', nota: 'Piezas que el modelo llama «poste 8a…8e» (numeración del plano 5807-431).' },
      { code: '6C', match: pn(/^Hex Cap 1-2x4_1-2 UNC/), criterio: 'especificacion' },
      { code: '6D', match: pn(/^NormalHexNut 1_2-13 UNC/), criterio: 'especificacion' },
      { code: '6E', match: pn(/^AS 1968 14$/), criterio: 'composicion', nota: 'Únicas arandelas del brazo; 8 por brazo, como en el plano.' },
    ],
  },
  '7': {
    roots: rx('^POSTE:'), criterio: 'descripcion',
    subs: [
      { code: '7A', by: 'root', match: p => /^poste 8|^POSTE 8|^Poste 8/.test(p.pn) && !p.anc.some(a => /^16522 - SOPORTE DE CONTRAPESO/.test(a.name)), criterio: 'nombre', nota: 'Piezas que el modelo llama «poste 8a…8e» (numeración del plano 5807-431).' },
      { code: '7C', match: pn(/^Hex Cap 1-2x4_1-2 UNC/), criterio: 'especificacion' },
      { code: '7D', match: pn(/^NormalHexNut 1_2-13 UNC/), criterio: 'especificacion' },
      { code: '7E', match: pn(/^AS 1968 14$/), criterio: 'composicion', nota: 'Únicas arandelas del brazo; 8 por brazo, como en el plano.' },
      { code: '7F', match: pn(/^17750 BUJE BRAZO AUXILIAR/), criterio: 'nombre' },
    ],
  },
  '8': {
    roots: rx('^17750 BRAZO PRINCIPAL 1(_MIR1)?:'), criterio: 'descripcion',
    subs: [
      { code: '8C', match: pn(/^Hex Bolt - Inch 1\/2-13 UNC - 3/), criterio: 'especificacion' },
      { code: '8D', match: pn(/^Circular Washer \(Inch\) 1\/2/), criterio: 'especificacion' },
      { code: '8E', match: pn(/^AS 2465 - Inch 1\/2  UNC/), criterio: 'especificacion' },
    ],
    nota: 'El modelo divide el brazo en cuerpo, base, base de chumacera, refuerzos y anillos; no permite separar con certeza 8A (superior) y 8B (inferior).',
  },
  '9': { roots: rx('^CUERPO DE CILINDRO HIDRAULICO PASAMANOS:'), criterio: 'descripcion', nota: 'El vástago del cilindro está agrupado en el modelo con la horquilla (ítem 19).' },
  '10': {
    roots: rx('^17750 MODULO DE CONTRAPESO:'), criterio: 'descripcion',
    subs: [
      { code: '10A', match: pn(/^Contrapeso$/), criterio: 'descripcion' },
      { code: '10B', match: pn(/^17750 HORQUILLA DE CONTRAPESO/), criterio: 'descripcion' },
      { code: '10C', match: pn(/^17750 Pasador 4 in/), criterio: 'descripcion' },
      { code: '10D', match: pn(/^90146A246/), criterio: 'especificacion' },
    ],
  },
  '11': {
    roots: rx('^17750 contrapeso redondo:'), criterio: 'descripcion',
    subs: [
      { code: '11A', match: pn(/^17750 Contrapeso Pequeño/), criterio: 'descripcion' },
      { code: '11B', match: pn(/^17750 Pasador 6 in con rosca/), criterio: 'descripcion' },
      { code: '11C', match: pn(/^AS 2465 - Inch 1 1\/2/), criterio: 'especificacion' },
    ],
  },
  '12': { roots: rx('^17750 EJE PRINC CHAV BP\\.ipt:'), criterio: 'descripcion', nota: 'Las cuñas montadas en cada eje se listan en el ítem 14.' },
  '13': { roots: rx('^17750 EJE PRINCIPAL CENTRAL BP:'), criterio: 'descripcion' },
  '14': { claim: pn(/chaveta/i), by: 'part', criterio: 'descripcion', nota: 'El modelo incluye las cuñas de los tres ejes del brazo auxiliar (2 por eje).' },
  '15': {
    roots: rx('^17750 ASSEM ESLABON TUBULAR BP:|^17750 Tornillo doble BP:'), merge: true, criterio: 'descripcion',
    nota: 'El modelo representa el eslabón con dos medios ensambles y un tornillo doble.',
    subs: [
      { code: '13A', match: pn(/^17750 Tornillo doble/), criterio: 'descripcion' },
      { code: '13B–13C', name: 'TUERCA DE AJUSTE DERECHA / IZQUIERDA', match: pn(/^17750 Camisa Tubo Central/), criterio: 'descripcion', nota: 'El modelo describe ambas como «Tuerca de ajuste derecha»; no se puede distinguir cuál corresponde a 13C (izquierda).' },
      { code: '13D–13E', name: 'CONTRATUERCA (ROSCA IZQUIERDA / DERECHA)', match: pn(/^AS 2465 - Inch 1 1\/4/), criterio: 'especificacion', nota: 'Tuercas hexagonales de 1 1/4 UNC; el modelo no indica el sentido de la rosca.' },
    ],
  },
  '16': { roots: rx('^17750 GRID CENTRO BP:'), criterio: 'descripcion' },
  '17': { roots: rx('^17750 GRID ESQUINA BP:'), criterio: 'descripcion' },
  '18': { roots: rx('^17750 GRID BP:'), criterio: 'descripcion' },
  '19': { roots: rx('^VASTAGO CILINDRO HIDRAULICO'), criterio: 'descripcion', nota: 'En el modelo, el ensamble «Vástago cilindro hidráulico» tiene la descripción HORQUILLA e incluye la horquilla (CLEVIS) y el vástago del cilindro Parker.' },
  '20': {
    roots: rx('^17750 BIELA  BP Mod 2:'), criterio: 'descripcion',
    subs: [
      { code: '20C', match: pn(/^Hex Bolt - Inch 1\/2-13 UNC - 3/), criterio: 'especificacion' },
      { code: '20D', match: pn(/^AS 2465 - Inch 1\/2  UNC/), criterio: 'especificacion' },
      { code: '20E', match: pn(/^Circular Washer \(Inch\) 1\/2/), criterio: 'especificacion' },
    ],
    nota: 'El modelo no permite separar con certeza 20A (biela corta) y 20B (biela cóncava).',
  },
  '21': {
    roots: rx('^17750 BIELA V2:'), criterio: 'descripcion',
    subs: [
      { code: '21B', by: 'root', match: pn(/^17750 CHUMACERA 3/), criterio: 'descripcion', nota: 'El modelo la representa con dos piezas «CHUMACERA 3» descritas como BRIDA DE APRIETE.' },
      { code: '21C', match: pn(/^Hex Bolt - Inch 1\/2-13 UNC - 3/), criterio: 'especificacion' },
      { code: '21D', match: pn(/^AS 2465 - Inch 1\/2  UNC/), criterio: 'especificacion' },
      { code: '21E', match: pn(/^Circular Washer \(Inch\) 1\/2/), criterio: 'especificacion' },
    ],
    nota: 'La biela larga (21A) no está identificada por nombre en el modelo.',
  },
  '22': {
    roots: rx('^17750 UNIÓN INTERMEDIA:'), criterio: 'descripcion',
    nota: 'El modelo llama a este conjunto «UNIÓN INTERMEDIA»; su descripción es MARCO DE SOPORTE CENTRAL.',
    subs: [
      { code: '22C', match: pn(/7\/16-14 UNC x 1/), criterio: 'especificacion' },
      { code: '22D', match: pn(/^17750 UHMW4/), criterio: 'descripcion' },
      { code: '22E', match: pn(/^17750 UHMW2/), criterio: 'descripcion' },
      { code: '27', ref: true, match: pn(/^17750 Pasador 22 in$/), criterio: 'descripcion' },
      { code: '22B', by: 'asm', asm: /^17750 TUBO CONECTOR:/, match: () => true, criterio: 'descripcion' },
      { code: '22A', by: 'part', match: TUBO_6X4, criterio: 'seccion', nota: 'Tubo de sección 6 x 4; el modelo lo divide en varios tramos, por eso hay más instancias que en el plano.' },
    ],
  },
  '23': {
    roots: rx('^17750 MITER FRAME:'), criterio: 'descripcion',
    subs: [
      { code: '23C', match: pn(/^17750 UHMW4/), criterio: 'descripcion' },
      { code: '23D', match: pn(/^17750 UHMW2/), criterio: 'descripcion' },
      { code: '23E', match: pn(/7\/16-14 UNC x 1/), criterio: 'especificacion' },
      { code: '27', ref: true, match: pn(/^17750 Pasador 22 in$/), criterio: 'descripcion' },
      { code: '23B', by: 'asm', asm: /^17750 TUBO CONECTOR:/, match: () => true, criterio: 'descripcion' },
      { code: '23A', by: 'part', match: pn(/^17750 TUBO (6X2X20|MITER)/), criterio: 'seccion', nota: 'Tubos de sección 6 x 4 y 6 x 2 que forman el marco de tubos.' },
    ],
  },
  '24': {
    roots: rx('^17750  FRAME TUBO 6 X 4 BP8:|^17750 EJE DE APOPYO DE CILINDRO BP1:|^AISC L 2 x 2 x 3/8 - 354\\.331:'),
    rootFilter: c => !/^AISC L/.test(c.name) || c.desc === 'Ángulo', merge: true, criterio: 'descripcion',
    subs: [
      { code: '24H', match: pn(/^17750 EJE DE APOPYO DE CILINDRO/), criterio: 'descripcion' },
      { code: '24B', match: p => /^AISC L 2 x 2/.test(p.pn) && p.desc === 'Ángulo', criterio: 'descripcion', nota: 'Asignado por la descripción «Ángulo»; el modelo usa perfil L 2 x 2 x 3/8 y el plano indica 2 x 2 x 1/4. El modelo incluye 1 de los 4 ángulos.' },
      { code: '24C', match: pn(/^17750 Base de soporte de cilindro/), criterio: 'nombre' },
      { code: '24D', match: pn(/^Test Ring soporte cilindro/), criterio: 'descripcion', nota: 'El modelo llama a la pieza «Test Ring soporte cilindro» y la describe como ESPACIADOR DEL CILINDRO.' },
      { code: '24E', by: 'asm', asm: /^17750 BALINERA/, match: () => true, criterio: 'descripcion', nota: 'El modelo describe estos subensambles como «Chumacera».' },
      { code: '24A', by: 'part', match: TUBO_6X4, criterio: 'seccion', nota: 'Tubo de sección 6 x 4; el modelo lo divide en varios tramos, por eso hay más instancias que en el plano.' },
    ],
  },
  '25': { roots: rx('^17750 Pasador 24 in:|^Assemb_Pasador BP:'), criterio: 'descripcion' },
  '26': { roots: rx('^17750 Pasador y Pin:'), criterio: 'descripcion' },
  '27': { claim: pn(/^17750 Pasador 22 in$/), by: 'part', criterio: 'descripcion', nota: '2 pasadores están en el marco de soporte central (22) y 1 en el marco de soporte externo (23).' },
  '28': { roots: rx('^17750 pasador y pin 2:'), criterio: 'descripcion' },
  '29': {
    roots: rx('^Assemb_Pasador_Sop_Inferior BP:'), criterio: 'descripcion',
    subs: [{ code: '29A', match: pn(/^17750 Lock Pasador 2/), criterio: 'descripcion' }],
  },
  '30': { roots: rx('^17750 Assemb_ Quick Release BP:'), by: 'part', criterio: 'especificacion', nota: 'McMaster 92384A138. El modelo los agrupa en 10 juegos de 4 pines.' },
  '31': { roots: rx('^94748A917_'), criterio: 'especificacion' },
  '32': { roots: rx('^17750 BASE DE PASAMANOS BP1:'), criterio: 'descripcion' },
  '33': { roots: rx('^17750 TELESCOPIO UHMW BP(_MIR1)?:'), criterio: 'descripcion' },
  '34': { roots: rx('^17750 GRID BP2:'), criterio: 'descripcion' },
  '35': {
    roots: rx('^17750  FRAME TUBO 6 X 4 BP7:|^AISC L 2 x 2 x 3/8 - 354\\.331:'),
    rootFilter: c => !/^AISC L/.test(c.name) || c.desc === 'Ángulo para marco de soporte corto', merge: true, criterio: 'descripcion',
    subs: [
      { code: '35G', match: p => /^AISC L 2 x 2/.test(p.pn), criterio: 'descripcion', nota: 'El modelo usa perfil L 2 x 2 x 3/8; el plano indica 2 x 2 x 1/4.' },
      { code: '35D', match: pn(/7\/16-14 UNC x 1/), criterio: 'especificacion' },
      { code: '35E', match: pn(/^17750 UHMW4/), criterio: 'descripcion' },
      { code: '35F', match: pn(/^17750 UHMW2/), criterio: 'descripcion' },
      { code: '35B', by: 'asm', asm: /^17750 TUBO CONECTOR pasarela:/, match: () => true, criterio: 'descripcion', nota: 'Soporte de la pasarela removible (37). No confundir con el ACOPLE DE TUBO (ítem 1).' },
      { code: '35C', by: 'asm', asm: /^17750 BALINERA/, match: () => true, criterio: 'descripcion', nota: 'Subensambles «BALINERA» (chumacera con cojinete) del modelo.' },
      { code: '35A', by: 'part', match: TUBO_6X4, criterio: 'seccion', nota: 'Tubo de sección 6 x 4; el modelo lo divide en varios tramos, por eso hay más instancias que en el plano.' },
    ],
  },
  '36': { roots: rx('^17750 TUBO INOX  MITER UP 4X2 BP 2(_MIR1)?:'), criterio: 'descripcion' },
  '37': { roots: rx('^Pasarela Removible BP1:'), criterio: 'descripcion' },
  '38': { roots: rx('^Escalera para referencia:'), criterio: 'descripcion' },
};

// Grupos que no son ítems de la lista de partes del plano.
export const GRUPOS_EXTRA = [
  { id: 'G-COMPUERTA', name: 'COMPUERTA DE INGLETE (parte superior, referencia)', roots: rx('^16522 -Miter EnsambleBP:'), merge: true, nota: 'Estructura de la compuerta sobre la que se monta el pasamanos. No forma parte de la lista de partes del pasamanos.' },
  { id: 'G-SEGURIDAD', name: 'PASADORES DE SEGURIDAD tipo horquilla (sin ítem en la lista de partes)', roots: rx('^90492A210_'), by: 'part', nota: 'McMaster 90492A210. El modelo los describe como pasadores de seguridad del eslabón central, del soporte, del marco de soporte y de la base.' },
  { id: 'G-SIN-ID', name: 'ELEMENTOS SIN IDENTIFICAR', roots: rx('^Ocurrencia 25:223:44'), by: 'part', nota: 'Ocurrencias del modelo sin nombre ni descripción; no se pueden relacionar con el plano.' },
];
