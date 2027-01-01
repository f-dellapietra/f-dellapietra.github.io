# f-dellapietra.github.io

Sito personale, pubblicato con GitHub Pages (Jekyll) dal ramo `main`. Ogni modifica salvata aggiorna il sito in un paio di minuti.

- `_data/publications.yml`: elenco delle pubblicazioni. Per aggiungere un lavoro basta una voce in cima al file: numerazione, conteggi, anni, filtri e "Latest papers" della home si aggiornano da soli.
- `_data/talks.yml`: convegni e seminari. Per un impegno futuro aggiungere `upcoming: true`: compare in cima a Talks e in home; a cose fatte si cancella la riga.
- `_data/topics.yml`: argomenti dei filtri; `_data/nav.yml`: voci del menu.
- `index.html`, `research.html`, `teaching.html`, `outreach.html`, `publications.html`, `talks.html`, `service.html`: testi delle pagine.
- `assets/css/style.css`: stile; `assets/img/portrait.jpg`: foto.
- `scripts/level_sets.py`: genera la figura dei livelli (autofunzione di Dirichlet e riordinamento).
- `scripts/theme_figures.py`: genera le figure dei temi nella pagina Research (`_includes/fig-*.svg`).
- `assets/js/string.js`: corda che suona nella pagina Outreach; `assets/img/preview.png`: anteprima del link.
