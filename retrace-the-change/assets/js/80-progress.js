// "I understand this step" marks, kept per walkthrough and reset when a step's code changes.
OTC.progress = (function progress() {
  const key = `otc:v1:${OTC.data.storage_key}`;
  const marks = OTC.store.get(key, {});
  const listeners = [];
  const LABELS = {
    todo: 'I understand this step', done: 'Understood ✓ (click to undo)',
    stale: 'The code changed since you marked it: review, then click again',
  };

  function state(id) {
    if (!marks[id]) return 'todo';
    return marks[id] === OTC.data.fingerprints[id] ? 'done' : 'stale';
  }

  function toggle(id) {
    if (state(id) === 'done') delete marks[id];
    else marks[id] = OTC.data.fingerprints[id];
    OTC.store.set(key, marks);
    listeners.forEach((listener) => listener(id));
  }

  function counts() {
    const states = OTC.index.steps.map((step) => state(step.id));
    const count = (wanted) => states.filter((s) => s === wanted).length;
    return { done: count('done'), stale: count('stale'), total: states.length };
  }

  function button(id) {
    const node = OTC.h('button', { type: 'button', onclick: () => toggle(id) });
    const paint = () => {
      const current = state(id);
      node.className = `btn ${current === 'todo' ? 'primary' : current}`;
      node.textContent = LABELS[current];
    };
    listeners.push((changed) => { if (changed === id) paint(); });
    paint();
    return node;
  }

  const onChange = (listener) => listeners.push(listener);

  return { state, counts, button, onChange };
})();
