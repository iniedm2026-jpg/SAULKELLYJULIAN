// Operaciones booleanas de sólidos (unión, resta, intersección) con árboles BSP, al estilo de csg.js (Evan Wallace,
// MIT). Cada polígono lleva «etiqueta»: de qué vista y de qué línea del plano procede, para vincular modelo y plano.

const EPS = 1e-5;
const COPLANAR = 0, FRONT = 1, BACK = 2, SPANNING = 3;

export class Plano {
  constructor(n, w) { this.n = n; this.w = w; }
  static dePuntos(a, b, c) {
    const ux = b[0] - a[0], uy = b[1] - a[1], uz = b[2] - a[2], vx = c[0] - a[0], vy = c[1] - a[1], vz = c[2] - a[2];
    let nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx;
    const l = Math.hypot(nx, ny, nz); if (l < 1e-14) return null;
    nx /= l; ny /= l; nz /= l;
    return new Plano([nx, ny, nz], nx * a[0] + ny * a[1] + nz * a[2]);
  }
  clone() { return new Plano(this.n.slice(), this.w); }
  invertir() { this.n = [-this.n[0], -this.n[1], -this.n[2]]; this.w = -this.w; }
  partir(pol, copDel, copDet, del, det) {
    const n = this.n, w = this.w;
    let tipoPol = 0; const tipos = [];
    for (const v of pol.v) {
      const t = n[0] * v[0] + n[1] * v[1] + n[2] * v[2] - w;
      const tipo = t < -EPS ? BACK : t > EPS ? FRONT : COPLANAR;
      tipoPol |= tipo; tipos.push(tipo);
    }
    switch (tipoPol) {
      case COPLANAR: (n[0] * pol.p.n[0] + n[1] * pol.p.n[1] + n[2] * pol.p.n[2] > 0 ? copDel : copDet).push(pol); break;
      case FRONT: del.push(pol); break;
      case BACK: det.push(pol); break;
      case SPANNING: {
        const f = [], b = [];
        for (let i = 0; i < pol.v.length; i++) {
          const j = (i + 1) % pol.v.length, ti = tipos[i], tj = tipos[j], vi = pol.v[i], vj = pol.v[j];
          if (ti !== BACK) f.push(vi);
          if (ti !== FRONT) b.push(ti !== BACK ? vi.slice() : vi);
          if ((ti | tj) === SPANNING) {
            const t = (w - (n[0] * vi[0] + n[1] * vi[1] + n[2] * vi[2])) / (n[0] * (vj[0] - vi[0]) + n[1] * (vj[1] - vi[1]) + n[2] * (vj[2] - vi[2]));
            const v = [vi[0] + (vj[0] - vi[0]) * t, vi[1] + (vj[1] - vi[1]) * t, vi[2] + (vj[2] - vi[2]) * t];
            f.push(v); b.push(v.slice());
          }
        }
        if (f.length >= 3) del.push(Poligono.conPlano(f, pol.p.clone(), pol.e));
        if (b.length >= 3) det.push(Poligono.conPlano(b, pol.p.clone(), pol.e));
        break;
      }
    }
  }
}

export class Poligono {
  // v: [[x,y,z],...] convexo; e: etiqueta
  constructor(v, e, p) { this.v = v; this.e = e; this.p = p || Plano.dePuntos(v[0], v[1], v[2]); }
  static conPlano(v, p, e) { return new Poligono(v, e, p); }
  clone() { return new Poligono(this.v.map(x => x.slice()), this.e, this.p.clone()); }
  invertir() { this.v.reverse(); this.p.invertir(); }
}

