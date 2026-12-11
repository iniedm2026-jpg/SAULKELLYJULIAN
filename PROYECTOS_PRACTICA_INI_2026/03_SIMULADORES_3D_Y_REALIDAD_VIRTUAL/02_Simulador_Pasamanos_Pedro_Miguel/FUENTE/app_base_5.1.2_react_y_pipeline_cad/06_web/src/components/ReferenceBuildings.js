import * as THREE from 'three'

// Reference: 20261006_110435.jpg and 20261006_121856.mp4.
// Local ground is y=0, the facade faces +Z. Approximate footprint 19 x 12 m,
// height 13 m. The exterior is decorative and is not an interior route.
export function createModernVisitorBuilding() {
  const root = new THREE.Group()
  root.name = 'Centro_de_visitantes_Miraflores'
  root.userData.noCollide = true
  const material = (color, metalness = 0, roughness = .8) =>
    new THREE.MeshStandardMaterial({ color, metalness, roughness })
  const m = {
    beige: material('#c4b58e'), plaster: material('#d8d9d3'),
    dark: material('#30383c', .52, .52), metal: material('#a5adab', .7, .38),
    glass: material('#527281', .42, .21), shade: material('#354049', .12, .85),
    roof: material('#7b858a', .55, .48), concrete: material('#b9b9b0'),
    fence: material('#53796f', .08, .9)
  }
  const geometries = new Map()
  function box(p, s, mat) {
    const key = s.join(',')
    if (!geometries.has(key)) geometries.set(key, new THREE.BoxGeometry(...s))
    const obj = new THREE.Mesh(geometries.get(key), mat)
    obj.position.fromArray(p)
    obj.castShadow = true
    obj.receiveShadow = true
    obj.userData.noCollide = true
    root.add(obj)
    return obj
  }
  function bar(a, b, radius = .02, mat = m.metal) {
    const from = new THREE.Vector3(...a), to = new THREE.Vector3(...b)
    const v = to.clone().sub(from)
    const obj = new THREE.Mesh(new THREE.CylinderGeometry(radius, radius, v.length(), 8), mat)
    obj.position.copy(from.add(to).multiplyScalar(.5))
    obj.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), v.normalize())
    obj.castShadow = true
    obj.userData.noCollide = true
    root.add(obj)
    return obj
  }
  function railing(a, b, height = .94) {
    const v = new THREE.Vector3(...b).sub(new THREE.Vector3(...a))
    const count = Math.max(1, Math.ceil(v.length() / 1.05))
    for (const h of [.32, .61, height])
      bar([a[0], a[1] + h, a[2]], [b[0], b[1] + h, b[2]], .018)
    for (let i = 0; i <= count; i++) {
      const p = new THREE.Vector3(...a).addScaledVector(v, i / count)
      bar(p.toArray(), [p.x, p.y + height, p.z], .025)
    }
  }

  // Solid volumes behind the facade give depth to the recessed balconies.
  box([0, .14, -.1], [17.3, .28, 11.3], m.concrete)
  box([-3.7, 6.05, -.6], [9.2, 12.1, 10.1], m.beige)
  box([4.15, 6.05, -1.65], [6.5, 12.1, 7.9], m.plaster)
  box([0, 6, -5.63], [17, 12, .25], m.plaster)

  // Tall arched window on the beige volume, divided into blue-gray glazing.
  const wx = -3.7, wz = 4.48, bottom = 1.1, radius = 2.03, straight = 6.3
  const arch = new THREE.Shape()
  arch.moveTo(-radius, 0)
  arch.lineTo(radius, 0)
  arch.lineTo(radius, straight)
  arch.absarc(0, straight, radius, 0, Math.PI, false)
  arch.lineTo(-radius, 0)
  const window = new THREE.Mesh(new THREE.ShapeGeometry(arch, 30), m.glass)
  window.position.set(wx, bottom, wz + .012)
  window.userData.noCollide = true
  root.add(window)
  for (const dx of [-radius - .06, radius + .06])
    box([wx + dx, bottom + straight / 2, wz + .04], [.13, straight + .17, .13], m.beige)
  box([wx, bottom, wz + .04], [radius * 2 + .24, .12, .13], m.beige)
  const arcPath = new THREE.CatmullRomCurve3(Array.from({ length: 41 }, (_, i) => {
    const angle = Math.PI * i / 40
    return new THREE.Vector3(wx + Math.cos(angle) * (radius + .055), bottom + straight + Math.sin(angle) * (radius + .055), wz + .05)
  }))
  const trim = new THREE.Mesh(new THREE.TubeGeometry(arcPath, 40, .078, 6, false), m.beige)
  trim.userData.noCollide = true
  root.add(trim)
  box([wx, bottom + (straight + radius) / 2, wz + .05], [.11, straight + radius, .095], m.beige)
  for (let y = 1.3; y <= straight + .03; y += 1.25)
    box([wx, bottom + y, wz + .06], [radius * 2, .105, .09], m.beige)
  // Thin masonry courses around the window rather than a featureless slab.
  for (let y = .65; y < 11.8; y += .64) {
    for (const side of [-1, 1])
      box([wx + side * 3.37, y, wz + .025], [2.1, .012, .012], m.concrete)
  }
  for (const x of [-7.78, .58])
    box([x, 6.07, 4.58], [.23, 12.1, .22], m.beige)

  // Horizontal public terraces on the right, open and shaded behind guardrails.
  for (let level = 0; level < 4; level++) {
    const y = 1.4 + level * 2.66
    box([4.22, y + .03, 3.89], [6.56, .19, 3.7], m.concrete)
    box([4.22, y - .04, 5.73], [6.56, .4, .2], m.plaster)
    box([4.22, y + 1.33, 2.22], [6.25, 2.4, .09], m.shade)
    for (let pane = 0; pane < 4; pane++)
      box([1.72 + pane * 1.61, y + 1.34, 2.28], [1.5, 1.96, .035], m.glass)
    railing([.97, y + .17, 5.7], [7.5, y + .17, 5.7])
    railing([7.5, y + .17, 2.36], [7.5, y + .17, 5.7])
    for (const x of [1.12, 7.36])
      box([x, y + 1.29, 5.23], [.12, 2.55, .13], m.dark)
  }
  for (const x of [-7.65, -.12])
    box([x, .92, 4.63], [1.1, 1.6, .045], m.shade)
  // Ground entry and a restrained blue/green screened service edge.
  box([-3.74, .92, 4.53], [2.09, 1.82, .06], m.shade)
  box([-3.74, 2.18, 5.2], [3.3, .14, 1.7], m.dark)
  for (const x of [-5.18, -2.3]) box([x, 1.13, 5.93], [.07, 2.22, .07], m.dark)
  box([-1.25, .72, 6], [10.6, 1.32, .055], m.fence)

  // External zigzag metal stair on the right-hand side of the terraces.
  const stairX = 8.33, startY = 1.57, rise = 2.66, z0 = -3.65, z1 = 3.35
  for (let flight = 0; flight < 4; flight++) {
    const y = startY + flight * rise
    const a = flight % 2 ? z1 : z0, b = flight % 2 ? z0 : z1
    const steps = 14
    for (let i = 0; i < steps; i++) {
      const z = a + (b - a) * (i + .5) / steps
      box([stairX, y + rise * (i + 1) / steps, z], [1.29, .065, .52], m.dark)
    }
    for (const dx of [-.67, .67]) {
      bar([stairX + dx, y, a], [stairX + dx, y + rise, b], .065, m.dark)
      bar([stairX + dx, y + .9, a], [stairX + dx, y + rise + .9, b], .025, m.metal)
      for (let i = 0; i <= 7; i++) {
        const z = a + (b - a) * i / 7, yy = y + rise * i / 7
        bar([stairX + dx, yy, z], [stairX + dx, yy + .9, z], .022)
      }
    }
    box([stairX, y + rise, b], [1.48, .12, 1.43], m.dark)
    railing([stairX - .72, y + rise, b + (b > 0 ? .69 : -.69)], [stairX + .72, y + rise, b + (b > 0 ? .69 : -.69)])
  }
  for (const z of [z0 - .57, z1 + .57])
    for (const x of [7.63, 9.03]) box([x, 6.15, z], [.13, 12.3, .13], m.dark)

  // Broad flat roof canopy, silver fascia and dark support steel.
  box([0, 12.36, -.05], [18.4, .26, 11.8], m.dark)
  box([0, 12.59, 0], [18.6, .28, 12], m.roof)
  box([0, 12.85, 5.99], [18.6, .55, .12], m.plaster)
  for (const x of [-9.22, 9.22]) box([x, 12.85, -.01], [.12, .55, 12], m.plaster)
  for (const x of [-7.4, -.1, 7.36])
    bar([x, 11.04, 4.42], [x, 12.34, 5.45], .066, m.dark)
  railing([-8.6, 11.99, 4.45], [7.4, 11.99, 4.45])

  root.traverse(obj => { if (obj.isMesh) obj.userData.noCollide = true })
  return root
}
