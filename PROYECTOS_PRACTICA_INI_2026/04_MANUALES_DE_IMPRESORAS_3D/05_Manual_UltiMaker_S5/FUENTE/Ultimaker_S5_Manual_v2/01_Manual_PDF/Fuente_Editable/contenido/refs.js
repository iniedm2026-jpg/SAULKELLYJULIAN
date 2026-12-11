// Shared URLs and credits
const MANUAL = 'https://um-support-files.ultimaker.com/manuals/user-manual/S5/ES%20-%20Ultimaker%20S5%20user%20manual%20%282018%29.pdf';
const XYSHEET = 'https://um-support-files.ultimaker.com/general/pdfs/XY-Calibration-sheet-v3.pdf';
const DF = 'https://digitalfactory.ultimaker.com/';
const MARKET = 'https://marketplace.ultimaker.com/app/cura/materials';
const CURA510 = 'https://github.com/Ultimaker/Cura/releases/tag/5.1.0';
const THUMB = 'https://um-support-files.ultimaker.com/print-files/stl-files/Thumb%20wheel%20rotation%20tool.stl';
const CONTACT = 'https://support.ultimaker.com/s/contactsupport';
const YT = (id) => `https://www.youtube.com/watch?v=${id}`;

const CR = {
  fmn: 'Foto: Olaf Kosinsky, «2018-11-15 Messe formnext Frankfurt 1128», CC BY-SA 3.0 DE (recortada y rotulada)',
  usaf: 'Foto: U.S. Air Force, Senior Airman Brooke Keisler, dominio público (recortada y rotulada)',
  miribel: 'Foto: Benoît Prieur, «Le French POC (Miribel) imprimante 3D», CC0 (recortada, rotulada y con una etiqueta ajena difuminada)',
  cura: 'Captura propia de UltiMaker Cura 5.1.0 (software LGPLv3), modelo de prueba propio',
};
const URL = {
  fmn: 'https://commons.wikimedia.org/wiki/File:2018-11-15_Messe_formnext_Frankfurt_1128.jpg',
  usaf1: 'https://commons.wikimedia.org/wiki/File:31st_MXG_innovates_through_3D_printing_%287346192%29.jpg',
  usaf2: 'https://commons.wikimedia.org/wiki/File:31st_MXG_innovates_through_3D_printing_%287346193%29.jpg',
  miribel: 'https://commons.wikimedia.org/wiki/File:Le_French_POC_%28Miribel%29_imprimante_3D_%28septembre_2022%29.JPG',
};

module.exports = { MANUAL, XYSHEET, DF, MARKET, CURA510, THUMB, CONTACT, YT, CR, URL };
