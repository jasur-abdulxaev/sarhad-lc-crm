// "14:00", "9:30" or just "14" as HH:MM; an empty text when there is no such time.
const clock = (value) => {
  const parts = /^(\d{1,2})(?::(\d{2})?)?$/.exec(value);
  return parts && Number(parts[1]) < 24 && Number(parts[2] || 0) < 60 ? `${parts[1].padStart(2, '0')}:${parts[2] || '00'}` : '';
};
// Two typed digits are an hour; "93" can only be the start of 9:3…
const typedHour = (value) => (Number(value) < 24 ? value + ':' : `${value[0]}:${value[1]}`);

/* A native date box follows the browser's language, so an English one wants the month first and "15.01.2027"
   cannot be typed. The visible box is always day.month.year, with 24 hours where a time belongs to it;
   the native one keeps the calendar and sends the ISO value. */
document.querySelectorAll('input[type="date"], input[type="datetime-local"]').forEach((native) => {
  const timed = native.type === 'datetime-local';
  const first = native.value;
  const text = document.createElement('input');
  text.type = 'text'; text.inputMode = 'numeric'; text.autocomplete = 'off'; text.maxLength = timed ? 16 : 10;
  text.placeholder = timed ? 'kk.oo.yyyy 14:00' : 'kk.oo.yyyy';
  text.id = native.id; native.removeAttribute('id');  // the label and the error link lead to the visible box
  text.required = native.required; native.required = false;
  text.disabled = native.disabled;
  ['aria-describedby', 'aria-invalid', 'aria-label'].forEach((name) => {
    if (native.hasAttribute(name)) text.setAttribute(name, native.getAttribute(name));
  });
  const button = document.createElement('button');
  button.type = 'button'; button.className = 'date-open'; button.disabled = native.disabled;
  button.setAttribute('aria-label', 'Kalendarni ochish');
  button.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3.5" y="5" width="17" height="15.5" rx="2.5"/><path d="M3.5 10h17M8 3v4M16 3v4"/></svg>';
  const box = document.createElement('span');
  box.className = 'date-box';
  native.before(box); box.append(text, native, button);
  native.tabIndex = -1; native.setAttribute('aria-hidden', 'true');

  const iso = (value) => {
    const parts = /^(\d{1,2})\.(\d{1,2})\.(\d{4}|\d{2})(?: (.*))?$/.exec(value.trim());
    if (!parts || timed !== Boolean(parts[4])) return '';
    const [day, month, year] = [Number(parts[1]), Number(parts[2]), Number(parts[3].length === 2 ? '20' + parts[3] : parts[3])];
    const date = new Date(Date.UTC(year, month - 1, day));
    const real = year >= 2000 && year <= 2099 && date.getUTCMonth() === month - 1 && date.getUTCDate() === day;
    if (!real || (timed && !clock(parts[4]))) return '';
    const result = date.toISOString().slice(0, 10) + (timed ? 'T' + clock(parts[4]) : '');
    // The seconds filled in by the server decide the order of payments, so the same minute keeps them.
    return first.slice(0, 16) === result ? first : result;
  };
  const check = () => text.setCustomValidity(text.value && !native.value
    ? (timed ? 'Sana va vaqtni 15.01.2027 14:00 ko‘rinishida yozing.' : 'Sanani kun.oy.yil tartibida yozing, masalan 15.01.2027.') : '');
  const show = () => {
    if (native.value) {
      const [day, time] = native.value.split('T');
      text.value = day.split('-').reverse().join('.') + (time ? ' ' + time.slice(0, 5) : '');
    }
    check();
  };
  text.addEventListener('input', (event) => {
    const parts = text.value.replace(/^\D+/, '').split(/\D+/);
    let value = parts.slice(0, timed ? 5 : 3).reduce((done, part, index) => done + ['.', '.', ' ', ':'][index - 1] + part);
    if (!(event.inputType || '').startsWith('delete') && text.selectionStart === text.value.length) {
      value = value.replace(/^(\d{2})(\d{2})(\d{4})(\d{4})?$/, (_, day, month, year, time) => `${day}.${month}.${year}` + (time ? ` ${time.slice(0, 2)}:${time.slice(2)}` : ''));
      if (/^(\d{2}|\d{1,2}\.\d{2})$/.test(value)) value += '.';
      else if (timed && /^\d{1,2}\.\d{1,2}\.\d{4}$/.test(value)) value += ' ';
      else if (timed) value = value.replace(/^(\S+ )(\d{2})$/, (_, day, hour) => day + typedHour(hour));
    }
    if (value !== text.value) text.value = value;
    native.value = iso(text.value);
    check();
    native.dispatchEvent(new Event('input', {bubbles: true}));
  });
  text.addEventListener('change', () => { native.value = iso(text.value); show(); });
  native.addEventListener('change', () => { if (!native.value) text.value = ''; show(); });
  window.addEventListener('pageshow', show);  // the browser puts the old value back after "Orqaga"
  button.addEventListener('click', () => { try { native.showPicker(); } catch (error) { native.focus(); } });
  show();
});

