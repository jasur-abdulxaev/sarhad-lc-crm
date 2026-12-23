// Small games (D55). The server judges every answer and keeps the real clock; this page only shows them.
(function () {
  var box = document.querySelector('[data-game]'), data = JSON.parse(document.getElementById('game-data').textContent);
  var stage = box.querySelector('[data-stage]'), clock = box.querySelector('[data-clock]'), bar = box.querySelector('[data-bar]');
  var score = box.querySelector('[data-score]'), miss = box.querySelector('[data-miss]'), token = box.querySelector('[name=csrfmiddlewaretoken]').value;
  var end = Date.now() + data.left * 1000, mistakes = data.mistakes, row = 0, over = false, timer;

  function make(tag, name, text) {
    var item = document.createElement(tag);
    item.className = name;
    if (text) item.textContent = text;
    return item;
  }
  function done() {
    if (over) return;
    over = true;
    clearInterval(timer);
    location.replace(box.dataset.done);
  }
  // A short tap of the phone inside Telegram.
  function feel(right) {
    var app = window.Telegram && window.Telegram.WebApp;
    try { app.HapticFeedback.notificationOccurred(right ? 'success' : 'error'); } catch (e) { /* only newer Telegram has it */ }
  }
  function lives() {
    var text = data.limit ? 'Xato: ' + mistakes + '/' + data.limit : mistakes ? 'Xato: ' + mistakes : '';
    miss.textContent = row > 2 ? (text ? text + ' · ' : '') + 'Ketma-ket ' + row + ' ta!' : text;
    miss.classList.toggle('is-hot', row > 2);
  }
  function tick() {
    var left = Math.max(0, end - Date.now());
    clock.textContent = Math.ceil(left / 1000);
    bar.style.transform = 'scaleX(' + left / (data.total * 1000) + ')';
    box.classList.toggle('is-last', left < 10000);
    if (!left) {
      Array.prototype.forEach.call(stage.querySelectorAll('button'), function (button) { button.disabled = true; });
      clearInterval(timer);
      miss.textContent = 'Vaqt tugadi!';
      post({stop: true}).then(done, done);
    }
  }
  function post(body) {
    return fetch(box.dataset.answer, {method: 'POST', credentials: 'same-origin', headers: {'Content-Type': 'application/json', 'X-CSRFToken': token},
      body: JSON.stringify(body)}).then(function (answer) {
      if (!answer.ok) throw new Error('answer');
      return answer.json();
    });
  }
  function send(first, second, then) {
    post({first: first, second: second}).then(function (result) {
      score.textContent = result.score;
      if (result.right) row += 1; else { mistakes += 1; row = 0; }
      feel(result.right);
      lives();
      then(result);
      if (result.over) setTimeout(done, 450);
    }).catch(function () {
      // Same position again is safe: the server counts an answer once.
      miss.textContent = 'Internet uzildi, yana bosing.';
      then(null);
    });
  }

  function choice(text, mark, act) {
    var button = make('button', 'option');
    button.type = 'button';
    if (mark) button.appendChild(make('i', '', mark));
    button.appendChild(make('span', '', text));
    button.addEventListener('click', act);
    return button;
  }
  // One question after another: the sprint, sums, true or false, and spelling.
  function ask(position) {
    var item = data.items[position], options = make('div', 'options'), busy = false, buttons = [];
    if (!item || over) return;
    stage.textContent = '';
    stage.appendChild(make('h1', data.kind === 'math' ? 'ask ask-big' : 'ask', item.text));
    function give(answer, mark) {
      if (busy) return;
      busy = true;
      send(position, answer, function (result) {
        busy = false;
        if (!result) return;
        busy = true;
        mark(result);
        if (!result.over) setTimeout(function () { ask(position + 1); }, result.right ? 160 : 900);
      });
    }
    if (item.letters) { spell(item, give); return; }
    if (item.claim) stage.appendChild(make('p', 'claim', item.claim));
    (item.options || ['Rost', 'Yolg‘on']).forEach(function (text, index) {
      buttons.push(choice(text, item.options ? 'ABCD'[index] : '', function () {
        give(index + 1, function (result) {
          buttons[index].classList.add(result.right ? 'is-right' : 'is-wrong');
          if (!result.right && buttons[result.correct - 1]) buttons[result.correct - 1].classList.add('is-right');
        });
      }));
      options.appendChild(buttons[index]);
    });
    if (data.kind !== 'sprint') options.classList.add('match-grid');
    stage.appendChild(options);
  }
  function spell(item, give) {
    var chosen = [], word = make('p', 'spelled'), tiles = make('div', 'tiles'), skip = make('button', 'quiet', 'Bilmayman');
    function draw() {
      word.textContent = chosen.map(function (tile) { return tile.textContent; }).join('') + '·'.repeat(item.letters.length - chosen.length);
    }
    function mark(result) {
      word.classList.add(result.right ? 'ok' : 'minus');
      if (!result.right) word.textContent = result.correct;
      Array.prototype.forEach.call(tiles.children, function (tile) { tile.disabled = true; });
    }
    item.letters.split('').forEach(function (letter) {
      var tile = make('button', 'option word tile', letter);
      tile.type = 'button';
      tile.addEventListener('click', function () {
        var at = chosen.indexOf(tile);
        if (at === -1) chosen.push(tile); else chosen.splice(at, 1);
        tile.classList.toggle('is-picked', at === -1);
        draw();
        if (chosen.length === item.letters.length) give(word.textContent, mark);
      });
      tiles.appendChild(tile);
    });
    skip.type = 'button';
    skip.addEventListener('click', function () { give('', mark); });
    tiles.className = 'options tiles';
    draw();
    [word, tiles, skip].forEach(function (part) { stage.appendChild(part); });
  }

  function match() {
    var found = {}, picked = {}, taken = {}, busy = false;
    data.done.forEach(function (pair) { found[pair[0]] = true; taken[pair[1]] = true; });
    function board() {
      var start = 0, grid = make('div', 'options match-grid');
      while (start < data.words.left.length) {
        var open = false;
        for (var i = start; i < start + data.board; i += 1) if (!found[i]) open = true;
        if (open) break;
        start += data.board;
      }
      if (start >= data.words.left.length) return;
      picked = {};
      stage.textContent = '';
      for (var n = start; n < start + data.board; n += 1) { grid.appendChild(card('left', n)); grid.appendChild(card('right', n)); }
      stage.appendChild(grid);
    }
    function card(side, index) {
      var button = make('button', 'option word', data.words[side][index]);
      button.type = 'button';
      button.disabled = Boolean((side === 'left' ? found : taken)[index]);
      button.addEventListener('click', function () {
        if (busy) return;
        if (picked[side]) picked[side].button.classList.remove('is-picked');
        picked[side] = {button: button, index: index};
        button.classList.add('is-picked');
        if (picked.left && picked.right) check();
      });
      return button;
    }
    function check() {
      var word = picked.left, meaning = picked.right;
      busy = true;
      send(word.index, meaning.index, function (result) {
        [word.button, meaning.button].forEach(function (button) {
          button.classList.remove('is-picked');
          if (result) button.classList.add(result.right ? 'is-right' : 'is-wrong');
          if (result && result.right) button.disabled = true;
        });
        picked = {};
        if (result && result.right) { found[word.index] = true; taken[meaning.index] = true; }
        setTimeout(function () {
          busy = false;
          [word.button, meaning.button].forEach(function (button) { button.classList.remove('is-wrong'); });
          if (result && result.right && !stage.querySelector('button:not(:disabled)') && !result.over) board();
        }, result && result.right ? 120 : 380);
      });
    }
    board();
  }

  if (data.kind === 'match') match(); else ask(data.position);
  lives();
  timer = setInterval(tick, 200);
  tick();
}());
