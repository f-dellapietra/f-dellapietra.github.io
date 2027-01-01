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

  // BibTeX, built from the same data as the page
  function bibtex([title, authors, year, journal, doi, arxiv, link], keyOnly) {
    const marks = { '\u0300': '`', '\u0301': "'", '\u0308': '"', '\u030c': 'v ', '\u0303': '~', '\u0327': 'c ' };
    const tex = s => s.normalize('NFD').replace(/(.)([\u0300\u0301\u0303\u0308\u030c\u0327])/g, (_, c, m) => `{\\${marks[m]}${c}}`).replace(/–/g, '--').replace(/’/g, "'").normalize('NFC');
    const names = authors.split(', ').map(a => a.match(/^((?:[A-Z]\.)+) (.*)$/)).map(m => [m[2], m[1].replace(/\.(?=.)/g, '. ')]);
    const plain = s => s.normalize('NFD').replace(/[^A-Za-z]/g, '');
    const word = title.replace(/\$[^$]*\$/g, '').split(/[\s-]+/).find(w => !/^(an?|the|on|some|for|of)$/i.test(w));
    const key = plain(names[0][0]) + (names[1] ? plain(names[1][0]) : '') + year + plain(word || '');
    if (keyOnly) return key;
    // capitals inside the title are protected; formulas are left alone
    const safe = title.split(/(\$[^$]*\$)/).map((s, i) => i % 2 ? s : tex(s.replace(/(^|[\s-])(\p{Lu}[\p{L}\p{M}]*)/gu, (w, p, u, at) => i === 0 && at === 0 ? w : `${p}{${u}}`))).join('');
    const f = [['author', names.map(n => tex(n.join(', '))).join(' and ')], ['title', safe]];
    const m = journal.match(/^(.+?)(?: \((\d+)\))? (\d+), (.+)$/);
    if (m) { f.push(['journal', tex(m[1])]); if (m[2]) f.push(['series', m[2]]); f.push(['volume', m[3]], ['pages', tex(m[4])]); }
    else if (journal) f.push(['journal', tex(journal.replace(/, in press$/, ''))], ['note', 'in press']);
    f.push(['year', year]);
    if (doi) f.push(['doi', doi]); else if (link) f.push(['url', link]);
    if (arxiv) f.push(['eprint', arxiv], ['archivePrefix', 'arXiv']);
    return `@${journal ? 'article' : 'misc'}{${key}${suffix(key, title)},\n${f.map(([k, v]) => `  ${k} = {${v}}`).join(',\n')}\n}`;
  }

  // papers that would get the same key are told apart by a letter
  function suffix(key, title) {
    const same = [...root.querySelectorAll('.bib')].map(b => b.dataset.pub.split('|||')).filter(p => bibtex(p, true) === key);
    return same.length < 2 ? '' : String.fromCharCode(97 + same.findIndex(p => p[0] === title));
  }

  root.addEventListener('click', async e => {
    const copy = e.target.closest('.copy');
    if (copy) {
      const pre = copy.previousElementSibling;
      try { await navigator.clipboard.writeText(pre.textContent); copy.textContent = 'Copied'; }
      catch { getSelection().selectAllChildren(pre); copy.textContent = 'Selected'; }
      setTimeout(() => { copy.textContent = 'Copy'; }, 1500);
      return;
    }
    const b = e.target.closest('.toggle'); if (!b) return;
    const box = document.getElementById(b.getAttribute('aria-controls'));
    box.hidden = !box.hidden;
    b.setAttribute('aria-expanded', !box.hidden);
    if ('bib' in b.dataset) { box.firstElementChild.textContent = bibtex(box.dataset.pub.split('|||')); return; }
    b.textContent = box.hidden ? 'Show abstract' : 'Hide abstract';
    if (!box.hidden && !box.dataset.done && window.MathJax && MathJax.startup) {
      box.dataset.done = 1;
      MathJax.startup.promise.then(() => MathJax.typesetPromise([box]));
    }
  });
})();
