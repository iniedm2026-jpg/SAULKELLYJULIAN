// Copia los entregables finales a "D:\FLUJOS OPPS\OPP-S entrega final" y verifica que coincidan con los borradores.
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";

const ORIG = "D:/ClaudeTemp/OPPS-final";
const DEST = "D:/FLUJOS OPPS/OPP-S entrega final";
// 27/10: el editor pasa a ser una sola pantalla (borradores_v2). Lo que el usuario ya pegó en Studio el
// 27/10 queda aparte para que no se vuelva a pegar (perdería sus ajustes), y la copia "Mover" queda obsoleta.
// 27/10 (tarde): OnStart con varEsINI (scripts/onstart_ini.py), scrInicio con el combo de Admin
// (scripts/inicio_combo_admin.py) y, al final, el editor con la leyenda como objeto (borradores_v3). Lo de la
// tarde ya está publicado (13:17): pasa a "ya aplicadas" y en la raíz queda solo el editor nuevo. Las copias
// que el usuario modificó (le quitó la cabecera) se movieron a mano (ya aplicadas / obsoletas), no se pisan.
// 28/10: editor que nunca guarda con un nombre que ya existe en la carpeta (borradores_v4). Su copia del editor
// del 27/10 (ya pegado y publicado) se movió a mano a obsoletas/scrEditorImagenFinal_2__leyenda_27-10.pa.yaml.
// 28/10 (tarde): editor que guarda sus formas en el archivo y las recupera al volver a editarlo (borradores_v5).
// Su copia del editor del nombre único (ya pegado y publicado) se movió a mano a
// obsoletas/scrEditorImagenFinal_2__nombre_unico_28-10.pa.yaml.
// 28/10 (2.ª): todo lo dibujado se vuelve a editar (también en archivos anteriores), papelera, una sola leyenda y
// cámara PTZ en círculo rojo (borradores_v6). Su copia de v5 se movió a mano a
// obsoletas/scrEditorImagenFinal_2__formas_en_archivo_28-10.pa.yaml.
// 28/10 (3.ª): el lienzo se monta apenas llega el archivo (no a los 4 s del temporizador) y vuelven también los
// objetos de un SVG guardado desde el 28/10 que haya quedado de fondo (borradores_v7). Su copia de v6 (sin la
// cabecera) se movió a mano a obsoletas/scrEditorImagenFinal_2__todo_editable_28-10.pa.yaml; v5 quedó además sola
// en 01_App_pantallas/Respaldo_pantalla_anterior_28-10, con los 14 flujos OPPS vigentes en su carpeta flujos.
// 28/10 (4.ª): la corrección de un archivo rechazado se guarda encima de él, con su mismo nombre (borradores_v8). El
// usuario pidió solo los OnSelect de los dos botones que cambian (OnSelect_*.txt, sin el "=" inicial, para la barra
// de fórmulas). Su copia de v7 (sin la cabecera) se movió a mano a
// obsoletas/scrEditorImagenFinal_2__carga_al_llegar_28-10.pa.yaml.
const PANT = "01_App_pantallas";
const YA = `${PANT}/ya_aplicadas_27-10_no_volver_a_pegar`;
const OBS = `${PANT}/obsoletas`;
const COMBO = "combo_admin_scrInicio";
const copias = [
  ["entrega/LEEME_ENTREGA.md", "LEEME_ENTREGA.md"],
  ["borradores_v8/scrEditorImagenFinal_2.pa.yaml", `${PANT}/scrEditorImagenFinal_2.pa.yaml`],
  ["borradores_v8/OnSelect_btnConfEnviar_2.txt", `${PANT}/OnSelect_btnConfEnviar_2.txt`],
  ["borradores_v8/OnSelect_Button1.txt", `${PANT}/OnSelect_Button1.txt`],
  // Ya aplicadas (lo último que el usuario pegó y publicó). El editor de las 12:10 es su propia copia.
  ["borradores_v2/App_OnStart.txt", `${YA}/App_OnStart.txt`],
  ["borradores_v2/scrInicio.pa.yaml", `${YA}/scrInicio.pa.yaml`],
  ["borradores_v2/admin_combo/OnVisible.txt", `${YA}/${COMBO}/scrInicio_OnVisible.txt`],
  ["borradores_v2/admin_combo/ItemDisplayText.txt", `${YA}/${COMBO}/cmbPersonaAdminInicio_ItemDisplayText.txt`],
  ["borradores_v2/admin_combo/Visible.txt", `${YA}/${COMBO}/cmbPersonaAdminInicio_Visible.txt`],
  ["borradores/srcCrear.pa.yaml", `${YA}/srcCrear.pa.yaml`],
  // Obsoletas: versiones anteriores, por si hay que volver atrás.
  ["borradores/App_OnStart.txt", `${OBS}/App_OnStart__manana_27-10.txt`],
  ["borradores/scrEditorImagenMover.pa.yaml", `${OBS}/scrEditorImagenMover.pa.yaml`],
  ["borradores/scrEditorImagenFinal_2.pa.yaml", `${OBS}/scrEditorImagenFinal_2__version_26-10.pa.yaml`],
];
// Archivos que ya no van en la raíz de 01_App_pantallas (sus copias quedan arriba).
const retirar = ["App_OnStart.txt", "scrInicio.pa.yaml", `${COMBO}/scrInicio_OnVisible.txt`,
  `${COMBO}/cmbPersonaAdminInicio_ItemDisplayText.txt`, `${COMBO}/cmbPersonaAdminInicio_Visible.txt`,
  "srcCrear.pa.yaml", "scrEditorImagenMover.pa.yaml"]
  .map(f => path.join(DEST, PANT, f));
