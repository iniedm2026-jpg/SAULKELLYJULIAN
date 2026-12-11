// state.js - estado compartido de la realidad virtual (WebXR) entre XRSystem y CameraSystem.
import * as THREE from 'three'

export const xr = {
  presenting: false,
  session: null,
  // entrada de locomocion que CameraSystem entrega a la fisica del personaje (sim/physics.js)
  input: null,
  rigYaw: 0, // giro acumulado del "rig" (giro por pasos con el stick derecho)
  rigY: null, // altura suavizada del suelo virtual (escalones)
  heightOffset: 0, // ajuste de altura (usuario sentado o espacio de referencia sin suelo)
  crouchToggle: false,
  snapDeg: 30,
  vignette: true,
  floorType: 'local-floor',
  follow: new THREE.Vector3(), // posicion del rig en 3a persona
  followInit: false,
  // navegador autonomo del visor (Quest Browser): menos carga grafica
  standalone: typeof navigator !== 'undefined' && /OculusBrowser|Quest|Pacific/i.test(navigator.userAgent || ''),
  // diagnostico / pruebas
  stats: { frames: 0, selects: 0, turns: 0 },
}

export const XR_MODES = ['first', 'third', 'inspection']
export const XR_MODE_LABEL = { first: '1ª PERSONA', third: '3ª PERSONA', inspection: 'VUELO LIBRE' }
