// The walkthrough data that build_site.py embedded, plus indexes the chapters share.
OTC.data = JSON.parse(document.getElementById('tour-data').textContent);
OTC.tour = OTC.data.tour;
OTC.changes = OTC.data.changes;

OTC.KIND_LABELS = {
  core: 'Core', 'enabling-refactor': 'Enabling refactor', plumbing: 'Plumbing',
  'data-model': 'Data model', config: 'Configuration', tests: 'Tests', docs: 'Docs',
  mechanical: 'Mechanical', unrelated: 'Unrelated',
};
// Supporting steps are read grouped by kind, in this order.
OTC.KIND_ORDER = Object.keys(OTC.KIND_LABELS);

OTC.index = (function buildIndex() {
  const core = (OTC.tour.core || []).map((step) => ({ ...step, kind: 'core' }));
  const rank = (step) => OTC.KIND_ORDER.indexOf(step.kind);
  const supporting = [...(OTC.tour.supporting || [])].sort((a, b) => rank(a) - rank(b));
  const steps = core.concat(supporting);
  const glossary = ((OTC.tour.context || {}).glossary || []).map((entry) => [entry.term, entry.definition]);
  return {
    core, supporting, steps, glossary: Object.fromEntries(glossary),
    stepById: Object.fromEntries(steps.map((step) => [step.id, step])),
    fileByPath: Object.fromEntries((OTC.changes.files || []).map((file) => [file.path, file])),
  };
})();

OTC.stepLabel = function stepLabel(step) {
  const position = OTC.index.core.indexOf(step);
  return position >= 0 ? `Core ${position + 1}` : OTC.KIND_LABELS[step.kind] || step.kind;
};

// The rows a ref shows, as {hunk, first, last}; build_site.py computed them into ref.shown.
OTC.refSlices = function refSlices(ref) {
  const file = OTC.index.fileByPath[ref.file];
  if (!file) return [];
  const byIndex = Object.fromEntries(file.hunks.map((hunk) => [hunk.index, hunk]));
  return (ref.shown || []).map(([index, first, last]) => ({ hunk: byIndex[index], first, last }));
};

OTC.sliceKinds = (slice) => slice.hunk.lines.slice(slice.first, slice.last + 1).map(([kind]) => kind);
OTC.countKinds = (kinds) => ({ plus: kinds.filter((k) => k === '+').length, minus: kinds.filter((k) => k === '-').length });

// Changed rows that some of the given steps show, keyed "path#hunk#row" so overlaps count once.
OTC.shownChanges = function shownChanges(steps) {
  const rows = new Map();
  steps.forEach((step) => (step.code || []).forEach((ref) => OTC.refSlices(ref).forEach((slice) => {
    OTC.sliceKinds(slice).forEach((kind, offset) => {
      if (kind === '+' || kind === '-') rows.set(`${ref.file}#${slice.hunk.index}#${slice.first + offset}`, kind);
    });
  })));
  return rows;
};

// Which steps explain each hunk, keyed "path#n"; n is 0 for whole-file refs to files without hunks.
OTC.coverage = (function buildCoverage() {
  const map = {};
  const add = (key, id) => { map[key] = [...new Set([...(map[key] || []), id])]; };
  OTC.index.steps.forEach((step) => (step.code || []).forEach((ref) => {
    const slices = OTC.refSlices(ref);
    if (!slices.length) add(`${ref.file}#0`, step.id);
    slices.forEach((slice) => add(`${ref.file}#${slice.hunk.index}`, step.id));
  }));
  return map;
})();
