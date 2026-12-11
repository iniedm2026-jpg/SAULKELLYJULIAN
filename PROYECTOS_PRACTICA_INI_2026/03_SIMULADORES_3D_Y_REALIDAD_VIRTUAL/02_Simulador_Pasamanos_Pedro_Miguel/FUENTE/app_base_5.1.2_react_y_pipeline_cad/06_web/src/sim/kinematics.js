// kinematics.js - port exacto del solver analitico de 04_blender/kinematics.py.
// Plano de movimiento: u = Z (Inventor), v = Y (vertical), cm. Todos los ejes de giro son paralelos a X.
// Web (glTF): coordenadas de Inventor en metros -> punto (u, v) = (z*100, y*100).

const sub = (a, b) => [a[0] - b[0], a[1] - b[1]]
const add = (a, b) => [a[0] + b[0], a[1] + b[1]]
const len = (a) => Math.hypot(a[0], a[1])
const ang = (v) => Math.atan2(v[1], v[0])
const wrap = (a) => {
  while (a > Math.PI) a -= 2 * Math.PI
  while (a < -Math.PI) a += 2 * Math.PI
  return a
}
const rot = (p, c, a) => {
  const x = p[0] - c[0]
  const y = p[1] - c[1]
  const cs = Math.cos(a)
  const sn = Math.sin(a)
  return [c[0] + cs * x - sn * y, c[1] + sn * x + cs * y]
}

export function circleIntersections(c0, r0, c1, r1) {
  const dx = c1[0] - c0[0]
  const dy = c1[1] - c0[1]
  const d = Math.hypot(dx, dy)
  if (d === 0 || d > r0 + r1 + 1e-9 || d < Math.abs(r0 - r1) - 1e-9) return []
  const a = (r0 * r0 - r1 * r1 + d * d) / (2 * d)
  const h = Math.sqrt(Math.max(r0 * r0 - a * a, 0))
  const px = c0[0] + (a * dx) / d
  const py = c0[1] + (a * dy) / d
  return [
    [px - (h * dy) / d, py + (h * dx) / d],
    [px + (h * dy) / d, py - (h * dx) / d],
  ]
}

export class Mechanism {
  constructor(K) {
    const s = K.solver
    this.K = K
    this.O1 = s.O1
    this.O2 = s.O2
    this.A = s.A
    this.B0 = s.B0
    this.P1_0 = s.P1_0
    this.P2_0 = s.P2_0
    this.segments = s.segments
    this.aux = s.aux_arms
    this.cw = s.counterweights || []
    this.telescopes = s.telescopes || []
    this.L_min = s.L_min
    this.L_max = s.L_max
    this.L0 = s.L0
    this.r_B = len(sub(this.B0, this.O1))
    this.r_P2 = len(sub(this.P2_0, this.O2))
    this.link = len(sub(this.P2_0, this.P1_0))
    // v2: la guia pasador-ranura del telescopio gobierna el eje 2 ('telescope'); 'link' = comportamiento v1
    this.sync = s.sync || 'telescope'
    this.m0 = [(this.P1_0[0] + this.P2_0[0]) / 2, (this.P1_0[1] + this.P2_0[1]) / 2]
    this.sim = K.sim
    this._last = null
  }

  // parametro maestro (0 = retraido, 1 = extendido) -> extension del cilindro en su carrera de catalogo
  cylFromMaster(em) {
    const s = this.sim
    const e = Math.max(0, Math.min(1, em))
    return s.cylinder_extension_min + e * (s.cylinder_extension_max - s.cylinder_extension_min)
  }

  length(e) {
    const x = Math.max(0, Math.min(1, e))
    return this.L_min + x * (this.L_max - this.L_min)
  }

