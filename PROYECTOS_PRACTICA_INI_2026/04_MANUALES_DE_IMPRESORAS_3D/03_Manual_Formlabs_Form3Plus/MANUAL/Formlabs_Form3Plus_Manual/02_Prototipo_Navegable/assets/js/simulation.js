/* =====================================================================
   Simulador LFS — SIMULACIÓN EDUCATIVA.
   Esquema simplificado, no a escala, que ilustra el principio de la
   estereolitografía de baja fuerza (LFS) de la Form 3+. No representa
   tiempos, velocidades, secuencias exactas ni posiciones reales del equipo
   y no se conecta con ninguna impresora.
   ===================================================================== */
(function () {
  'use strict';
  const H = window.F3P;
  const { esc, $ } = H;
  const ic = H.icon;
  const NS = 'http://www.w3.org/2000/svg';
  const FILM = 262, LH = 7, X0 = 200, X1 = 460;

  const SHAPES = {
    soportes: { t: 'Pieza con base y soportes', n: 22, seg(k) { if (k < 3) return [[228, 432]]; if (k < 8) return [[252, 259], [300, 307], [353, 360], [401, 408]]; const w = 62 + (k - 8) * 3.2; return [[330 - w, 330 + w]]; } },
    solida: { t: 'Pieza sólida directamente sobre la plataforma', n: 20, seg(k) { const w = 104 - k * 2.6; return [[330 - w, 330 + w]]; } },
    hueca: { t: 'Pieza hueca con orificio de drenaje', n: 20, seg(k) { if (k < 2) return [[232, 428]]; if (k >= 18) return [[232, 306], [354, 428]]; return [[232, 248], [412, 428]]; } }
  };
  const STAGES = {
    baja: ['Descenso', 'La plataforma de impresión desciende dentro del tanque hasta dejar, entre la plataforma y la película flexible del fondo, el espesor de una capa ocupado por resina líquida.'],
    expone: ['Exposición', 'La unidad de procesamiento de luz (LPU) se desplaza por debajo del tanque. Su láser atraviesa la ventana óptica y la película flexible y solidifica la sección de la capa. En la Form 3+ el haz se orienta mediante un galvanómetro y espejos dentro de la LPU.'],
    separa: ['Separación', 'La película flexible del tanque se separa gradualmente de la capa recién solidificada, lo que reduce las fuerzas sobre la pieza (de ahí el nombre «baja fuerza»). La plataforma sube el espesor de una capa.'],
    mezcla: ['Mezcla', 'El mezclador recorre el tanque para mantener la resina homogénea. (En el esquema se dibuja por detrás de la pieza.)'],
    rellena: ['Llenado', 'A medida que se consume resina, la impresora dispensa más desde el cartucho a través de su válvula para mantener el nivel del tanque.'],
    fin: ['Fin', 'Terminada la última capa, la plataforma sube y la pieza queda colgando boca abajo. Después se retira la plataforma, se lava y se cura la pieza (capítulos 20 a 22).']
  };
  const DUR = { baja: 1.3, expone: 2.2, separa: 1.0, mezcla: 1.5, rellena: 1.1, fin: 1.8 };

  function svg() {
    return '<svg class="lfs-svg" viewBox="0 0 640 380" role="img" aria-labelledby="lfsT lfsD"><title id="lfsT">Esquema animado del proceso LFS</title><desc id="lfsD">Vista lateral simplificada: plataforma, pieza invertida, tanque con película flexible, LPU con láser, mezclador y cartucho.</desc>' +
      '<defs><linearGradient id="lfsRes" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#9AA6B2" stop-opacity=".45"/><stop offset="1" stop-color="#6F7C89" stop-opacity=".6"/></linearGradient><pattern id="lfsHatch" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="6" stroke="currentColor" stroke-opacity=".25" stroke-width="2"/></pattern></defs>' +
      '<rect x="0" y="352" width="640" height="28" fill="url(#lfsHatch)" class="lfs-base"/>' +
      '<rect x="62" y="24" width="30" height="328" rx="4" class="lfs-metal"/><text x="77" y="18" class="lfs-small" text-anchor="middle">Eje Z</text>' +
      '<g id="lfsCart"><rect x="462" y="36" width="92" height="112" rx="10" class="lfs-cart"/><rect x="470" y="70" width="76" height="70" rx="6" fill="url(#lfsRes)"/><rect x="486" y="148" width="14" height="14" rx="2" class="lfs-metal"/><circle id="lfsDrop" cx="493" cy="170" r="4" class="lfs-drop" opacity="0"/></g>' +
      '<rect id="lfsMixer" x="473" y="246" width="24" height="12" rx="3" class="lfs-mixer"/>' +
      '<path d="M150 222 V266 H510 V222" class="lfs-tank"/>' +
      '<rect id="lfsResin" x="156" y="232" width="348" height="30" fill="url(#lfsRes)"/>' +
      '<g id="lfsPart"></g>' +
      '<path id="lfsFilm" d="M156 262 H504" class="lfs-film"/>' +
      '<g id="lfsPlat"><rect id="lfsArm" x="92" y="0" width="238" height="16" rx="3" class="lfs-metal"/><rect id="lfsPlate" x="214" y="0" width="232" height="10" rx="2" class="lfs-plate"/></g>' +
      '<line id="lfsBeam" x1="0" y1="292" x2="0" y2="262" class="lfs-beam" opacity="0"/>' +
      '<g id="lfsLPU"><rect x="-46" y="292" width="92" height="46" rx="6" class="lfs-lpu"/><rect x="-36" y="292" width="72" height="6" class="lfs-win"/><text x="0" y="322" text-anchor="middle" class="lfs-lpu-t">LPU</text></g>' +
      '<g id="lfsLabels" class="lfs-labels">' +
      '<text x="508" y="30" text-anchor="middle">Cartucho</text><text x="512" y="182" class="lfs-small">Válvula</text>' +
      '<text x="512" y="244" class="lfs-small">Tanque</text><text x="160" y="282" class="lfs-small">Película flexible</text>' +
      '<text id="lfsLPlat" x="214" y="0" class="lfs-small">Plataforma</text><text id="lfsLPart" x="0" y="0" class="lfs-small" text-anchor="end">Pieza (boca abajo)</text>' +
      '<text id="lfsLLpu" x="0" y="352" class="lfs-small" text-anchor="middle">Unidad de procesamiento de luz</text><text id="lfsLBeam" x="0" y="286" class="lfs-small lfs-violet">Láser</text>' +
      '<text id="lfsLMix" x="0" y="216" class="lfs-small" text-anchor="middle">Mezclador</text></g>' +
      '<text x="632" y="372" text-anchor="end" class="lfs-tag">SIMULACIÓN EDUCATIVA · NO A ESCALA</text></svg>';
  }

  H.registerModule('simulador-lfs', {
    t: 'Simulador LFS (simulación educativa)', icon: 'sim', href: '#/simulador',
    render(el) {
      const reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
      const S = { shape: 'soportes', k: 0, stage: 'baja', t: 0, dir: 1, playing: !reduce, speed: 1, labels: true, level: 0, lpu: X0 };
      el.innerHTML = '<div class="lfs"><div class="callout notice lfs-note"><p><b>Simulación educativa.</b> Esquema simplificado y no a escala del principio LFS. No representa tiempos, velocidades ni la secuencia exacta de movimientos de la impresora, y no se conecta con ningún equipo.</p></div>' +
        '<div class="lfs-grid"><div class="lfs-stage card">' + svg() + '</div><div class="lfs-side"><div class="lfs-count"><b data-k>Capa 0 de 0</b><div class="meter"><i data-m style="width:0"></i></div></div>' +
        '<ol class="lfs-steps">' + ['baja', 'expone', 'separa', 'mezcla', 'rellena', 'fin'].map((s) => '<li data-s="' + s + '">' + esc(STAGES[s][0]) + '</li>').join('') + '</ol><p class="lfs-txt" data-txt aria-live="polite"></p></div></div>' +
        '<div class="row lfs-ctrl"><button class="btn primary" data-a="play">' + ic('play', 'sm') + ' <span>Reproducir</span></button><button class="btn" data-a="step">' + ic('chevR', 'sm') + ' Siguiente etapa</button><button class="btn ghost" data-a="reset">' + ic('refresh', 'sm') + ' Reiniciar</button>' +
        '<label class="field-inline small">Velocidad <input type="range" min="0.25" max="3" step="0.25" value="1" data-sp aria-label="Velocidad de la animación"></label>' +
        '<label class="field-inline small"><input type="checkbox" data-lb checked> Rótulos</label>' +
        '<select class="input" data-sh style="max-width:280px" aria-label="Tipo de pieza">' + Object.keys(SHAPES).map((k) => '<option value="' + k + '">' + esc(SHAPES[k].t) + '</option>').join('') + '</select></div></div>';
      const g = (id) => el.querySelector('#' + id);
      const part = g('lfsPart'), film = g('lfsFilm'), beam = g('lfsBeam'), lpu = g('lfsLPU'), arm = g('lfsArm'), plate = g('lfsPlate'), mixer = g('lfsMixer'), resin = g('lfsResin'), drop = g('lfsDrop');
      const sh = () => SHAPES[S.shape];
      const ease = (t) => t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2;

      function draw() {
        const n = sh().n; const t = Math.min(1, S.t); const e = ease(t);
        // Posición de la cara inferior de la plataforma
        let pb;
        if (S.stage === 'baja') pb = 110 + (FILM - LH - 110) * e;
        else if (S.stage === 'expone') pb = FILM - (S.k + 1) * LH;
        else if (S.stage === 'separa') pb = FILM - S.k * LH - e * LH;
        else if (S.stage === 'fin') pb = FILM - (S.k + 1) * LH - e * 60;
        else pb = FILM - (S.k + 1) * LH;
        plate.setAttribute('y', pb - 10); arm.setAttribute('y', pb - 26);
        // Capas de la pieza
        let html = '';
        for (let j = 0; j < S.k; j++) sh().seg(j).forEach((sg) => { html += '<rect x="' + sg[0] + '" y="' + (pb + j * LH) + '" width="' + (sg[1] - sg[0]) + '" height="' + (LH + 0.4) + '" class="lfs-cured"/>'; });
        // Capa en exposición
        let laser = false;
        if (S.stage === 'expone') {
          S.lpu = S.dir > 0 ? X0 + (X1 - X0) * t : X1 - (X1 - X0) * t;
          const lo = S.dir > 0 ? X0 : S.lpu, hi = S.dir > 0 ? S.lpu : X1;
          sh().seg(S.k).forEach((sg) => { const a = Math.max(sg[0], lo), b = Math.min(sg[1], hi); if (b > a) html += '<rect x="' + a + '" y="' + (pb + S.k * LH) + '" width="' + (b - a) + '" height="' + LH + '" class="lfs-new"/>'; if (S.lpu >= sg[0] && S.lpu <= sg[1]) laser = true; });
        }
        part.innerHTML = html;
        lpu.setAttribute('transform', 'translate(' + S.lpu + ' 0)');
        beam.setAttribute('x1', S.lpu); beam.setAttribute('x2', S.lpu); beam.setAttribute('opacity', laser ? 1 : 0);
        // Película: se flexiona durante la separación
        if (S.stage === 'separa' && S.k > 0) {
          const sg = sh().seg(S.k - 1); const a = sg[0][0], b = sg[sg.length - 1][1]; const amp = Math.sin(Math.PI * t) * 7;
          film.setAttribute('d', 'M156 262 H' + (a - 30) + ' Q' + ((a + b) / 2) + ' ' + (262 - amp * 2) + ' ' + (b + 30) + ' 262 H504');
        } else film.setAttribute('d', 'M156 262 H504');
        // Mezclador
        const mx = S.stage === 'mezcla' ? (t < 0.5 ? 473 - (473 - 162) * ease(t * 2) : 162 + (473 - 162) * ease((t - 0.5) * 2)) : 473;
        mixer.setAttribute('x', mx);
        // Nivel de resina y llenado
        const lvl = S.stage === 'rellena' ? S.level * (1 - e) : S.level;
        resin.setAttribute('y', 232 + lvl); resin.setAttribute('height', 30 - lvl);
        if (S.stage === 'rellena') { drop.setAttribute('opacity', t < 0.85 ? 1 : 0); drop.setAttribute('cy', 166 + ((t * 3) % 1) * (232 + lvl - 166)); } else drop.setAttribute('opacity', 0);
        // Rótulos
        const L = g('lfsLabels'); L.style.display = S.labels ? '' : 'none';
        g('lfsLPlat').setAttribute('y', pb - 30);
        const lp = g('lfsLPart'); lp.setAttribute('x', 222); lp.setAttribute('y', pb + Math.max(1, S.k) * LH * 0.6 + 4); lp.style.display = S.k > 2 ? '' : 'none';
        g('lfsLLpu').setAttribute('x', Math.min(540, Math.max(110, S.lpu)));
        const lb = g('lfsLBeam'); lb.setAttribute('x', S.lpu + 6); lb.style.display = laser ? '' : 'none';
        const lm = g('lfsLMix'); lm.setAttribute('x', mx + 12); lm.style.display = S.stage === 'mezcla' || S.k < 2 ? '' : 'none';
        // Panel
        $('[data-k]', el).textContent = 'Capa ' + Math.min(n, S.k + (S.stage === 'expone' ? 1 : 0)) + ' de ' + n;
        $('[data-m]', el).style.width = (S.k / n * 100).toFixed(1) + '%';
        el.querySelectorAll('[data-s]').forEach((li) => li.classList.toggle('on', li.dataset.s === S.stage));
        const tx = $('[data-txt]', el); if (tx.dataset.cur !== S.stage) { tx.dataset.cur = S.stage; tx.textContent = STAGES[S.stage][1]; }
      }
      function next() {
        const n = sh().n;
        if (S.stage === 'baja') S.stage = 'expone';
        else if (S.stage === 'expone') { S.k++; S.level = Math.min(10, S.level + 0.9); S.stage = 'separa'; }
        else if (S.stage === 'separa') { if (S.k >= n) S.stage = 'fin'; else if (S.k % 5 === 0) S.stage = 'mezcla'; else if (S.k % 7 === 0) S.stage = 'rellena'; else { S.dir *= -1; S.stage = 'expone'; } }
        else if (S.stage === 'mezcla') { if (S.k % 7 === 0 || S.level > 8) S.stage = 'rellena'; else { S.dir *= -1; S.stage = 'expone'; } }
        else if (S.stage === 'rellena') { S.level = 0; S.dir *= -1; S.stage = 'expone'; }
        else if (S.stage === 'fin') { S.playing = false; syncPlay(); S.t = 1; draw(); return; }
        S.t = 0;
      }
      const syncPlay = () => { const b = el.querySelector('[data-a="play"]'); b.innerHTML = ic(S.playing ? 'stop' : 'play', 'sm') + ' <span>' + (S.playing ? 'Pausar' : (S.stage === 'fin' && S.t >= 1 ? 'Repetir' : 'Reproducir')) + '</span>'; };
      const reset = () => { Object.assign(S, { k: 0, stage: 'baja', t: 0, dir: 1, level: 0, lpu: X0 }); draw(); };
      let last = 0, visible = true;
      function frame(ts) {
        if (!el.isConnected) return;
        const dt = last ? Math.min(0.1, (ts - last) / 1000) : 0; last = ts;
        if (S.playing && visible) { S.t += dt * S.speed / DUR[S.stage]; if (S.t >= 1) { S.t = 1; draw(); next(); } draw(); }
        requestAnimationFrame(frame);
      }
      if ('IntersectionObserver' in window) new IntersectionObserver((en) => { visible = en[0].isIntersecting; }).observe(el);
      el.addEventListener('click', (e) => {
        const b = e.target.closest('[data-a]'); if (!b) return;
        if (b.dataset.a === 'play') { if (S.stage === 'fin' && S.t >= 1) reset(); S.playing = !S.playing; }
        else if (b.dataset.a === 'step') { S.playing = false; if (S.stage === 'fin' && S.t >= 1) reset(); else { S.t = 1; draw(); next(); draw(); } }
        else if (b.dataset.a === 'reset') reset();
        syncPlay();
      });
      el.addEventListener('input', (e) => { if (e.target.matches('[data-sp]')) S.speed = +e.target.value; });
      el.addEventListener('change', (e) => { if (e.target.matches('[data-lb]')) { S.labels = e.target.checked; draw(); } if (e.target.matches('[data-sh]')) { S.shape = e.target.value; reset(); } });
      draw(); syncPlay(); requestAnimationFrame(frame);
    }
  });
  H.toolPage(/^\/simulador$/, 'simulador-lfs', 'sim', 'Capítulo 1 · Simulación educativa', 'Simulador del proceso LFS', 'Animación simplificada del principio de estereolitografía de baja fuerza: descenso de la plataforma, exposición con la LPU, separación de la película flexible, mezcla y llenado desde el cartucho.');
})();
