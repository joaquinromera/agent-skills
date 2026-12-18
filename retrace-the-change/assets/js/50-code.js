// Code references: a file header, then each hunk as a +/- table with inline notes.
OTC.code = (function codeRefs() {
  const LANGUAGES = {
    py: 'python', pyi: 'python', js: 'javascript', mjs: 'javascript', cjs: 'javascript', jsx: 'javascript',
    ts: 'typescript', tsx: 'typescript', go: 'go', rs: 'rust', java: 'java', kt: 'kotlin', kts: 'kotlin',
    rb: 'ruby', php: 'php', c: 'c', h: 'cpp', cc: 'cpp', cpp: 'cpp', cxx: 'cpp', hpp: 'cpp', hh: 'cpp',
    m: 'objectivec', mm: 'objectivec', cs: 'csharp', swift: 'swift', sql: 'sql', yml: 'yaml', yaml: 'yaml',
    json: 'json', toml: 'ini', ini: 'ini', cfg: 'ini', conf: 'ini', md: 'markdown', sh: 'bash', bash: 'bash',
    zsh: 'bash', html: 'xml', xml: 'xml', vue: 'xml', svg: 'xml', css: 'css', scss: 'scss', less: 'less',
    lua: 'lua', r: 'r', pl: 'perl', graphql: 'graphql', gql: 'graphql', mk: 'makefile',
  };
  const BY_NAME = { Makefile: 'makefile', Dockerfile: 'dockerfile', Gemfile: 'ruby', Rakefile: 'ruby' };
  const ROW_CLASS = { '+': 'add', '-': 'del', ' ': 'ctx', '\\': 'meta' };
  const FOLD_ABOVE = 80;
  const FOLD_KEEP = 40;

  function languageFor(path) {
    const name = path.split('/').pop();
    const lang = BY_NAME[name] || LANGUAGES[name.split('.').pop().toLowerCase()];
    return window.hljs && lang && hljs.getLanguage(lang) ? lang : null;
  }

  function highlight(text, lang) {
    if (!lang) return OTC.escapeHtml(text);
    try { return hljs.highlight(text, { language: lang, ignoreIllegals: true }).value; } catch { return OTC.escapeHtml(text); }
  }

  function numbered(hunk) {
    let oldNo = hunk.old_start;
    let newNo = hunk.new_start;
    return hunk.lines.map(([kind, text]) => {
      const onOld = kind === ' ' || kind === '-';
      const onNew = kind === ' ' || kind === '+';
      const row = { kind, text, old: onOld ? oldNo : null, new: onNew ? newNo : null };
      oldNo += onOld ? 1 : 0;
      newNo += onNew ? 1 : 0;
      return row;
    });
  }

  function notesAt(row, notes) {
    return notes.filter((note) => row.kind !== '\\' && (note.side === 'old' ? row.old : row.new) === note.line);
  }

  function lineRow(row, lang, noted) {
    const source = row.kind === '\\' ? OTC.escapeHtml(row.text.trim()) : highlight(row.text, lang);
    return OTC.h('tr', { class: `${ROW_CLASS[row.kind] || 'ctx'}${noted ? ' has-note' : ''}` },
      OTC.h('td', { class: 'no' }, row.old ?? ''), OTC.h('td', { class: 'no' }, row.new ?? ''),
      OTC.h('td', { class: 'mark' }, row.kind === '\\' ? '' : row.kind), OTC.h('td', { class: 'src', html: source }));
  }

  function noteRow(note) {
    return OTC.h('tr', { class: 'note' }, OTC.h('td', { colspan: 4 }, OTC.h('div', { class: 'note-box' }, OTC.mdBlock(note.text))));
  }

  function tableRows(row, i, lang, notes, fold) {
    const hits = notesAt(row, notes);
    const rows = [lineRow(row, lang, hits.length > 0), ...hits.map(noteRow)];
    if (fold && i >= FOLD_KEEP) rows.forEach((tr) => tr.classList.add('fold'));
    return rows;
  }

  function caption(slice, rows) {
    const { hunk } = slice;
    const span = `-${hunk.old_start},${hunk.old_lines} +${hunk.new_start},${hunk.new_lines}`;
    const partial = slice.first > 0 || slice.last < hunk.lines.length - 1;
    const numbers = rows.map((row) => row.new).filter((n) => n != null);
    const part = partial && numbers.length ? ` · showing lines ${numbers[0]}–${numbers[numbers.length - 1]}` : '';
    return `Hunk #${hunk.index} · @@ ${span} @@ ${hunk.section || ''}${part}`;
  }

  function hunkTable(file, slice, notes) {
    const lang = languageFor(file.path);
    const rows = numbered(slice.hunk).slice(slice.first, slice.last + 1);
    const lastNote = Math.max(-1, ...rows.map((row, i) => (notesAt(row, notes).length ? i : -1)));
    const fold = rows.length > FOLD_ABOVE && lastNote < FOLD_KEEP;
    const body = OTC.h('tbody', {}, rows.flatMap((row, i) => tableRows(row, i, lang, notes, fold)));
    const table = OTC.h('table', { class: 'hunk' }, OTC.h('caption', {}, caption(slice, rows)), body);
    if (fold) body.append(foldToggle(table, rows.length - FOLD_KEEP));
    return table;
  }

  function foldToggle(table, hidden) {
    const row = OTC.h('tr', { class: 'fold-toggle' });
    const reveal = () => { table.classList.add('unfolded'); row.remove(); };
    row.append(OTC.h('td', { colspan: 4 }, OTC.h('button', { class: 'btn', type: 'button', onclick: reveal }, `Show ${hidden} more lines`)));
    return row;
  }

  function body(file, slices, notes) {
    const empty = (text) => OTC.h('div', { class: 'code-empty' }, text);
    if (file.binary) return empty('Binary file: no text diff to show.');
    if (file.omitted_lines) return empty(`Generated file: ${file.omitted_lines} changed lines not shown.`);
    if (!slices.length) return empty(file.status === 'renamed' ? 'Renamed, content unchanged.' : 'No text changes (file mode or metadata only).');
    return slices.map((slice) => hunkTable(file, slice, notes));
  }

  function statusText(file) {
    return `${file.status}${file.old_path ? ` from ${file.old_path}` : ''}${file.generated ? ' · generated' : ''}`;
  }

  function scopeText(file, ref) {
    const hunks = ref.hunks && ref.hunks.length ? `hunk ${ref.hunks.map((n) => `#${n}`).join(', ')} of ${file.hunks.length}` : '';
    const lines = ref.lines ? `lines ${ref.lines[0]}–${ref.lines[1]}` : '';
    return [hunks, lines].filter(Boolean).join(' · ') || 'whole file';
  }

  function fileHead(file, ref, slices) {
    const counts = OTC.countKinds(slices.flatMap(OTC.sliceKinds));
    return OTC.h('div', { class: 'code-head' }, OTC.h('span', { class: 'code-path' }, file.path),
      OTC.h('span', { class: 'chip' }, statusText(file)),
      OTC.h('span', { class: 'code-stats' }, OTC.h('span', { class: 'plus' }, `+${counts.plus}`), ' ', OTC.h('span', { class: 'minus' }, `−${counts.minus}`)),
      OTC.h('span', { class: 'code-scope' }, scopeText(file, ref)));
  }

  function refCard(ref) {
    const file = OTC.index.fileByPath[ref.file];
    if (!file) return OTC.h('div', { class: 'callout warn' }, `Not part of this change: ${ref.file}`);
    const slices = OTC.refSlices(ref);
    return OTC.h('section', { class: 'code-ref' }, fileHead(file, ref, slices),
      ref.caption ? OTC.mdBlock(ref.caption, 'code-caption') : null,
      OTC.h('div', { class: 'hunk-wrap' }, body(file, slices, ref.notes || [])));
  }

  return { refCard, statusText };
})();
