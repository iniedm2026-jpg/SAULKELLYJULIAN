// Renderizador: WebGL2 con búfer de profundidad logarítmico (escena de varios km sin parpadeos), sombras suaves,
// mapeo tonal neutro (V3) y posproceso opcional (bloom suave, gradación de color cinematográfica, viñeta).
import * as THREE from 'three';
import { EffectComposer } from 'three/examples/jsm/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/examples/jsm/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/examples/jsm/postprocessing/UnrealBloomPass.js';
import { ShaderPass } from 'three/examples/jsm/postprocessing/ShaderPass.js';
import { OutputPass } from 'three/examples/jsm/postprocessing/OutputPass.js';
import { ES_QUEST } from '../core/settings.js';

const GradeShader = {
  uniforms: { tDiffuse: { value: null }, uSat: { value: 1.06 }, uWarm: { value: 0.015 }, uVig: { value: 0.22 }, uContrast: { value: 1.04 } },
  vertexShader: `varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }`,
  fragmentShader: `
    uniform sampler2D tDiffuse; uniform float uSat, uWarm, uVig, uContrast; varying vec2 vUv;
    void main(){
      vec4 c = texture2D(tDiffuse, vUv);
      float l = dot(c.rgb, vec3(0.2126, 0.7152, 0.0722));
      c.rgb = mix(vec3(l), c.rgb, uSat);
      c.rgb = pow(max(c.rgb, 0.0), vec3(uContrast)) * (1.0 + 0.0 * uContrast);
      c.rgb *= vec3(1.0 + uWarm, 1.0, 1.0 - uWarm);
      vec2 d = vUv - 0.5; float v = 1.0 - uVig * smoothstep(0.25, 0.85, length(d * vec2(1.2, 1.0)));
      c.rgb *= v;
      gl_FragColor = c;
    }`,
};

export class Renderer {
  constructor(canvasParent) {
    // VR: en el visor Quest no se usa el búfer de profundidad logarítmico (escribe gl_FragDepth en cada píxel y anula el
    // descarte temprano de la GPU móvil); allí la profundidad estándar con planos cercano y lejano ajustados basta
    this.logDepth = !ES_QUEST;
    this.r = new THREE.WebGLRenderer({ antialias: true, logarithmicDepthBuffer: this.logDepth, powerPreference: 'high-performance', preserveDrawingBuffer: false });
    this.r.xr.enabled = true;                         // VR: WebXR (sin efecto hasta que se inicia una sesión inmersiva)
    this.r.outputColorSpace = THREE.SRGBColorSpace;
    this.r.toneMapping = THREE.NeutralToneMapping;   // V3: Khronos PBR Neutral (colores de material fieles; probado frente a ACES y AgX)
    this.r.toneMappingExposure = 0.5;
    this.r.shadowMap.enabled = true;
    this.r.shadowMap.type = THREE.PCFSoftShadowMap;
    this.r.domElement.id = 'lienzo';
    canvasParent.appendChild(this.r.domElement);
    this.composer = null; this.q = null; this.scale = 1;
  }
  get dom() { return this.r.domElement; }

  apply(q, scene, camera, sun) {
    this.q = q; this.scene = scene; this.camera = camera;
    this.scale = q.resolution || 1;
    const vr = this.r.xr.isPresenting;                // VR: durante la sesión el tamaño lo fija el visor
    if (!vr) this.r.setPixelRatio(Math.min(2, (window.devicePixelRatio || 1) * this.scale));
    // sombras
    this.r.shadowMap.enabled = q.shadows !== 'off';
    if (sun) {
      const size = q.shadows === 'bajas' ? Math.min(2048, q.shadowSize) : q.shadowSize;
      if (sun.shadow.mapSize.x !== size) { sun.shadow.mapSize.set(size, size); sun.shadow.map?.dispose(); sun.shadow.map = null; }
    }
    scene.traverse(o => { if (o.material) { const ms = Array.isArray(o.material) ? o.material : [o.material]; ms.forEach(m => m.needsUpdate = true); } });
    // posproceso
    if (this.composer) { this.composer.dispose?.(); this.composer = null; }
    if (q.post) {
      const size = this.r.getDrawingBufferSize(new THREE.Vector2());
      const rt = new THREE.WebGLRenderTarget(size.x, size.y, { type: THREE.HalfFloatType, samples: 4 });
      this.composer = new EffectComposer(this.r, rt);
      this.composer.addPass(new RenderPass(scene, camera));
      if (q.bloom) { this.bloom = new UnrealBloomPass(new THREE.Vector2(size.x, size.y), 0.16, 0.5, 0.92); this.composer.addPass(this.bloom); }
      this.grade = new ShaderPass(GradeShader); this.composer.addPass(this.grade);
      this.composer.addPass(new OutputPass());
    }
    this.resize();
  }

  resize() {
    if (this.r.xr.isPresenting) return;              // VR: three.js no permite cambiar el tamaño durante la sesión
    const w = innerWidth, h = innerHeight;
    this.r.setSize(w, h, true);
    if (this.camera) { this.camera.aspect = w / h; this.camera.updateProjectionMatrix(); }
    if (this.composer) { this.composer.setPixelRatio(this.r.getPixelRatio()); this.composer.setSize(w, h); }
  }

  // v1.6: escena que se dibuja (el mundo o el entorno de exploración)
  setScene(s) { this.scene = s; if (this.composer && this.composer.passes[0]) this.composer.passes[0].scene = s; }

  render() {
    // VR: en la sesión inmersiva se dibuja directo en las capas del visor con la cámara del rig (el posproceso de pantalla
    // —bloom, gradación y viñeta— no se aplica en XR: el mapeo tonal y el espacio de color los hace el propio sombreador)
    if (this.r.xr.isPresenting && this.xrCamera) { this.r.render(this.scene, this.xrCamera); return; }
    if (this.composer) this.composer.render(); else this.r.render(this.scene, this.camera);
  }
}
