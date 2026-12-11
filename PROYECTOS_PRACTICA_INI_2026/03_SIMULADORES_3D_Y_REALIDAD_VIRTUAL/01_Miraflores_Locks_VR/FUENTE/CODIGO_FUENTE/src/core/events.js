// Bus de eventos mínimo para desacoplar módulos (simulación, interfaz, cámara, audio).
const map = new Map();

export const events = {
  on(name, fn) { if (!map.has(name)) map.set(name, new Set()); map.get(name).add(fn); return () => map.get(name)?.delete(fn); },
  emit(name, data) { map.get(name)?.forEach(fn => { try { fn(data); } catch (e) { console.error('[evento ' + name + ']', e); } }); },
};
