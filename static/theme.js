// Day/night mode (owner request 2026-12-19). Loaded in <head> without defer so the saved
// theme is applied before the first paint; the buttons are wired once the page is parsed.
(function () {
  const root = document.documentElement;
  const read = () => { try { return localStorage.getItem('sarhad.theme'); } catch (error) { return null; } };
  const apply = theme => {
    root.dataset.theme = theme === 'dark' ? 'dark' : 'light';
    document.querySelectorAll('[data-theme-set]').forEach(button => {
      button.setAttribute('aria-pressed', String(button.dataset.themeSet === root.dataset.theme));
    });
  };
  apply(read());
  document.addEventListener('click', event => {
    const button = event.target.closest('[data-theme-set]');
    if (!button) return;
    try { localStorage.setItem('sarhad.theme', button.dataset.themeSet); } catch (error) { /* storage blocked */ }
    apply(button.dataset.themeSet);
  });
  document.addEventListener('DOMContentLoaded', () => apply(root.dataset.theme));
}());

// Local style preview (owner 2026-12-21): flat / soft / glass, chosen with the switcher shown only in DEBUG.
(function () {
  const root = document.documentElement;
  const read = () => { try { return localStorage.getItem('sarhad.style'); } catch (error) { return null; } };
  const apply = style => {
    root.dataset.style = ['soft', 'glass'].includes(style) ? style : 'flat';
    document.querySelectorAll('[data-style-set]').forEach(button => {
      button.setAttribute('aria-pressed', String(button.dataset.styleSet === root.dataset.style));
    });
  };
  apply(read());
  document.addEventListener('click', event => {
    const button = event.target.closest('[data-style-set]');
    if (!button) return;
    try { localStorage.setItem('sarhad.style', button.dataset.styleSet); } catch (error) { /* storage blocked */ }
    apply(button.dataset.styleSet);
  });
  document.addEventListener('DOMContentLoaded', () => apply(root.dataset.style));
}());
