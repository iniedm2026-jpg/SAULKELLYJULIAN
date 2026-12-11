/* Cámara libre: velocidad ajustable (2 a 80 m/s, por defecto 12 m/s), Shift multiplica por 4, teclas + y − para
   cambiar la velocidad, «Restablecer vista» y «Enfocar mecanismo». El desplazamiento usa el tiempo de cada fotograma
   (no depende de los fotogramas por segundo). Solo afecta a la cámara libre: no cambia la velocidad del recorrido a pie,
   del pasamanos ni del crucero, y la cámara libre no puede cambiar el estado de ningún elemento.
   En las gafas no existe cámara libre (la aplicación pasa a primera persona); su locomoción no se modifica. */
(function () {
  'use strict';
  const PM = window.PM;
  const K = (PM.camLibre = { min: 2, max: 80, turbo: 4, base: 12 });
  K.base = PM.clamp(+PM.prefs.get('velLibre', 12) || 12, K.min, K.max);
  window.__pmVelLibre = shift => K.base * (shift ? K.turbo : 1);
  K.poner = function (v) { K.base = Math.round(PM.clamp(v, K.min, K.max) * 10) / 10; PM.prefs.set('velLibre', K.base); PM.emit('camLibre', K.base); actualizarBarra(); };
  K.activa = () => { try { return PM.st().cameraMode === 'free' && !PM.enVR(); } catch (e) { return false; } };

  // colocar la cámara libre mirando a un punto (coordenadas locales de la esclusa)
  function mirar(posL, tgtL) {
    const S = PM.sim(), T = PM.T(), Di = window.__pmCamLibre; if (!S || !T || !Di) return;
    const F = S.lock.frame, p = new T.Vector3(...posL).applyMatrix4(F), t = new T.Vector3(...tgtL).applyMatrix4(F);
    const d = t.clone().sub(p).normalize();
    Di.pos.copy(p); Di.yaw = Math.atan2(-d.x, -d.z); Di.pitch = Math.asin(PM.clamp(d.y, -1, 1)); Di.init = true;
  }
  K.restablecer = function () { mirar([-70, 42, -40], [-40, 0, 20]); PM.emit('vistaRestablecida'); PM.aviso('Vista general de la esclusa', 1800); };
  K.enfocarMecanismo = function () { mirar([5.5, 3.2, -4.5], [3.6, -0.2, -12.5]); PM.emit('camLibreEnfoque'); PM.aviso('Pasamanos MG 57 (vía oeste)', 1800); };

  window.addEventListener('keydown', e => {
    if (!K.activa() || (e.target && /INPUT|TEXTAREA|SELECT/.test(e.target.tagName))) return;
    if (e.key === '+' || e.code === 'NumpadAdd' || e.key === ']') { K.poner(K.base * 1.25); PM.aviso(`Cámara libre: ${PM.fmt(K.base, 0)} m/s`, 1200); }
    else if (e.key === '-' || e.code === 'NumpadSubtract' || e.key === '[') { K.poner(K.base / 1.25); PM.aviso(`Cámara libre: ${PM.fmt(K.base, 0)} m/s`, 1200); }
  });

  // barra flotante visible solo con la cámara libre
  let barra = null;
  function crearBarra() {
    const h = PM.h;
    const rango = h('input', { type: 'range', min: K.min, max: K.max, step: 1, value: K.base, id: 'pm-vel-libre', 'aria-label': 'Velocidad de la cámara libre (m/s)' });
    rango.addEventListener('input', () => K.poner(+rango.value));
    barra = h('div', { class: 'pm-barra-libre', role: 'toolbar', 'aria-label': 'Cámara libre', hidden: true },
      h('b', { text: 'Cámara libre' }),
      h('label', { class: 'pm-rango', for: 'pm-vel-libre' }, h('span', { text: 'Velocidad' }), rango, h('b', { class: 'pm-vel-txt', text: '' })),
      h('span', { class: 'pm-sutil', text: 'Shift ×4 · teclas + / −' }),
      h('button', { type: 'button', class: 'pm-btn', 'data-pm-accion': 'libreRestablecer', onclick: () => K.restablecer() }, 'Restablecer vista'),
      h('button', { type: 'button', class: 'pm-btn', 'data-pm-accion': 'libreEnfocar', onclick: () => K.enfocarMecanismo() }, 'Enfocar mecanismo'));
    ['keydown', 'keyup'].forEach(ev => barra.addEventListener(ev, e => { if (e.target.tagName === 'INPUT') e.stopPropagation(); }));
    document.body.append(barra);
    actualizarBarra();
  }
  function actualizarBarra() {
    if (!barra) return;
    const r = barra.querySelector('#pm-vel-libre'); if (r && +r.value !== K.base) r.value = K.base;
    barra.querySelector('.pm-vel-txt').textContent = `${PM.fmt(K.base, 0)} m/s (${PM.fmt(K.base * 3.6, 0)} km/h)`;
  }
  PM.on('listo', crearBarra);
  let t = 0;
  PM.alTick(dt => { t -= dt; if (t > 0 || !barra) return; t = 0.3; const v = K.activa(); if (barra.hidden === v) barra.hidden = !v; });
})();
