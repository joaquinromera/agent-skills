// Chapter navigation: sidebar, previous/next, arrow keys, URL hash and one-page mode.
OTC.nav = (function navigation() {
  const articles = new Map();
  let current = null;
  const onePage = () => document.body.classList.contains('one-page');

  function footer(chapter, i) {
    const prev = OTC.chapters[i - 1];
    const next = OTC.chapters[i + 1];
    return OTC.h('footer', { class: 'chapter-foot' }, chapter.step ? OTC.progress.button(chapter.id) : null,
      OTC.h('span', { class: 'spacer' }),
      prev ? OTC.h('a', { class: 'btn', href: `#${prev.id}` }, `← ${prev.nav}`) : null,
      next ? OTC.h('a', { class: `btn${chapter.step ? '' : ' primary'}`, href: `#${next.id}` }, `${next.nav} →`) : null);
  }

  function renderChapter(chapter, i) {
    return OTC.h('article', { class: 'chapter', id: `ch-${chapter.id}`, hidden: true },
      OTC.h('header', {}, OTC.h('div', { class: 'eyebrow' }, chapter.eyebrow), OTC.h('h1', {}, chapter.title)),
      chapter.build(), footer(chapter, i));
  }

  function navLink(chapter) {
    const number = OTC.index.core.indexOf(chapter.step) + 1;
    const mark = chapter.step ? OTC.h('span', { class: 'nav-mark', 'data-step': chapter.id, 'data-label': number || '' })
      : OTC.h('span', { class: 'nav-dot' });
    return OTC.h('a', { class: 'nav-link', href: `#${chapter.id}`, 'data-chapter': chapter.id }, mark, OTC.h('span', {}, chapter.nav));
  }

  function headings(chapter, previous) {
    const newGroup = !previous || previous.group !== chapter.group;
    const newSub = chapter.sub && (newGroup || previous.sub !== chapter.sub);
    return [newGroup ? OTC.h('div', { class: 'nav-group' }, chapter.group) : null,
      newSub ? OTC.h('div', { class: 'nav-sub' }, chapter.sub) : null];
  }

  function buildSidebar() {
    const sidebar = document.getElementById('sidebar');
    OTC.chapters.forEach((chapter, i) => {
      headings(chapter, OTC.chapters[i - 1]).forEach((heading) => OTC.append(sidebar, heading));
      sidebar.append(navLink(chapter));
    });
  }

  function build() {
    const content = document.getElementById('content');
    OTC.chapters.forEach((chapter, i) => {
      const article = renderChapter(chapter, i);
      articles.set(chapter.id, article);
      content.append(article);
    });
    buildSidebar();
    const { repo, head } = OTC.changes;
    document.getElementById('topbar-title').append((OTC.tour.meta || {}).title || 'Walkthrough',
      OTC.h('small', {}, `${repo.remote || repo.name} · ${head.branch || head.short}`));
  }

  function markActive(id) {
    document.querySelectorAll('.nav-link').forEach((link) => link.classList.toggle('is-active', link.dataset.chapter === id));
  }

  function show(id) {
    current = articles.has(id) ? id : OTC.chapters[0].id;
    markActive(current);
    document.body.classList.remove('nav-open');
    if (onePage()) {
      articles.get(current).scrollIntoView();
      return;
    }
    articles.forEach((article, key) => { article.hidden = key !== current; });
    window.scrollTo(0, 0);
  }

  const go = (id) => { location.hash = id; };

  function setOnePage(on) {
    document.body.classList.toggle('one-page', on);
    articles.forEach((article, key) => { article.hidden = !on && key !== current; });
    document.getElementById('layout-toggle').textContent = on ? 'One chapter at a time' : 'One page';
    OTC.store.set('otc:one-page', on);
  }

  function onKey(event) {
    if (event.metaKey || event.ctrlKey || event.altKey || onePage() || OTC.lightbox.isOpen()) return;
    if (/^(INPUT|TEXTAREA|SELECT)$/.test(event.target.tagName)) return;
    const i = OTC.chapters.findIndex((chapter) => chapter.id === current);
    const target = { ArrowRight: OTC.chapters[i + 1], ArrowLeft: OTC.chapters[i - 1] }[event.key];
    if (target) go(target.id);
  }

  function refreshMarks() {
    document.querySelectorAll('.nav-mark').forEach((mark) => {
      const state = OTC.progress.state(mark.dataset.step);
      mark.dataset.state = state;
      mark.textContent = { done: '✓', stale: '!' }[state] || mark.dataset.label;
    });
    const { done, stale, total } = OTC.progress.counts();
    document.getElementById('progress-fill').style.width = `${total ? (100 * done) / total : 0}%`;
    document.getElementById('progress-label').textContent = `${done}/${total} understood${stale ? ` · ${stale} to re-check` : ''}`;
  }

  function start() {
    window.addEventListener('hashchange', () => show(location.hash.slice(1)));
    document.addEventListener('keydown', onKey);
    document.getElementById('layout-toggle').addEventListener('click', () => setOnePage(!onePage()));
    document.getElementById('menu-toggle').addEventListener('click', () => document.body.classList.toggle('nav-open'));
    OTC.progress.onChange(refreshMarks);
    refreshMarks();
    show(location.hash.slice(1));
    if (OTC.store.get('otc:one-page', false)) setOnePage(true);
  }

  return { build, start, go };
})();
