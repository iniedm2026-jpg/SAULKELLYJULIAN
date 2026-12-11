// v1.6 · Materiales de los modelos GLB exportados desde Blender (entorno de exploración, nicho PC-4 y estructura PE-3 por
// fases): mapa de luz horneado en la arquitectura (viaja en la ranura de oclusión del glTF), oclusión de detalle en los
// accesorios y recortes (alfa) en rejillas, mallas y letreros. Módulo aparte para que el visor de fases lo use sin incluir
// el entorno de exploración.
import * as THREE from 'three';

export const INTERIOR_EXPOSICION = 1.3;   // factor de exposición objetivo con mapas de luz horneados (calibrado con capturas)
// radiancia de las tiras de las luminarias al capturar las sondas: en Blender cada luminaria es además una lámpara de área;
// en pantalla la tira se limita (resplandor), pero las sondas deben «ver» la luz real para iluminar los objetos sin mapa de luz
export const EMISION_SONDA = 60;

export function prepararMaterial(m, k) {
  const n = m.name || '';
  if (n.endsWith('_LM') && m.aoMap) {                       // arquitectura: el «aoMap» del glTF es el mapa de luz
    m.lightMap = m.aoMap; m.lightMap.colorSpace = THREE.SRGBColorSpace; m.lightMap.needsUpdate = true; m.lightMapIntensity = k;
    m.aoMap = null; m.envMapIntensity = 0.18; m.userData.arq = true;
  } else if (m.aoMap) { m.aoMapIntensity = 0.85; }
  if (/rejilla|malla|senales/.test(n)) { m.alphaTest = 0.5; m.transparent = false; m.depthWrite = true; m.side = THREE.DoubleSide; }
  if (/manchas/.test(n)) {                                  // calcomanías de desgaste (túnel PE-3): mezcla suave, pegadas a la superficie
    m.transparent = true; m.depthWrite = false; m.alphaTest = 0; m.polygonOffset = true; m.polygonOffsetFactor = -2; m.polygonOffsetUnits = -2; m.envMapIntensity = 0.3;
  }
  if (/difusor/.test(n)) { m.emissiveIntensity = Math.min(m.emissiveIntensity || 1, 3.2); m.toneMapped = true; }
  if (/piloto/.test(n)) m.emissiveIntensity = Math.min(m.emissiveIntensity || 1, 2.5);
  m.needsUpdate = true;
}
