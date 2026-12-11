// Genera el código QR (SVG) del manual en línea con la misma biblioteca del prototipo.
const qrcode = require('../../02_Prototipo_Navegable/assets/js/vendor/qrcode.js');
const URL = 'https://sbarria1209-droid.github.io/H2S_Manual_Fase1/Manual-H2S.html';
const q = qrcode(0, 'Q'); q.addData(URL); q.make();
require('fs').writeFileSync(require('path').join(__dirname, 'img', 'qr-manual.svg'), q.createSvgTag({ cellSize: 4, margin: 0, scalable: true }));
console.log('QR', q.getModuleCount(), 'módulos');
