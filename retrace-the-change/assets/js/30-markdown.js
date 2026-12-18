// Markdown to sanitized HTML, with [[step-id]] links and {{Term}} glossary hints.
OTC.linkify = function linkify(text) {
  return text
    .replace(/\[\[([a-z0-9][a-z0-9-]*)\]\]/g, (match, id) => OTC.stepLink(id) || match)
    .replace(/\{\{([^{}\n]{1,60})\}\}/g, (match, term) => OTC.termHint(term.trim()) || match);
};

OTC.stepLink = function stepLink(id) {
  const step = OTC.index.stepById[id];
  return step && `<a class="xref" href="#${id}">${OTC.escapeHtml(`${OTC.stepLabel(step)}: ${step.title}`)}</a>`;
};

OTC.termHint = function termHint(term) {
  const definition = OTC.index.glossary[term];
  return definition && `<abbr class="term" title="${OTC.escapeHtml(definition)}">${OTC.escapeHtml(term)}</abbr>`;
};

OTC.md = function md(text, inline) {
  if (!window.marked || !window.DOMPurify) return OTC.escapeHtml(text).replace(/\n/g, '<br>');
  const source = OTC.linkify(String(text ?? ''));
  return DOMPurify.sanitize(inline ? marked.parseInline(source) : marked.parse(source));
};

OTC.mdBlock = function mdBlock(text, extraClass) {
  const block = OTC.h('div', { class: `md ${extraClass || ''}`.trim(), html: OTC.md(text) });
  if (window.hljs) block.querySelectorAll('pre code').forEach((code) => hljs.highlightElement(code));
  return block;
};

OTC.mdInline = (text) => OTC.h('span', { html: OTC.md(text, true) });
