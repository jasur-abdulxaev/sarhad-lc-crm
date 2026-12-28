// Small games (D55, D80, D81). The server judges every answer and keeps the real clock; this page only shows them.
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
    if (item.text) stage.appendChild(make('h1', data.kind === 'math' ? 'ask ask-big' : 'ask', item.text));
    function give(answer, mark) {
      if (busy) return;
      busy = true;
      send(position, answer, function (result) {
        busy = false;
        if (!result) return;
        busy = true;
        mark(result);
        if (!result.over) setTimeout(function () { ask(position + 1); }, result.right ? (item.events ? 900 : 260) : item.events || item.goal || item.words || item.mixed ? 2200 : 900);
      });
    }
    if (item.letters) { spell(item, give); return; }
    if (item.goal) { target(item, give); return; }
    if (item.events) { order(item, give); return; }
    if (item.words) { find(item, give); return; }
    if (item.mixed) { build(item, give); return; }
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

  function plain(text, name, act) {
    var button = make('button', name, text);
    button.type = 'button';
    button.addEventListener('click', act);
    return button;
  }
  // Join two numbers into one until a single number is left. A step can always be taken back.
  function target(item, give) {
    var tiles = [], steps = [], first = null, sign = null, board = make('div', 'options tiles'), signs = make('div', 'signs'), note = make('p', 'hint');
    var tools = make('div', 'pair'), goal = make('p', 'goal');
    goal.appendChild(make('small', '', 'Nishon'));
    goal.appendChild(make('strong', '', String(item.goal)));
    function count(a, b) {
      if (sign === '+') return a + b;
      if (sign === '−') return a >= b ? a - b : null;
      if (sign === '×') return a * b;
      return b && a % b === 0 ? a / b : null;
    }
    function start() {
      tiles = item.numbers.map(function (value) { return {value: value, used: false}; });
      steps = []; first = sign = null;
      note.textContent = 'Son, amal, yana son. Hamma son bir marta ishlatiladi.';
      draw();
    }
    function draw() {
      board.textContent = signs.textContent = '';
      tiles.forEach(function (tile, index) {
        if (tile.used) return;
        var button = plain(String(tile.value), 'option word tile' + (first === index ? ' is-picked' : ''), function () { pick(index); });
        board.appendChild(button);
      });
      ['+', '−', '×', ':'].forEach(function (text) {
        var button = plain(text, 'option word tile' + (sign === text ? ' is-picked' : ''), function () { sign = text; draw(); });
        button.disabled = first === null;
        signs.appendChild(button);
      });
      undo.disabled = !steps.length;
    }
    function pick(index) {
      if (first === index) { first = sign = null; draw(); return; }
      if (first === null || !sign) { first = index; draw(); return; }
      var value = count(tiles[first].value, tiles[index].value);
      if (value === null) { note.textContent = sign === ':' ? 'Butun bo‘linmaydi.' : 'Noldan kichik chiqadi.'; sign = null; draw(); return; }
      steps.push([first, sign, index]);
      tiles[first].used = tiles[index].used = true;
      tiles.push({value: value, used: false});
      first = tiles.length - 1; sign = null; note.textContent = '';
      draw();
      if (steps.length < item.numbers.length - 1) return;
      if (value === item.goal) give(steps, mark);
      else note.textContent = value + ' chiqdi, kerak edi ' + item.goal + '. Qaytarib ko‘ring.';
    }
    function mark(result) {
      Array.prototype.forEach.call(stage.querySelectorAll('button'), function (button) { button.disabled = true; });
      goal.classList.add(result.right ? 'is-right' : 'is-wrong');
      if (!result.right) note.textContent = result.correct + ' = ' + item.goal;
    }
    var undo = plain('Qaytarish', 'soft', function () {
      var step = steps.pop();
      tiles.pop();
      tiles[step[0]].used = tiles[step[2]].used = false;
      first = sign = null; note.textContent = '';
      draw();
    });
    tools.appendChild(undo);
    tools.appendChild(plain('Bilmayman', 'soft', function () { give([], mark); }));
    [goal, board, signs, note, tools].forEach(function (part) { stage.appendChild(part); });
    start();
  }
  // Tap the events from the oldest to the newest; the fourth tap sends the line.
  function order(item, give) {
    var chosen = [], list = make('div', 'options line-up'), buttons = item.events.map(function (text, index) {
      return choice(text, ' ', function () {
        var at = chosen.indexOf(index);
        if (at === -1) chosen.push(index); else chosen.splice(at, 1);
        draw();
        if (chosen.length === buttons.length) give(chosen, mark);
      });
    });
    function draw() {
      buttons.forEach(function (button, index) {
        var at = chosen.indexOf(index);
        button.firstChild.textContent = at === -1 ? '' : at + 1;
        button.classList.toggle('is-picked', at !== -1);
      });
    }
    function mark(result) {
      result.correct.order.forEach(function (index, place) {
        var button = buttons[index];
        button.disabled = true;
        button.classList.add(chosen[place] === index ? 'is-right' : 'is-wrong');
        button.classList.remove('is-picked');
        button.firstChild.textContent = place + 1;
        button.lastChild.appendChild(make('small', '', result.correct.years[index]));
        list.appendChild(button);
      });
    }
    stage.appendChild(make('h1', 'ask', 'Eskisidan yangisiga bosing'));
    buttons.forEach(function (button) { list.appendChild(button); });
    stage.appendChild(list);
    draw();
  }
  // One word of the sentence is wrong: tap it.
  function find(item, give) {
    var line = make('p', 'sentence'), buttons = item.words.map(function (text, index) {
      return plain(text, 'quiet token', function () {
        give(index, function (result) {
          buttons[index].classList.add(result.right ? 'is-right' : 'is-wrong');
          buttons[result.correct.place].classList.add('is-right');
          buttons[result.correct.place].textContent = result.correct.mend;
        });
      });
    });
    stage.appendChild(make('h1', 'ask', 'Xato so‘zni bosing'));
    buttons.forEach(function (button) { line.appendChild(button); });
    stage.appendChild(line);
  }
  // Put the words in order; a word in the line goes back when it is tapped.
  function build(item, give) {
    var chosen = [], sent = false, line = make('div', 'built'), pool = make('div', 'options tiles');
    function draw() {
      line.textContent = pool.textContent = '';
      chosen.forEach(function (index, place) {
        line.appendChild(plain(item.mixed[index], 'option word chip', function () { if (!sent) { chosen.splice(place, 1); draw(); } }));
      });
      item.mixed.forEach(function (text, index) {
        var button = plain(text, 'option word chip', function () {
          if (sent) return;
          chosen.push(index);
          draw();
          if (chosen.length === item.mixed.length) finish(chosen);
        });
        button.disabled = chosen.indexOf(index) !== -1;
        pool.appendChild(button);
      });
    }
    function finish(answer) {
      sent = true;
      give(answer, function (result) {
        line.classList.add(result.right ? 'is-right' : 'is-wrong');
        if (!result.right) line.textContent = result.correct;
      });
      setTimeout(function () { sent = false; }, 1500);  // the network may have failed: let the player try again
    }
    [line, pool, plain('Bilmayman', 'quiet', function () { finish([]); })].forEach(function (part) { stage.appendChild(part); });
    draw();
  }
  // The word of the day: no clock, six tries.
  function word() {
    var rows = data.rows, guess = '', busy = false, grid = make('div', 'guesses'), keys = make('div', 'keys'), note = make('p', 'hint'), known = {};
    function draw() {
      grid.textContent = '';
      for (var row = 0; row < data.tries; row += 1) {
        for (var place = 0; place < data.size; place += 1) {
          var done = rows[row], text = done ? done[0][place] : row === rows.length ? guess[place] || '' : '';
          grid.appendChild(make('b', done ? 'mark-' + done[1][place] : text ? 'is-typed' : '', text));
        }
      }
      rows.forEach(function (row) {
        row[0].split('').forEach(function (letter, place) { if ('xyg'.indexOf(row[1][place]) > 'xyg'.indexOf(known[letter] || '')) known[letter] = row[1][place]; });
      });
      Array.prototype.forEach.call(keys.querySelectorAll('[data-key]'), function (key) {
        if (known[key.dataset.key]) key.classList.add('mark-' + known[key.dataset.key]);
      });
      note.textContent = data.hint ? 'Yordam: ' + data.hint : 'Yashil – joyida, sariq – bor, lekin boshqa joyda.';
    }
    function type(letter) { if (!busy && guess.length < data.size) { guess += letter; draw(); } }
    function back() { if (!busy) { guess = guess.slice(0, -1); draw(); } }
    function enter() {
      if (busy) return;
      if (guess.length < data.size) { note.textContent = data.size + ' ta harf kerak.'; return; }
      busy = true;
      post({first: rows.length, second: guess}).then(function (result) {
        rows.push([guess, result.correct.marks]);
        data.hint = result.correct.hint;
        guess = '';
        known = {};
        draw();
        feel(result.right);
        if (result.over) setTimeout(done, 1200); else busy = false;
      }).catch(function () { busy = false; note.textContent = 'Internet uzildi, yana bosing.'; });
    }
    data.keys.forEach(function (letters, index) {
      var row = make('div', '');
      if (index === 2) row.appendChild(plain('OK', 'quiet key wide', enter));
      letters.split('').forEach(function (letter) {
        var key = plain(letter, 'quiet key', function () { type(letter); });
        key.dataset.key = letter;
        row.appendChild(key);
      });
      if (index === 2) {
        var erase = plain('⌫', 'quiet key wide', back);
        erase.setAttribute('aria-label', 'O‘chirish');
        row.appendChild(erase);
      }
      keys.appendChild(row);
    });
    document.addEventListener('keydown', function (event) {
      if (event.ctrlKey || event.metaKey || event.altKey) return;
      if (event.key === 'Backspace') back();
      else if (event.key === 'Enter') { event.preventDefault(); enter(); }
      else if (data.keys.join('').indexOf(event.key) !== -1 && event.key.length === 1) type(event.key);
    });
    box.classList.add('is-calm');
    stage.textContent = '';
    [grid, note, keys].forEach(function (part) { stage.appendChild(part); });
    draw();
  }
  // Two boards of sixteen words: pick four that belong together.
  function groups() {
    var done = data.done, picked = [], busy = false;
    function board() {
      var number = Math.floor(done.length / 4), tiles = data.boards[number], here = done.filter(function (item) { return item[0] === number; });
      if (!tiles || over) return;
      var grid = make('div', 'options match-grid group-grid'), taken = [].concat.apply([], here.map(function (item) { return item[1]; }));
      var check = plain('Tekshirish', 'group-send', send4), short = tiles.every(function (text) { return text.length < 10 || (text.length < 17 && text.indexOf(' ') > 0); });
      picked = [];
      stage.textContent = '';
      stage.appendChild(make('h1', 'ask', (number + 1) + '-doska: mos 4 tasini toping'));
      here.forEach(function (item) {
        var row = make('p', 'group-found');
        row.appendChild(make('strong', '', item[2]));
        row.appendChild(make('span', '', item[1].map(function (place) { return tiles[place]; }).join(', ')));
        stage.appendChild(row);
      });
      if (short) grid.classList.add('is-small');
      tiles.forEach(function (text, place) {
        if (taken.indexOf(place) !== -1) return;
        var button = plain(text, 'option word', function () {
          var at = picked.indexOf(place);
          if (busy || (at === -1 && picked.length === 4)) return;
          if (at === -1) picked.push(place); else picked.splice(at, 1);
          button.classList.toggle('is-picked', at === -1);
          check.disabled = picked.length !== 4;
        });
        button.dataset.place = place;
        grid.appendChild(button);
      });
      check.disabled = true;
      stage.appendChild(grid);
      stage.appendChild(check);
      function send4() {
        if (busy) return;
        busy = true;
        check.disabled = true;
        send(number, picked.slice(), function (result) {
          var tapped = Array.prototype.filter.call(grid.children, function (button) { return picked.indexOf(Number(button.dataset.place)) !== -1; });
          if (!result) { busy = false; check.disabled = false; return; }
          tapped.forEach(function (button) { button.classList.add(result.right ? 'is-right' : 'is-wrong'); });
          if (result.right) done.push([number, picked.slice(), result.correct.name]);
          else if (result.correct.near) miss.textContent += ' · Yaqin: 3 tasi mos';
          setTimeout(function () {
            busy = false;
            if (result.right) { if (!result.over) board(); return; }
            tapped.forEach(function (button) { button.classList.remove('is-wrong'); });
            check.disabled = picked.length !== 4;
          }, result.right ? 350 : 600);
        });
      }
    }
    board();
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

  if (data.kind === 'word') { word(); return; }
  if (data.kind === 'match') match(); else if (data.kind === 'groups') groups(); else ask(data.position);
  lives();
  timer = setInterval(tick, 200);
  tick();
}());