class Nodo {
  constructor(pols) { this.plano = null; this.del = null; this.det = null; this.pols = []; if (pols) this.construir(pols); }
  clone() {
    const n = new Nodo(); n.plano = this.plano && this.plano.clone(); n.del = this.del && this.del.clone(); n.det = this.det && this.det.clone();
    n.pols = this.pols.map(p => p.clone()); return n;
  }
  invertir() {
    // iterativo para no agotar la pila con árboles profundos
    const pila = [this];
    while (pila.length) {
      const n = pila.pop();
      for (const p of n.pols) p.invertir();
      if (n.plano) n.plano.invertir();
      const t = n.del; n.del = n.det; n.det = t;
      if (n.del) pila.push(n.del); if (n.det) pila.push(n.det);
    }
  }
  recortarPoligonos(pols) {
    if (!this.plano) return pols.slice();
    let del = [], det = [];
    for (const p of pols) this.plano.partir(p, del, det, del, det);
    if (this.del) del = this.del.recortarPoligonos(del);
    det = this.det ? this.det.recortarPoligonos(det) : [];
    return del.concat(det);
  }
  recortarCon(bsp) {
    const pila = [this];
    while (pila.length) {
      const n = pila.pop();
      n.pols = bsp.recortarPoligonos(n.pols);
      if (n.del) pila.push(n.del); if (n.det) pila.push(n.det);
    }
  }
  todos() {
    const out = [], pila = [this];
    while (pila.length) { const n = pila.pop(); for (const p of n.pols) out.push(p); if (n.del) pila.push(n.del); if (n.det) pila.push(n.det); }
    return out;
  }
  construir(pols) {
    // iterativo: cola de (nodo, polígonos)
    const cola = [[this, pols]];
    while (cola.length) {
      const [n, ps] = cola.pop();
      if (!ps.length) continue;
      if (!n.plano) n.plano = ps[0].p.clone();
      const del = [], det = [];
      for (const p of ps) n.plano.partir(p, n.pols, n.pols, del, det);
      if (del.length) { if (!n.del) n.del = new Nodo(); cola.push([n.del, del]); }
      if (det.length) { if (!n.det) n.det = new Nodo(); cola.push([n.det, det]); }
    }
  }
}

export class Solido {
  constructor(pols = []) { this.pols = pols; }
  clone() { return new Solido(this.pols.map(p => p.clone())); }
  get vacio() { return this.pols.length === 0; }
  caja() {
    const c = [Infinity, Infinity, Infinity, -Infinity, -Infinity, -Infinity];
    for (const p of this.pols) for (const v of p.v) for (let k = 0; k < 3; k++) { if (v[k] < c[k]) c[k] = v[k]; if (v[k] > c[k + 3]) c[k + 3] = v[k]; }
    return c;
  }
  union(o) {
    if (this.vacio) return o.clone(); if (o.vacio) return this.clone();
    if (!cajasSolapan(this.caja(), o.caja())) return new Solido(this.clone().pols.concat(o.clone().pols));
    const a = new Nodo(this.clone().pols), b = new Nodo(o.clone().pols);
    a.recortarCon(b); b.recortarCon(a); b.invertir(); b.recortarCon(a); b.invertir();
    a.construir(b.todos());
    return new Solido(a.todos());
  }
  restar(o) {
    if (this.vacio || o.vacio) return this.clone();
    if (!cajasSolapan(this.caja(), o.caja())) return this.clone();
    const a = new Nodo(this.clone().pols), b = new Nodo(o.clone().pols);
    a.invertir(); a.recortarCon(b); b.recortarCon(a); b.invertir(); b.recortarCon(a); b.invertir();
    a.construir(b.todos()); a.invertir();
    return new Solido(a.todos());
  }
  intersecar(o) {
    if (this.vacio || o.vacio) return new Solido([]);
    if (!cajasSolapan(this.caja(), o.caja())) return new Solido([]);
    const a = new Nodo(this.clone().pols), b = new Nodo(o.clone().pols);
    a.invertir(); b.recortarCon(a); b.invertir(); a.recortarCon(b); b.recortarCon(a);
    a.construir(b.todos()); a.invertir();
    return new Solido(a.todos());
  }
}
const cajasSolapan = (a, b) => a[0] <= b[3] + EPS && b[0] <= a[3] + EPS && a[1] <= b[4] + EPS && b[1] <= a[4] + EPS && a[2] <= b[5] + EPS && b[2] <= a[5] + EPS;

// Une varios sólidos (por parejas, para equilibrar el coste).
export function unirTodos(lista) {
  let l = lista.filter(s => s && !s.vacio);
  if (!l.length) return new Solido([]);
  while (l.length > 1) {
    const sig = [];
    for (let i = 0; i < l.length; i += 2) sig.push(i + 1 < l.length ? l[i].union(l[i + 1]) : l[i]);
    l = sig;
  }
  return l[0];
}
