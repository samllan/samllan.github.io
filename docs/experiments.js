'use strict';

const SVG_NS = 'http://www.w3.org/2000/svg';
function svgNode(tag, attrs, parent) {
  const item = document.createElementNS(SVG_NS, tag);
  for (const [k, v] of Object.entries(attrs)) item.setAttribute(k, String(v));
  if (parent) parent.append(item);
  return item;
}

// 1. Generic accessible tab & view switcher (used across PhD, Tuberculosis, Morrow, Lorbefor)
document.querySelectorAll('[data-tab-group]').forEach(group => {
  const buttons = [...group.querySelectorAll('[data-tab-target]')];
  const panels = [...group.querySelectorAll('[data-tab-content]')];
  function select(id) {
    buttons.forEach(b => {
      const active = b.dataset.tabTarget === id;
      b.setAttribute('aria-selected', String(active));
      b.setAttribute('aria-pressed', String(active));
    });
    panels.forEach(p => { p.hidden = p.dataset.tabContent !== id; });
  }
  buttons.forEach(b => b.addEventListener('click', () => select(b.dataset.tabTarget)));
});

// 2. Reusable before/after reveal sliders (Lane detection + PhD Patch Score Overlay)
document.querySelectorAll('[data-reveal-slider]').forEach(slider => {
  const overlay = document.querySelector(slider.dataset.revealSlider);
  const out = slider.dataset.revealOut ? document.querySelector(slider.dataset.revealOut) : null;
  if (!overlay) return;
  const apply = val => {
    const n = Number(val);
    slider.value = String(n);
    overlay.style.clipPath = `inset(0 ${100 - n}% 0 0)`;
    if (out) out.textContent = `${n}%`;
  };
  slider.addEventListener('input', () => apply(slider.value));
  const container = slider.closest('.interactive-box, .experiment, .tab-panel');
  if (container) {
    container.querySelectorAll('[data-reveal-preset]').forEach(btn => {
      btn.addEventListener('click', () => apply(btn.dataset.revealPreset));
    });
  }
  apply(slider.value);
});

