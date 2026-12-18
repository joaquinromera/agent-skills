// A diagram card: before/after panes the reader can flip between or see side by side.
OTC.diagramCard = (function diagramCards() {
  const KIND_LABELS = {
    module: 'Module diagram', class: 'Class diagram', sequence: 'Sequence diagram', flow: 'Flowchart',
    state: 'State diagram', er: 'Data model', 'data-flow': 'Data flow', other: 'Diagram',
  };
  const MODES = [['before', 'Before'], ['after', 'After'], ['both', 'Both']];
  const PANE_CHROME = 70; // padding and borders around each pane's SVG, in px
  const LEGEND = { added: 'Added', removed: 'Removed', changed: 'Changed', focus: 'Look here' };

  function panesFor(diagram) {
    if (diagram.diagram) return [{ key: 'single', label: '', source: diagram.diagram }];
    return MODES.slice(0, 2).filter(([key]) => diagram[key]).map(([key, label]) => ({ key, label, source: diagram[key] }));
  }

  function create(diagram, where) {
    const panes = panesFor(diagram);
    const figure = OTC.h('figure', { class: 'diagram' });
    const body = OTC.h('div', { class: 'diagram-body' }, panes.map((spec) => pane(spec, diagram, where)));
    [head(diagram, panes, figure), body, foot(diagram, panes)].forEach((part) => OTC.append(figure, part));
    setMode(figure, panes.length === 2 ? 'both' : panes[0].key);
    return figure;
  }

  function pane(spec, diagram, where) {
    const holder = OTC.h('div', { class: 'pane-svg' });
    const side = spec.label ? ` (${spec.label.toLowerCase()})` : '';
    OTC.render.queue(spec.source, holder, `${where} · ${diagram.title || 'diagram'}${side}`);
    return OTC.h('div', { class: `pane ${spec.key}` },
      spec.label ? OTC.h('div', { class: 'pane-label' }, paneLabel(spec, diagram)) : null, holder);
  }

  function paneLabel(spec, diagram) {
    if (diagram.before && diagram.after) return spec.label;
    return spec.key === 'after' ? 'After · new, nothing like it before' : 'Before · removed by this change';
  }

  function head(diagram, panes, figure) {
    return OTC.h('div', { class: 'diagram-head' },
      OTC.h('div', { class: 'diagram-title' }, diagram.title || 'Diagram'),
      OTC.h('span', { class: 'diagram-kind' }, KIND_LABELS[diagram.kind] || 'Diagram'),
      panes.length === 2 ? modeTabs(figure) : null,
      OTC.h('button', { class: 'icon-btn', type: 'button', title: 'Enlarge', 'aria-label': 'Enlarge diagram',
        onclick: () => OTC.lightbox.open(figure, diagram.title) }, '⤢'));
  }

  function modeTabs(figure) {
    return OTC.h('div', { class: 'mode-tabs', role: 'group', 'aria-label': 'Diagram view' },
      MODES.map(([mode, label]) => OTC.h('button', { type: 'button', 'data-mode': mode,
        onclick: () => setMode(figure, mode) }, label)));
  }

  function setMode(figure, mode) {
    figure.dataset.mode = mode;
    figure.querySelectorAll('.mode-tabs button')
      .forEach((button) => button.setAttribute('aria-pressed', String(button.dataset.mode === mode)));
  }

  function foot(diagram, panes) {
    const used = [...new Set(panes.flatMap((spec) => OTC.render.usedHighlights(spec.source)))];
    if (!used.length && !diagram.caption) return null;
    return OTC.h('div', { class: 'diagram-foot' },
      used.length ? OTC.h('div', { class: 'legend' }, used.map((name) => OTC.h('span', { class: name }, LEGEND[name]))) : null,
      diagram.caption ? OTC.h('div', { class: 'diagram-caption' }, OTC.mdBlock(diagram.caption)) : null);
  }

  // "Both" shows the panes side by side only when each fits half the column at full size.
  function adaptLayouts() {
    const half = document.getElementById('content').clientWidth / 2 - PANE_CHROME;
    document.querySelectorAll('figure.diagram').forEach((figure) => {
      const widths = [...figure.querySelectorAll('.pane-svg svg')].map(OTC.svgWidth);
      figure.classList.toggle('stacked', widths.length === 2 && Math.max(...widths) > half);
    });
  }

  let resizeTimer = null;
  window.addEventListener('resize', () => { clearTimeout(resizeTimer); resizeTimer = setTimeout(adaptLayouts, 150); });
  document.addEventListener('otc:diagrams-rendered', adaptLayouts);

  return { create };
})();
