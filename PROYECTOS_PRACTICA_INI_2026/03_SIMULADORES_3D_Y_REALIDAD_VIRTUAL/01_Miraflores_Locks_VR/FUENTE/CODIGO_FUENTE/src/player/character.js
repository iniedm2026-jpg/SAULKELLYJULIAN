// Personaje en tercera persona: operario con casco blanco y chaleco reflectivo, animación procedural de marcha.
import * as THREE from 'three';

export class Character {
  constructor() {
    const g = new THREE.Group(); g.name = 'personaje';
    const skin = new THREE.MeshStandardMaterial({ color: 0x9c6b4f, roughness: 0.7 });
    const shirt = new THREE.MeshStandardMaterial({ color: 0x2f4a6b, roughness: 0.85 });
    const vest = new THREE.MeshStandardMaterial({ color: 0xf0a020, roughness: 0.6, emissive: 0x302000, emissiveIntensity: 0.2 });
    const reflect = new THREE.MeshStandardMaterial({ color: 0xd8dcdc, roughness: 0.3, metalness: 0.6 });
    const pants = new THREE.MeshStandardMaterial({ color: 0x2a2d33, roughness: 0.9 });
    const boots = new THREE.MeshStandardMaterial({ color: 0x3a2a1c, roughness: 0.8 });
    const helmet = new THREE.MeshStandardMaterial({ color: 0xf2f2f0, roughness: 0.35 });
    const cap = (r, h, m) => { const me = new THREE.Mesh(new THREE.CapsuleGeometry(r, h, 4, 10), m); me.castShadow = true; return me; };
    this.hips = new THREE.Group(); this.hips.position.y = 0.95; g.add(this.hips);
    const torso = cap(0.19, 0.42, shirt); torso.position.y = 0.33; this.hips.add(torso);
    const v = cap(0.205, 0.34, vest); v.position.y = 0.36; v.scale.set(1.02, 1, 0.92); this.hips.add(v);
    for (const y of [0.22, 0.42]) { const b = new THREE.Mesh(new THREE.TorusGeometry(0.205, 0.018, 6, 20), reflect); b.rotation.x = Math.PI / 2; b.position.y = y; b.scale.z = 0.9; this.hips.add(b); }
    const neck = cap(0.06, 0.06, skin); neck.position.y = 0.66; this.hips.add(neck);
    this.head = new THREE.Mesh(new THREE.SphereGeometry(0.115, 16, 12), skin); this.head.position.y = 0.8; this.head.castShadow = true; this.hips.add(this.head);
    const hel = new THREE.Mesh(new THREE.SphereGeometry(0.135, 16, 8, 0, Math.PI * 2, 0, Math.PI / 2), helmet); hel.position.y = 0.83; hel.castShadow = true; this.hips.add(hel);
    const brim = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.16, 0.012, 20), helmet); brim.position.set(0, 0.83, 0.02); this.hips.add(brim);
    const limb = (len, r, m) => { const p = new THREE.Group(); const me = cap(r, len - 2 * r, m); me.position.y = -len / 2; p.add(me); return p; };
    this.legs = []; this.arms = [];
    for (const s of [-1, 1]) {
      const up = limb(0.46, 0.075, pants); up.position.set(s * 0.1, 0, 0); this.hips.add(up);
      const lo = limb(0.46, 0.065, pants); lo.position.y = -0.46; up.add(lo);
      const foot = new THREE.Mesh(new THREE.BoxGeometry(0.11, 0.08, 0.26), boots); foot.position.set(0, -0.47, 0.05); foot.castShadow = true; lo.add(foot);
      this.legs.push({ up, lo });
      const ua = limb(0.3, 0.06, shirt); ua.position.set(s * 0.25, 0.58, 0); this.hips.add(ua);
      const la = limb(0.3, 0.05, skin); la.position.y = -0.3; ua.add(la);
      ua.rotation.z = s * 0.08;
      this.arms.push({ ua, la, s });
    }
    this.group = g; this.phase = 0; this.blend = 0;
  }
  // speed: m/s horizontal; air: en el aire; fly: volando
  animate(dt, speed, air, fly) {
    const target = Math.min(1, speed / 2.0);
    this.blend += (target - this.blend) * Math.min(1, dt * 8);
    const run = Math.min(1, Math.max(0, (speed - 2.5) / 3));
    this.phase += dt * (speed > 0.05 ? (5.5 + run * 3.5) * Math.min(1.4, 0.6 + speed / 3) : 1.2);
    const amp = (0.45 + run * 0.35) * this.blend;
    const s = Math.sin(this.phase);
    this.legs.forEach((l, i) => {
      const k = i === 0 ? s : -s;
      l.up.rotation.x = air ? -0.5 + i * 0.3 : fly ? 0.15 : k * amp;
      l.lo.rotation.x = air ? 0.9 : fly ? 0.3 : Math.max(0, -Math.cos(this.phase + (i ? Math.PI : 0))) * amp * 1.3;
    });
    this.arms.forEach((a, i) => {
      const k = i === 0 ? -s : s;
      a.ua.rotation.x = fly ? -0.2 : air ? -0.9 : k * amp * 0.8;
      a.la.rotation.x = -0.25 - run * 0.8 * this.blend;
      a.ua.rotation.z = a.s * (fly ? 0.5 : 0.08);
    });
    this.hips.position.y = 0.95 + (fly ? 0 : Math.abs(Math.cos(this.phase)) * 0.04 * this.blend) + Math.sin(this.phase * 0.5) * 0.004;
    this.hips.rotation.x = fly ? 0.35 : run * 0.12 * this.blend;
  }
}