// A native time box of an English browser wants AM or PM. This one is always 24 hours: 1400, 14:00, 9.30 and 9 are all understood.
document.querySelectorAll('input[type="time"]').forEach((input) => {
  const {min, max} = input;
  const saved = input.value.slice(0, 5);
  input.type = 'text'; input.inputMode = 'numeric'; input.autocomplete = 'off'; input.maxLength = 5;
  input.placeholder = 'Masalan, 14:00';
  input.value = saved;
  const check = () => {
    const time = clock(input.value);
    let problem = '';
    if (input.value && !time) problem = 'Vaqtni soat:daqiqa tartibida yozing, masalan 14:00.';
    else if (time && ((min && time < min) || (max && time > max))) problem = `Markaz ${min} dan ${max} gacha ishlaydi.`;
    input.setCustomValidity(problem);
  };
  input.addEventListener('input', (event) => {
    let value = input.value.replace(/[^\d]+/g, ':').replace(/^:/, '');
    if (!(event.inputType || '').startsWith('delete') && input.selectionStart === input.value.length) {
      value = value.replace(/^(\d{1,2})(\d{2})$/, '$1:$2');
      if (/^\d{2}$/.test(value)) value = typedHour(value);
    }
    if (value !== input.value) input.value = value;
    check();
  });
  input.addEventListener('change', () => { input.value = clock(input.value) || input.value; check(); });
  window.addEventListener('pageshow', check);
  check();
});

// Filters without a button: choosing a value shows the result at once.
document.querySelectorAll('form[data-auto-submit]').forEach((form) => {
  form.addEventListener('change', () => form.requestSubmit());
});

// The timetable opens at the current hour instead of the early morning.
document.querySelectorAll('[data-timetable]').forEach((box) => {
  const now = box.querySelector('.cal-now');
  if (now) box.scrollTop = now.offsetTop - box.clientHeight / 3;
});

// Presets are optional: native checkboxes still work without JavaScript.
function addWeekdayPresets(boxes, changed) {
  const presets = document.createElement('div');
  presets.className = 'weekday-presets';
  [['Toq kunlar (Du, Cho, Ju)', [0, 2, 4]], ['Juft kunlar (Se, Pay, Sha)', [1, 3, 5]], ['Tozalash', []]].forEach(([label, days]) => {
    const button = document.createElement('button');
    button.type = 'button'; button.className = 'button-secondary'; button.textContent = label;
    button.addEventListener('click', () => {
      boxes.forEach(box => { box.checked = days.includes(Number(box.value)); });
      changed();
    });
    presets.append(button);
  });
  (boxes[0].closest('fieldset') || boxes[0].closest('.weekday-options')).append(presets);
}

const plannedDays = [...document.querySelectorAll('input[name="planned_weekdays"]')];
if (plannedDays.length) addWeekdayPresets(plannedDays, () => {});

