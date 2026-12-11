// LockEnvironment.jsx - EnvironmentManager (NuevoPrompt FASES 7 y ENTORNO TIPO ESCLUSA).
// Entorno tecnico GENERICO inspirado en una esclusa (concreto, agua, acero, pasarelas, barandas). No reproduce
// edificios, logotipos ni fotografias reales. La maquina es el elemento principal.
//  - Cielo procedural con sol (three/examples Sky) + mapa de entorno PMREM generado del propio cielo (reflejos
//    fisicamente plausibles en metales y barniz; sin descargar HDR).
//  - Luz solar direccional con sombras (resolucion segun calidad) + luz ambiente hemisferica.
//  - Fondo y agua de la camara principal. Muros, plataforma de acceso, isla central, camara paralela, albardillas,
//    bolardos, escalas y barandas se construyen fusionados en ReferenceFacility.jsx (pocas llamadas de dibujo).
//  - FINAL2: compuerta Miter de DOS hojas iguales; el entorno se construye en el marco local de la esclusa
//    (components/Lock.js), cuyo eje sale del plano de encuentro miter medido en el CAD.
//  - Todo se agrupa en world.envGroup para ocultarlo en Mixed Reality (passthrough); zoneGroup y skyGroup los
//    oculta systems/Zones.jsx bajo la isla.
import { useEffect, useMemo, useRef, useState } from 'react'
import { useFrame, useThree } from '@react-three/fiber'
import * as THREE from 'three'
import { Sky } from 'three/examples/jsm/objects/Sky.js'
import { concreteTextures, waterNormal } from '../render/proceduralTextures'
import { useStore } from '../sim/store'
import { lock } from './Lock'
import { xr } from '../xr/state'

// sombras que siguen a la camara (PC): encuadre ajustado a la distancia de la vista y anclado a la rejilla de texeles
// del mapa de sombras para que no tiemblen al moverse. En el visor autonomo las sombras son estaticas.
const _sh = { f: new THREE.Vector3(), d: new THREE.Vector3(), m: new THREE.Matrix4(), mi: new THREE.Matrix4(), up: new THREE.Vector3(0, 1, 0), o: new THREE.Vector3() }

// waterRect: rectangulo del agua en el marco LOCAL de la esclusa [x0, x1, z0, z1] (ver toLock en Lock.js)
// zoneGroup / skyGroup: visibilidad por zonas (systems/Zones.jsx); bajo la isla no se dibuja el exterior
export const env = { sun: new THREE.Vector3(), sunLight: null, hemiLight: null, sky: null, water: null, waterLevel: -1.2, waterRect: null, waterLocal: true, envTexture: null, group: null, zoneGroup: null, skyGroup: null, lighting: 'noon' }

// iluminacion: mediodia (por defecto), tarde, nublado
export const LIGHTING = {
  noon: { elev: 55, azim: 212, sun: 2.7, color: '#fff3df', turbidity: 3.6, rayleigh: 2.1, hemi: 0.46, envI: 1.0 },
  evening: { elev: 16, azim: 250, sun: 1.8, color: '#ffc58f', turbidity: 8, rayleigh: 2.6, hemi: 0.3, envI: 0.75 },
  overcast: { elev: 58, azim: 212, sun: 0.7, color: '#e6ecf2', turbidity: 18, rayleigh: 0.6, hemi: 0.75, envI: 0.8 },
}
let current = LIGHTING.noon

function sunDir(L = current) {
  const phi = THREE.MathUtils.degToRad(90 - L.elev)
  const theta = THREE.MathUtils.degToRad(L.azim)
  return new THREE.Vector3().setFromSphericalCoords(1, phi, theta)
}

// el shader Sky de three esta calibrado para exposicion ~0,5: se atenua para la exposicion 1,0 de la escena
function makeSky(scale, gain = 0.5) {
  const s = new Sky()
  s.material.fragmentShader = s.material.fragmentShader.replace('gl_FragColor = vec4( retColor, 1.0 );', 'gl_FragColor = vec4( retColor * ' + gain.toFixed(3) + ', 1.0 );')
  s.scale.setScalar(scale)
  const u = s.material.uniforms
  u.turbidity.value = current.turbidity
  u.rayleigh.value = current.rayleigh
  u.mieCoefficient.value = 0.004
  u.mieDirectionalG.value = 0.82
  u.sunPosition.value.copy(sunDir())
  s.userData.noCollide = true
  s.frustumCulled = false
  return s
}

