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
    var timer = document.querySelector('[data-seconds]'), paper = document.querySelector('[data-contest]');
    if (timer && paper) {
      var end = Date.now() + timer.dataset.seconds * 1000, out = timer.querySelector('strong'), sent = false;
      paper.addEventListener('submit', function () { sent = true; });
      // One attempt only: a reload must not lose the choices.
      var place = 'sarhad-contest:' + location.pathname, kept = {};
      try { kept = JSON.parse(sessionStorage.getItem(place)) || {}; } catch (e) { /* storage may be blocked */ }
      paper.querySelectorAll('input[type=radio]').forEach(function (input) { if (kept[input.name] === input.value) input.checked = true; });
      paper.addEventListener('change', function (event) {
        kept[event.target.name] = event.target.value;
        try { sessionStorage.setItem(place, JSON.stringify(kept)); } catch (e) { /* the choice stays on this page */ }
      });
      var tick = function () {
        var left = Math.max(0, Math.round((end - Date.now()) / 1000));
        out.textContent = Math.floor(left / 60) + ':' + String(left % 60).padStart(2, '0');
        if (!left && !sent) { sent = true; paper.submit(); }
      };
      tick();
      setInterval(tick, 1000);
    }
    var tg = window.Telegram && window.Telegram.WebApp;
    if (!tg || !tg.initData) return;
    tg.ready();
    tg.expand();
    if (!saved) root.dataset.theme = tg.colorScheme;
    document.querySelectorAll('[data-init-data]').forEach(function (input) { input.value = tg.initData; });
  });
})();
