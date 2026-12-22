// Telegram Mini App glue. The pages also work in a normal browser.
(function () {
  var tg = window.Telegram && window.Telegram.WebApp;
  if (!tg || !tg.initData) return;
  tg.ready();
  tg.expand();
  document.documentElement.dataset.theme = tg.colorScheme;
  document.querySelectorAll('[data-init-data]').forEach(function (input) { input.value = tg.initData; });
})();
