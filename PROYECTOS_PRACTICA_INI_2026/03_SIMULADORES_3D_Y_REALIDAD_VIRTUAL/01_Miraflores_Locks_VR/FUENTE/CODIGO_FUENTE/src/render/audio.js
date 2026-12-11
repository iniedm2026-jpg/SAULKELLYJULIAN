// V4.3 · Mezclador de sonido por eventos con audio 3D (Web Audio). TODO el sonido es síntesis procedimental original
// generada en tiempo real por este código: no hay grabaciones de terceros ni audio extraído de videos (ver
// Documentacion/audio_licenses.csv). Son RECREACIONES SONORAS, no grabaciones auténticas de Miraflores ni de Cocolí.
//
// - Se eliminó el canto de pájaro que se repetía cada 1,5-6,5 s desde el inicio (V1-V4.2: método bird() del bucle de
//   ambiente). No hay ningún otro emisor de aves.
// - Cada fuente es un emisor posicional (PannerNode HRTF, atenuación inversa con la distancia) que sólo suena cuando su
//   evento ocurre: locomotoras en movimiento, maquinaria hidráulica de las compuertas mientras se mueven (y golpe de
//   cierre al encajar), agua turbulenta durante las nivelaciones, motores de buques y remolcadores en movimiento, bocinas
//   al iniciar la aproximación o la salida, murmullo de visitantes cerca de ellos. Presupuesto de voces: sólo los
//   emisores más cercanos de cada tipo.
// - Ambiente: viento según la altura y chapoteo suave cerca del agua (sin cascada permanente).
// - Volumen independiente por categoría + general; limitador final (sin saturación); ruido con buffers de longitudes
//   distintas y modulación lenta aleatoria (sin bucles cortos reconocibles).
import { settings, save } from '../core/settings.js';
import { events } from '../core/events.js';
import { LANES, GATE_SETS } from '../core/config.js';
// v1.6 · sonidos ORIGINALES sintetizados fuera de línea (SONIDOS/sintetizar_sonidos.py), incrustados como WAV
import W_PC1 from '../../recursos/v16/sonidos/paso_concreto_1.wav'; import W_PC2 from '../../recursos/v16/sonidos/paso_concreto_2.wav';
import W_PC3 from '../../recursos/v16/sonidos/paso_concreto_3.wav'; import W_PC4 from '../../recursos/v16/sonidos/paso_concreto_4.wav';
import W_PM1 from '../../recursos/v16/sonidos/paso_metal_1.wav'; import W_PM2 from '../../recursos/v16/sonidos/paso_metal_2.wav';
import W_PM3 from '../../recursos/v16/sonidos/paso_metal_3.wav'; import W_PM4 from '../../recursos/v16/sonidos/paso_metal_4.wav';
import W_PA from '../../recursos/v16/sonidos/puerta_abrir.wav'; import W_PCE from '../../recursos/v16/sonidos/puerta_cerrar.wav';
import W_VENT from '../../recursos/v16/sonidos/ventilacion_bucle.wav';
import W_I1 from '../../recursos/v16/sonidos/industrial_lejano_1.wav'; import W_I2 from '../../recursos/v16/sonidos/industrial_lejano_2.wav'; import W_I3 from '../../recursos/v16/sonidos/industrial_lejano_3.wav';
const WAVS = { paso_concreto_1: W_PC1, paso_concreto_2: W_PC2, paso_concreto_3: W_PC3, paso_concreto_4: W_PC4, paso_metal_1: W_PM1, paso_metal_2: W_PM2, paso_metal_3: W_PM3, paso_metal_4: W_PM4,
  puerta_abrir: W_PA, puerta_cerrar: W_PCE, ventilacion_bucle: W_VENT, industrial_lejano_1: W_I1, industrial_lejano_2: W_I2, industrial_lejano_3: W_I3 };

// V5.0 · Cuatro categorías con volumen independiente (requisito del paquete): ambiente, efectos, voces y música.
// Los subcanales internos (maquinaria, agua, buques, vehículos, aves) siguen existiendo para las mediciones automáticas.
export const AUDIO_CATS = [['ambiente', 'Ambiente (viento, agua y aves)'], ['efectos', 'Efectos (máquinas, buques y vehículos)'], ['voces', 'Voces (visitantes)'], ['musica', 'Música']];
const SUBS = { maquinaria: 'efectos', agua: 'efectos', buques: 'efectos', vehiculos: 'efectos', aves: 'ambiente' };
const ZSET = { U: -336, I: -197, M: 0, L: 348 };

