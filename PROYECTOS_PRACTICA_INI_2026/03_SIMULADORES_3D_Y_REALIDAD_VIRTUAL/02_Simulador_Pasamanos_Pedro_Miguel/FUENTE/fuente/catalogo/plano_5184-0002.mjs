// Listas de partes transcritas del plano 5184-0002-M-(0001-0014) "PASAMANOS CON CONTRAPESO".
// q2 = cantidad en la hoja M-0002 (pasamano abatible CON escalera, esclusas de Pedro Miguel y Gatún, con "bomb proofing").
// q1 = cantidad en la hoja M-0001 (pasamano abatible SIN escalera, esclusa de Miraflores, sin "bomb proofing"); null = no figura.
// hoja = plano de detalle indicado en la lista. Los textos se conservan como aparecen en el plano.

export const PLANO = {
  numero: '5184-0002-M-(0001-0014)',
  titulo: 'PASAMANOS CON CONTRAPESO · COMPUERTA DE INGLETE · ESCLUSAS PANAMAX',
  variantes: {
    'M-0002': 'Pasamano abatible con escalera · Esclusas de Pedro Miguel y Gatún · compuertas con "bomb proofing"',
    'M-0001': 'Pasamano abatible sin escalera · Esclusa de Miraflores · compuertas sin "bomb proofing"',
  },
};

