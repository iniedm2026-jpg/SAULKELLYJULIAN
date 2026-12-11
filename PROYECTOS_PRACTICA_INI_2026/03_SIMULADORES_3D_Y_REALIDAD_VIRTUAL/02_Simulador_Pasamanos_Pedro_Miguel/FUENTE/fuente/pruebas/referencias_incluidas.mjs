// Comprobación compartida (regresión y APK): todas las fotos y videos de la galería «Referencias» y los cuadros de la
// galería de servicio salen del propio HTML (URL interna blob:) y el navegador los abre: los videos con su duración y
// tamaño de imagen, las fotos con su tamaño. Devuelve { total, ok, videos, fotos, cuadros, fallos }.
export async function referenciasIncluidas(b) {
  return JSON.parse(await b.eval(`(async () => {
    const lista = (window.__visitMedia || []).map(m => m.file);
    const cuadros = ((window.__sim && __sim.facility && __sim.facility.frames) || []).map(f => f.photo);
    const r = { total: lista.length, ok: 0, videos: 0, fotos: 0, cuadros: 0, fallos: [] };
    const abrir = (ruta) => new Promise(res => {
      const u = window.__visitAsset(ruta);
      if (!/^blob:/.test(u)) return res('fuera del HTML');
      const video = /\\.(mp4|webm|mov|m4v)$/i.test(ruta);
      const el = video ? document.createElement('video') : new Image();
      const t = setTimeout(() => res('sin respuesta'), 20000);
      const fin = v => { clearTimeout(t); res(v); };
      if (video) { el.muted = true; el.preload = 'metadata'; el.onloadedmetadata = () => fin(el.duration > 0 && el.videoWidth > 0 ? 'video' : 'vacío'); }
      else el.onload = () => fin(el.naturalWidth > 0 ? 'foto' : 'vacía');
      el.onerror = () => fin('no se abre');
      el.src = u;
    });
    for (const f of lista) { const v = await abrir(f); if (v === 'video') { r.ok++; r.videos++; } else if (v === 'foto') { r.ok++; r.fotos++; } else r.fallos.push(f + ' (' + v + ')'); }
    for (const f of cuadros) { const v = await abrir(f); if (v === 'foto') r.cuadros++; else r.fallos.push(f + ' (' + v + ')'); }
    r.totalCuadros = cuadros.length;
    return JSON.stringify(r);
  })()`));
}
