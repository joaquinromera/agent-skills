// Draws the Mermaid diagrams, and leaves a JSON render report in #render-report for check_render.py.
// nav.js has already laid out the chapters; this scrolls back to the linked spot once diagrams have sized.
(function verifiedReview() {
  const report = { done: false, diagrams: { total: 0, ok: 0, failed: [] }, libraries: {}, errors: [] };
  const CLASS_STYLES = {
    bad: 'fill:#dc262626,stroke:#dc2626,stroke-width:2px',
    ok: 'fill:#16a34a26,stroke:#16a34a,stroke-width:2px',
    focus: 'stroke:#2563eb,stroke-width:3px',
  };
  const RECT_COLORS = { bad: 'rgba(220, 38, 38, 0.14)', ok: 'rgba(22, 163, 74, 0.14)', focus: 'rgba(37, 99, 235, 0.12)' };
  const STYLABLE = /^(flowchart|graph|classDiagram|stateDiagram|stateDiagram-v2)$/;

  window.addEventListener('error', (event) => report.errors.push(String(event.message)));

  function diagramType(source) {
    const first = source.split('\n').map((line) => line.trim()).find((line) => line && !line.startsWith('%%'));
    return (first || '').split(/\s+/)[0];
  }

  // `rect bad` in sequence diagrams, and `:::bad` or `class X bad` elsewhere, become real colours.
  function withHighlights(source) {
    const type = diagramType(source);
    if (type === 'sequenceDiagram') {
      return source.replace(/^(\s*)rect\s+(bad|ok|focus)\s*$/gm, (match, indent, name) => `${indent}rect ${RECT_COLORS[name]}`);
    }
    if (!STYLABLE.test(type)) return source;
    const defs = Object.entries(CLASS_STYLES)
      .filter(([name]) => !new RegExp(`^\\s*classDef\\s+${name}\\b`, 'm').test(source))
      .map(([name, style]) => `  classDef ${name} ${style}`);
    return `${source.trimEnd()}\n${defs.join('\n')}\n`;
  }

  function fail(pre, message) {
    const note = document.createElement('div');
    note.className = 'diagram-error';
    note.textContent = `This diagram failed to render: ${message.split('\n')[0]}`;
    pre.before(note);
    report.diagrams.failed.push({ where: pre.dataset.label || '?', error: message.slice(0, 400) });
  }

  async function renderOne(pre, id) {
    try {
      const { svg } = await window.mermaid.render(id, withHighlights(pre.textContent));
      const holder = document.createElement('div');
      holder.className = 'diagram';
      holder.innerHTML = svg;
      pre.replaceWith(holder);
      report.diagrams.ok += 1;
    } catch (error) {
      [`d${id}`, id].forEach((leftover) => document.getElementById(leftover)?.remove());
      fail(pre, String((error && error.message) || error));
    }
  }

  async function renderDiagrams() {
    const sources = [...document.querySelectorAll('pre.mermaid-src')];
    report.diagrams.total = sources.length;
    report.libraries.mermaid = Boolean(window.mermaid);
    if (!window.mermaid) {
      sources.forEach((pre) => fail(pre, 'Mermaid did not load (are you offline?)'));
      return;
    }
    const dark = window.matchMedia('(prefers-color-scheme: dark)').matches;
    window.mermaid.initialize({ startOnLoad: false, securityLevel: 'strict', suppressErrorRendering: true,
      theme: dark ? 'dark' : 'neutral' });
    let counter = 0;
    for (const pre of sources) await renderOne(pre, `vr-mmd-${++counter}`);
  }

  // Every sidebar link must lead to something, and exactly one chapter shows unless the whole page does.
  function checkNavigation() {
    const hrefs = [...document.querySelectorAll('.nav-link')].map((link) => link.getAttribute('href'));
    const chapters = [...document.querySelectorAll('.chapter')];
    report.nav = {
      links: hrefs.length, chapters: chapters.length,
      broken: hrefs.filter((href) => !document.getElementById(href.slice(1))),
      current: chapters.filter((chapter) => chapter.classList.contains('is-current')).length,
      visible: chapters.filter((chapter) => getComputedStyle(chapter).display !== 'none').length,
      onePage: document.documentElement.classList.contains('one-page'),
    };
  }

  function publish() {
    checkNavigation();
    report.done = true;
    document.getElementById('render-report').textContent = JSON.stringify(report);
  }

  renderDiagrams().catch((error) => report.errors.push(String(error)))
    .finally(() => { publish(); if (location.hash && window.reviewNav) window.reviewNav.revealTarget(); });
})();
