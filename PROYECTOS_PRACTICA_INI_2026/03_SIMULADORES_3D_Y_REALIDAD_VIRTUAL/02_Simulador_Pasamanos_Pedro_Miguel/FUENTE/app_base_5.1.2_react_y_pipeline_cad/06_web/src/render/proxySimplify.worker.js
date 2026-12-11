// proxySimplify.worker.js - simplificacion por celdas (meshoptimizer) de las versiones lejanas de las hojas, en un
// hilo aparte para no detener el dibujo (en el visor, una pausa de cientos de milisegundos se nota mucho).
// Entrada: { id, index: Uint32Array, pos: Float32Array, levels: [[proporcion, error relativo], ...] }
// Salida: { id, out: [Uint32Array por nivel] } o { id, error }
import { MeshoptSimplifier } from '../vendor/meshopt_simplifier.js'

self.onmessage = async (e) => {
  const { id, index, pos, levels } = e.data
  try {
    await MeshoptSimplifier.ready
    const out = levels.map(([ratio, err]) => MeshoptSimplifier.simplifySloppy(index, pos, 3, null, Math.max(36, Math.floor((index.length * ratio) / 3) * 3), err)[0])
    self.postMessage({ id, out }, out.map((a) => a.buffer))
  } catch (err) {
    self.postMessage({ id, error: String(err && err.message ? err.message : err) })
  }
}
