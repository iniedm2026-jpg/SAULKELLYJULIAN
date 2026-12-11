// Office Script: CrearZipHtml
// Recibe un HTML en base64 y devuelve, en base64, un .zip que contiene ese HTML como "index.html"
// (formato que exige Adobe PDF Services en "Convert Static HTML to PDF").
// Se ejecuta desde Power Automate con la acción "Ejecutar script" de Excel Online (Business).

function main(workbook: ExcelScript.Workbook, htmlBase64: string): string {
  const datos: Uint8Array = base64ABytes(htmlBase64);
  const nombre: Uint8Array = textoABytes("index.html");
  const crc: number = calcularCrc32(datos);
  const tam: number = datos.length;

  // Encabezado local del archivo
  const local: number[] = [];
  escribir32(local, 0x04034b50);
  escribir16(local, 20);        // versión necesaria
  escribir16(local, 0);         // banderas
  escribir16(local, 0);         // método: almacenado (sin compresión)
  escribir16(local, 0);         // hora
  escribir16(local, 0x21);      // fecha (01/01/1980)
  escribir32(local, crc);
  escribir32(local, tam);       // tamaño comprimido
  escribir32(local, tam);       // tamaño original
  escribir16(local, nombre.length);
  escribir16(local, 0);         // campo extra
  for (let i = 0; i < nombre.length; i++) local.push(nombre[i]);

  // Directorio central
  const central: number[] = [];
  escribir32(central, 0x02014b50);
  escribir16(central, 20);      // versión que lo creó
  escribir16(central, 20);      // versión necesaria
  escribir16(central, 0);
  escribir16(central, 0);
  escribir16(central, 0);
  escribir16(central, 0x21);
  escribir32(central, crc);
  escribir32(central, tam);
  escribir32(central, tam);
  escribir16(central, nombre.length);
  escribir16(central, 0);       // campo extra
  escribir16(central, 0);       // comentario
  escribir16(central, 0);       // disco
  escribir16(central, 0);       // atributos internos
  escribir32(central, 0);       // atributos externos
  escribir32(central, 0);       // desplazamiento del encabezado local
  for (let i = 0; i < nombre.length; i++) central.push(nombre[i]);

  // Fin del directorio central
  const fin: number[] = [];
  const inicioCentral: number = local.length + tam;
  escribir32(fin, 0x06054b50);
  escribir16(fin, 0);
  escribir16(fin, 0);
  escribir16(fin, 1);           // entradas en este disco
  escribir16(fin, 1);           // entradas totales
  escribir32(fin, central.length);
  escribir32(fin, inicioCentral);
  escribir16(fin, 0);           // comentario

  const zip: Uint8Array = new Uint8Array(local.length + tam + central.length + fin.length);
  zip.set(local, 0);
  zip.set(datos, local.length);
  zip.set(central, inicioCentral);
  zip.set(fin, inicioCentral + central.length);
  return bytesABase64(zip);
}

function escribir16(destino: number[], valor: number): void {
  destino.push(valor & 0xff, (valor >>> 8) & 0xff);
}

function escribir32(destino: number[], valor: number): void {
  destino.push(valor & 0xff, (valor >>> 8) & 0xff, (valor >>> 16) & 0xff, (valor >>> 24) & 0xff);
}

function calcularCrc32(datos: Uint8Array): number {
  const tabla: number[] = [];
  for (let n = 0; n < 256; n++) {
    let c = n;
    for (let k = 0; k < 8; k++) {
      c = (c & 1) ? (0xedb88320 ^ (c >>> 1)) : (c >>> 1);
    }
    tabla.push(c >>> 0);
  }
  let crc = 0xffffffff;
  for (let i = 0; i < datos.length; i++) {
    crc = tabla[(crc ^ datos[i]) & 0xff] ^ (crc >>> 8);
  }
  return (crc ^ 0xffffffff) >>> 0;
}

const ALFABETO: string = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";

function base64ABytes(texto: string): Uint8Array {
  const limpio: string = texto.replace(/[^A-Za-z0-9+/]/g, "");
  const salida: number[] = [];
  let buffer = 0;
  let bits = 0;
  for (let i = 0; i < limpio.length; i++) {
    buffer = (buffer << 6) | ALFABETO.indexOf(limpio.charAt(i));
    bits += 6;
    if (bits >= 8) {
      bits -= 8;
      salida.push((buffer >>> bits) & 0xff);
    }
  }
  return new Uint8Array(salida);
}

function bytesABase64(datos: Uint8Array): string {
  const partes: string[] = [];
  for (let i = 0; i < datos.length; i += 3) {
    const a = datos[i];
    const b = i + 1 < datos.length ? datos[i + 1] : 0;
    const c = i + 2 < datos.length ? datos[i + 2] : 0;
    const triple = (a << 16) | (b << 8) | c;
    partes.push(
      ALFABETO.charAt((triple >>> 18) & 63) +
      ALFABETO.charAt((triple >>> 12) & 63) +
      (i + 1 < datos.length ? ALFABETO.charAt((triple >>> 6) & 63) : "=") +
      (i + 2 < datos.length ? ALFABETO.charAt(triple & 63) : "=")
    );
  }
  return partes.join("");
}

function textoABytes(texto: string): Uint8Array {
  const salida: number[] = [];
  for (let i = 0; i < texto.length; i++) salida.push(texto.charCodeAt(i) & 0xff);
  return new Uint8Array(salida);
}