  solve(e, prev) {
    const L = this.length(e)
    prev = prev || this._last
    const sols = circleIntersections(this.A, L, this.O1, this.r_B)
    if (!sols.length) return null
    const ref = prev ? prev.B : this.B0
    const B = sols.reduce((m, p) => (len(sub(p, ref)) < len(sub(m, ref)) ? p : m))
    const d1 = wrap(ang(sub(B, this.O1)) - ang(sub(this.B0, this.O1)))
    const P1 = rot(this.P1_0, this.O1, d1)
    let P2
    let d2
    if (this.sync === 'telescope' && this.telescopes.length) {
      d2 = this.d2FromTelescope(d1, prev ? prev.d2 : 0)
      P2 = rot(this.P2_0, this.O2, d2)
    } else {
      const sols2 = circleIntersections(P1, this.link, this.O2, this.r_P2)
      if (!sols2.length) return null
      const ref2 = prev ? prev.P2 : this.P2_0
      P2 = sols2.reduce((m, p) => (len(sub(p, ref2)) < len(sub(m, ref2)) ? p : m))
      d2 = wrap(ang(sub(P2, this.O2)) - ang(sub(this.P2_0, this.O2)))
    }
    const linkResidual = len(sub(P2, P1)) - this.link
    const seg = {}
    for (const [nm, sg] of Object.entries(this.segments)) {
      const [c, dd] = sg.arm === 'O1' ? [this.O1, d1] : [this.O2, d2]
      seg[nm] = sub(rot(sg.pin0, c, dd), sg.pin0)
    }
    const aux = this.aux.map((a) => {
      const t = seg[a.segment]
      const pin = add(a.pin0, t)
      const da = wrap(ang(sub(pin, a.pivot)) - ang(sub(a.pin0, a.pivot)))
      return { angle: da, residual_cm: len(sub(pin, a.pivot)) - len(sub(a.pin0, a.pivot)) }
    })
    const linkAngle = wrap(ang(sub(P2, P1)) - ang(sub(this.P2_0, this.P1_0)))
    // eslabon centrado en el punto medio de sus pasadores: la holgura residual se reparte entre ambos
    const mid = [(P1[0] + P2[0]) / 2, (P1[1] + P2[1]) / 2]
    const linkT = sub(sub(mid, this.P1_0), sub(rot(this.m0, this.P1_0, linkAngle), this.P1_0))
    const cylAngle = wrap(ang(sub(B, this.A)) - ang(sub(this.B0, this.A)))
    const st = { e, L, B, P1, P2, d1, d2, seg, aux, linkAngle, linkT, linkResidual, cylAngle, rodSlide: L - this.L0 }
    st.telescopeDy = {}
    st.telescopeDz = {}
    for (const t of this.telescopes) {
      st.telescopeDy[t.key] = seg[t.sliding_segment][1] - seg[t.fixed_segment][1]
      st.telescopeDz[t.key] = seg[t.sliding_segment][0] - seg[t.fixed_segment][0]
    }
    st.cw = this.cw.map((c) => {
      let a, piv
      if (c.arm === 'O1') [a, piv] = [d1, this.O1]
      else if (c.arm === 'O2') [a, piv] = [d2, this.O2]
      else {
        const angs = aux.filter((_, i) => this.aux[i].id === c.arm).map((x) => x.angle)
        a = angs.reduce((s, x) => s + x, 0) / angs.length
        piv = this.aux.find((d) => d.id === c.arm).pivot
      }
      return { id: c.id, t: sub(rot(c.pin0, piv, a), c.pin0) }
    })
    this._last = st
    return st
  }

  // movimiento rigido plano de un cuerpo: p' = R(ang)(p - c) + c + t
  bodyMotion(st, body) {
    if (body === 'SHAFT1') return { a: st.d1, t: [0, 0] }
    if (body === 'SHAFT2') return { a: st.d2, t: [0, 0] }
    if (body.startsWith('OA')) {
      const angs = st.aux.filter((_, i) => this.aux[i].id === body).map((x) => x.angle)
      return { a: angs.reduce((s, x) => s + x, 0) / angs.length, t: [0, 0] }
    }
    if (body.startsWith('SEG_')) return { a: 0, t: st.seg[body] }
    if (body === 'LINK') return { a: st.linkAngle, t: st.linkT }
    if (body === 'CYL_BODY') return { a: st.cylAngle, t: [0, 0] }
    if (body === 'CYL_ROD') return { a: 0, slide: st.rodSlide }
    if (body.startsWith('CW_')) {
      const c = st.cw.find((x) => x.id === body)
      return { a: 0, t: c ? c.t : [0, 0] }
    }
    return { a: 0, t: [0, 0] }
  }

