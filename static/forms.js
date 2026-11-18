/* Keep the native calendar and ISO submission; explain the selected day clearly. */
document.querySelectorAll('output[data-date-for]').forEach((output) => {
  const input = document.getElementById(output.dataset.dateFor);
  if (!input) return;
  const update = () => {
    const parts = /^(\d{4})-(\d{2})-(\d{2})$/.exec(input.value);
    output.textContent = parts ? `Tanlangan sana: ${parts[3]}.${parts[2]}.${parts[1]}` : '';
  };
  input.addEventListener('input', update);
  input.addEventListener('change', update);
  update();
});

// Presets are optional: native checkboxes still work without JavaScript.
document.querySelectorAll('.schedule-form').forEach((form) => {
  const boxes = [...form.querySelectorAll('input[name="weekdays"]')];
  if (!boxes.length) return;
  const presets = document.createElement('div');
  presets.className = 'weekday-presets';
  [['Dush / Chor / Jum', [0, 2, 4]], ['Sesh / Pay / Shan', [1, 3, 5]], ['Tozalash', []]].forEach(([label, days]) => {
    const button = document.createElement('button');
    button.type = 'button'; button.className = 'button-secondary'; button.textContent = label;
    button.addEventListener('click', () => {
      boxes.forEach(box => { box.checked = days.includes(Number(box.value)); });
      update();
    });
    presets.append(button);
  });
  boxes[0].closest('fieldset').append(presets);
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
  [...select.options].forEach(option => {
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