// 3. Interactive seasonal Fourier curve + overfitting / next-year error demo (Weather)
const fourierSvg = document.querySelector('#fourier');
if (fourierSvg) {
  const slider = document.querySelector('#harmonics');
  const noiseToggle = document.querySelector('#weather-noise');
  const countOut = document.querySelector('#harmonic-count');
  const fitOut = document.querySelector('#weather-fit-err');
  const nextOut = document.querySelector('#weather-next-err');

  // Underlying smooth seasonal shape (3 true harmonics) + two distinct yearly weather realisations.
  const trueShape = x => 0.56 * Math.sin(x - 1.35) + 0.21 * Math.cos(2 * x + 0.32) + 0.10 * Math.sin(3 * x - 0.9);
  const N = 48;
  const xs = Array.from({ length: N }, (_, i) => (i / N) * Math.PI * 2);
  // Deterministic year-1 (observed) and year-2 (held-out) high-frequency anomalies (orthogonal on harmonics 4..6)
  const noise1 = xs.map((x, i) => 0.085 * Math.sin(4 * x + 0.3) + 0.08 * Math.cos(5 * x - 0.5) + 0.07 * Math.sin(6 * x + 0.9) + 0.03 * Math.sin(11 * i));
  const noise2 = xs.map((x, i) => -0.065 * Math.sin(4 * x + 0.3) - 0.075 * Math.cos(5 * x - 0.5) - 0.06 * Math.sin(6 * x + 0.9) + 0.04 * Math.cos(7 * x));
  const year1 = xs.map((x, i) => trueShape(x) + noise1[i]);
  const year2 = xs.map((x, i) => trueShape(x) + noise2[i]);

  function fitFourier(ys, k) {
    const a0 = ys.reduce((s, v) => s + v, 0) / N;
    const ak = [], bk = [];
    for (let h = 1; h <= k; h++) {
      let ca = 0, cb = 0;
      for (let i = 0; i < N; i++) {
        ca += ys[i] * Math.cos(h * xs[i]);
        cb += ys[i] * Math.sin(h * xs[i]);
      }
      ak.push((2 / N) * ca);
      bk.push((2 / N) * cb);
    }
    return x => {
      let sum = a0;
      for (let h = 1; h <= k; h++) sum += ak[h - 1] * Math.cos(h * x) + bk[h - 1] * Math.sin(h * x);
      return sum;
    };
  }

  function rmse(fn, ys) {
    const mse = ys.reduce((s, y, i) => s + (fn(xs[i]) - y) ** 2, 0) / ys.length;
    return Math.sqrt(mse);
  }

  function drawFourier() {
    fourierSvg.replaceChildren();
    const k = Number(slider.value);
    const withNoise = noiseToggle ? noiseToggle.checked : true;
    countOut.textContent = String(k);
    const target = withNoise ? year1 : xs.map(trueShape);
    const fitted = fitFourier(target, k);

    const W = 860, H = 310, padL = 34, padR = 20, padT = 22, padB = 34;
    const xOf = rad => padL + (rad / (Math.PI * 2)) * (W - padL - padR);
    const yOf = v => padT + ((1.05 - v) / 2.1) * (H - padT - padB);

    for (let row = 0; row <= 4; row++) {
      const y = padT + (row / 4) * (H - padT - padB);
      svgNode('line', { x1: padL, y1: y, x2: W - padR, y2: y, stroke: '#e1e2d8' }, fourierSvg);
    }

    // Smooth true cycle reference
    const smoothD = Array.from({ length: 241 }, (_, i) => {
      const x = (i / 240) * Math.PI * 2;
      return `${i ? 'L' : 'M'}${xOf(x).toFixed(1)},${yOf(trueShape(x)).toFixed(1)}`;
    }).join(' ');
    svgNode('path', { d: smoothD, fill: 'none', stroke: '#a9a598', 'stroke-width': 2.5, 'stroke-dasharray': '6 5' }, fourierSvg);

    // Noisy year observations when enabled
    if (withNoise) {
      xs.forEach((x, i) => {
        svgNode('circle', { cx: xOf(x), cy: yOf(year1[i]), r: 3.3, fill: '#b4643a', opacity: 0.72 }, fourierSvg);
      });
    }

    // Fitted Fourier curve
    const fitD = Array.from({ length: 241 }, (_, i) => {
      const x = (i / 240) * Math.PI * 2;
      return `${i ? 'L' : 'M'}${xOf(x).toFixed(1)},${yOf(fitted(x)).toFixed(1)}`;
    }).join(' ');
    svgNode('path', { d: fitD, fill: 'none', stroke: '#345743', 'stroke-width': 3.5, 'stroke-linecap': 'round' }, fourierSvg);

    ['Jan', 'Apr', 'Jul', 'Oct', 'Jan'].forEach((m, i) => {
      const t = svgNode('text', {
        x: padL + (i / 4) * (W - padL - padR),
        y: H - 8,
        fill: '#5a6357',
        'font-size': 12,
        'text-anchor': i === 4 ? 'end' : i === 0 ? 'start' : 'middle',
      }, fourierSvg);
      t.textContent = m;
    });

    if (fitOut && nextOut) {
      fitOut.textContent = rmse(fitted, target).toFixed(3);
      nextOut.textContent = rmse(fitted, withNoise ? year2 : xs.map(trueShape)).toFixed(3);
    }
  }

  slider.addEventListener('input', drawFourier);
  noiseToggle?.addEventListener('change', drawFourier);
  drawFourier();
}

