// Chapters that set the scene before any code: overview, context, goal, and the change at a glance.
// Chapter files register in reading order; navigation renders them as they come.
OTC.chapters = [];
OTC.addChapter = (chapter) => OTC.chapters.push(chapter);

OTC.chip = (text, cls, href) => OTC.h(href ? 'a' : 'span', { class: `chip ${cls || ''}`.trim(), href }, text);
OTC.callout = (kind, title, body) => OTC.h('div', { class: `callout ${kind}` }, OTC.h('div', { class: 'callout-title' }, title), body);
OTC.qa = (item) => OTC.h('details', { class: 'qa' }, OTC.h('summary', {}, item.q), OTC.mdBlock(item.a));
OTC.stepChips = (ids) => (ids || []).map((id) => OTC.index.stepById[id]).filter(Boolean)
  .map((step) => OTC.chip(`${OTC.stepLabel(step)}: ${step.title}`, step.kind === 'core' ? 'core' : 'support', `#${step.id}`));
OTC.table = (headings, rows) => OTC.h('div', { class: 'table-wrap' }, OTC.h('table', { class: 'data-table' },
  OTC.h('thead', {}, OTC.h('tr', {}, headings.map((text) => OTC.h('th', {}, text)))), OTC.h('tbody', {}, rows)));

