// Student Mini App: day/night mode and Telegram glue. The pages also work in a normal browser.
(function () {
  var root = document.documentElement, KEY = 'sarhad-app-theme', saved = null;
  try { saved = localStorage.getItem(KEY); } catch (e) { /* storage may be blocked */ }
  root.dataset.theme = saved || (window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light');

  document.addEventListener('click', function (event) {
    if (!event.target.closest('[data-theme-toggle]')) return;
    saved = root.dataset.theme === 'dark' ? 'light' : 'dark';
    root.dataset.theme = saved;
    try { localStorage.setItem(KEY, saved); } catch (e) { /* the choice lasts for this page */ }
  });

  document.addEventListener('DOMContentLoaded', function () {
    var tg = window.Telegram && window.Telegram.WebApp;
    if (!tg || !tg.initData) return;
    tg.ready();
    tg.expand();
    if (!saved) root.dataset.theme = tg.colorScheme;
    document.querySelectorAll('[data-init-data]').forEach(function (input) { input.value = tg.initData; });
  });
})();