// 4. Interactive Word Map neighbourhood explorer (Words)
const wordBox = document.querySelector('#word-explorer');
if (wordBox) {
  const SENSES = {
    timepiece: {
      label: 'A timepiece',
      centre: 'watch',
      neighbours: ['wristwatch', 'stopwatch', 'digital watch', 'pocket watch', 'chronograph', 'clock'],
      hops: {
        wristwatch: ['strap', 'dial', 'timepiece', 'bracelet'],
        stopwatch: ['timer', 'chronometer', 'lap', 'split'],
        'digital watch': ['LCD', 'alarm', 'quartz', 'timer'],
        'pocket watch': ['chain', 'fob', 'antique', 'timepiece'],
        chronograph: ['tachymeter', 'stopwatch', 'precision', 'dial'],
        clock: ['wall clock', 'pendulum', 'chime', 'hour'],
      },
    },
    vigil: {
      label: 'Keeping watch',
      centre: 'watch',
      neighbours: ['vigil', 'attention', 'scrutiny', 'supervision', 'guard', 'lookout'],
      hops: {
        vigil: ['night watch', 'surveillance', 'patrol', 'sentry'],
        attention: ['focus', 'alertness', 'heed', 'awareness'],
        scrutiny: ['inspection', 'audit', 'examination', 'review'],
        supervision: ['oversight', 'guidance', 'monitoring', 'care'],
        guard: ['sentry', 'sentinel', 'patrol', 'ward'],
        lookout: ['observer', 'spotter', 'scout', 'vantage'],
      },
    },
    observe: {
      label: 'To look at',
      centre: 'watch',
      neighbours: ['inspect', 'observe', 'follow', 'view', 'take notice', 'witness'],
      hops: {
        inspect: ['examine', 'check', 'audit', 'scan'],
        observe: ['notice', 'study', 'monitor', 'perceive'],
        follow: ['track', 'trace', 'keep up with', 'attend'],
        view: ['behold', 'survey', 'see', 'regard'],
        'take notice': ['register', 'spot', 'heed', 'note'],
        witness: ['see', 'attest', 'observe', 'experience'],
      },
    },
    care: {
      label: 'To look after',
      centre: 'watch',
      neighbours: ['attend', 'care for', 'mind', 'tend', 'protect', 'be on the lookout'],
      hops: {
        attend: ['assist', 'serve', 'wait on', 'see to'],
        'care for': ['nurture', 'support', 'look after', 'tend'],
        mind: ['babysit', 'supervise', 'watch over', 'keep'],
        tend: ['cultivate', 'nurse', 'maintain', 'look after'],
        protect: ['shield', 'safeguard', 'defend', 'guard'],
        'be on the lookout': ['stay alert', 'watch out', 'anticipate', 'guard'],
      },
    },
  };

  let currentSense = 'timepiece';
  let pickedWord = null;
  const clusterEl = wordBox.querySelector('#word-cluster');
  const hopEl = wordBox.querySelector('#word-hop');

  function renderWords() {
    const s = SENSES[currentSense];
    wordBox.querySelectorAll('[data-sense]').forEach(b => {
      b.setAttribute('aria-pressed', String(b.dataset.sense === currentSense));
    });
    clusterEl.replaceChildren(...s.neighbours.map(w => {
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'word-node' + (pickedWord === w ? ' active' : '');
      btn.textContent = w;
      btn.addEventListener('click', () => { pickedWord = w; renderWords(); });
      return btn;
    }));
    if (pickedWord && s.hops[pickedWord]) {
      hopEl.textContent = `Path: watch → ${pickedWord} → ${s.hops[pickedWord].join(', ')}`;
    } else {
      hopEl.textContent = 'Select any neighbour above to step one hop further along the graph.';
    }
  }

  wordBox.querySelectorAll('[data-sense]').forEach(btn => {
    btn.addEventListener('click', () => { currentSense = btn.dataset.sense; pickedWord = null; renderWords(); });
  });
  renderWords();
}

