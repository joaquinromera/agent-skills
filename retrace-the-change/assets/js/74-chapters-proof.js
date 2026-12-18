// Chapters that test the change and the reader: verification, risks and self-check.
(function proofChapters() {
  const tour = OTC.tour;
  const verification = tour.verification || {};
  const STATUS = { covered: 'Covered', partial: 'Partly covered', untested: 'Not tested', missing: 'Not implemented' };
  const RISK_GROUPS = [['risk', 'Risks'], ['edge-case', 'Edge cases'], ['trade-off', 'Trade-offs'],
    ['alternative', 'Alternatives not taken'], ['question', 'Open questions']];
  const SEVERITY_RANK = { high: 0, medium: 1, low: 2 };
  const bySeverity = (a, b) => (SEVERITY_RANK[a.severity] ?? 3) - (SEVERITY_RANK[b.severity] ?? 3);

  function traceRow(row) {
    const criterion = ((tour.goal || {}).criteria || []).find((c) => c.id === row.criterion) || {};
    return OTC.h('tr', {},
      OTC.h('td', { class: 'criterion' }, OTC.h('div', { class: 'chips' }, OTC.h('strong', {}, row.criterion),
        OTC.chip(STATUS[row.status] || row.status, row.status)), OTC.mdInline(criterion.text || '')),
      OTC.h('td', {}, OTC.h('div', { class: 'chips' }, OTC.stepChips(row.implemented_in))),
      OTC.h('td', { class: 'tests' }, (row.tests || []).length ? row.tests.map((test) => OTC.h('div', {}, OTC.h('code', {}, test))) : '—'),
      OTC.h('td', {}, row.note ? OTC.mdInline(row.note) : ''));
  }

  function traceTable() {
    const rows = verification.traceability || [];
    if (!rows.length) return OTC.callout('warn', 'No traceability', OTC.mdBlock('The walkthrough maps no criteria to code and tests.'));
    return OTC.table(['Criterion', 'Implemented in', 'Tests', 'Note'], rows.map(traceRow));
  }

  function gaps() {
    const open = (verification.traceability || []).filter((row) => row.status !== 'covered');
    if (!open.length) return null;
    const lines = open.map((row) => `- **${row.criterion}**: ${STATUS[row.status] || row.status}`).join('\n');
    return OTC.callout('warn', `${OTC.plural(open.length, 'gap')} to look at`, OTC.mdBlock(lines));
  }

  function runIt() {
    if (!verification.how_to_run) return null;
    return [OTC.h('h2', {}, 'Run it yourself'), OTC.h('pre', { class: 'run' }, OTC.h('code', {}, verification.how_to_run))];
  }

  function riskCard(risk) {
    return OTC.h('div', { class: `risk ${risk.severity || ''}` }, OTC.h('h3', {}, risk.title),
      OTC.h('div', { class: 'chips' }, risk.severity ? OTC.chip(`${risk.severity} severity`, risk.severity) : null, OTC.stepChips(risk.refs)),
      OTC.mdBlock(risk.text));
  }

  function riskGroups() {
    const risks = tour.risks || [];
    if (!risks.length) return OTC.callout('warn', 'Nothing listed', OTC.mdBlock('No risks or open questions were recorded. That is rare: think about what could go wrong.'));
    return RISK_GROUPS.map(([kind, title]) => {
      const group = risks.filter((risk) => risk.kind === kind).sort(bySeverity);
      return group.length ? [OTC.h('h2', {}, title), group.map(riskCard)] : null;
    });
  }

  function selfCheck() {
    const stepsWithChecks = OTC.index.steps.filter((step) => (step.checks || []).length);
    return [OTC.mdBlock('Questions on the key points of the change, with the answers folded. If one is unclear, follow its step link back.'),
      (tour.questions || []).length ? [OTC.h('h2', {}, 'The whole change'), tour.questions.map(OTC.qa)] : null,
      stepsWithChecks.map((step) => [OTC.h('h2', {}, OTC.h('a', { href: `#${step.id}` }, `${OTC.stepLabel(step)}: ${step.title}`)),
        step.checks.map(OTC.qa)])];
  }

  OTC.addChapter({ id: 'verification', group: 'Prove it', nav: 'Verification', eyebrow: 'Prove it', title: 'How we know it works',
    build: () => [gaps(), verification.text ? OTC.mdBlock(verification.text) : null, runIt(),
      OTC.h('h2', {}, 'Criteria → code → tests'), traceTable()] });
  OTC.addChapter({ id: 'risks', group: 'Prove it', nav: 'Risks and open questions', eyebrow: 'Prove it',
    title: 'What could go wrong, and what is still open', build: riskGroups });
  OTC.addChapter({ id: 'self-check', group: 'Prove it', nav: 'Self-check', eyebrow: 'Prove it',
    title: 'Key questions', build: selfCheck });
})();
