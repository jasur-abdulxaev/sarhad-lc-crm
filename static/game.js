// Small games (D55). The server judges every answer and keeps the real clock; this page only shows them.
(function () {
  var box = document.querySelector('[data-game]'), data = JSON.parse(document.getElementById('game-data').textContent);
  var stage = box.querySelector('[data-stage]'), clock = box.querySelector('[data-clock]'), bar = box.querySelector('[data-bar]');
  var score = box.querySelector('[data-score]'), miss = box.querySelector('[data-miss]'), token = box.querySelector('[name=csrfmiddlewaretoken]').value;
  var end = Date.now() + data.left * 1000, mistakes = data.mistakes, over = false, timer;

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
  function lives() {
    miss.textContent = data.limit ? 'Xato: ' + mistakes + '/' + data.limit : mistakes ? 'Xato: ' + mistakes : '';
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
      if (!result.right) mistakes += 1;
      lives();
      then(result);
      if (result.over) setTimeout(done, 450);
    }).catch(function () {
      // Same position again is safe: the server counts an answer once.
      miss.textContent = 'Internet uzildi, yana bosing.';
      then(null);
    });
  }

  function sprint(position) {
    var question = data.questions[position], options = make('div', 'options'), busy = false;
    if (!question) return;
    stage.textContent = '';
    stage.appendChild(make('h1', 'ask', question.text));
    question.options.forEach(function (text, index) {
      var button = make('button', 'option');
      button.type = 'button';
      button.appendChild(make('i', '', 'ABCD'[index]));
      button.appendChild(make('span', '', text));
      button.addEventListener('click', function () {
        if (busy) return;
        busy = true;
        send(position, index + 1, function (result) {
          busy = false;
          if (!result) return;
          busy = true;
          button.classList.add(result.right ? 'is-right' : 'is-wrong');
          if (!result.over) setTimeout(function () { sprint(position + 1); }, result.right ? 160 : 420);
        });
      });
      options.appendChild(button);
    });
    stage.appendChild(options);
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

  if (data.kind === 'sprint') sprint(data.position); else match();
  lives();
  timer = setInterval(tick, 200);
  tick();
}());