export const ITEMS = [
  { code: '1', name: 'ACOPLE DE TUBO', q2: 10, q1: 12, hoja: 'M-0007', desc: 'Lámina de acero inoxidable grado 316, según ASTM A 554.' },
  { code: '2', name: 'BARANDAL CORTO', q2: 2, q1: 4, hoja: 'M-0007', desc: 'Tubo rectangular 4 x 2 de 1/8 de acero inoxidable grado 316 según ASTM A 554.' },
  { code: '3', name: 'BARANDAL LARGO', q2: 2, q1: 4, hoja: 'M-0007', desc: 'Tubo rectangular 4 x 2 de 1/8 de acero inoxidable grado 316 según ASTM A 554.' },
  { code: '4', name: 'BASE DE PASAMANOS CENTRAL', q2: 1, q1: 1, hoja: 'M-0013', desc: 'Acero ASTM A36, fabricado de placas de 1.' },
  { code: '5', name: 'BASE DE PASAMANOS LATERAL', q2: 1, q1: 2, hoja: 'M-0013', desc: 'Acero ASTM A36, fabricado de placas de 1.' },
  { code: '6', name: 'BRAZO AUXILIAR', q2: 3, q1: 3, hoja: 'M-0009' },
  { code: '7', name: 'BRAZO AUXILIAR PARA CONTRAPESO', q2: 3, q1: 5, hoja: 'M-0009' },
  { code: '8', name: 'BRAZO PRINCIPAL', q2: 4, q1: 4, hoja: 'M-0008', desc: 'Peso aproximado: 200 lb.' },
  { code: '9', name: 'CILINDRO HIDRÁULICO', q2: 1, q1: 1, hoja: 'Nota 6 del plano 5807-417' },
  { code: '10', name: 'CONTRAPESO MODULAR', q2: 5, q1: 5, hoja: 'M-0011', desc: 'Peso aproximado: 300 lb.' },
  { code: '11', name: 'CONTRAPESO CILÍNDRICO', q2: 2, q1: 4, hoja: 'M-0011', desc: 'Peso aproximado: 45 lb.' },
  { code: '12', name: 'EJE DEL BRAZO AUXILIAR', q2: 3, q1: 4, hoja: 'M-0012', desc: 'Fabricado de acero ASTM A36.' },
  { code: '13', name: 'EJE DEL BRAZO PRINCIPAL', q2: 2, q1: 2, hoja: 'M-0012', desc: 'Fabricado de acero ASTM A36.' },
  { code: '14', name: 'CUÑA', q2: 10, q1: 12, hoja: 'M-0014' },
  { code: '15', name: 'ESLABÓN CENTRAL MODULAR', q2: 1, q1: 1, hoja: 'M-0012', nota: 'En M-0001 figura como "ESLABON CENTRAL TUBULAR" y en M-0012 como "15. ESLABÓN CENTRAL TUBULAR".' },
  { code: '16', name: 'PASARELA CENTRAL', q2: 1, q1: 1, desc: 'Fibra de vidrio. Artículo de inventario CTR-WAL-00051.' },
  { code: '17', name: 'PASARELA EXTERNA', q2: 1, q1: 1, desc: 'Fibra de vidrio. Artículo de inventario CTR-WAL-00051.' },
  { code: '18', name: 'PASARELA LARGA', q2: 1, q1: 2, desc: 'Fibra de vidrio. Artículo de inventario CTR-WAL-00051.' },
  { code: '19', name: 'HORQUILLA', q2: 1, q1: 1, hoja: 'Plano 5807-420 hoja 2 de 3' },
  { code: '20', name: 'JUEGO DE BIELA PRINCIPAL', q2: 1, q1: 1, hoja: 'M-0010', desc: 'Peso aproximado: 41 lb.' },
  { code: '21', name: 'JUEGO DE BIELA SECUNDARIO', q2: 1, q1: 1, hoja: 'M-0010', desc: 'Peso aproximado: 35 lb.' },
  { code: '22', name: 'MARCO DE SOPORTE CENTRAL', q2: 1, q1: 1, hoja: 'M-0005', desc: 'Peso aproximado: 400 lb.' },
  { code: '23', name: 'MARCO DE SOPORTE EXTERNO', q2: 1, q1: 1, hoja: 'M-0006' },
  { code: '24', name: 'MARCO DE SOPORTE LARGO', q2: 1, q1: 2, hoja: 'M-0003', desc: 'Peso aproximado: 2220 lb.' },
  { code: '25', name: 'PASADOR DE BASE', q2: 3, q1: 5, hoja: 'M-0014', desc: 'Acero inoxidable grado 316 según ASTM A 554.' },
  { code: '26', name: 'PASADOR DE LA BIELA', q2: 1, q1: 1, hoja: 'M-0014', desc: 'Acero inoxidable grado 316 según ASTM A 554.' },
  { code: '27', name: 'PASADOR DE MARCO DE SOPORTE', q2: 8, q1: 6, hoja: 'M-0014', desc: 'Acero inoxidable grado 316 según ASTM A 554.' },
  { code: '28', name: 'PASADOR DEL ESLABÓN CENTRAL', q2: 2, q1: 2, hoja: 'M-0014', desc: 'Acero inoxidable grado 316 según ASTM A 554.' },
  { code: '29', name: 'PASADOR DEL SOPORTE', q2: 2, q1: 2, hoja: 'M-0014', desc: 'Material ASTM A36.' },
  { code: '30', name: 'PIN QUICK-RELEASE PARA BARANDAL', q2: 40, q1: 48, desc: 'Acero inoxidable 17-4 PH. Referencia McMaster 92384A138.' },
  { code: '31', name: 'PIN QUICK-RELEASE PARA BRAZOS', q2: 10, q1: 12, desc: 'Acero inoxidable 17-4 PH. Referencia McMaster 94748A917.' },
  { code: '32', name: 'SOPORTE DE PASAMANOS', q2: 2, q1: 2, hoja: 'M-0013', desc: 'Acero ASTM A36.' },
  { code: '33', name: 'TELESCOPIO UHMW-PE', q2: 2, q1: 2, hoja: 'M-0005 (detalle en M-0007)', desc: 'UHMW-PE.' },
  { code: '34', name: 'PASARELA CORTA', q2: 1, q1: null, desc: 'Fabricado de UHMW-PE.' },
  { code: '35', name: 'MARCO DE SOPORTE CORTO', q2: 1, q1: null, hoja: 'M-0004', desc: 'Peso aproximado: 790 lb.' },
  { code: '36', name: 'BARANDAL CORTO CON DOBLE ACOPLE', q2: 2, q1: null, hoja: 'M-0007', desc: 'Tubo rectangular 4 x 2 de 1/8 de acero inoxidable grado 316 según ASTM A 554.' },
  { code: '37', name: 'PASARELA REMOVIBLE', q2: 1, q1: null, hoja: 'Plano 5807-449', desc: 'Descansa sobre el tubo conector del componente 35 (nota del plano M-0002).' },
  { code: '38', name: 'ESCALERA MODULAR', q2: 1, q1: null, hoja: 'Plano 5807-418' },
];

