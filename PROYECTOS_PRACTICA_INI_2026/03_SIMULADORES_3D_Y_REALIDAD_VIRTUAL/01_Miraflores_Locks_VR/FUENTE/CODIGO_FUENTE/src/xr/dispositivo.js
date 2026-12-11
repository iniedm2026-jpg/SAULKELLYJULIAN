// VR · Detección del visor y perfil de rendimiento en XR.
// Quest Browser identifica el visor en el agente de usuario (p. ej. «… Quest 3) … OculusBrowser/…»); si no lo dice, se
// deduce por la GPU (Adreno 740 = XR2 Gen 2: Quest 3 y 3S; Adreno 650 = XR2: Quest 2 y Pro).
import { ES_QUEST } from '../core/settings.js';

export function detectarVisor(renderer) {
  const ua = navigator.userAgent || '';
  let modelo = '';
  if (/Quest 3S/i.test(ua)) modelo = 'Quest 3S';
  else if (/Quest 3/i.test(ua)) modelo = 'Quest 3';
  else if (/Quest Pro/i.test(ua)) modelo = 'Quest Pro';
  else if (/Quest 2/i.test(ua)) modelo = 'Quest 2';
  else if (/Quest/i.test(ua)) modelo = 'Quest';
  let gpu = '';
  try {
    const gl = renderer.getContext(), ext = gl.getExtension('WEBGL_debug_renderer_info');
    gpu = String(ext ? gl.getParameter(ext.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER));
  } catch { /* sin información de la GPU */ }
  if (!modelo || modelo === 'Quest') {
    if (/Adreno[^0-9]*(7[3-9]\d|8\d\d)/i.test(gpu)) modelo = 'Quest 3 / 3S';
    else if (/Adreno[^0-9]*6[5-9]\d/i.test(gpu)) modelo = 'Quest 2 / Pro';
  }
  const gama = /Quest 3|Adreno[^0-9]*(7[3-9]\d|8\d\d)/i.test(modelo + ' ' + gpu) ? 'alta' : (ES_QUEST || /Quest/i.test(modelo)) ? 'media' : 'pc';
  return { quest: ES_QUEST || !!modelo, modelo: modelo || (ES_QUEST ? 'Quest' : 'PC'), gpu, gama };
}

// Parámetros de la sesión XR según el visor y la preferencia de calidad (auto | alta | media | baja).
//  escala: framebufferScaleFactor (1 = resolución recomendada por el visor); foveacion: 0…1 (renderizado foveado fijo);
//  hz: frecuencia pedida; sombras: sombra del sol; lejos: plano lejano (m).
export function perfilXR(visor, pref = 'auto') {
  const nivel = pref !== 'auto' ? pref : visor.gama === 'alta' ? 'alta' : visor.gama === 'pc' ? 'alta' : 'media';
  return ({
    alta: { nivel, escala: 1.0, foveacion: 0.5, hz: 72, sombras: true, sombraTam: 1024, lejos: 12000 },
    media: { nivel, escala: 0.9, foveacion: 0.8, hz: 72, sombras: false, sombraTam: 1024, lejos: 9000 },
    baja: { nivel, escala: 0.75, foveacion: 1.0, hz: 72, sombras: false, sombraTam: 512, lejos: 6000 },
  })[nivel];
}
