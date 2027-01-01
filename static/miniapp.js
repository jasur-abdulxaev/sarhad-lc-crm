// Student Mini App: day/night mode and Telegram glue. The pages also work in a normal browser.
(function () {
  var root = document.documentElement, KEY = 'sarhad-app-theme', saved = null;
  try { saved = localStorage.getItem(KEY); } catch (e) { /* storage may be blocked */ }
  root.dataset.theme = saved || (window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light');

  try { if (sessionStorage.getItem('sarhad-seen')) root.classList.add('seen'); sessionStorage.setItem('sarhad-seen', 1); } catch (e) { /* the photo moves on every page */ }

  // Telegram for Android names the phone's strength at the end of its browser line; other browsers tell only the memory.
  var strength = /Telegram-Android.*;\s*(LOW|AVERAGE|HIGH)\)/.exec(navigator.userAgent);
  if (strength ? strength[1] !== 'HIGH' : navigator.deviceMemory <= 2) root.classList.add('plain');

  // A tap answers at once: the tab lights up and a line runs while the next page is on its way.
  document.addEventListener('click', function (event) {
    var link = event.target.closest('a[href]');
    if (!link || event.defaultPrevented || event.button || event.ctrlKey || event.metaKey || event.shiftKey || link.target || link.hasAttribute('download')) return;
    if (link.origin !== location.origin || link.getAttribute('href').charAt(0) === '#') return;
    if (link.closest('.tabs')) light(link);
    going();
  });
  document.addEventListener('submit', function (event) { if (!event.defaultPrevented) going(); });
  var tab = null;  // the tab of this page, lit again when the next one does not come
  function light(link) {
    var old = document.querySelector('.tabs [aria-current]');
    tab = tab || old;
    if (old) old.removeAttribute('aria-current');
    link.setAttribute('aria-current', 'page');
  }
  function rest() { root.classList.remove('going'); if (tab) { light(tab); tab = null; } }
  function going() { root.classList.add('going'); setTimeout(rest, 8000); }
  window.addEventListener('pageshow', rest);

  // On the full screen the phone's clock and Telegram's own buttons lie over the page: everything starts below them.
  // Telegram tells the size a moment after the start, so the last one is kept: the next page must not jump.
  var above = 0;
  function space(size) {
    above = size;
    root.style.setProperty('--above', size + 'px');
    try { sessionStorage.setItem('sarhad-above', size); } catch (e) { /* the page jumps once */ }
  }
  try { space(Number(sessionStorage.getItem('sarhad-above')) || 0); } catch (e) { /* storage may be blocked */ }
  function keepClear(tg) {
    function measure() {
      var size = ((tg.safeAreaInset || {}).top || 0) + ((tg.contentSafeAreaInset || {}).top || 0);
      if (size !== above) space(size);
    }
    tg.onEvent('safeAreaChanged', measure);
    tg.onEvent('contentSafeAreaChanged', measure);
    setTimeout(measure, 1000);  // no event comes when nothing lies over the page any more
  }

  document.addEventListener('click', function (event) {
    if (!event.target.closest('[data-theme-toggle]')) return;
    saved = root.dataset.theme === 'dark' ? 'light' : 'dark';
    root.dataset.theme = saved;
    try { localStorage.setItem(KEY, saved); } catch (e) { /* the choice lasts for this page */ }
  });

  // The four questions of the first launch, one at a time. Without JavaScript they are one plain form.
  function steps(form) {
    var parts = Array.prototype.slice.call(form.querySelectorAll('fieldset')), dots = form.querySelectorAll('.steps li');
    var bad = form.querySelector('.field-bad'), now = bad ? parts.indexOf(bad.closest('fieldset')) : 0;
    var label = form.querySelector('[data-phone-label]'), own = label.textContent;
    function show(index, focus) {
      now = index;
      parts.forEach(function (part, number) { part.hidden = number !== now; });
      dots.forEach(function (dot, number) { dot.className = number < now ? 'is-right' : number === now ? 'is-now' : ''; });
      // A ring around the first card would look like a ready answer, so the whole question takes the focus.
      if (focus) { parts[now].tabIndex = -1; (parts[now].querySelector('input:not([type=radio])') || parts[now]).focus({preventScroll: true}); }
    }
    function ready() {
      return Array.prototype.every.call(parts[now].querySelectorAll('input'), function (field) { return field.reportValidity(); });
    }
    function next() { if (now < parts.length - 1 && ready()) show(now + 1, true); }
    function phone() {
      var age = form.querySelector('[name=age]:checked');
      label.textContent = age && Number(age.value) <= Number(form.dataset.child) ? label.dataset.childText : own;
    }
    form.classList.add('is-live');
    form.querySelectorAll('[data-next],[data-back]').forEach(function (button) {
      button.hidden = false;
      button.addEventListener('click', function () { if (button.hasAttribute('data-next')) next(); else show(now - 1, true); });
    });
    // A tap on a card is the answer; arrow keys only move, so the keyboard confirms with Enter.
    form.querySelectorAll('.picks input').forEach(function (input) {
      input.addEventListener('change', phone);
      input.addEventListener('click', function (event) { if (event.detail) setTimeout(next, 220); });
    });
    form.addEventListener('keydown', function (event) {
      if (event.key === 'Enter' && event.target.matches('input') && now < parts.length - 1) { event.preventDefault(); next(); }
    });
    phone();
    show(Math.max(now, 0), false);
  }

  // Invite friends: Telegram opens its own list of chats, as when a message is forwarded. Nothing is only copied.
  document.addEventListener('click', function (event) {
    var button = event.target.closest('[data-share]');
    if (!button) return;
    var link = 'https://t.me/share/url?url=' + encodeURIComponent(button.dataset.share) + '&text=' + encodeURIComponent(button.dataset.shareText);
    var tg = window.Telegram && window.Telegram.WebApp;
    if (tg && tg.initData && tg.openTelegramLink) { tg.openTelegramLink(link); return; }
    // Outside Telegram the same address opens the app and its list; a blocked new window falls back to this one.
    var opened = window.open(link, '_blank');
    if (opened) opened.opener = null; else location.href = link;
  });

  // The teacher's register: every tap is saved at once, one after another, because each save moves the lesson's version.
  function attendance(form) {
    var version = form.elements.version, status = form.querySelector('[data-marked]'), bad = form.querySelector('[data-mark-error]');
    var all = form.querySelector('[data-all]'), done = form.querySelector('[data-all-done]'), radios = Array.prototype.slice.call(form.querySelectorAll('input[type=radio]'));
    var total = radios.length / 2, saved = {}, queue = Promise.resolve(), waiting = 0;
    function chosen() { return radios.filter(function (radio) { return radio.checked; }); }
    function show() {
      var count = chosen().length;
      status.innerHTML = '<strong>' + count + ' / ' + total + '</strong> ' + (waiting ? 'saqlanmoqda…' : 'belgilandi');
      all.hidden = count === total;
      done.hidden = count !== total;
    }
    function save(list) {
      waiting += 1;
      bad.hidden = true;
      show();
      queue = queue.then(function () {
        var data = new FormData();
        data.append('csrfmiddlewaretoken', form.elements.csrfmiddlewaretoken.value);
        data.append('version', version.value);
        list.forEach(function (radio) { data.append(radio.name, radio.value); });
        return fetch(form.action, {method: 'POST', body: data, credentials: 'same-origin', headers: {'X-Requested-With': 'fetch'}}).then(function (response) {
          return response.json().then(function (body) { if (!response.ok) throw new Error(body.error); return body; }, function () { throw new Error(''); });
        }, function () { throw new Error('Internet yo‘q. Ulanib, qayta bosing.'); }).then(function (body) {
          version.value = body.version;
          list.forEach(function (radio) { saved[radio.name] = radio.value; });
        }).catch(function (error) {
          // The page must never show a mark that the centre did not get.
          list.forEach(function (one) { radios.forEach(function (radio) { if (radio.name === one.name) radio.checked = saved[radio.name] === radio.value; }); });
          bad.textContent = 'Saqlanmadi. ' + (error.message || 'Sahifani yangilab, qayta urinib ko‘ring.');
          bad.hidden = false;
        });
      }).then(function () { waiting -= 1; show(); });
    }
    chosen().forEach(function (radio) { saved[radio.name] = radio.value; });
    form.querySelector('[data-save]').hidden = true;
    form.addEventListener('change', function (event) { save([event.target]); });
    // «Tayyor» leaves only when the centre has every mark; after a failed save the page stays with the reason.
    done.addEventListener('click', function (event) {
      event.preventDefault();
      done.disabled = true;
      queue.then(function () {
        if (bad.hidden && chosen().length === total) location.href = form.dataset.doneUrl;
        else done.disabled = false;
      });
    });
    form.addEventListener('submit', function (event) {
      event.preventDefault();
      var marked = chosen().map(function (radio) { return radio.name; });
      var rest = radios.filter(function (radio) { return radio.value === 'present' && marked.indexOf(radio.name) < 0; });
      rest.forEach(function (radio) { radio.checked = true; });
      if (rest.length) save(rest);
    });
  }

  // The line below the field says what the balance will be.
  function coinBox(form) {
    var amount = form.elements.amount, hint = form.querySelector('[data-coin-hint]'), error = form.querySelector('.note-bad');
    function show() {
      var number = Number(amount.value) || 0, balance = Number(form.dataset.balance), after = balance + number;
      hint.textContent = !number ? '' : Math.abs(number) > 100 ? 'Bir martada ko‘pi bilan 100 coin' : after < 0 ? 'Mumkin emas: ' + balance + ' coin bor' : 'Bo‘ladi: ' + after + ' coin';
    }
    form.addEventListener('input', function () {
      if (error) error.hidden = true;
      show();
    });
    if (!error) show();
  }

  // The Telegram photo becomes the profile photo: asked once per start for each account.
  function keepPhoto(tg) {
    var form = document.querySelector('[data-telegram-photo]'), account = form && form.dataset.telegramPhoto;
    if (!form || !window.fetch) return;
    try {
      if (sessionStorage.getItem('sarhad-photo') === account) return;
      sessionStorage.setItem('sarhad-photo', account);
    } catch (e) { return; /* without storage every page would ask */ }
    var data = new FormData(form);
    data.append('init_data', tg.initData);
    fetch(form.action, {method: 'POST', body: data, credentials: 'same-origin', keepalive: true}).then(function (response) {
      return response.ok ? response.json() : {};
    }).then(function (body) {
      var face = document.querySelector('.person .face');
      if (!face || !body.url) return;
      var image = new Image();
      image.className = 'face';
      image.alt = '';
      image.onload = function () { face.replaceWith(image); };
      image.src = body.url;
    }).catch(function () { /* the letter stays; the next start asks again */ });
  }

  // A badge level reached since this phone last looked is told once. The first look only remembers.
  function newAward(part) {
    var place = 'sarhad-awards:' + part.dataset.account, before, fresh;
    if (document.querySelector('.toast')) return;
    try { before = localStorage.getItem(place); localStorage.setItem(place, part.dataset.awards); } catch (e) { return; }
    if (before === null) return;
    var old = {};
    before.split(',').forEach(function (pair) { var bits = pair.split(':'); old[bits[0]] = Number(bits[1]); });
    fresh = part.dataset.awards.split(',').map(function (pair) { return pair.split(':'); }).filter(function (bits) { return Number(bits[1]) > (old[bits[0]] || 0); });
    if (!fresh.length) return;
    var best = fresh.sort(function (one, two) { return two[1] - one[1]; })[0], stage = Number(best[1]), said = document.createElement('div');
    var ready = Array.prototype.filter.call(part.querySelectorAll('[data-badge]'), function (item) { return item.dataset.badge === best[0]; })[0];
    if (!ready) return;
    said.className = 'cheer up-' + stage;
    said.setAttribute('role', 'status');
    said.appendChild(ready.content.cloneNode(true));
    if (fresh.length > 1) said.querySelector('span').textContent += ' Yana ' + (fresh.length - 1) + ' ta yangi';
    ['#ff5fc4', '#ffd23f', '#45d5ff', '#5ff0a0', '#b04dff', '#ff7a3f'].forEach(function (color, number) {
      for (var piece = 0; piece < 4 + 2 * stage; piece += 1) {
        var paper = document.createElement('b');
        paper.style.background = color;
        paper.style.left = (number * 17 + piece * 31) % 100 + '%';
        paper.style.animationDelay = (number * 7 + piece * 5) % 12 / 12 + 's';
        said.appendChild(paper);
      }
    });
    // It goes away by itself; a tap closes it at once.
    var close = function () { said.remove(); };
    said.addEventListener('click', close);
    setTimeout(close, stage > 4 ? 5000 : 3400);
    document.body.appendChild(said);
  }

  // The heart: a lost piece falls out once, a tap on any heart opens the details.
  function life(box) {
    var now = Number(box.dataset.count), before = null;
    try { before = sessionStorage.getItem('sarhad-lives'); sessionStorage.setItem('sarhad-lives', now); } catch (e) { /* no animation then */ }
    if (before !== null && Number(before) > now) {
      document.querySelectorAll('.life-heart').forEach(function (heart) {
        for (var piece = now; piece < Number(before); piece += 1) heart.querySelectorAll('rect')[piece].classList.add('gone');
      });
    }
    document.querySelectorAll('[data-hearts]').forEach(function (button) {
      button.addEventListener('click', function () { if (box.showModal) box.showModal(); else box.setAttribute('open', ''); });
    });
    box.addEventListener('click', function (event) { if (event.target === box) box.close(); });
  }

  document.addEventListener('DOMContentLoaded', function () {
    document.querySelectorAll('.chips').forEach(function (row) {
      var on = row.querySelector('[aria-current]');
      if (on) row.scrollLeft = on.offsetLeft - row.offsetLeft - (row.clientWidth - on.offsetWidth) / 2;
    });
    var heart = document.querySelector('[data-life]');
    if (heart) life(heart);
    var register = document.querySelector('[data-attendance]');
    if (register && window.fetch) attendance(register);
    // A short message is said once: a reload must not repeat it.
    if (document.querySelector('.toast')) {
      var here = new URL(location.href);
      ['saved', 'done'].forEach(function (key) { here.searchParams.delete(key); });
      history.replaceState(null, '', here);
    }
    var badges = document.querySelector('[data-awards]');
    if (badges) newAward(badges);
    var box = document.querySelector('[data-coin-box]');
    if (box) coinBox(box);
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
    var form = document.querySelector('[data-steps]');
    if (form) steps(form);
    var tg = window.Telegram && window.Telegram.WebApp;
    if (!tg || !tg.initData) return;
    tg.ready();
    tg.expand();
    keepClear(tg);
    if (!saved) root.dataset.theme = tg.colorScheme;
    keepPhoto(tg);
    // Telegram's own back button does the same as the one on the page.
    var back = document.querySelector('a.back');
    if (tg.BackButton && tg.isVersionAtLeast('6.1')) {
      tg.BackButton[back ? 'show' : 'hide']();
      if (back) tg.BackButton.onClick(function () { location.href = back.href; });
    }
    document.querySelectorAll('[data-init-data]').forEach(function (input) { input.value = tg.initData; });
    var name = document.querySelector('[data-tg-name]'), user = tg.initDataUnsafe && tg.initDataUnsafe.user;
    if (name && !name.value && user && user.first_name) name.value = user.first_name;
    // First screen inside Telegram: a known guest goes straight in, a new one gets the four questions.
    var share = document.querySelector('[data-share-phone]');
    if (share && tg.requestContact) {
      var note = document.querySelector('[data-share-note]');
      share.hidden = false;
      document.querySelector('[data-no-telegram]').hidden = true;
      share.addEventListener('click', function () {
        tg.requestContact(function (sent) {
          note.hidden = false;
          note.textContent = sent ? 'Tekshirilyapti…' : 'Raqam yuborilmadi. Qayta urinib ko‘ring.';
          // The number goes to the bot, which marks the account; the page then shows the next step.
          if (sent) setTimeout(function () { location.reload(); }, 2500);
        });
      });
    }
    var enter = document.querySelector('[data-tg-enter]');
    if (enter) enter.submit();
  });
})();