document.querySelectorAll('.schedule-form').forEach((form) => {
  const boxes = [...form.querySelectorAll('input[name="weekdays"]')];
  if (!boxes.length) return;
  addWeekdayPresets(boxes, () => update());
  const preview = document.createElement('output');
  preview.className = 'schedule-preview'; preview.setAttribute('aria-live', 'polite');
  form.querySelector('.form-fields').after(preview);
  const update = () => {
    const days = boxes.filter(box => box.checked).map(box => Number(box.value));
    const start = form.elements.start_date.value, end = form.elements.end_date.value;
    if (!days.length || !start || !end) { preview.textContent = 'Kunlar va sana oralig‘ini tanlang — darslar soni shu yerda ko‘rinadi.'; return; }
    const first = Date.parse(start + 'T00:00:00Z'), last = Date.parse(end + 'T00:00:00Z');
    const length = (last - first) / 86400000;
    if (!Number.isFinite(length) || length < 0 || length > 366) { preview.textContent = 'Sana oralig‘ini tekshiring: oxirgi sana boshlanishdan oldin bo‘lmasin, oraliq 366 kundan oshmasin.'; return; }
    let count = 0;
    for (let date = first; date <= last; date += 86400000) {
      if (days.includes((new Date(date).getUTCDay() + 6) % 7)) count++;
    }
    preview.textContent = `Haftada ${days.length} kun · tanlangan oraliqda ${count} ta dars. Saqlashda xona va o‘qituvchi bandligi tekshiriladi.`;
  };
  form.addEventListener('change', update); form.addEventListener('input', update); update();
});

