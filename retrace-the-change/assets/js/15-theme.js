// Light/dark theme: follows the system until the reader picks one.
OTC.theme = (function theme() {
  const KEY = 'otc:theme';
  const root = document.documentElement;
  const systemDark = window.matchMedia('(prefers-color-scheme: dark)');

  function isDark() {
    return root.dataset.theme ? root.dataset.theme === 'dark' : systemDark.matches;
  }

  function syncCodeTheme() {
    document.getElementById('hljs-dark').media = isDark() ? 'all' : 'not all';
    document.getElementById('hljs-light').media = isDark() ? 'not all' : 'all';
  }

  function toggle() {
    root.dataset.theme = isDark() ? 'light' : 'dark';
    OTC.store.set(KEY, root.dataset.theme);
    syncCodeTheme();
    OTC.render.renderAll();
  }

  function init() {
    const saved = OTC.store.get(KEY, null);
    if (saved) root.dataset.theme = saved;
    syncCodeTheme();
    document.getElementById('theme-toggle').addEventListener('click', toggle);
    systemDark.addEventListener('change', () => {
      if (!root.dataset.theme) { syncCodeTheme(); OTC.render.renderAll(); }
    });
  }

  return { init, isDark };
})();
