// Entrada: teclado (acciones personalizables), ratón con bloqueo de puntero, rueda y clics.
import { settings } from './settings.js';

export class Input {
  constructor(dom) {
    this.dom = dom;
    this.keys = new Set(); this.edges = new Set();
    this.dx = 0; this.dy = 0; this.wheel = 0;
    this.buttons = 0; this.locked = false;
    this.captureNext = null;           // reasignación de teclas
    this.enabled = true;
    this.clicks = [];
    addEventListener('keydown', e => {
      if (this.captureNext) { e.preventDefault(); const f = this.captureNext; this.captureNext = null; f(e.code); return; }
      if (e.target && (e.target.tagName === 'INPUT' || e.target.tagName === 'SELECT')) return;
      if (['Space', 'Tab'].includes(e.code) || e.code.startsWith('Arrow')) e.preventDefault();
      if (!this.keys.has(e.code)) this.edges.add(e.code);
      this.keys.add(e.code);
    });
    addEventListener('keyup', e => { this.keys.delete(e.code); });
    addEventListener('blur', () => { this.keys.clear(); this.buttons = 0; });
    document.addEventListener('pointerlockchange', () => { this.locked = document.pointerLockElement === this.dom; this.onLockChange?.(this.locked); });
    dom.addEventListener('mousemove', e => { if (this.locked || this.buttons) { this.dx += e.movementX; this.dy += e.movementY; } this.mx = e.clientX; this.my = e.clientY; });
    dom.addEventListener('mousedown', e => { this.buttons |= (1 << e.button); this.downAt = [e.clientX, e.clientY, performance.now()]; });
    addEventListener('mouseup', e => {
      this.buttons &= ~(1 << e.button);
      if (this.downAt && e.button === 0) { const [x, y, t] = this.downAt; if (Math.hypot(e.clientX - x, e.clientY - y) < 5 && performance.now() - t < 400) this.clicks.push([e.clientX, e.clientY]); }
    });
    dom.addEventListener('wheel', e => { this.wheel += Math.sign(e.deltaY) * Math.min(3, Math.abs(e.deltaY) / 100 + 0.5); e.preventDefault(); }, { passive: false });
    dom.addEventListener('contextmenu', e => e.preventDefault());
  }
  code(action) { return settings.keys[action]; }
  down(action) { const c = settings.keys[action]; if (!c) return false; if (this.keys.has(c)) return true; if (c === 'ShiftLeft' && this.keys.has('ShiftRight')) return true; if (c === 'ControlLeft' && this.keys.has('ControlRight')) return true; return false; }
  pressed(action) { const c = settings.keys[action]; return !!c && this.edges.has(c); }
  mouse() { const r = [this.dx, this.dy]; this.dx = 0; this.dy = 0; return r; }
  takeWheel() { const w = this.wheel; this.wheel = 0; return w; }
  takeClicks() { const c = this.clicks; this.clicks = []; return c; }
  endFrame() { this.edges.clear(); }
  lock() { try { const p = this.dom.requestPointerLock({ unadjustedMovement: false }); if (p && p.catch) p.catch(() => { }); } catch { } }
  unlock() { if (document.pointerLockElement) document.exitPointerLock(); }
}
