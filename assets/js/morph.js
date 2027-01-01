// Domain to disc: r_s^2 = (1-s) r^2 + s R^2 around the maximum point of u.
// The area of every level set is the same for all s, and the level sets stay nested.
(() => {
  const svg = document.getElementById('morph'), bar = document.getElementById('morph-s'), g = svg.querySelector('g');
  const paths = [...g.children], { centre, r } = LEVELS, m = r[0].length;
  const R2 = r.map(q => q.reduce((a, v) => a + v * v, 0) / m), start = paths.map(p => p.getAttribute('d')), place = g.getAttribute('transform');
  const dir = Array.from({ length: m }, (_, k) => [Math.cos(2 * Math.PI * k / m), -Math.sin(2 * Math.PI * k / m)]);
  function draw(s) {
    if (!s) { paths.forEach((p, i) => p.setAttribute('d', start[i])); g.setAttribute('transform', place); return; }
    g.setAttribute('transform', `translate(${-(1 - s) * centre[0]} ${(1 - s) * centre[1]})`);
    paths.forEach((p, i) => p.setAttribute('d', 'M' + r[i].map((v, k) => {
      const q = Math.sqrt((1 - s) * v * v + s * R2[i]);
      return (q * dir[k][0]).toFixed(1) + ' ' + (q * dir[k][1]).toFixed(1);
    }).join('L') + 'Z'));
  }
  bar.hidden = false;
  bar.addEventListener('input', () => draw(+bar.value));
  draw(+bar.value);
})();