// Update only the coin area so unsaved attendance choices stay intact.
const pendingCoinForms = new WeakSet();
let pendingCoinCount = 0;
document.addEventListener('submit', async (event) => {
  const form = event.target;
  if (!form.matches('.inline-award form') || !window.fetch) return;
  event.preventDefault();
  if (pendingCoinForms.has(form)) return;
  pendingCoinForms.add(form);
  pendingCoinCount++;
  const row = form.closest('.teacher-student-row');
  const feedback = document.getElementById('coin-feedback');
  const button = form.querySelector('button[type="submit"]');
  const attendanceButton = document.querySelector('button[form="attendance-form"]');
  button.disabled = true;
  if (attendanceButton) attendanceButton.disabled = true;
  feedback.textContent = 'Coin saqlanmoqda…';
  try {
    const response = await fetch(form.getAttribute('action') || location.href, {
      method: 'POST', body: new FormData(form), credentials: 'same-origin'
    });
    const html = new DOMParser().parseFromString(await response.text(), 'text/html');
    const updated = html.getElementById(row.id)?.querySelector('.teacher-coin');
    if (!updated) throw new Error('Unexpected response');
    row.querySelector('.teacher-coin').replaceWith(updated);
    feedback.textContent = response.ok ? 'Coin berildi.' : 'Coin saqlanmadi. O‘quvchi yonidagi xatolarni tekshiring.';
    if (response.ok) row.querySelector('.inline-award summary')?.focus();
  } catch (_) {
    feedback.textContent = 'Natijani tekshirib bo‘lmadi. Qayta berishdan oldin Coin tarixini tekshiring.';
  } finally {
    pendingCoinForms.delete(form);
    pendingCoinCount--;
    button.disabled = false;
    if (attendanceButton) attendanceButton.disabled = pendingCoinCount > 0;
  }
});
// Native selects remain available when scripting is unavailable.
const attendanceSelects = [...document.querySelectorAll('.teacher-attendance select')];
const progress = document.querySelector('[data-attendance-progress]');
const refreshAttendance = () => {
  if (progress) progress.textContent = `${attendanceSelects.filter(s => s.value !== 'unmarked').length} / ${attendanceSelects.length} belgilandi`;
};
attendanceSelects.forEach(select => {
  const choices = document.createElement('div');
  choices.className = 'attendance-choices';
  choices.setAttribute('role', 'group');
  choices.setAttribute('aria-label', select.closest('article').querySelector('h3').textContent + ' — davomat');
  [...select.options].filter(option => option.value !== 'unmarked').forEach(option => {
    const button = document.createElement('button');
    button.type = 'button'; button.textContent = option.textContent;
    button.dataset.mark = option.value;
    button.addEventListener('click', () => { select.value = option.value; select.dispatchEvent(new Event('change', {bubbles: true})); });
    choices.append(button);
  });
  const update = () => {
    choices.querySelectorAll('button').forEach(button => button.setAttribute('aria-pressed', String(button.dataset.mark === select.value)));
    refreshAttendance();
  };
  select.after(choices); select.hidden = true;
  select.addEventListener('change', update); update();
});
document.querySelector('[data-mark-all]')?.addEventListener('click', () => {
  attendanceSelects.forEach(select => { select.value = 'present'; select.dispatchEvent(new Event('change', {bubbles: true})); });
});
document.querySelector('[data-student-search]')?.addEventListener('input', event => {
  const query = event.target.value.trim().toLocaleLowerCase();
  const rows = [...document.querySelectorAll('.teacher-student-row')];
  rows.forEach(row => { row.hidden = !row.querySelector('h3').textContent.toLocaleLowerCase().includes(query); });
  document.querySelector('[data-search-empty]').hidden = rows.some(row => !row.hidden);
});
// Delegation also covers coin forms replaced after a successful award.
document.addEventListener('click', event => {
  const button = event.target.closest('[data-coin-amount]');
  if (!button) return;
  const input = button.closest('form').elements.amount;
  input.value = button.dataset.coinAmount;
  input.dispatchEvent(new Event('input', {bubbles: true}));
});
// The register writes one attendance cell at a time; all dates are authorized on the server.
let registerBusy = false;
document.addEventListener('submit', async event => {
  const form = event.target;
  if (!form.matches('.register-mark, .register-award') || !window.fetch) return;
  event.preventDefault();
  if (registerBusy) return;
  registerBusy = true;
  const feedback = document.getElementById('register-feedback');
  const payload = new FormData(form);
  if (event.submitter?.name) payload.append(event.submitter.name, event.submitter.value);
  const isMark = form.matches('.register-mark');
  const isClear = isMark && payload.get('mark') === 'unmarked';
  const row = form.closest('.register-row');
  const lessonId = form.elements.lesson_id?.value;
  const controls = [...document.querySelectorAll('.teacher-register button:enabled'),
    ...form.querySelectorAll('input:not([type=hidden]):enabled, select:enabled')];
  controls.forEach(control => { control.disabled = true; });
  feedback.textContent = isMark ? 'Davomat saqlanmoqda…' : 'Coin saqlanmoqda…';
  try {
    const response = await fetch(location.href, {method: 'POST', body: payload, credentials: 'same-origin'});
    // A server error can hide a committed award. Keep the form and its retry key.
    if (!isMark && response.status >= 500) throw new Error('Unconfirmed coin result');
    if (!response.ok) {
      feedback.textContent = response.status === 409 ? 'Ma’lumot o‘zgargan. Sahifani yangilab, qayta urinib ko‘ring.' : 'Saqlanmadi. Maydonlarni tekshiring yoki sahifani yangilang.';
      if (!isMark && response.headers.get('content-type')?.includes('text/html')) {
        const html = new DOMParser().parseFromString(await response.text(), 'text/html');
        const updated = html.getElementById(row.id)?.querySelector('.register-coins');
        if (updated) {
          row.querySelector('.register-coins').replaceWith(updated);
          if (updated.querySelector('.register-error')) feedback.textContent = 'Coin saqlanmadi.';  // the reason is under the box
          const input = updated.querySelector('input[name="amount"]');
          input?.focus({preventScroll: true}); input?.select();
        }
      }
      return;
    }
    const html = new DOMParser().parseFromString(await response.text(), 'text/html');
    const updatedRow = html.getElementById(row.id);
    if (!updatedRow) throw new Error('Unexpected response');
    if (isMark) {
      const updated = [...updatedRow.querySelectorAll('.register-mark')].find(item => item.elements.lesson_id.value === lessonId);
      if (!updated) throw new Error('Missing attendance');
      // Versions belong to the lesson, so refresh every cell in that date column.
      document.querySelectorAll('.register-mark').forEach(item => {
        if (item.elements.lesson_id.value === lessonId) item.elements.expected_version.value = updated.elements.expected_version.value;
      });
      form.replaceWith(updated);
      (isClear ? updated.querySelector('button[value="present"]') : updated)?.focus({preventScroll: true});
    } else {
      row.querySelector('.register-coins').replaceWith(updatedRow.querySelector('.register-coins'));
    }
    feedback.textContent = isClear ? 'Belgi bekor qilindi.' : isMark ? 'Davomat saqlandi.' : 'Coin berildi. Bugungi va jami coin yangilandi.';
  } catch (_) {
    feedback.textContent = isMark
      ? 'Natijani tekshirib bo‘lmadi. Sahifani yangilab, davomatni tekshiring.'
      : 'Coin natijasini tekshirib bo‘lmadi. Sahifani yangilamasdan, shu miqdor bilan qayta yuboring.';
  } finally {
    registerBusy = false;
    controls.forEach(control => { control.disabled = false; });
  }
});
document.querySelector('[data-register-search]')?.addEventListener('input', event => {
  const query = event.target.value.trim().toLocaleLowerCase();
  document.querySelectorAll('.register-row').forEach(row => { row.hidden = !row.querySelector('.register-name').textContent.toLocaleLowerCase().includes(query); });
});
const registerScroll = document.querySelector('.register-scroll');
const registerArrows = document.querySelector('[data-register-arrows]');
if (registerScroll && registerArrows) {
  const [left, right] = registerArrows.querySelectorAll('button');
  const updateArrows = () => {
    const end = registerScroll.scrollWidth - registerScroll.clientWidth;
    left.disabled = registerScroll.scrollLeft < 2;
    right.disabled = registerScroll.scrollLeft >= end - 2;
  };
  registerArrows.addEventListener('click', event => {
    const button = event.target.closest('[data-register-step]');
    if (!button) return;
    const column = registerScroll.querySelector('.register-date');
    const step = (column?.offsetWidth || 80) * 3;
    registerScroll.scrollBy({left: Number(button.dataset.registerStep) * step, behavior: 'auto'});
  });
  registerScroll.addEventListener('scroll', updateArrows, {passive: true});
  new ResizeObserver(updateArrows).observe(registerScroll);
  updateArrows();
}
// Teachers can hide the coin columns to see more dates; the choice is remembered on this device.
const coinToggle = document.querySelector('[data-register-coin-toggle]');
if (coinToggle) {
  const card = coinToggle.closest('.register-card');
  const apply = () => { card.classList.toggle('coins-hidden', !coinToggle.checked); registerScroll?.dispatchEvent(new Event('scroll')); };
  try { coinToggle.checked = localStorage.getItem('sarhad.register.coins') !== 'hidden'; } catch (error) { /* storage blocked */ }
  coinToggle.addEventListener('change', () => {
    try { localStorage.setItem('sarhad.register.coins', coinToggle.checked ? 'shown' : 'hidden'); } catch (error) { /* storage blocked */ }
    apply();
  });
  apply();
}
const coinJump = document.querySelector('[data-register-coin-jump]');
const coinHeading = registerScroll?.querySelector('.register-coin-heading');
if (coinJump && coinHeading) {
  // On narrow screens the coin column is not pinned; give teachers a one-tap way to reach it.
  const updateCoinJump = () => {
    coinJump.hidden = getComputedStyle(coinHeading).position === 'sticky'
      || registerScroll.scrollWidth - registerScroll.clientWidth < 2;
  };
  coinJump.addEventListener('click', () => registerScroll.scrollTo({left: registerScroll.scrollWidth}));
  new ResizeObserver(updateCoinJump).observe(registerScroll);
  updateCoinJump();
}
const registerJump = document.querySelector('[data-register-jump]');
const initialColumn = registerScroll?.querySelector('[data-register-initial]');
if (registerJump && initialColumn) {
  const studentColumn = registerScroll.querySelector('th.register-person');
  const coinColumn = registerScroll.querySelector('.register-coin-heading');
  const centerLesson = () => {
    const viewport = registerScroll.getBoundingClientRect();
    const date = initialColumn.getBoundingClientRect();
    const pinnedWidth = studentColumn.getBoundingClientRect().width;
    const pinnedCoinWidth = getComputedStyle(coinColumn).position === 'sticky'
      ? coinColumn.getBoundingClientRect().width : 0;
    const visibleCenter = viewport.left + registerScroll.clientLeft
      + (pinnedWidth + registerScroll.clientWidth - pinnedCoinWidth) / 2;
    registerScroll.scrollBy({left: date.left + date.width / 2 - visibleCenter});
  };
  registerJump.hidden = false;
  registerJump.addEventListener('click', centerLesson);
  window.addEventListener('pageshow', event => {
    if (!event.persisted) requestAnimationFrame(centerLesson);
  });
}
