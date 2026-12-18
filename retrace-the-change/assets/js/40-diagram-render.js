// Renders Mermaid sources to SVG, one at a time, adding the standard highlight classes.
OTC.render = (function diagramRendering() {
  const jobs = [];
  const report = { total: 0, ok: 0, failed: [] };
  let counter = 0;
  const CLASS_STYLES = {
    added: 'fill:#16a34a2e,stroke:#16a34a,stroke-width:2px',
    removed: 'fill:#dc262624,stroke:#dc2626,stroke-width:2px,stroke-dasharray:6 4',
    changed: 'fill:#d977062e,stroke:#d97706,stroke-width:2px',
    focus: 'stroke:#2563eb,stroke-width:3px',
  };
  const RECT_COLORS = {
    added: 'rgba(22, 163, 74, 0.14)', removed: 'rgba(220, 38, 38, 0.12)',
    changed: 'rgba(217, 119, 6, 0.14)', focus: 'rgba(37, 99, 235, 0.12)',
  };
  const STYLABLE = /^(flowchart|graph|classDiagram|stateDiagram|stateDiagram-v2)$/;

  function diagramType(source) {
    const first = source.split('\n').map((line) => line.trim()).find((line) => line && !line.startsWith('%%'));
    return (first || '').split(/\s+/)[0];
  }

  // `rect added` in sequence diagrams and `:::added` / `class X added` elsewhere become real colours.
  function withHighlights(source) {
    const type = diagramType(source);
    if (type === 'sequenceDiagram') {
      return source.replace(/^(\s*)rect\s+(added|removed|changed|focus)\s*$/gm,
        (match, indent, name) => `${indent}rect ${RECT_COLORS[name]}`);
    }
    if (!STYLABLE.test(type)) return source;
    const defs = Object.entries(CLASS_STYLES)
      .filter(([name]) => !new RegExp(`^\\s*classDef\\s+${name}\\b`, 'm').test(source))
      .map(([name, style]) => `  classDef ${name} ${style}`);
    return `${source.trimEnd()}\n${defs.join('\n')}\n`;
  }

  function usedHighlights(source) {
    return Object.keys(CLASS_STYLES).filter((name) => new RegExp(
      `(:::${name}\\b)|(^\\s*(class|cssClass)\\s.*\\b${name}\\s*;?\\s*$)|(^\\s*rect\\s+${name}\\s*$)`, 'm').test(source));
  }

  function queue(source, target, label, onRender) {
    jobs.push({ source, target, label, onRender });
    target.classList.add('is-pending');
    report.total += 1;
  }

  function configure() {
    mermaid.initialize({
      startOnLoad: false, securityLevel: 'strict', suppressErrorRendering: true,
      theme: OTC.theme.isDark() ? 'dark' : 'neutral', fontFamily: getComputedStyle(document.body).fontFamily,
    });
  }

  async function renderAll() {
    report.ok = 0;
    report.failed = [];
    if (!window.mermaid) {
      jobs.forEach((job) => fail(job, new Error('Mermaid did not load (are you offline?)')));
      return report;
    }
    configure();
    for (const job of jobs) await renderJob(job);
    document.dispatchEvent(new Event('otc:diagrams-rendered'));
    return report;
  }

  async function renderJob(job) {
    const id = `otc-mmd-${++counter}`;
    try {
      const { svg, bindFunctions } = await mermaid.render(id, withHighlights(job.source));
      job.target.innerHTML = svg;
      if (bindFunctions) bindFunctions(job.target);
      if (job.onRender) job.onRender(job.target);
      report.ok += 1;
    } catch (error) {
      [`d${id}`, id].forEach((leftover) => document.getElementById(leftover)?.remove());
      fail(job, error);
    }
    job.target.classList.remove('is-pending');
  }

  function fail(job, error) {
    const message = String((error && error.message) || error);
    job.target.replaceChildren(OTC.h('div', { class: 'diagram-error' },
      OTC.h('strong', {}, 'This diagram failed to render. '), message.split('\n')[0],
      OTC.h('pre', {}, job.source)));
    report.failed.push({ where: job.label, error: message.slice(0, 400) });
  }

  return { queue, renderAll, usedHighlights };
})();

// Mermaid caps each SVG at its natural width with an inline max-width; the viewBox is the fallback.
OTC.svgWidth = function svgWidth(svg) {
  const capped = parseFloat(svg.style.maxWidth);
  if (capped) return capped;
  const viewBox = svg.viewBox && svg.viewBox.baseVal;
  return (viewBox && viewBox.width) || 600;
};
