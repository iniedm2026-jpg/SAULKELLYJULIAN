// v1.6 · Parches del sombreador estándar (MeshStandardMaterial) para los modelos horneados de Blender (nicho PC-4 y entorno).
//  - luzPropia: sin luz directa ni ambiental/hemisférica del mundo (el nicho está cerrado): quedan el mapa de luz, la
//    emisión y la sonda.
//  - caja: reflejos de la sonda con corrección de paralaje («box projection»): el rayo reflejado se intersecta con la caja del
//    recinto desde la posición real del fragmento y se consulta la sonda en esa dirección (sin esto, un gabinete de acero
//    junto a una pared refleja lo que se ve desde el centro del recinto, no lo que tiene enfrente).
//  - soloEspecular: en superficies con mapa de luz la sonda aporta sólo el reflejo especular (el difuso ya está horneado).
import * as THREE from 'three';

const ENV = THREE.ShaderChunk.envmap_physical_pars_fragment
  .replace('return PI * envMapColor.rgb * envMapIntensity;',
    '#ifdef SOLO_ESPECULAR\n\t\t\treturn vec3( 0.0 );\n\t\t\t#else\n\t\t\treturn PI * envMapColor.rgb * envMapIntensity;\n\t\t\t#endif')
  .replace('reflectVec = inverseTransformDirection( reflectVec, viewMatrix );', `reflectVec = inverseTransformDirection( reflectVec, viewMatrix );
			#ifdef CAJA_SONDA
			{
				vec3 rbmax = ( uCajaMax - vPosMundo ) / reflectVec, rbmin = ( uCajaMin - vPosMundo ) / reflectVec;
				vec3 rbm = vec3( reflectVec.x > 0.0 ? rbmax.x : rbmin.x, reflectVec.y > 0.0 ? rbmax.y : rbmin.y, reflectVec.z > 0.0 ? rbmax.z : rbmin.z );
				float fa = max( min( min( rbm.x, rbm.y ), rbm.z ), 0.0 );
				reflectVec = normalize( vPosMundo + reflectVec * fa - uCajaCentro );
			}
			#endif`);
if (!/CAJA_SONDA/.test(ENV) || !/SOLO_ESPECULAR/.test(ENV)) console.warn('[parche_sonda] el fragmento de three.js cambió: sin corrección de paralaje');

/**
 * @param {THREE.MeshStandardMaterial} m
 * @param {{luzPropia?: boolean, caja?: number[]|null, centro?: number[]|null, soloEspecular?: boolean}} o
 *   caja = [x0, x1, y0, y1, z0, z1] del recinto · centro = posición de la sonda
 */
export function parcheSonda(m, { luzPropia = false, caja = null, centro = null, soloEspecular = false } = {}) {
  const conCaja = !!(caja && centro);
  m.userData.parche = { luzPropia, caja, centro, soloEspecular };
  m.onBeforeCompile = sh => {
    let pre = '';
    if (conCaja) {
      pre += '#define CAJA_SONDA\n';
      sh.uniforms.uCajaMin = { value: new THREE.Vector3(caja[0], caja[2], caja[4]) };
      sh.uniforms.uCajaMax = { value: new THREE.Vector3(caja[1], caja[3], caja[5]) };
      sh.uniforms.uCajaCentro = { value: new THREE.Vector3(...centro) };
      sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vPosMundo;')
        .replace('#include <worldpos_vertex>', '#include <worldpos_vertex>\n#ifdef USE_ENVMAP\n\tvPosMundo = worldPosition.xyz;\n#endif');
      sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vPosMundo;\nuniform vec3 uCajaMin;\nuniform vec3 uCajaMax;\nuniform vec3 uCajaCentro;');
    }
    if (soloEspecular) pre += '#define SOLO_ESPECULAR\n';
    sh.fragmentShader = pre + sh.fragmentShader.replace('#include <envmap_physical_pars_fragment>', ENV);
    if (luzPropia) sh.fragmentShader = sh.fragmentShader.replace('#include <lights_fragment_begin>',
      '#include <lights_fragment_begin>\n\treflectedLight.directDiffuse = vec3( 0.0 ); reflectedLight.directSpecular = vec3( 0.0 );\n#if defined( RE_IndirectDiffuse )\n\tirradiance = vec3( 0.0 );\n#endif');
  };
  m.customProgramCacheKey = () => `v16-sonda-${+luzPropia}${+conCaja}${+soloEspecular}`;
  m.needsUpdate = true;
}
