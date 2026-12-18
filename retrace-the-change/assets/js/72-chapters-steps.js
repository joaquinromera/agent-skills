// One chapter per step: why it exists, how it works, its diagrams and code, and questions to check yourself.
(function stepChapters() {
  function relationRow(label, ids) {
    const chips = OTC.stepChips(ids);
    return chips.length ? OTC.h('div', { class: 'relations' }, OTC.h('span', {}, label), chips) : null;
  }

  function supportedBy(step) {
    return OTC.index.supporting.filter((other) => (other.needed_by || []).includes(step.id)).map((other) => other.id);
  }

  function unrelatedWarning(step) {
    if (step.kind !== 'unrelated') return null;
    return OTC.callout('warn', 'Not needed for the goal', OTC.mdBlock(
      'Nothing in the core change depends on this. Decide whether it belongs in this PR, in a separate one, or nowhere.'));
  }

  function checks(step) {
    if (!(step.checks || []).length) return null;
    return [OTC.h('h2', {}, 'Check yourself'), OTC.h('p', { class: 'muted' }, 'Answer out loud before you open each one.'),
      step.checks.map(OTC.qa)];
  }

  function code(step) {
    return (step.code || []).length ? [OTC.h('h2', {}, 'The code'), step.code.map(OTC.code.refCard)] : null;
  }

  function build(step) {
    return [unrelatedWarning(step),
      step.why ? OTC.callout('why', 'Why this step', OTC.mdBlock(step.why)) : null,
      relationRow('Builds on', step.builds_on), relationRow('Needed by', step.needed_by),
      relationRow('Supported by', step.kind === 'core' ? supportedBy(step) : []),
      OTC.mdBlock(step.explanation),
      (step.diagrams || []).map((diagram) => OTC.diagramCard.create(diagram, step.id)),
      code(step),
      step.session ? OTC.callout('session', 'From the implementation session', OTC.mdBlock(step.session)) : null,
      checks(step)];
  }

  function eyebrow(step) {
    const position = OTC.index.core.indexOf(step);
    if (position >= 0) return `Core change · step ${position + 1} of ${OTC.index.core.length}`;
    return `Supporting change · ${OTC.KIND_LABELS[step.kind] || step.kind}`;
  }

  OTC.index.steps.forEach((step) => OTC.addChapter({
    id: step.id, step, title: step.title, nav: step.title, eyebrow: eyebrow(step),
    group: step.kind === 'core' ? 'Core change' : 'Supporting changes',
    sub: step.kind === 'core' ? null : OTC.KIND_LABELS[step.kind] || step.kind,
    build: () => build(step),
  }));
})();