  // giro del eje 2 tal que cada tramo fijo al telescopio sube lo mismo que el que desliza en su ranura
  d2FromTelescope(d1, guess = 0) {
    const dy = (nm, d) => {
      const sg = this.segments[nm]
      const c = sg.arm === 'O1' ? this.O1 : this.O2
      return rot(sg.pin0, c, d)[1] - sg.pin0[1]
    }
    const pairs = []
    for (const t of this.telescopes) {
      const af = this.segments[t.fixed_segment].arm
      const as = this.segments[t.sliding_segment].arm
      if (af === 'O2' && as === 'O1') pairs.push([t.fixed_segment, dy(t.sliding_segment, d1)])
      else if (af === 'O1' && as === 'O2') pairs.push([t.sliding_segment, dy(t.fixed_segment, d1)])
    }
    if (!pairs.length) return guess
    let d = guess
    for (let it = 0; it < 60; it++) {
      let f = 0
      let df = 0
      for (const [nm, target] of pairs) {
        const v = sub(this.segments[nm].pin0, this.O2)
        const r = len(v)
        const a0 = ang(v)
        f += r * (Math.sin(a0 + d) - Math.sin(a0)) - target
        df += r * Math.cos(a0 + d)
      }
      const step = f / df
      d -= step
      if (Math.abs(step) < 1e-12) break
    }
    return d
  }

  pivotOf(body) {
    const s = this.K.solver
    if (body === 'SHAFT1') return s.O1
    if (body === 'SHAFT2') return s.O2
    if (body === 'LINK') return s.P1_0
    if (body === 'CYL_BODY' || body === 'CYL_ROD') return s.A
    if (body.startsWith('SEG_')) return s.segments[body].pin0
    if (body.startsWith('OA')) return s.aux_arms.find((a) => a.id === body).pivot
    if (body.startsWith('CW_')) return s.counterweights.find((c) => c.id === body).pin0
    return [0, 0]
  }

  // barrido para limites angulares de cada cuerpo en el rango util
  ranges(n = 101) {
    const out = {}
    this._last = null
    const st0 = this.solve(this.cylFromMaster(this.sim.e_model))
    const dirs = [
      [this.sim.e_model, 1],
      [this.sim.e_model, 0],
    ]
    for (const [from, to] of dirs) {
      this._last = st0
      for (let i = 0; i <= n; i++) {
        const em = from + ((to - from) * i) / n
        const st = this.solve(this.cylFromMaster(em))
        if (!st) continue
        const bodies = ['SHAFT1', 'SHAFT2', 'OA1', 'OA2', 'OA3', 'LINK', 'CYL_BODY']
        for (const b of bodies) {
          const a = (this.bodyMotion(st, b).a * 180) / Math.PI
          const r = out[b] || (out[b] = { min: Infinity, max: -Infinity })
          r.min = Math.min(r.min, a)
          r.max = Math.max(r.max, a)
        }
        const r = out.CYL_ROD || (out.CYL_ROD = { min: Infinity, max: -Infinity })
        r.min = Math.min(r.min, st.L)
        r.max = Math.max(r.max, st.L)
      }
    }
    this._last = null
    return out
  }
}

// ángulo absoluto del brazo principal (grados sobre la horizontal) para la interfaz
export function armAngleDeg(mech, st, segName = 'SEG_A_L') {
  const sg = mech.segments[segName]
  const O = sg.arm === 'O1' ? mech.O1 : mech.O2
  const d = sg.arm === 'O1' ? st.d1 : st.d2
  const v = sub(sg.pin0, O)
  let a = ((ang(v) + d) * 180) / Math.PI
  if (sg.arm === 'O2') a = 180 - a
  return a
}
