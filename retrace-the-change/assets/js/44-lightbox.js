// Full-screen view of a diagram with zoom, for diagrams too big for the column.
OTC.lightbox = (function lightbox() {
  let zoom = 1;
  const box = () => document.getElementById('lightbox');
  const stage = () => box().querySelector('.lightbox-stage');

  function visiblePanes(figure) {
    const mode = figure.dataset.mode;
    return [...figure.querySelectorAll('.pane')]
      .filter((pane) => mode === 'both' || pane.classList.contains(mode) || pane.classList.contains('single'));
  }

  function open(figure, title) {
    stage().replaceChildren(...visiblePanes(figure).map((pane) => pane.cloneNode(true)));
    box().querySelector('.lightbox-title').textContent = title || 'Diagram';
    box().hidden = false;
    document.body.classList.add('lightbox-open');
    fit();
  }

  function close() {
    box().hidden = true;
    document.body.classList.remove('lightbox-open');
  }

  function naturalWidth(svg) {
    if (!svg.dataset.natural) svg.dataset.natural = OTC.svgWidth(svg);
    return Number(svg.dataset.natural);
  }

  function apply() {
    stage().querySelectorAll('svg').forEach((svg) => {
      svg.style.width = `${Math.round(naturalWidth(svg) * zoom)}px`;
      svg.style.maxWidth = 'none';
      svg.style.height = 'auto';
    });
    box().querySelector('.zoom-level').textContent = `${Math.round(zoom * 100)}%`;
  }

  function fit() {
    const svgs = [...stage().querySelectorAll('svg')];
    const total = svgs.reduce((sum, svg) => sum + naturalWidth(svg), 0) || 1;
    const room = stage().clientWidth - 60 * Math.max(svgs.length, 1);
    zoom = Math.min(2, Math.max(0.25, room / total));
    apply();
  }

  function scale(factor) {
    zoom = Math.min(4, Math.max(0.2, zoom * factor));
    apply();
  }

  function init() {
    box().querySelector('[data-zoom="in"]').addEventListener('click', () => scale(1.25));
    box().querySelector('[data-zoom="out"]').addEventListener('click', () => scale(0.8));
    box().querySelector('[data-zoom="fit"]').addEventListener('click', fit);
    box().querySelector('[data-close]').addEventListener('click', close);
    document.addEventListener('keydown', (event) => { if (event.key === 'Escape' && !box().hidden) close(); });
  }

  return { open, init, isOpen: () => !box().hidden };
})();