// 5. Music Note Rain — playable falling piano notes with tempo control
const rain = document.querySelector('#rain');
if (rain) {
  const play = document.querySelector('#play');
  const reset = document.querySelector('#reset');
  const status = document.querySelector('#music-status');
  let notes = [], duration = 24, position = 0, base = 0, speed = 1, running = false, ctx, active = [];
  const low = 36, high = 84, width = 900 / (high - low + 1);

  function stopAudio() {
    for (const voice of active) { try { voice.stop(); } catch {} }
    active = [];
  }

  function draw() {
    rain.replaceChildren();
    for (let pitch = low; pitch <= high; pitch++) {
      const black = [1, 3, 6, 8, 10].includes(pitch % 12);
      const x = (pitch - low) * width;
      svgNode('line', { x1: x, y1: 15, x2: x, y2: 308, stroke: '#ffffff0d' }, rain);
      const sounding = running && notes.some(n => n.pitch === pitch && n.start <= position && n.start + n.duration > position);
      svgNode('rect', { x: x + 1, y: 310, width: width - 2, height: 42, rx: 2, fill: sounding ? '#bce5d7' : black ? '#55505f' : '#ece6f0' }, rain);
    }
    for (const note of notes) {
      const bottom = 310 - (note.start - position) * 62;
      const h = Math.max(4, note.duration * 62);
      if (bottom < 0 || bottom - h > 310) continue;
      svgNode('rect', {
        x: (note.pitch - low) * width + 2,
        y: Math.max(4, bottom - h),
        width: width - 4,
        height: Math.max(0, Math.min(310, bottom) - Math.max(4, bottom - h)),
        rx: 3,
        fill: note.pitch < 60 ? '#98cdbb' : '#d4b8ef',
      }, rain);
    }
    svgNode('line', { x1: 0, y1: 309, x2: 900, y2: 309, stroke: '#e3d2a9', 'stroke-width': 2 }, rain);
    if (running) {
      position = Math.min(duration, (ctx.currentTime - base) * speed);
      status.textContent = `${position.toFixed(1)} / ${duration} s · ${speed}×`;
      if (position >= duration) {
        running = false;
        position = 0;
        play.textContent = 'Play again';
        stopAudio();
      } else {
        requestAnimationFrame(draw);
      }
    }
  }

  function schedule() {
    for (const n of notes) {
      if (n.start + n.duration <= position) continue;
      const start = ctx.currentTime + Math.max(0, n.start - position) / speed;
      const length = Math.max(0.02, (n.duration - Math.max(0, position - n.start)) / speed);
      const voice = ctx.createOscillator();
      const gain = ctx.createGain();
      voice.type = 'triangle';
      voice.frequency.value = 440 * Math.pow(2, (n.pitch - 69) / 12);
      gain.gain.setValueAtTime(0, start);
      gain.gain.linearRampToValueAtTime(0.07, start + 0.02);
      gain.gain.exponentialRampToValueAtTime(0.001, start + length + 0.12);
      voice.connect(gain);
      gain.connect(ctx.destination);
      voice.onended = () => { voice.disconnect(); gain.disconnect(); active = active.filter(v => v !== voice); };
      voice.start(start);
      voice.stop(start + length + 0.15);
      active.push(voice);
    }
  }

  document.querySelectorAll('[data-tempo]').forEach(btn => {
    btn.addEventListener('click', () => {
      speed = Number(btn.dataset.tempo);
      document.querySelectorAll('[data-tempo]').forEach(b => b.setAttribute('aria-pressed', String(b === btn)));
      if (running) {
        stopAudio();
        base = ctx.currentTime - position / speed;
        schedule();
      } else {
        status.textContent = `${duration} s · ${speed}×`;
      }
    });
  });

  play.addEventListener('click', async () => {
    try {
      if (running) {
        position = Math.min(duration, (ctx.currentTime - base) * speed);
        running = false;
        stopAudio();
        play.textContent = 'Resume';
        draw();
        return;
      }
      ctx ??= new AudioContext();
      await ctx.resume();
      base = ctx.currentTime - position / speed;
      running = true;
      schedule();
      play.textContent = 'Pause';
      draw();
    } catch {
      running = false;
      status.textContent = 'Audio unavailable in this browser.';
      play.textContent = 'Play';
    }
  });

  reset.addEventListener('click', () => {
    running = false;
    position = 0;
    stopAudio();
    play.textContent = 'Play';
    status.textContent = `${duration} s · ${speed}×`;
    draw();
  });

  document.addEventListener('visibilitychange', () => {
    if (document.hidden && running) {
      position = Math.min(duration, (ctx.currentTime - base) * speed);
      running = false;
      stopAudio();
      play.textContent = 'Resume';
    }
  });

  fetch('../assets/music-demo.json')
    .then(r => { if (!r.ok) throw Error(); return r.json(); })
    .then(data => {
      notes = data.notes;
      duration = data.duration;
      play.disabled = false;
      play.textContent = 'Play';
      status.textContent = `${duration} s · 1×`;
      draw();
    })
    .catch(() => {
      status.textContent = 'Could not load piece.';
      play.textContent = 'Unavailable';
    });
}
