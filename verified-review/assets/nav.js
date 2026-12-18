// Navigation: one chapter at a time or the whole report, the sidebar, previous/next keys and the URL hash.
// Runs before Mermaid loads so the page is laid out right away. If anything here fails, the page falls
// back to a single long page, which is how it reads without JavaScript.
(function navigation() {
  const ONE_PAGE_KEY = 'verified-review:one-page';
  const root = document.documentElement;
  const chapters = [...document.querySelectorAll('.chapter')];
  const links = [...document.querySelectorAll('.nav-link')];
  const sidebar = document.getElementById('sidebar');
  const layoutButton = document.getElementById('layout-toggle');
  let current = null;

  const onePage = () => root.classList.contains('one-page');
  const idOf = (chapter) => chapter.dataset.chapter;

  function storage(action) {
    try { return action(window.localStorage); } catch (error) { return null; }
  }

  function openAncestors(node) {
    for (let up = node; up; up = up.parentElement) {
      if (up.tagName === 'DETAILS') up.open = true;
    }
  }

  function keepInView(link) {
    const top = link.offsetTop;
    const outside = top < sidebar.scrollTop || top + link.offsetHeight > sidebar.scrollTop + sidebar.clientHeight;
    if (outside) sidebar.scrollTop = Math.max(0, top - sidebar.clientHeight / 3);
  }

  function markLink(link, active) {
    link.classList.toggle('is-active', active);
    if (!active) { link.removeAttribute('aria-current'); return; }
    link.setAttribute('aria-current', 'true');
    openAncestors(link);
    keepInView(link);
  }

  function select(chapter) {
    current = chapter;
    chapters.forEach((other) => other.classList.toggle('is-current', other === chapter));
    links.forEach((link) => markLink(link, link.dataset.chapter === idOf(chapter)));
    openAncestors(chapter);
    document.body.classList.remove('nav-open');
  }

  // The chapter that holds the element; for a group heading, the chapter that follows it.
  function chapterFor(target) {
    if (!target) return null;
    return target.closest('.chapter')
      || chapters.find((chapter) => target.compareDocumentPosition(chapter) & Node.DOCUMENT_POSITION_FOLLOWING)
      || null;
  }

  function hashTarget() {
    const id = decodeURIComponent(location.hash.slice(1));
    return id ? document.getElementById(id) : null;
  }

  // One page: scroll to the target. One chapter: only to a spot inside it, never to the chapter's own anchor.
  function scrollsToTarget(target) {
    if (!target) return false;
    return onePage() || (current.contains(target) && target.id !== idOf(current));
  }

  function revealTarget() {
    const target = hashTarget();
    openAncestors(target || current);
    if (scrollsToTarget(target)) target.scrollIntoView({ block: 'start' });
    else if (!onePage()) window.scrollTo(0, 0);
  }

  function route() {
    select(chapterFor(hashTarget()) || current || chapters[0]);
    revealTarget();
  }

  function setOnePage(on) {
    root.classList.toggle('one-page', on);
    layoutButton.textContent = on ? 'One chapter at a time' : 'One page';
    storage((store) => store.setItem(ONE_PAGE_KEY, on ? '1' : '0'));
    if (on) current.scrollIntoView({ block: 'start' });
    else window.scrollTo(0, 0);
  }

  function onKey(event) {
    if (event.key === 'Escape') document.body.classList.remove('nav-open');
    const step = { ArrowLeft: -1, ArrowRight: 1 }[event.key];
    const typing = /^(INPUT|TEXTAREA|SELECT)$/.test(event.target.tagName);
    if (!step || typing || onePage() || event.metaKey || event.ctrlKey || event.altKey) return;
    const next = chapters[chapters.indexOf(current) + step];
    if (next) location.hash = idOf(next);
  }

  // In the one-page layout, the sidebar follows the chapter near the top of the window.
  function followScrolling() {
    const nearTop = new Set();
    const observer = new IntersectionObserver((entries) => {
      entries.forEach((entry) => (entry.isIntersecting ? nearTop.add(entry.target) : nearTop.delete(entry.target)));
      const first = chapters.find((chapter) => nearTop.has(chapter));
      if (onePage() && first && first !== current) select(first);
    }, { rootMargin: '-64px 0px -70% 0px' });
    chapters.forEach((chapter) => observer.observe(chapter));
  }

  function start() {
    root.classList.toggle('one-page', storage((store) => store.getItem(ONE_PAGE_KEY)) === '1');
    layoutButton.textContent = onePage() ? 'One chapter at a time' : 'One page';
    layoutButton.addEventListener('click', () => setOnePage(!onePage()));
    document.getElementById('menu-toggle').addEventListener('click', () => document.body.classList.toggle('nav-open'));
    document.getElementById('content').addEventListener('click', () => document.body.classList.remove('nav-open'));
    window.addEventListener('hashchange', route);
    // The browser scrolls to the fragment itself just before load, which undoes the chapter's start.
    window.addEventListener('load', () => { if (location.hash) revealTarget(); });
    document.addEventListener('keydown', onKey);
    route();
    followScrolling();
  }

  try {
    start();
    window.reviewNav = { revealTarget };
  } catch (error) {
    root.classList.remove('js');
    console.error('verified-review navigation failed; showing one page', error);
  }
})();