for (const f of fs.readdirSync(path.join(ORIG, "borradores/flujos")))
  if (f.endsWith(".json")) copias.push([`borradores/flujos/${f}`, `02_Flujos/${f}`]);
const recorrer = (dir, base) => fs.readdirSync(dir, { withFileTypes: true }).flatMap(e =>
  e.isDirectory() ? recorrer(path.join(dir, e.name), `${base}/${e.name}`) : [[`${base}/${e.name}`.replace(/^\//, "")]]);
for (const [rel] of recorrer(path.join(ORIG, "entrega/03_Analisis"), "")) copias.push([`entrega/03_Analisis/${rel}`, `03_Analisis/${rel}`]);
for (const [rel] of recorrer(path.join(ORIG, "entrega/04_Pruebas_correos"), "")) copias.push([`entrega/04_Pruebas_correos/${rel}`, `04_Pruebas_correos/${rel}`]);

const hash = p => crypto.createHash("sha256").update(fs.readFileSync(p)).digest("hex");
// Registro de lo último que se copió. Un archivo de la entrega que ya no coincide ni con su fuente ni con
// el registro lo cambió el usuario: se conserva y se avisa, nunca se sobrescribe.
const REGISTRO = path.join(ORIG, "entrega_registro.json");
const registro = fs.existsSync(REGISTRO) ? JSON.parse(fs.readFileSync(REGISTRO, "utf8")) : {};
const conservados = [];
for (const [de, a] of copias) {
  const destino = path.join(DEST, a), fuente = path.join(ORIG, de);
  if (fs.existsSync(destino) && hash(destino) !== hash(fuente) && hash(destino) !== registro[a]) {
    conservados.push(a);
    continue;
  }
  fs.mkdirSync(path.dirname(destino), { recursive: true });
  fs.copyFileSync(fuente, destino);
  if (hash(fuente) !== hash(destino)) throw new Error(`Copia distinta: ${a}`);
  registro[a] = hash(destino);
}
fs.writeFileSync(REGISTRO, JSON.stringify(registro, null, 2));
// Solo se retira un archivo viejo si es idéntico a su copia nueva (no se pierde nada).
const porNombre = Object.fromEntries(copias.map(([de, a]) => [path.basename(a), path.join(ORIG, de)]));
for (const viejo of retirar) {
  if (!fs.existsSync(viejo)) continue;
  const fuente = porNombre[path.basename(viejo)];
  if (!fuente || hash(fuente) !== hash(viejo)) throw new Error(`No se retira (distinto de su copia): ${viejo}`);
  fs.unlinkSync(viejo);
  console.log("  retirado de la raíz: " + path.relative(DEST, viejo));
}
const carpetaCombo = path.join(DEST, PANT, COMBO);
if (fs.existsSync(carpetaCombo) && fs.readdirSync(carpetaCombo).length === 0) fs.rmdirSync(carpetaCombo);
console.log(`${copias.length - conservados.length} archivos copiados y verificados en ${DEST}`);
for (const [, a] of copias) if (!conservados.includes(a)) console.log("  " + a);
for (const a of conservados) console.log(`  CONSERVADO (lo modificó el usuario, no se sobrescribe): ${a}`);
