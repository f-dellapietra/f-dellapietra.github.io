(() => {
  const root = document.getElementById('pubs');
  const slug = s => s.toLowerCase().replace(/\s+/g, '-');
  const buttons = [...root.querySelectorAll('[data-filter]')], all = buttons[0];
  const pubs = [...root.querySelectorAll('.pub[data-tags]')].map(el => ({ el, tags: el.dataset.tags.split('|') }));
  const active = new Set();

  function update() {
    let n = 0;
    for (const { el, tags } of pubs) {
      const ok = [...active].every(t => tags.includes(t));
      el.hidden = !ok; if (ok) n++;
    }
    root.querySelectorAll('.year').forEach(y => { y.hidden = !y.querySelector('.pub:not([hidden])'); });
    buttons.forEach(b => b.setAttribute('aria-pressed', b === all ? !active.size : active.has(b.dataset.filter)));
    root.querySelector('.summary').textContent = active.size ? `Showing ${n} of ${pubs.length} publications.` : `Showing all ${n} publications.`;
    root.querySelector('.none').hidden = n > 0;
  }
  buttons.forEach(b => b.addEventListener('click', () => {
    const t = b.dataset.filter;
    if (b === all) active.clear(); else if (!active.delete(t)) active.add(t);
    update();
  }));

  // publications.html#optimal-insulation opens the page already filtered
  function fromHash() {
    const b = buttons.find(b => b !== all && slug(b.dataset.filter) === location.hash.slice(1));
    if (b) { active.clear(); active.add(b.dataset.filter); update(); }
  }
  addEventListener('hashchange', fromHash); fromHash();

  root.addEventListener('click', e => {
    const b = e.target.closest('.toggle'); if (!b) return;
    const box = document.getElementById(b.getAttribute('aria-controls'));
    box.hidden = !box.hidden;
    b.setAttribute('aria-expanded', !box.hidden);
    b.textContent = box.hidden ? 'Show abstract' : 'Hide abstract';
    if (!box.hidden && !box.dataset.done && window.MathJax && MathJax.startup) {
      box.dataset.done = 1;
      MathJax.startup.promise.then(() => MathJax.typesetPromise([box]));
    }
  });
})();
