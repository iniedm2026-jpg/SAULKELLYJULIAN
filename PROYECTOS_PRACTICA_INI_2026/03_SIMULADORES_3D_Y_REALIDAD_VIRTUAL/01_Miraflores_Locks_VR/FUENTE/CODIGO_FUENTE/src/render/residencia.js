// v1.6 · Residencia en la GPU bajo demanda (sin bajar la calidad).
// Los modelos de Blender traen juegos PBR de 2K y 4K y mapas de luz que, subidos todos a la vez, ocupan ~1,4 GB de memoria
// de video (la v1.5 usaba ~1 GB en total). Cada «consumidor» (entorno de exploración, nicho PC-4, puertas del mundo,
// actuadores) declara sus materiales; sus texturas se suben a la GPU sólo cuando está activo (jugador o cámara cerca, o
// dentro) y se liberan de la GPU al alejarse. La imagen decodificada se conserva en la memoria del sistema, así que al volver
// se sube otra vez completa, a la misma resolución. Las imágenes compartidas (mismo `Source`) sólo se liberan si ningún
// consumidor activo las usa. La subida es progresiva (una textura cada pocos cuadros) para no producir tirones.
const SLOTS = ['map', 'normalMap', 'roughnessMap', 'metalnessMap', 'aoMap', 'emissiveMap', 'alphaMap', 'lightMap', 'bumpMap', 'displacementMap'];

export class ResidenciaGPU {
  constructor(renderer) { this.r = renderer; this.c = new Map(); this.cola = []; this.paso = 0; this.stats = { subidas: 0, liberadas: 0 }; }

  registrar(nombre, materiales, { activo = false, raices = [], cada = 2 } = {}) {
    const c = this.c.get(nombre) || { nombre, tex: new Set(), activo, raices: [], cada };
    for (const m of materiales) for (const k of SLOTS) { const t = m && m[k]; if (t && t.isTexture && !t.isRenderTargetTexture) c.tex.add(t); }
    c.raices.push(...raices); this.c.set(nombre, c);
    for (const o of c.raices) o.visible = c.activo;
    return c;
  }
  activo(nombre) { return !!this.c.get(nombre)?.activo; }
  activar(nombre) {
    const c = this.c.get(nombre); if (!c || c.activo) return false;
    c.activo = true; for (const o of c.raices) o.visible = true;
    for (const t of c.tex) if (!this.cola.includes(t)) this.cola.push(t);
    return true;
  }
  desactivar(nombre) {
    const c = this.c.get(nombre); if (!c || !c.activo) return false;
    c.activo = false; for (const o of c.raices) o.visible = false;
    const usadas = this.fuentesActivas();
    this.cola = this.cola.filter(t => usadas.has(t.source));
    this.liberar(usadas);
    return true;
  }
  fuentesActivas() { const s = new Set(); for (const c of this.c.values()) if (c.activo) for (const t of c.tex) s.add(t.source); return s; }
  // ¿la textura pertenece sólo a consumidores inactivos? (para no subirla al cargar)
  excluida(t) {
    let registrada = false;
    for (const c of this.c.values()) for (const u of c.tex) if (u.source === t.source) { registrada = true; if (c.activo) return false; }
    return registrada;
  }
  liberar(usadas = this.fuentesActivas()) {
    for (const c of this.c.values()) if (!c.activo) for (const t of c.tex) if (!usadas.has(t.source)) { t.dispose(); this.stats.liberadas++; }
  }
  // texturas de un consumidor que aún esperan su subida
  pendientes(nombre) { const c = this.c.get(nombre); return c ? this.cola.filter(t => c.tex.has(t)).length : 0; }
  // subir ya todo lo pendiente de un consumidor (p. ej. durante un fundido a negro)
  completar(nombre) {
    const c = this.c.get(nombre); if (!c) return;
    for (const t of this.cola.filter(u => c.tex.has(u))) this.subir(t);
    this.cola = this.cola.filter(u => !c.tex.has(u));
  }
  subir(t) { try { this.r.initTexture(t); this.stats.subidas++; } catch { } }
  // por cuadro: una textura cada 'cada' cuadros
  update() {
    if (!this.cola.length) return;
    if (++this.paso % 2) return;
    this.subir(this.cola.shift());
  }
}