export class Ambience {
  constructor() { this.ctx = null; this.voices = {}; this.t = 0; this.stats = { bocinas: 0, golpes: 0, activas: {} }; }
  start() {
    if (this.ctx) { this.ctx.resume?.(); return; }
    try { this.ctx = new (window.AudioContext || window.webkitAudioContext)(); } catch { return; }
    const ctx = this.ctx;
    if (!settings.vol) settings.vol = {};
    for (const [k] of AUDIO_CATS) if (settings.vol[k] === undefined) settings.vol[k] = k === 'musica' ? 0.7 : 1;
    save();
    this.limiter = ctx.createDynamicsCompressor(); this.limiter.threshold.value = -10; this.limiter.knee.value = 8; this.limiter.ratio.value = 12; this.limiter.attack.value = 0.004; this.limiter.release.value = 0.25;
    this.master = ctx.createGain(); this.master.connect(this.limiter); this.limiter.connect(ctx.destination);
    this.cat = {}; for (const [k] of AUDIO_CATS) { const g = ctx.createGain(); g.connect(this.master); this.cat[k] = g; }
    for (const [k, parent] of Object.entries(SUBS)) { const g = ctx.createGain(); g.connect(this.cat[parent]); this.cat[k] = g; }
    this.ui = ctx.createGain(); this.ui.connect(this.master);
    // v1.6 · bus del MUNDO (ambiente, efectos y voces existentes): se atenúa y se apaga en agudos dentro de la escena de
    // exploración; bus INTERIOR (puertas, pasos, ventilación) con reverberación de sala sintética
    this.worldLP = ctx.createBiquadFilter(); this.worldLP.type = 'lowpass'; this.worldLP.frequency.value = 20000; this.worldG = ctx.createGain(); this.worldLP.connect(this.worldG); this.worldG.connect(this.master);
    for (const k of ['ambiente', 'efectos', 'voces']) { this.cat[k].disconnect(); this.cat[k].connect(this.worldLP); }
    this.intEf = ctx.createGain(); this.intAmb = ctx.createGain(); this.intDry = ctx.createGain(); this.intEf.connect(this.intDry); this.intAmb.connect(this.intDry); this.intDry.connect(this.master);
    this.verb = ctx.createConvolver(); this.verb.buffer = this.impulse(1.7, 2.6); this.verbIn = ctx.createGain(); this.verbIn.gain.value = 0.0; this.verbOut = ctx.createGain(); this.verbOut.gain.value = 0.55;
    this.verbIn.connect(this.verb); this.verb.connect(this.verbOut); this.verbOut.connect(this.master);
    this.interiorK = 0; this.sfx = {}; this.loadSfx();
    this.setVolume();
    // buffers de ruido de distintas longitudes (primos en décimas de segundo): rosa/marrón para agua y viento
    this.noise = [7.3, 8.9, 10.7, 12.1].map(sec => { const b = ctx.createBuffer(1, Math.floor(ctx.sampleRate * sec), ctx.sampleRate), d = b.getChannelData(0); let p = 0; for (let i = 0; i < d.length; i++) { const w = Math.random() * 2 - 1; p = 0.985 * p + 0.015 * w; d[i] = p * 5 + w * 0.12; } return b; });
    // ambiente global (sin posición): viento y chapoteo
    this.wind = this.bed('ambiente', 'lowpass', 380, 0.10, 0);
    this.lap = this.bed('ambiente', 'bandpass', 620, 0.0, 1);
    // emisores posicionales (con presupuesto de voces)
    this.pool = {
      loco: [0, 1, 2].map(i => this.locoVoice(i)),
      gate: [0, 1].map(() => this.gateVoice()),
      flow: [0, 1].map(i => this.flowVoice(i)),
      ship: [0, 1].map(i => this.engineVoice('buques', 42 + i * 7, 0.9)),
      tug: [this.engineVoice('buques', 78, 0.6)],
      car: [0, 1, 2].map(i => this.engineVoice('vehiculos', 52 + i * 9, 0.32)),            // V5.0: vehículos cercanos
      crowd: [this.crowdVoice()],
    };
    this.music = this.musicVoice(); this.nextAve = 15 + Math.random() * 25; this.lastAve = -1; this.stats.aves = 0; this.stats.avesT = [];
    events.on('ops:gateDone', e => this.gateClunk(e));
    events.on('sim:stage', e => { if (/Aproximación|Saliendo/.test(e.label) && Math.random() < 0.7) this.pendingHorn = e; });
    events.on('cocoli:stage', e => { if (/Aproximación|Saliendo/.test(e.label) && Math.random() < 0.6) this.pendingHorn = { cocoli: true }; });
  }
  // medidor RMS de una categoría (para las pruebas automáticas de atenuación y de saturación)
  rms(cat) {
    if (!this.ctx) return 0;
    this.an = this.an || {};
    if (!this.an[cat]) { const a = this.ctx.createAnalyser(); a.fftSize = 2048; (cat === 'master' ? this.limiter : this.cat[cat]).connect(a); this.an[cat] = { a, buf: new Float32Array(2048) }; }
    const { a, buf } = this.an[cat]; a.getFloatTimeDomainData(buf); let s = 0, pk = 0; for (const v of buf) { s += v * v; pk = Math.max(pk, Math.abs(v)); } return { rms: Math.sqrt(s / buf.length), pico: pk };
  }
  setVolume() {
    if (!this.master) return;
    this.master.gain.value = settings.muted ? 0 : settings.volume * 0.9;
    const v = settings.vol || {}; for (const [k] of AUDIO_CATS) this.cat[k].gain.value = v[k] ?? 1;
    if (this.intEf) { this.intEf.gain.value = v.efectos ?? 1; this.intAmb.gain.value = v.ambiente ?? 1; }
  }
  // ---------- v1.6 · efectos de las puertas, pasos, ventilación y sonidos industriales lejanos (WAV propios)
  impulse(sec, decay) {
    const c = this.ctx, n = Math.floor(c.sampleRate * sec), b = c.createBuffer(2, n, c.sampleRate);
    for (let ch = 0; ch < 2; ch++) { const d = b.getChannelData(ch); let lp = 0; for (let i = 0; i < n; i++) { const w = Math.random() * 2 - 1; lp = lp * 0.6 + w * 0.4; d[i] = lp * Math.pow(1 - i / n, decay) * (i < 90 ? i / 90 : 1); } }
    return b;
  }
  async loadSfx() {
    for (const [k, u8] of Object.entries(WAVS)) {
      try { this.sfx[k] = await this.ctx.decodeAudioData(u8.buffer.slice(u8.byteOffset, u8.byteOffset + u8.byteLength)); } catch (e) { console.warn('sonido', k, e); }
    }
    this.stats.sfx = Object.keys(this.sfx).length;
  }
  // efecto posicional; interior=true lo envía al bus interior (con reverberación), si no al de efectos del mundo
  sfxAt(name, x, y, z, interior = false, gain = 1, ref = 4) {
    if (!this.ctx || this.ctx.state !== 'running' || !this.sfx[name]) return;
    const c = this.ctx, s = c.createBufferSource(); s.buffer = this.sfx[name]; s.playbackRate.value = 0.96 + Math.random() * 0.08;
    const g = c.createGain(); g.gain.value = gain; const p = this.panner(); p.refDistance = ref; p.rolloffFactor = 1.4; this.setPos(p, x, y, z);
    s.connect(g); g.connect(p); p.connect(interior ? this.intEf : this.cat.maquinaria);
    if (interior || this.interiorK > 0 || this.cerradoK > 0.05) { const sv = c.createGain(); sv.gain.value = 0.45; p.connect(sv); sv.connect(this.verbIn); }
    s.start(); s.onended = () => { try { p.disconnect(); } catch { } };
    this.stats.sfxN = (this.stats.sfxN || 0) + 1; this.stats.ultimo = name;
  }
  // paso del jugador: superficie 'concreto' o 'metal'; recinto cerrado (con reverberación) o no
  paso(surface, x, y, z, run, cerrado) {
    if (!this.ctx || this.ctx.state !== 'running') return;
    const k = 1 + Math.floor(Math.random() * 4), name = 'paso_' + surface + '_' + k;
    this.sfxAt(name, x, y - 1.5, z, cerrado, run ? 0.75 : 0.5, 2.5);
    this.stats.pasos = (this.stats.pasos || 0) + 1; this.stats.ultimoPaso = surface;
  }
  // entrar o salir de la escena de exploración: mundo atenuado y amortiguado, ventilación y reverberación interiores
  setInterior(on) {
    if (!this.ctx) return;
    const c = this.ctx, t = c.currentTime; this.interiorK = on ? 1 : 0;
    this.worldG.gain.setTargetAtTime(on ? 0.06 : 1, t, 0.4); this.worldLP.frequency.setTargetAtTime(on ? 500 : 20000, t, 0.4);
    this.verbIn.gain.setTargetAtTime(on ? 1 : 0, t, 0.3);
    if (on && !this.vent && this.sfx.ventilacion_bucle) {
      const s = c.createBufferSource(); s.buffer = this.sfx.ventilacion_bucle; s.loop = true; const g = c.createGain(); g.gain.value = 0;
      s.connect(g); g.connect(this.intAmb); const sv = c.createGain(); sv.gain.value = 0.15; g.connect(sv); sv.connect(this.verbIn); s.start(); this.vent = { s, g };
    }
    if (this.vent) this.vent.g.gain.setTargetAtTime(on ? 0.12 : 0, t, 0.6);
    this.nextIndustrial = this.t + 6 + Math.random() * 8;
  }
  // galerías y vestíbulos del mundo (bajo techo): reverberación leve para los pasos y la puerta
  setCerrado(k) { this.cerradoK = k; if (!this.ctx || this.interiorK) return; this.verbIn.gain.setTargetAtTime(k * 0.6, this.ctx.currentTime, 0.4); }
  // ---------- piezas de síntesis
  src(i = 0) { const s = this.ctx.createBufferSource(); s.buffer = this.noise[i % this.noise.length]; s.loop = true; s.loopStart = Math.random(); s.start(0, Math.random() * 5); return s; }
  panner() { const p = this.ctx.createPanner(); p.panningModel = 'HRTF'; p.distanceModel = 'inverse'; p.refDistance = 18; p.maxDistance = 4000; p.rolloffFactor = 1.15; return p; }
  setPos(p, x, y, z) { if (p.positionX) { p.positionX.value = x; p.positionY.value = y; p.positionZ.value = z; } else p.setPosition(x, y, z); }
  bed(cat, type, f, g, i) { const s = this.src(i), fl = this.ctx.createBiquadFilter(); fl.type = type; fl.frequency.value = f; fl.Q.value = 0.6; const gn = this.ctx.createGain(); gn.gain.value = g; s.connect(fl); fl.connect(gn); gn.connect(this.cat[cat]); return { g: gn, f: fl }; }
  // locomotora: motor de tracción eléctrico (zumbido armónico y silbido que sube con la velocidad) + rodadura con golpeteo
  locoVoice(i) {
    const c = this.ctx, out = c.createGain(); out.gain.value = 0; const p = this.panner(); out.connect(p); p.connect(this.cat.maquinaria);
    const o1 = c.createOscillator(); o1.type = 'sawtooth'; const f1 = c.createBiquadFilter(); f1.type = 'lowpass'; f1.frequency.value = 420; const g1 = c.createGain(); g1.gain.value = 0.35; o1.connect(f1); f1.connect(g1); g1.connect(out); o1.start();
    const o2 = c.createOscillator(); o2.type = 'sine'; const g2 = c.createGain(); g2.gain.value = 0.05; o2.connect(g2); g2.connect(out); o2.start();
    const n = this.src(i + 1), fn = c.createBiquadFilter(); fn.type = 'bandpass'; fn.frequency.value = 900; fn.Q.value = 0.5; const am = c.createGain(); am.gain.value = 0.2; n.connect(fn); fn.connect(am); am.connect(out);
    return { out, p, o1, o2, am, level: 0, kind: 'loco' };
  }
  // compuertas: bomba hidráulica (motor 60 Hz + armónicos, silbido de la bomba) y crujido metálico ocasional
  gateVoice() {
    const c = this.ctx, out = c.createGain(); out.gain.value = 0; const p = this.panner(); p.refDistance = 25; out.connect(p); p.connect(this.cat.maquinaria);
    const o = c.createOscillator(); o.type = 'square'; o.frequency.value = 60; const fl = c.createBiquadFilter(); fl.type = 'lowpass'; fl.frequency.value = 260; const g = c.createGain(); g.gain.value = 0.18; o.connect(fl); fl.connect(g); g.connect(out); o.start();
    const w = c.createOscillator(); w.type = 'triangle'; w.frequency.value = 310; const gw = c.createGain(); gw.gain.value = 0.035; w.connect(gw); gw.connect(out); w.start();
    const n = this.src(2), fn = c.createBiquadFilter(); fn.type = 'bandpass'; fn.frequency.value = 1500; fn.Q.value = 3; const gn = c.createGain(); gn.gain.value = 0.04; n.connect(fn); fn.connect(gn); gn.connect(out);
    return { out, p, w, level: 0, kind: 'gate' };
  }
  // agua turbulenta en las alcantarillas y la cámara durante una nivelación
  flowVoice(i) {
    const c = this.ctx, out = c.createGain(); out.gain.value = 0; const p = this.panner(); p.refDistance = 35; out.connect(p); p.connect(this.cat.agua);
    const n = this.src(i + 2), f = c.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = 480; n.connect(f); f.connect(out);
    const n2 = this.src(i + 3), f2 = c.createBiquadFilter(); f2.type = 'bandpass'; f2.frequency.value = 1800; f2.Q.value = 0.7; const g2 = c.createGain(); g2.gain.value = 0.25; n2.connect(f2); f2.connect(g2); g2.connect(out);
    return { out, p, f, level: 0, kind: 'flow' };
  }
  // motor diésel de buque o remolcador: fundamental grave con modulación de las palas de la hélice
  engineVoice(cat, f0, gain) {
    const c = this.ctx, out = c.createGain(); out.gain.value = 0; const p = this.panner(); p.refDistance = 40; out.connect(p); p.connect(this.cat[cat]);
    const o = c.createOscillator(); o.type = 'sawtooth'; o.frequency.value = f0; const fl = c.createBiquadFilter(); fl.type = 'lowpass'; fl.frequency.value = 220; const g = c.createGain(); g.gain.value = 0.5 * gain;
    const lfo = c.createOscillator(); lfo.frequency.value = 2.1; const lg = c.createGain(); lg.gain.value = 0.18 * gain; lfo.connect(lg); lg.connect(g.gain); lfo.start();
    o.connect(fl); fl.connect(g); g.connect(out); o.start();
    const n = this.src(1), fn = c.createBiquadFilter(); fn.type = 'lowpass'; fn.frequency.value = 160; const gn = c.createGain(); gn.gain.value = 0.35 * gain; n.connect(fn); fn.connect(gn); gn.connect(out);
    return { out, p, o, level: 0, kind: 'engine', f0 };
  }
  // murmullo de visitantes: ruido con «formantes» que se mueven lentamente (sin voces reconocibles)
  crowdVoice() {
    const c = this.ctx, out = c.createGain(); out.gain.value = 0; const p = this.panner(); p.refDistance = 14; out.connect(p); p.connect(this.cat.voces);
    const fs = [450, 1100, 2400].map((f, i) => { const n = this.src(i), b = c.createBiquadFilter(); b.type = 'bandpass'; b.frequency.value = f; b.Q.value = 4; const g = c.createGain(); g.gain.value = 0.12; n.connect(b); b.connect(g); g.connect(out); return b; });
    return { out, p, fs, level: 0, kind: 'crowd' };
  }
  // V5.0 · Música original (síntesis): colchón armónico lento para el menú y la pausa. Acordes de cuatro notas con
  // osciladores desafinados, filtro suave y eco; cambia cada ~9 s con fundido. Sin melodías de terceros.
  musicVoice() {
    const c = this.ctx, out = c.createGain(); out.gain.value = 0; out.connect(this.cat.musica);
    const lp = c.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 1400; lp.connect(out);
    const dl = c.createDelay(1.5); dl.delayTime.value = 0.48; const fb = c.createGain(); fb.gain.value = 0.32; dl.connect(fb); fb.connect(dl); dl.connect(lp);
    const CH = [[146.8, 220.0, 277.2, 370.0], [123.5, 185.0, 246.9, 311.1], [98.0, 196.0, 246.9, 293.7], [110.0, 220.0, 277.2, 329.6]];
    const voices = [0, 1, 2, 3].map(i => { const g = c.createGain(); g.gain.value = 0.0; const os = [-4, 4].map(det => { const o = c.createOscillator(); o.type = i % 2 ? 'triangle' : 'sine'; o.detune.value = det; o.frequency.value = CH[0][i]; o.connect(g); o.start(); return o; }); g.connect(lp); g.connect(dl); return { g, os }; });
    return { out, voices, CH, k: 0, t: 0, level: 0 };
  }
  // V5.0 · Cantos de aves OCASIONALES (no el pájaro repetitivo eliminado en la V4.3): intervalos aleatorios de 12 a
  // ~90 s, cinco variantes que nunca se repiten dos veces seguidas, tono y duración variables, y posición 3D en un ave
  // o en la vegetación cercana al oyente. No suenan desde el aire (> 250 m) ni con el ambiente apagado.
  callAve(x, y, z, kind) {
    const c = this.ctx, t = c.currentTime, p = this.panner(); p.refDistance = 12; p.rolloffFactor = 1.4; this.setPos(p, x, y, z); p.connect(this.cat.aves);
    const g = c.createGain(); g.gain.value = 0; g.connect(p);
    const pf = 0.82 + Math.random() * 0.36, vol = 0.07 + Math.random() * 0.07;
    const blip = (t0, f0, f1, d, type = 'sine') => { const o = c.createOscillator(); o.type = type; o.frequency.setValueAtTime(f0 * pf, t0); o.frequency.exponentialRampToValueAtTime(f1 * pf, t0 + d); const e = c.createGain(); e.gain.setValueAtTime(0, t0); e.gain.linearRampToValueAtTime(vol, t0 + Math.min(0.02, d / 4)); e.gain.exponentialRampToValueAtTime(0.0005, t0 + d); o.connect(e); e.connect(g); o.start(t0); o.stop(t0 + d + 0.05); };
    g.gain.value = 1;
    let dur = 0;
    if (kind === 0) { const n = 2 + (Math.random() * 2 | 0); for (let i = 0; i < n; i++) blip(t + i * 0.32, 2200, 3400, 0.22); dur = n * 0.32; }                       // silbido ascendente
    else if (kind === 1) { const o = c.createOscillator(), am = c.createOscillator(), ag = c.createGain(), e = c.createGain(); o.frequency.value = 3800 * pf; am.frequency.value = 22 + Math.random() * 10; ag.gain.value = vol * 0.5; e.gain.setValueAtTime(0, t); e.gain.linearRampToValueAtTime(vol * 0.5, t + 0.05); e.gain.setValueAtTime(vol * 0.5, t + 0.5); e.gain.linearRampToValueAtTime(0, t + 0.7); am.connect(ag); ag.connect(e.gain); o.connect(e); e.connect(g); o.start(t); am.start(t); o.stop(t + 0.75); am.stop(t + 0.75); dur = 0.75; }   // trino
    else if (kind === 2) { blip(t, 1800, 2600, 0.35); blip(t + 0.42, 2600, 1900, 0.28); dur = 0.75; }                                                          // silbido de dos tonos
    else if (kind === 3) { const n = this.src(2), b = c.createBiquadFilter(); b.type = 'bandpass'; b.frequency.value = 520 * pf; b.Q.value = 3; const e = c.createGain(); e.gain.setValueAtTime(0, t); e.gain.linearRampToValueAtTime(vol * 2.2, t + 0.03); e.gain.exponentialRampToValueAtTime(0.0005, t + 0.32); n.connect(b); b.connect(e); e.connect(g); setTimeout(() => { try { n.stop(); } catch { } }, 600); dur = 0.35; }   // graznido de garza
    else { const n = 3 + (Math.random() * 3 | 0); let tt = t; for (let i = 0; i < n; i++) { blip(tt, 4300, 4900, 0.07, 'triangle'); tt += 0.09 + Math.random() * 0.12; } dur = tt - t; }   // serie de pitidos
    setTimeout(() => { try { p.disconnect(); } catch { } }, (dur + 1) * 1000);
    this.stats.aves++; this.stats.avesT.push(+this.t.toFixed(1)); if (this.stats.avesT.length > 40) this.stats.avesT.shift();
  }
  // ---------- eventos puntuales
  gateClunk(e) {
    if (!this.ctx || this.ctx.state !== 'running') return;
    const lane = LANES.find(l => l.id === e.laneId), z = ZSET[e.setId]; if (!lane || z === undefined) return;
    const c = this.ctx, t = c.currentTime, p = this.panner(); p.refDistance = 30; this.setPos(p, lane.x, 18, z); p.connect(this.cat.maquinaria);
    const o = c.createOscillator(); o.type = 'sine'; o.frequency.setValueAtTime(70, t); o.frequency.exponentialRampToValueAtTime(38, t + 0.6);
    const g = c.createGain(); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(0.9, t + 0.01); g.gain.exponentialRampToValueAtTime(0.001, t + 1.2);
    const n = this.src(0), fb = c.createBiquadFilter(); fb.type = 'bandpass'; fb.frequency.value = 900; fb.Q.value = 1.2; const gn = c.createGain(); gn.gain.setValueAtTime(0.5, t); gn.gain.exponentialRampToValueAtTime(0.001, t + 0.35);
    o.connect(g); g.connect(p); n.connect(fb); fb.connect(gn); gn.connect(p); o.start(t); o.stop(t + 1.3); setTimeout(() => { try { n.stop(); p.disconnect(); } catch { } }, 1500);
    this.stats.golpes++;
  }
  horn(x, y, z, big = true) {
    const c = this.ctx, t = c.currentTime, p = this.panner(); p.refDistance = 80; p.rolloffFactor = 0.8; this.setPos(p, x, y, z); p.connect(this.cat.buques);
    const dur = 1.6 + Math.random() * 1.6, g = c.createGain(); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(0.5, t + 0.15); g.gain.setValueAtTime(0.5, t + dur); g.gain.linearRampToValueAtTime(0, t + dur + 0.4);
    const f = big ? 98 + Math.random() * 30 : 180; const fl = c.createBiquadFilter(); fl.type = 'lowpass'; fl.frequency.value = 900;
    for (const k of [1, 2, 3, 4.02]) { const o = c.createOscillator(); o.type = 'sawtooth'; o.frequency.value = f * k; const gk = c.createGain(); gk.gain.value = 0.25 / k; o.connect(gk); gk.connect(fl); o.start(t); o.stop(t + dur + 0.5); }
    fl.connect(g); g.connect(p); setTimeout(() => { try { p.disconnect(); } catch { } }, (dur + 1) * 1000);
    this.stats.bocinas++;
  }
  // ---------- interfaz (sin cambios desde la V4.1)
  tone(freqs, dur, vol, type = 'sine') {
    if (!this.ctx || this.ctx.state !== 'running') return;
    const ctx = this.ctx, t = ctx.currentTime, g = ctx.createGain();
    g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(vol, t + 0.012); g.gain.exponentialRampToValueAtTime(0.0008, t + dur);
    g.connect(this.ui);
    freqs.forEach((f, i) => { const o = ctx.createOscillator(); o.type = type; o.frequency.setValueAtTime(f, t + i * 0.045); o.connect(g); o.start(t + i * 0.045); o.stop(t + dur + 0.05); });
  }
  uiHover() { this.tone([1320], 0.09, 0.018, 'triangle'); }
  uiSelect() { this.tone([660, 990, 1320], 0.55, 0.035); }
  // ---------- actualización por cuadro: oyente, asignación de voces a los emisores más cercanos y niveles
  update(dt, app) {
    if (!this.ctx || this.ctx.state !== 'running' || !app || !app.camera) return;
    const c = this.ctx, cam = app.camera, L = c.listener, P = cam.position, now = c.currentTime;
    if (!isFinite(P.x + P.y + P.z)) return;
    const f = cam.getWorldDirection(this._f || (this._f = cam.position.clone())), up = cam.up;
    if (L.positionX) { L.positionX.value = P.x; L.positionY.value = P.y; L.positionZ.value = P.z; L.forwardX.value = f.x; L.forwardY.value = f.y; L.forwardZ.value = f.z; L.upX.value = up.x; L.upY.value = up.y; L.upZ.value = up.z; }
    else { L.setPosition(P.x, P.y, P.z); L.setOrientation(f.x, f.y, f.z, up.x, up.y, up.z); }
    this.t += dt;
    // v1.6 · golpes industriales genéricos y lejanos dentro de la escena de exploración (en la sala de máquinas)
    if (this.interiorK && this.t > (this.nextIndustrial || 0) && app.exploracion?.inside) {
      const n = 1 + Math.floor(Math.random() * 3), x = -13 + Math.random() * 10, z = -7 + Math.random() * 14;
      this.sfxAt('industrial_lejano_' + n, x, -2.5, z, true, 0.35, 6); this.nextIndustrial = this.t + 9 + Math.random() * 14;
    }
    const k = Math.min(1, dt * 3), set = (v, x, target, rate = k) => { v.level += (target - v.level) * rate; v.out.gain.setTargetAtTime(v.level, now, 0.08); };
    const d2 = (x, z) => (x - P.x) ** 2 + (z - P.z) ** 2;
    const nearest = (list, n) => list.map(e => [e, d2(e.x, e.z)]).sort((a, b) => a[1] - b[1]).slice(0, n).map(a => a[0]);
    // ambiente: viento con la altura, chapoteo cerca de las cámaras o del lago
    const h = P.y - 19, alt = Math.min(1, Math.max(0, (h - 25) / 400));
    this.wind.g.gain.setTargetAtTime(0.06 + alt * 0.12 + 0.02 * Math.sin(this.t * 0.13), now, 0.3);
    const nearWater = Math.max(0, 1 - Math.min(Math.abs(P.x) - 60, Math.abs(P.z) - 500) / 200) * (1 - alt);
    this.lap.g.gain.setTargetAtTime(0.035 * Math.min(1, nearWater + 0.3 * (Math.abs(P.x) < 60 ? 1 : 0)), now, 0.4);
    this.lap.f.frequency.setTargetAtTime(560 + 120 * Math.sin(this.t * 0.37), now, 0.5);
    // locomotoras en movimiento (las tres más cercanas)
    const locos = []; for (const ln of Object.values(app.director?.lanes || {})) for (const l of ln.locos) if (Math.abs(l.speed) > 0.05) locos.push({ x: l.mesh.position.x, y: l.mesh.position.y + 2, z: l.mesh.position.z, s: Math.abs(l.speed) });
    const nl = nearest(locos, this.pool.loco.length);
    this.pool.loco.forEach((v, i) => { const e = nl[i]; if (e) { this.setPos(v.p, e.x, e.y, e.z); v.o1.frequency.setTargetAtTime(48 + e.s * 14, now, 0.2); v.o2.frequency.setTargetAtTime(520 + e.s * 120, now, 0.2); v.am.gain.setTargetAtTime(0.1 + 0.08 * (Math.sin(this.t * e.s * 3.1 + i) > 0.6 ? 1 : 0), now, 0.03); } set(v, 0, e ? Math.min(1, 0.35 + e.s * 0.2) : 0); });
    // maquinaria de compuertas que se mueven
    const gates = []; const ops = app.ops;
    if (ops) for (const lane of LANES) for (const s of GATE_SETS) { const st = ops.lanes[lane.id].sets[s.id]; if (Math.abs(st.t - st.target) > 1e-4) gates.push({ x: lane.x, z: ZSET[s.id], y: 17 }); }
    for (const g of app.cocoliSim?.gates || []) if (g.open > 0.001 && g.open < 0.999 && g.idx === 0) gates.push({ x: g.group.position.x + g.px, z: g.group.position.z + g.pz, y: 20 });
    const ng = nearest(gates, this.pool.gate.length);
    this.pool.gate.forEach((v, i) => { const e = ng[i]; if (e) { this.setPos(v.p, e.x, e.y, e.z); v.w.frequency.setTargetAtTime(300 + 20 * Math.sin(this.t * 0.7 + i), now, 0.3); } set(v, 0, e ? 0.55 : 0); });
    // agua durante las nivelaciones (Miraflores) y los cambios de nivel (Cocolí)
    const flows = [];
    if (ops) for (const lane of LANES) { const ln = ops.lanes[lane.id]; if (ln.flow) flows.push({ x: lane.x, z: ln.flow.setId === 'U' ? -180 : ln.flow.setId === 'L' ? 180 : 0, y: 10, a: Math.max(0.25, Math.sin(Math.PI * ln.flow.p)) }); }
    const cs = app.cocoliSim; if (cs) for (let i = 0; i < 3; i++) if (Math.abs(cs.L[i] - cs.Lt[i]) > 0.01) { const w = cs.wat.chambers[i]; w.geometry.computeBoundingSphere(); const bs = w.geometry.boundingSphere.center; flows.push({ x: bs.x, z: bs.z, y: cs.L[i], a: 0.7 }); }
    const nf = nearest(flows, this.pool.flow.length);
    this.pool.flow.forEach((v, i) => { const e = nf[i]; if (e) { this.setPos(v.p, e.x, e.y, e.z); v.f.frequency.setTargetAtTime(380 + 220 * e.a, now, 0.5); } set(v, 0, e ? 0.9 * e.a : 0); });
    // motores de buques en movimiento y del remolcador más cercano
    const ships = [...(app.director?.ships() || []).map(s => s.m), ...(cs?.ships() || [])].filter(m => m.mesh.visible && Math.abs(m.v) > 0.05).map(m => ({ x: m.mesh.position.x, y: m.mesh.position.y + 8, z: m.mesh.position.z, s: Math.abs(m.v) }));
    const ns = nearest(ships, this.pool.ship.length);
    this.pool.ship.forEach((v, i) => { const e = ns[i]; if (e) { this.setPos(v.p, e.x, e.y, e.z); v.o.frequency.setTargetAtTime(v.f0 + e.s * 3, now, 0.5); } set(v, 0, e ? Math.min(1, 0.4 + e.s * 0.15) : 0, k * 0.5); });
    const tugs = (cs?.tugs || []).map(t => ({ x: t.mesh.position.x, y: t.mesh.position.y + 3, z: t.mesh.position.z }));
    const nt = nearest(tugs, 1); this.pool.tug.forEach((v, i) => { const e = nt[i]; if (e) this.setPos(v.p, e.x, e.y, e.z); set(v, 0, e ? 0.6 : 0, k * 0.5); });
    // bocina pendiente (al empezar la aproximación o la salida): desde el buque correspondiente
    if (this.pendingHorn) {
      const e = this.pendingHorn; this.pendingHorn = null;
      const m = e.cocoli ? cs?.cur?.mover : app.director?.lanes[e.laneId]?.cur?.mover;
      if (m && m.mesh.visible) this.horn(m.mesh.position.x, m.mesh.position.y + 30, m.mesh.position.z, true);
    }
    // murmullo: en el grupo de visitantes más cercano
    const vis = (app.npcs?.npcs || []).filter(n => n.kind === 'visitante' && n.visible);
    if (vis.length) {
      let best = vis[0], bd = Infinity; for (const n of vis) { const dd = d2(n.pos.x, n.pos.z); if (dd < bd) { bd = dd; best = n; } }
      const v = this.pool.crowd[0]; this.setPos(v.p, best.pos.x, best.pos.y + 1.6, best.pos.z);
      v.fs.forEach((b, i) => b.frequency.setTargetAtTime([450, 1100, 2400][i] * (0.85 + 0.3 * Math.abs(Math.sin(this.t * (0.9 + i * 0.37) + i))), now, 0.15));
      set(v, 0, bd < 120 * 120 ? 0.5 : 0, k * 0.5);
    }
    // V5.0 · vehículos cercanos en marcha
    const cars = (app.traffic?.vehicles || []).filter(v => v.v > 0.5).map(v => ({ x: v.x, y: v.y + 0.8, z: v.z, s: v.v }));
    const nc = nearest(cars, this.pool.car.length).filter(e => d2(e.x, e.z) < 160 * 160);
    this.pool.car.forEach((v, i) => { const e = nc[i]; if (e) { this.setPos(v.p, e.x, e.y, e.z); v.o.frequency.setTargetAtTime(v.f0 + e.s * 2.4, now, 0.3); } set(v, 0, e ? Math.min(0.7, 0.25 + e.s * 0.03) : 0, k * 0.6); });
    // V5.0 · cantos ocasionales de aves (aleatorios, variados, espaciales)
    this.nextAve -= dt;
    if (this.nextAve <= 0) {
      this.nextAve = 12 + -Math.log(1 - Math.random() * 0.98) * 26;
      if (h < 250 && (settings.vol?.ambiente ?? 1) > 0) {
        let kind; do { kind = (Math.random() * 5) | 0; } while (kind === this.lastAve); this.lastAve = kind;
        const b = app.birds?.near(P, 160);
        let x, y, z; if (b && (b.kind === 'garza' ? true : kind !== 3)) { x = b.pos.x; y = b.pos.y; z = b.pos.z; if (b.kind === 'garza') kind = 3; }
        else { const a = Math.random() * 6.283, r = 25 + Math.random() * 70; x = P.x + Math.cos(a) * r; z = P.z + Math.sin(a) * r; y = P.y + 6 + Math.random() * 12; }
        this.callAve(x, y, z, kind);
      }
    }
    // V5.0 · música: en el menú y la pausa; se apaga suavemente durante el recorrido
    { const m = this.music, want = app.state === 'play' ? 0 : 1; m.level += (want - m.level) * Math.min(1, dt * 0.6); m.out.gain.setTargetAtTime(m.level * 0.09, now, 0.2);
      m.t += dt; if (m.level > 0.01 && m.t > 9) { m.t = 0; m.k = (m.k + 1) % m.CH.length; m.voices.forEach((vv, i) => { for (const o of vv.os) o.frequency.setTargetAtTime(m.CH[m.k][i], now, 1.8); }); }
      m.voices.forEach((vv, i) => vv.g.gain.setTargetAtTime(0.16 + 0.05 * Math.sin(this.t * (0.21 + i * 0.07) + i), now, 0.8)); }
    this.stats.activas = { locomotoras: nl.length, compuertas: ng.length, agua: nf.length, buques: ns.length, vehiculos: nc.length };
  }
}