(function startChapters() {
  const tour = OTC.tour;
  const summary = tour.summary || {};
  const context = tour.context || {};
  const goal = tour.goal || {};
  const glance = tour.big_picture || {};
  const SOURCES = { issue: 'From the issue', pr: 'From the PR', session: 'From the AI session', inferred: 'Inferred' };

  function metaChips() {
    const meta = tour.meta || {};
    const { repo, base, head } = OTC.changes;
    return OTC.h('div', { class: 'chips' }, OTC.chip(repo.remote || repo.name),
      OTC.chip(`${base.ref} ← ${head.branch || head.short}`),
      meta.pr ? OTC.chip(`PR #${meta.pr.number}`, 'core', meta.pr.url) : null,
      meta.issue ? OTC.chip(`Issue #${meta.issue.number}`, 'core', meta.issue.url) : null,
      head.worktree ? OTC.chip('Includes uncommitted changes', 'warn') : null,
      (meta.sources || []).length ? OTC.chip(`Sources: ${meta.sources.join(', ')}`) : null,
      OTC.chip(`Built ${OTC.data.built_at.replace('T', ' ')}`));
  }

  function scopeCard(cls, label, steps, note) {
    const rows = OTC.shownChanges(steps);
    const files = new Set([...rows.keys()].map((key) => key.split('#')[0]));
    const counts = OTC.countKinds([...rows.values()]);
    return OTC.h('div', { class: `card ${cls}` }, OTC.h('div', { class: 'card-label' }, label),
      OTC.h('div', { class: 'card-value' }, OTC.plural(steps.length, 'step')),
      OTC.h('div', { class: 'card-note' }, `${OTC.plural(files.size, 'file')} · +${counts.plus} −${counts.minus}`),
      OTC.h('div', { class: 'card-note' }, note));
  }

  function scopeCards() {
    const unrelated = OTC.index.supporting.filter((step) => step.kind === 'unrelated');
    const { stats, commits } = OTC.changes;
    return OTC.h('div', { class: 'cards' },
      scopeCard('core', 'Core change', OTC.index.core, 'Does what was asked'),
      scopeCard('support', 'Supporting changes', OTC.index.supporting.filter((s) => s.kind !== 'unrelated'), 'Needed around the core change'),
      unrelated.length ? scopeCard('unrelated', 'Unrelated', unrelated, 'Not needed for the goal') : null,
      OTC.h('div', { class: 'card' }, OTC.h('div', { class: 'card-label' }, 'Whole diff'),
        OTC.h('div', { class: 'card-value' }, OTC.plural(stats.files, 'file')),
        OTC.h('div', { class: 'card-note' }, `${OTC.plural(stats.hunks, 'hunk')} · +${stats.additions} −${stats.deletions}`),
        OTC.h('div', { class: 'card-note' }, OTC.plural(commits.length, 'commit'))));
  }

  function supportingPlan() {
    const unrelated = OTC.index.supporting.filter((step) => step.kind === 'unrelated').length;
    const related = OTC.index.supporting.length - unrelated;
    const flagged = unrelated ? `, plus ${unrelated} flagged as not needed for the goal` : '';
    return [`Supporting changes: ${OTC.plural(related, 'step')}${flagged}`, 'What the core change needed around it, and why.'];
  }

  function readingPlan() {
    const items = [
      ['Context', 'The system as it was, and the words you need.'],
      ['Goal', 'What had to change, as acceptance criteria.'],
      ['At a glance', 'Before and after from far away, plus a map of this walkthrough.'],
      [`Core change: ${OTC.plural(OTC.index.core.length, 'step')}`, 'The part that does the job, one idea at a time.'],
      supportingPlan(),
      ['Verification, risks, self-check', 'How it is proven, what could go wrong, questions on the key points.'],
      ['Inventory', 'Every file and hunk, and the step that explains it.'],
    ];
    return OTC.h('ol', { class: 'plan' }, items.map(([title, text]) => OTC.h('li', {}, OTC.h('div', {}, OTC.h('strong', {}, title), OTC.h('small', {}, text)))));
  }

  function glossary() {
    const entries = context.glossary || [];
    if (!entries.length) return null;
    return [OTC.h('h2', {}, 'Words you will meet'), OTC.h('dl', { class: 'glossary' },
      entries.flatMap((entry) => [OTC.h('dt', {}, entry.term), OTC.h('dd', {}, OTC.mdInline(entry.definition))]))];
  }

  function criteriaTable() {
    const criteria = goal.criteria || [];
    if (!criteria.length) {
      return OTC.callout('warn', 'No acceptance criteria', OTC.mdBlock('Neither the issue nor the PR states any. Decide what "done" means before you read on.'));
    }
    return OTC.table(['ID', 'Criterion', 'Source'], criteria.map((c) => OTC.h('tr', {},
      OTC.h('td', {}, OTC.h('strong', {}, c.id)), OTC.h('td', {}, OTC.mdInline(c.text)),
      OTC.h('td', {}, OTC.chip(SOURCES[c.source || 'inferred'], (c.source || 'inferred') === 'inferred' ? 'warn' : '')))));
  }

  const diagrams = (holder, where) => (holder.diagrams || []).map((diagram) => OTC.diagramCard.create(diagram, where));
  const section = (title, ...content) => [OTC.h('h2', {}, title), ...content];

  OTC.addChapter({ id: 'overview', group: 'Start here', nav: 'Overview', eyebrow: 'Start here', title: (tour.meta || {}).title,
    build: () => [OTC.h('p', { class: 'lede' }, summary.one_liner), metaChips(), scopeCards(),
      section('The problem', OTC.mdBlock(summary.problem)), section('The solution', OTC.mdBlock(summary.solution)),
      summary.story ? section('How it was built', OTC.callout('session', 'From the implementation session', OTC.mdBlock(summary.story))) : null,
      section('How to read this', readingPlan())] });

  OTC.addChapter({ id: 'context', group: 'Start here', nav: 'Context: before the change', eyebrow: 'Start here · context',
    title: 'The system before this change', build: () => [OTC.mdBlock(context.intro), glossary(), diagrams(context, 'context')] });

  OTC.addChapter({ id: 'goal', group: 'Start here', nav: 'Goal: what had to change', eyebrow: 'Start here · goal',
    title: 'What had to change', build: () => [goal.text ? OTC.mdBlock(goal.text) : null, section('Acceptance criteria', criteriaTable()),
      OTC.h('p', { class: 'muted' }, 'Where each criterion is implemented and tested: ', OTC.h('a', { href: '#verification' }, 'Verification'), '.')] });

  OTC.addChapter({ id: 'glance', group: 'Start here', nav: 'At a glance', eyebrow: 'Start here · big picture',
    title: 'The change at a glance', build: () => [glance.text ? OTC.mdBlock(glance.text) : null, diagrams(glance, 'glance'), OTC.tourMap.card()] });
})();
