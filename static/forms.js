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
