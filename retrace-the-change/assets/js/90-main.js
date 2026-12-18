// Boot: theme, chapters and navigation first, then diagrams. The final report is what check_render.py reads.
(async function boot() {
  const report = { done: false, errors: [], diagrams: null };
  const record = (message) => { if (!/ResizeObserver/.test(message)) report.errors.push(message); };
  window.addEventListener('error', (event) => record(String(event.message)));
  window.addEventListener('unhandledrejection', (event) => record(String(event.reason)));
  report.libraries = { mermaid: !!window.mermaid, marked: !!window.marked, DOMPurify: !!window.DOMPurify, hljs: !!window.hljs };
  try {
    OTC.theme.init();
    OTC.lightbox.init();
    OTC.nav.build();
    OTC.nav.start();
    report.diagrams = await OTC.render.renderAll();
  } catch (error) {
    record(String((error && error.stack) || error));
  }
  report.done = true;
  document.getElementById('render-report').textContent = JSON.stringify(report);
})();
