// A generated map of the walkthrough: core steps in order, supporting steps pointing at what they serve.
OTC.tourMap = (function tourMap() {
  const nodeId = (step) => `n_${step.id.replace(/[^A-Za-z0-9]/g, '_')}`;
  const ESCAPES = { '"': '#quot;', '<': '#lt;', '>': '#gt;' };
  const label = (step) => `${OTC.stepLabel(step)}: ${step.title}`.replace(/["<>]/g, (char) => ESCAPES[char]);
  const node = (step, cls) => `  ${nodeId(step)}["${label(step)}"]:::${cls}`;
  const known = (ids) => (ids || []).map((id) => OTC.index.stepById[id]).filter(Boolean);

  function coreEdges(core) {
    return core.flatMap((step, i) => {
      const from = known(step.builds_on).length ? known(step.builds_on) : core.slice(Math.max(i - 1, 0), i);
      return from.map((dep) => `  ${nodeId(dep)} --> ${nodeId(step)}`);
    });
  }

  // Drawn from the step that needs the support, so each supporting step hangs beside it.
  function supportEdges(supporting) {
    return supporting.flatMap((step) => known(step.needed_by).map((target) => `  ${nodeId(target)} -. needs .-> ${nodeId(step)}`));
  }

  function unrelatedGroup(unrelated) {
    if (!unrelated.length) return [];
    return ['  subgraph not_needed["Not needed for the goal"]', ...unrelated.map((step) => node(step, 'unrelatedStep')), '  end'];
  }

  function source() {
    const { core, supporting } = OTC.index;
    const related = supporting.filter((step) => step.kind !== 'unrelated');
    return ['flowchart TB', ...core.map((step) => node(step, 'coreStep')),
      ...related.map((step) => node(step, 'supportStep')),
      ...unrelatedGroup(supporting.filter((step) => step.kind === 'unrelated')),
      ...coreEdges(core), ...supportEdges(related),
      '  classDef coreStep fill:#3657d61f,stroke:#3657d6,stroke-width:2px',
      '  classDef supportStep fill:#0d74801a,stroke:#0d7480,stroke-width:1.5px',
      '  classDef unrelatedStep fill:#d977061f,stroke:#d97706,stroke-width:1.5px,stroke-dasharray:5 4'].join('\n');
  }

  function linkNodes(holder) {
    const nodes = [...holder.querySelectorAll('g.node')];
    OTC.index.steps.forEach((step) => {
      const match = nodes.find((g) => g.id.includes(`-${nodeId(step)}-`));
      if (!match) return;
      match.style.cursor = 'pointer';
      match.addEventListener('click', () => OTC.nav.go(step.id));
    });
  }

  function card() {
    const holder = OTC.h('div', { class: 'pane-svg' });
    OTC.render.queue(source(), holder, 'glance · map of this walkthrough', linkNodes);
    return OTC.h('figure', { class: 'diagram', 'data-mode': 'single' },
      OTC.h('div', { class: 'diagram-head' }, OTC.h('div', { class: 'diagram-title' }, 'Map of this walkthrough'),
        OTC.h('span', { class: 'diagram-kind' }, 'Click a step to open it')),
      OTC.h('div', { class: 'diagram-body' }, OTC.h('div', { class: 'pane single' }, holder)),
      OTC.h('div', { class: 'diagram-foot' }, OTC.h('div', { class: 'diagram-caption' },
        'Solid arrows: core steps in the order they build on each other. Dashed arrows: a core step and the supporting change it needs.')));
  }

  return { card };
})();