export default function LockEnvironment({ L }) {
  const { gl, scene, camera } = useThree()
  const quality = useStore((s) => s.quality)
  const envMode = useStore((s) => s.envMode)
  const group = useRef()
  const zoneRef = useRef()
  const skyRef = useRef()
  const sunRef = useRef()
  const waterRef = useRef()
  const { ground } = L
  // centro de la esclusa (entre las dos hojas) en el mundo: sol, sombras y reflejos centrados en la compuerta
  const cx = lock.origin.x
  const cz = lock.origin.z
  const hw = lock.halfWidth // del eje a la cara de cada muro
  const waterY = -1.2
  const W = lock.wallLen // semilongitud modelada de la camara a lo largo del eje

  const tex = useMemo(() => {
    const c = concreteTextures(512)
    const w = waterNormal(256)
    return { c, w }
  }, [])

  // materiales del entorno
  const mats = useMemo(() => {
    const concrete = (rep, tint = '#bdb8ae') => {
      const m = new THREE.MeshStandardMaterial({ color: tint, roughness: 1, metalness: 0, map: tex.c.map.clone(), roughnessMap: tex.c.roughnessMap.clone(), normalMap: tex.c.normalMap.clone(), normalScale: new THREE.Vector2(0.9, 0.9) })
      for (const t of [m.map, m.roughnessMap, m.normalMap]) {
        t.repeat.set(rep[0], rep[1])
        t.needsUpdate = true
      }
      return m
    }
    const water = new THREE.MeshPhysicalMaterial({ color: '#415345', roughness: 0.22, metalness: 0.0, normalMap: tex.w, normalScale: new THREE.Vector2(0.11, 0.11), envMapIntensity: 0.65, specularIntensity: 0.55, ior: 1.333 })
    water.normalMap.repeat.set(26, 26)
    // muros, plataforma, isla, albardillas, barandas, bolardos y escalas: geometria fusionada en ReferenceFacility
    return { floor: concrete([30, 30], '#8f8b83'), water }
  }, [tex])

  // cielo + mapa de entorno (PMREM) generado del propio cielo y de un suelo neutro
  const sky = useMemo(() => makeSky(380, 0.78), []) // cielo diurno azul (referencia: fotografias de Miraflores)
  const hemiRef = useRef()
  const [lightKey, setLightKey] = useState('noon')
  useEffect(() => {
    env.setLighting = (k) => {
      if (!LIGHTING[k]) return
      current = LIGHTING[k]
      env.lighting = k
      setLightKey(k)
    }
    env.lighting = lightKey
  }, [lightKey])
  useEffect(() => {
    const L = current
    env.sky = sky
    env.sun.copy(sunDir())
    const su = sky.material.uniforms
    su.turbidity.value = L.turbidity
    su.rayleigh.value = L.rayleigh
    su.sunPosition.value.copy(sunDir())
    if (sunRef.current) {
      sunRef.current.intensity = L.sun
      sunRef.current.color.set(L.color)
      sunRef.current.position.copy(sunDir().multiplyScalar(45).add(new THREE.Vector3(cx, 0, cz)))
    }
    if (hemiRef.current) hemiRef.current.intensity = L.hemi
    env.hemiLight = hemiRef.current
    const pm = new THREE.PMREMGenerator(gl)
    const es = new THREE.Scene()
    es.add(makeSky(100, 0.42))
    const g = new THREE.Mesh(new THREE.CircleGeometry(90, 32), new THREE.MeshBasicMaterial({ color: '#77736b' }))
    g.rotation.x = -Math.PI / 2
    g.position.y = -4
    es.add(g)
    const rt = pm.fromScene(es, 0.0, 0.1, 400)
    scene.environment = rt.texture
    scene.environmentIntensity = L.envI
    env.envTexture = rt.texture
    return () => {
      scene.environment = null
      rt.dispose()
      pm.dispose()
    }
  }, [gl, scene, sky, lightKey, cx, cz])

  // calidad: resolucion de sombras
  useEffect(() => {
    const l = sunRef.current
    if (!l) return
    env.sunLight = l
    const size = { BAJA: 1024, MEDIA: 2048, ALTA: 2048, ULTRA: 4096 }[quality] || 2048
    if (l.shadow.mapSize.x !== size) {
      l.shadow.mapSize.set(size, size)
      if (l.shadow.map) {
        l.shadow.map.dispose()
        l.shadow.map = null
      }
    }
    l.shadow.radius = quality === 'ULTRA' ? 3 : 2
  }, [quality])

  // modo de entorno: virtual (esclusa) o passthrough (Mixed Reality: se oculta todo el entorno)
  useEffect(() => {
    if (group.current) group.current.visible = envMode !== 'passthrough'
    sky.visible = envMode !== 'passthrough'
  }, [envMode, sky])


  useEffect(() => {
    env.group = group.current
    env.zoneGroup = zoneRef.current
    env.skyGroup = skyRef.current
    env.water = waterRef.current
    env.waterLevel = waterY
    env.waterRect = [-W, W, -hw, hw] // marco local de la esclusa
    // camara principal y camara paralela (la isla central y las salas bajo ella quedan fuera)
    env.waterRects = [env.waterRect, [-W, W, hw + 18, 3 * hw + 18]]
    env.waterLocal = true
  }, [waterY, W, hw])

  useFrame((_, dt) => {
    const w = waterRef.current
    if (w && w.visible) {
      const t = w.material.normalMap
      t.offset.x += dt * 0.006
      t.offset.y += dt * 0.0035
    }
    const l = sunRef.current
    if (!l || xr.standalone) return
    // punto de interes: 6 m delante de la camara, a la altura de la pasarela
    const cp = camera.getWorldPosition(_sh.o)
    camera.getWorldDirection(_sh.d)
    const dist = Math.max(4, Math.min(40, Math.abs(cp.y) / Math.max(0.15, -_sh.d.y)))
    _sh.f.copy(cp).addScaledVector(_sh.d, Math.min(dist, 14) * 0.6)
    _sh.f.y = 0
    const half = THREE.MathUtils.clamp(dist * 0.75, 9, 27)
    const sc = l.shadow.camera
    if (Math.abs(sc.right - half) > half * 0.15) {
      sc.left = sc.bottom = -half
      sc.right = sc.top = half
      sc.updateProjectionMatrix()
    }
    // anclaje a texel en el espacio de la luz
    const texel = (2 * sc.right) / l.shadow.mapSize.x
    const dir = env.sun
    _sh.m.lookAt(dir, new THREE.Vector3(0, 0, 0), _sh.up)
    _sh.mi.copy(_sh.m).invert()
    const q = _sh.f.clone().applyMatrix4(_sh.mi)
    q.x = Math.round(q.x / texel) * texel
    q.y = Math.round(q.y / texel) * texel
    q.applyMatrix4(_sh.m)
    l.target.position.copy(q)
    l.position.copy(q).addScaledVector(dir, 45)
    l.target.updateMatrixWorld()
  })

  const sunPos = useMemo(() => sunDir().multiplyScalar(45).add(new THREE.Vector3(cx, 0, cz)), [cx, cz])
  return (
    <>
      <group ref={skyRef} userData={{ userVisible: true }}>
        <primitive object={sky} />
      </group>
      <hemisphereLight ref={hemiRef} args={['#dce8f2', '#5b554c', 0.42]} />
      <directionalLight
        ref={sunRef}
        position={sunPos.toArray()}
        intensity={2.6}
        color="#fff4e2"
        castShadow
        shadow-mapSize={[2048, 2048]}
        shadow-camera-left={-27}
        shadow-camera-right={27}
        shadow-camera-top={27}
        shadow-camera-bottom={-27}
        shadow-camera-near={5}
        shadow-camera-far={120}
        shadow-bias={-0.00035}
        shadow-normalBias={0.02}
      >
        <object3D attach="target" position={[cx, 0, cz]} />
      </directionalLight>
      <group ref={group}>
        <group ref={zoneRef} userData={{ userVisible: true }} matrixAutoUpdate={false} matrix={lock.frame}>
          {/* fondo de la camara (bajo el agua) */}
          <mesh rotation-x={-Math.PI / 2} position={[0, ground - 0.002, 0]} receiveShadow material={mats.floor} userData={{ walkable: true }}>
            <planeGeometry args={[160, 160]} />
          </mesh>
          {/* agua de la camara entre ambos muros (no es solida: caer al agua cuesta una vida) */}
          <mesh ref={waterRef} rotation-x={-Math.PI / 2} position={[0, waterY, 0]} material={mats.water} userData={{ noCollide: true, water: true }} receiveShadow>
            <planeGeometry args={[W * 2, hw * 2]} />
          </mesh>
        </group>
      </group>
    </>
  )
}
