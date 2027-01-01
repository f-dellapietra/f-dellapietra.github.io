// Plucked string, after mathmusic-unina.github.io. Plucked at p (0<p<1), the n-th
// harmonic has amplitude proportional to sin(n pi p)/n^2.
(() => {
  const L = 760, N = 12, F = 196;
  const svg = document.getElementById('string'), wire = document.getElementById('wire');
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  let t0 = 0, amp = [], frame = 0, ac, out;

  function shape(t) {
    let d = '';
    for (let i = 0; i <= 152; i++) {
      const x = i / 152; let y = 0;
      for (let n = 1; n <= N; n++) y += amp[n] * Math.sin(n * Math.PI * x) * Math.cos(2 * Math.PI * 1.1 * n * t) * Math.exp(-t * (.45 + .12 * n));
      d += (i ? 'L' : 'M') + (L * x).toFixed(1) + ' ' + (-y).toFixed(2);
    }
    return d;
  }
  function step(now) {
    const t = Math.max(0, (now - t0) / 1000);
    if (t > 9) { wire.setAttribute('d', 'M0 0H760'); frame = 0; return; }
    wire.setAttribute('d', shape(t)); frame = requestAnimationFrame(step);
  }
  function pluck(p, h) {
    for (let n = 1; n <= N; n++) amp[n] = 2 * h / (n * n * Math.PI * Math.PI * p * (1 - p)) * Math.sin(n * Math.PI * p);
    t0 = performance.now(); if (!frame) frame = requestAnimationFrame(step);
  }
  function sound(p) {
    const AC = window.AudioContext || window.webkitAudioContext; if (!AC) return;
    ac = ac || new AC(); ac.resume();
    const now = ac.currentTime + .01;
    if (out) out.gain.setTargetAtTime(0, now, .02);
    out = ac.createGain(); out.gain.value = .22; out.connect(ac.destination);
    for (let n = 1; n <= N; n++) {
      const a = Math.abs(Math.sin(n * Math.PI * p)) / n, len = 2.6 / (1 + .25 * n);
      if (a < .001) continue;
      const o = ac.createOscillator(), g = ac.createGain();
      o.frequency.value = F * n; g.gain.setValueAtTime(0, now); g.gain.linearRampToValueAtTime(a, now + .006);
      g.gain.setTargetAtTime(0, now + .006, len / 2); o.connect(g).connect(out); o.start(now); o.stop(now + 6);
    }
  }
  function play(p) { p = Math.min(.95, Math.max(.05, p)); if (!still) pluck(p, 68); sound(p); }
  svg.addEventListener('click', e => { const r = svg.getBoundingClientRect(); play(((e.clientX - r.left) / r.width * 768 - 4) / L); });
  svg.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); if (!e.repeat) play(.3); } });
})();
