// v1.6 · Puertas metálicas interactivas (mecánica FICTICIA del juego; no representa cerraduras, controles de acceso ni
// procedimientos reales). La hoja del modelo de Blender cuelga de un nodo pivote en el eje de las bisagras; aquí se anima
// su giro y un colisionador orientado (OBB) dinámico la acompaña: cerrada bloquea el paso, abierta queda contra la pared.
// Bisagra «a la derecha» vista desde el lado hacia el que abre: la hoja cerrada va del eje en la dirección (−nz, nx) y al
// abrir gira +90° (rotación +y) hacia la normal (nx, nz).
const ease = t => t * t * (3 - 2 * t);

export class PuertaInteractiva {
  /**
   * @param {object} o
   *  pivot: Object3D del pivote · col: CollisionWorld · eje: [x, y, z] del eje de bisagras (en el marco de 'col')
   *  normal: [nx, nz] hacia donde abre · ancho, alto · abierta: estado inicial · nombre · sonido(nombre, x, y, z)
   */
  constructor(o) {
    Object.assign(this, { ancho: 1.0, alto: 2.08, angulo: Math.PI / 180 * 88, duracion: 1.25, abierta: false, sonido: null }, o);
    const [nx, nz] = this.normal; this.dc = [-nz, nx];
    this.base = this.pivot ? this.pivot.rotation.y : 0;
    this.t = this.abierta ? 1 : 0; this.objetivo = this.t; this.bloqueoHasta = 0;
    const [hx, hy, hz] = this.eje;
    this.obb = this.col.addOBB({ dynamic: true, px: hx, pz: hz, yaw: 0, lx0: 0.0, lx1: this.ancho - 0.02, lz0: -0.03, lz1: 0.03, y0: hy, y1: hy + this.alto, tag: 'puerta', walk: false });
    this.obb.noCamera = false;
    this.aplicar();
  }
  dir() { const a = this.angulo * ease(this.t), c = Math.cos(a), s = Math.sin(a), [x, z] = this.dc; return [x * c + z * s, -x * s + z * c]; }
  centro() { const [dx, dz] = this.dir(), [hx, hy, hz] = this.eje; return [hx + dx * this.ancho / 2, hy + 1.1, hz + dz * this.ancho / 2]; }
  aplicar() {
    const a = this.angulo * ease(this.t);
    if (this.pivot) this.pivot.rotation.y = this.base + a;
    const [dx, dz] = this.dir(); this.obb.yaw = Math.atan2(-dz, dx);
  }
  // ¿el cilindro del jugador (pos, radio) está en el barrido de la hoja?
  enBarrido(p, r = 0.32) {
    const [hx, , hz] = this.eje, vx = p.x - hx, vz = p.z - hz, d = Math.hypot(vx, vz);
    const [nx, nz] = this.normal, [cx, cz] = this.dc;
    return d < this.ancho + r + 0.05 && vx * cx + vz * cz > -r - 0.05 && vx * nx + vz * nz > -r - 0.05 && Math.abs(p.y - this.eje[1]) < 2.2;
  }
  // distancia del jugador a la hoja y si la está mirando (para el aviso y la tecla E)
  alcance(p, camPos, camDir) {
    const [cx, cy, cz] = this.centro(), d = Math.hypot(p.x - cx, p.z - cz);
    if (d > 2.0 || Math.abs(p.y + 0.9 - cy) > 1.6) return false;                 // a 2 m como máximo
    const vx = cx - camPos.x, vy = cy - camPos.y, vz = cz - camPos.z, L = Math.hypot(vx, vy, vz) || 1;
    return (vx * camDir.x + vy * camDir.y + vz * camDir.z) / L > 0.55;
  }
  rotulo() { return this.objetivo > 0.5 ? 'Cerrar puerta' : 'Abrir puerta'; }
  // E: alterna. Devuelve un mensaje si no se puede (jugador en el barrido) o null
  alternar(jugador, ahora) {
    if (ahora < this.bloqueoHasta) return null;                                 // sin rebotes al mantener la tecla
    if (this.t !== this.objetivo) return null;                                  // en movimiento
    if (this.enBarrido(jugador)) return 'Apártese del recorrido de la hoja para mover la puerta.';
    this.objetivo = this.objetivo > 0.5 ? 0 : 1; this.bloqueoHasta = ahora + 0.35;
    if (this.objetivo === 1 && this.sonido) { const [x, y, z] = this.centro(); this.sonido('puerta_abrir', x, y, z); }
    return null;
  }
  update(dt) {
    if (this.t === this.objetivo) return;
    const v = dt / this.duracion;
    this.t = this.objetivo > this.t ? Math.min(this.objetivo, this.t + v) : Math.max(this.objetivo, this.t - v);
    this.aplicar();
    if (this.t === 0 && this.objetivo === 0 && this.sonido) { const [x, y, z] = this.centro(); this.sonido('puerta_cerrar', x, y, z); }
  }
  set(abierta) { this.t = this.objetivo = abierta ? 1 : 0; this.aplicar(); }
}