// Subpiezas de las listas de partes de las hojas de detalle.
export const SUBITEMS = {
  '24': [
    { code: '24A', name: 'TUBO RECTANGULAR', q: 4, desc: 'Tubo rectangular de 6 x 4 de 1/2 de 19\' (5.8 m), acero ASTM A500 grado B.' },
    { code: '24B', name: 'ÁNGULO', q: 4, desc: '2 x 2 x 1/4, acero ASTM A36.' },
    { code: '24C', name: 'BASE DEL CILINDRO', q: 1, desc: 'Acero ASTM A36, 5/8 de espesor.' },
    { code: '24D', name: 'ESPACIADOR DEL CILINDRO', q: 2, desc: 'Acero ASTM A36.' },
    { code: '24E', name: 'CHUMACERA', q: 6, desc: 'Ver plano 5807-424 y 5807-425.' },
    { code: '24F', name: 'BUJE GUÍA DE PASADOR', q: 8, desc: 'Buje de 1 1/2 de diámetro, 1/2 de espesor, 4 de largo.' },
    { code: '24G', name: 'BUJE GUÍA DE PASADOR', q: 4, desc: 'Buje de 1 de diámetro, 1/2 de espesor, 4 de largo.' },
    { code: '24H', name: 'PASADOR DEL CILINDRO', q: 1, desc: 'Ver plano 5184-0002-M-0014.' },
    { code: '24I', name: 'PERNO DE LA BASE DEL CILINDRO', q: 8, desc: 'Perno estructural hexagonal 3/4-10 x 8, ASTM F3125 grado A325 tipo 1.' },
    { code: '24J', name: 'TUERCA', q: 8, desc: 'Tuerca estructural hexagonal 3/4-10, ASTM A563 grado C.' },
  ],
  '35': [
    { code: '35A', name: 'TUBO RECTANGULAR', q: 2, desc: 'Tubo rectangular de 6 x 4 x 1/2 (5.8 m), acero ASTM A500 grado B.' },
    { code: '35B', name: 'TUBO CONECTOR', q: 1, desc: 'Arreglo para el soporte de la pasarela removible.' },
    { code: '35C', name: 'CHUMACERA', q: 4, desc: 'Ver plano 5807-424 y 5807-425.' },
    { code: '35D', name: 'TORNILLO ALLEN DE CABEZA PLANA', q: 36, desc: '7/16-14 UNC - 1, según ANSI B18.3.' },
    { code: '35E', name: 'LÁMINA UHMW 10 X 4', q: 4, desc: 'UHMW-PE, según ASTM D792.' },
    { code: '35F', name: 'LÁMINA UHMW 10 X 2', q: 4, desc: 'UHMW-PE, según ASTM D792.' },
    { code: '35G', name: 'ÁNGULO PARA MARCO DE SOPORTE CORTO', q: 1, desc: '2 x 2 x 1/4 (5.8 m), acero ASTM A36.' },
  ],
  '22': [
    { code: '22A', name: 'TUBO RECTANGULAR', q: 1, desc: 'Tubo rectangular de 6 x 4 x 1/2 (5.8 m), acero ASTM A500 grado B.' },
    { code: '22B', name: 'TUBO CONECTOR', q: 4, desc: 'Arreglo para la conexión del marco de soporte central.' },
    { code: '22C', name: 'TORNILLO ALLEN DE CABEZA PLANA', q: 72, desc: '7/16-14 UNC - 1, según ANSI B18.3.' },
    { code: '22D', name: 'LÁMINA UHMW 10 X 4', q: 8, desc: 'UHMW-PE, según ASTM D792.' },
    { code: '22E', name: 'LÁMINA UHMW 10 X 2', q: 8, desc: 'UHMW-PE, según ASTM D792.' },
    { code: '27', name: 'PASADOR DE MARCO DE SOPORTE', q: 2, desc: 'Ver plano 5184-0002-M-0014.', ref: true },
  ],
  '23': [
    { code: '23A', name: 'MARCO DE TUBOS', q: 1, desc: 'Fabricado de acero ASTM A500 grado B.' },
    { code: '23B', name: 'TUBO CONECTOR', q: 1, desc: 'Ver plano 5184-0002-M-0005 ítem 22B.' },
    { code: '23C', name: 'LÁMINA UHMW 10 X 4', q: 4, desc: 'UHMW-PE, según ASTM D792 (ítem 22D).' },
    { code: '23D', name: 'LÁMINA UHMW 10 X 2', q: 4, desc: 'UHMW-PE, según ASTM D792 (ítem 22E).' },
    { code: '23E', name: 'TORNILLO PARA LLAVE L', q: 36, desc: '7/16-14 UNC - 1, según ANSI B18.3.' },
    { code: '23F', name: 'TUBO GUÍA DE PASADOR', q: 4, desc: 'Tubo de 2 de diámetro con 1/2 de espesor, de 3 de largo.' },
    { code: '27', name: 'PASADOR DE MARCO DE SOPORTE', q: 1, desc: 'Ver plano 5184-0002-M-0013.', ref: true },
  ],
  '8': [
    { code: '8A', name: 'BRAZO PRINCIPAL SUPERIOR', q: 1, desc: 'Fabricado de acero ASTM A36.' },
    { code: '8B', name: 'BRAZO PRINCIPAL INFERIOR', q: 1, desc: 'Fabricado de acero ASTM A36.' },
    { code: '8C', name: 'TORNILLO', q: 4, desc: 'Tornillo hexagonal ANSI/ASME B18.2.1 - 1/2-13 UNC - 3.' },
    { code: '8D', name: 'ARANDELA', q: 8, desc: 'ASTM F436 - 1/2.' },
    { code: '8E', name: 'TUERCA', q: 4, desc: 'AS 2465 - 1/2 UNC.' },
  ],
  '6': [
    { code: '6A', name: 'POSTE', q: 1, desc: 'Ver plano 5807-431.' },
    { code: '6B', name: 'BRIDA DE APRIETE', q: 1, desc: 'Acero ASTM A36.' },
    { code: '6C', name: 'TORNILLO DE CABEZA HEXAGONAL', q: 4, desc: '1/2-13 UNC-2A x 4 1/2 long., SAE grado 5.' },
    { code: '6D', name: 'TUERCA', q: 4, desc: '1/2-13 UNC-2B, regular SAE grado 5.' },
    { code: '6E', name: 'ARANDELA DE PRESIÓN', q: 8, desc: '1/2, según ANSI B18.22.1, acero templado.' },
    { code: '6F', name: 'BUJE PARA BRAZO AUXILIAR', q: 1, desc: 'Acero ASTM A36.' },
  ],
  '7': [
    { code: '7A', name: 'POSTE', q: 1, desc: 'Ver plano 5807-431.' },
    { code: '7B', name: 'BRIDA DE APRIETE CON EXTENSIÓN PARA CONTRAPESO', q: 1, desc: 'Acero ASTM A36.' },
    { code: '7C', name: 'TORNILLO DE CABEZA HEXAGONAL', q: 4, desc: '1/2-13 UNC-2A x 4 1/2 long., SAE grado 5.' },
    { code: '7D', name: 'TUERCA', q: 4, desc: '1/2-13 UNC-2B, regular SAE grado 5.' },
    { code: '7E', name: 'ARANDELA DE PRESIÓN', q: 8, desc: '1/2, según ANSI B18.22.1, acero templado.' },
    { code: '7F', name: 'BUJE PARA BRAZO AUXILIAR', q: 1, desc: 'Acero ASTM A36.' },
  ],
  '20': [
    { code: '20A', name: 'BIELA CORTA', q: 1, desc: 'Acero ASTM A36.' },
    { code: '20B', name: 'BIELA CÓNCAVA', q: 1, desc: 'Acero ASTM A36.' },
    { code: '20C', name: 'TORNILLO', q: 6, desc: 'Tornillo de cabeza hexagonal de 1/2, rosca UNC, ANSI/ASME B18.2.1.' },
    { code: '20D', name: 'TUERCA', q: 6, desc: 'Tuerca de 1/2, rosca UNC, AS 2465 - 1/2.' },
    { code: '20E', name: 'ARANDELA', q: 12, desc: 'Arandela de presión de 1/2, ASTM F436 - 1/2.' },
  ],
  '21': [
    { code: '21A', name: 'BIELA LARGA', q: 1, desc: 'Acero ASTM A36.' },
    { code: '21B', name: 'BRIDA DE APRIETE', q: 1, desc: 'Acero ASTM A36.' },
    { code: '21C', name: 'TORNILLO', q: 6, desc: 'Tornillo de cabeza hexagonal de 1/2, rosca UNC, ANSI/ASME B18.2.1.' },
    { code: '21D', name: 'TUERCA', q: 6, desc: 'Tuerca de 1/2, rosca UNC, AS 2465 - 1/2.' },
    { code: '21E', name: 'ARANDELA', q: 12, desc: 'Arandela de presión de 1/2, ASTM F436 - 1/2.' },
  ],
  '10': [
    { code: '10A', name: 'CONTRAPESO CUADRADO', q: 5, desc: 'Acero ASTM A36. Peso aproximado: 55 lb.' },
    { code: '10B', name: 'HORQUILLA DE CONTRAPESO MODULAR', q: 1, desc: 'Barra de 2, acero ASTM A36.' },
    { code: '10C', name: 'PASADOR DE CONTRAPESO MODULAR', q: 1, desc: 'Acero ASTM A36.' },
    { code: '10D', name: 'PASADOR DE GRILLETE CURVADO', q: 1, desc: 'Acero AISI 316, referencia McMaster 90146A246.' },
  ],
  '11': [
    { code: '11A', name: 'CONTRAPESO CILÍNDRICO', q: 2, desc: 'Acero ASTM A36. Peso aproximado: 20 lb.' },
    { code: '11B', name: 'PASADOR DE CONTRAPESO CILÍNDRICO', q: 1, desc: 'Acero ASTM A36.' },
    { code: '11C', name: 'TUERCA', q: 1, desc: 'Tuerca de 1 1/2, rosca UNC, AS 2465 - 1 1/2.' },
  ],
  // M-0012 numera las subpiezas del ítem 15 como 13A-13E (se conserva la numeración del plano).
  '15': [
    { code: '13A', name: 'TORNILLO DOBLE', q: 1, desc: 'Acero AISI 1045.' },
    { code: '13B', name: 'TUERCA DE AJUSTE DERECHA', q: 1, desc: 'Acero ASTM A36.' },
    { code: '13C', name: 'TUERCA DE AJUSTE IZQUIERDA', q: 1, desc: 'Acero ASTM A36.' },
    { code: '13D', name: 'CONTRATUERCA', q: 1, desc: 'Tuerca hexagonal de 1 1/4 UNC de rosca izquierda, ASME B18.2.2.' },
    { code: '13E', name: 'CONTRATUERCA', q: 1, desc: 'Tuerca hexagonal de 1 1/4 UNC de rosca derecha, ASME B18.2.2.' },
  ],
  '4': [
    { code: '4A', name: 'MIEMBRO SUPERIOR', q: null, desc: 'Acero ASTM A36 (vista en M-0013, sin lista de cantidades).' },
    { code: '4B', name: 'MIEMBRO INFERIOR', q: null, desc: 'Acero ASTM A36 (vista en M-0013, sin lista de cantidades).' },
  ],
  '29': [
    { code: '29A', name: 'PIN DEL PASADOR DEL SOPORTE', q: null, desc: 'Acero inoxidable grado 316 según ASTM A 554 (M-0014).' },
  ],
};

// Discrepancias internas observadas en el propio plano (se documentan, no se corrigen).
export const OBSERVACIONES_PLANO = [
  'M-0004: los títulos de las vistas rotulan "35F. LÁMINA UHMW 10 X 4" y "35G. LÁMINA UHMW 10 X 2", mientras la lista de partes asigna 35E = LÁMINA UHMW 10 X 4, 35F = LÁMINA UHMW 10 X 2 y 35G = ÁNGULO. Se usa la lista de partes.',
  'M-0012: las subpiezas del ítem 15 (ESLABÓN CENTRAL TUBULAR) se numeran 13A a 13E. Se conserva esa numeración.',
  'M-0002: el ítem 15 se llama "ESLABÓN CENTRAL MODULAR"; en M-0001 y M-0012 se llama "ESLABÓN CENTRAL TUBULAR".',
  'M-0002: el ítem 33 (TELESCOPIO UHMW-PE) remite a M-0005, pero su detalle aparece en M-0007.',
  'M-0006: el ítem 27 de su lista remite a M-0013; los pasadores se detallan en M-0014.',
];
