// Every file and hunk in the diff with the steps that explain it: the proof nothing was skipped.
(function inventoryChapter() {
  function hunkCells(file) {
    const keys = file.hunks.length ? file.hunks.map((hunk) => [`#${hunk.index}`, `${file.path}#${hunk.index}`])
      : [['file', `${file.path}#0`]];
    return keys.map(([label, key]) => {
      const ids = OTC.coverage[key] || [];
      return OTC.h('div', { class: 'inv-hunk' }, OTC.h('span', { class: 'inv-label' }, label),
        ids.length ? OTC.stepChips(ids) : OTC.chip('not explained', 'danger'));
    });
  }

  function kindsOf(file) {
    const ids = Object.entries(OTC.coverage).filter(([key]) => key.startsWith(`${file.path}#`)).flatMap(([, list]) => list);
    return [...new Set(ids.map((id) => OTC.index.stepById[id].kind))];
  }

  function fileRow(file) {
    return OTC.h('tr', { 'data-kinds': kindsOf(file).join(' ') },
      OTC.h('td', {}, OTC.h('code', {}, file.path)),
      OTC.h('td', {}, OTC.code.statusText(file)),
      OTC.h('td', { class: 'nowrap' }, `+${file.additions} −${file.deletions}`),
      OTC.h('td', {}, hunkCells(file)));
  }

  function applyFilter(table, buttons, kind) {
    buttons.forEach((button) => button.setAttribute('aria-pressed', String(button.dataset.kind === kind)));
    table.querySelectorAll('tbody tr').forEach((row) => {
      row.hidden = kind !== 'all' && !row.dataset.kinds.split(' ').includes(kind);
    });
  }

  function filterBar(table) {
    const kinds = ['all', ...new Set(OTC.index.steps.map((step) => step.kind))];
    const buttons = kinds.map((kind) => OTC.h('button', { type: 'button', class: 'chip', 'data-kind': kind,
      'aria-pressed': String(kind === 'all'), onclick: () => applyFilter(table, buttons, kind) },
    kind === 'all' ? 'All files' : OTC.KIND_LABELS[kind] || kind));
    return OTC.h('div', { class: 'chips' }, buttons);
  }

  function commits() {
    const list = OTC.changes.commits || [];
    if (!list.length) return null;
    return [OTC.h('h2', {}, OTC.plural(list.length, 'commit')), OTC.h('ul', { class: 'commits' },
      list.map((commit) => OTC.h('li', {}, OTC.h('code', {}, commit.short), ` ${commit.date} · ${commit.subject}`)))];
  }

  function build() {
    const { stats, base, head } = OTC.changes;
    const table = OTC.table(['File', 'Status', '+/−', 'Hunks → explained in'], (OTC.changes.files || []).map(fileRow));
    return [OTC.mdBlock(`${OTC.plural(stats.files, 'file')} and ${OTC.plural(stats.hunks, 'hunk')} between \`${base.ref}\` ` +
      `(merge-base \`${base.short}\`) and \`${head.short}\`${head.worktree ? ' plus the working tree' : ''}. ` +
      'The build refuses a walkthrough that leaves any changed line unexplained.'),
    filterBar(table), table, commits()];
  }

  OTC.addChapter({ id: 'inventory', group: 'Reference', nav: 'Inventory: every change', eyebrow: 'Reference',
    title: 'Every change, and where it is explained', build });
})();
