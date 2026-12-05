/* Initialize the dashboard progress bar from its accessible value. */
document.querySelectorAll('.pj-progress[role="progressbar"]').forEach((progress) => {
  const bar = progress.querySelector('.progress-bar');
  const value = Number(progress.getAttribute('aria-valuenow'));

  if (!bar || !Number.isFinite(value)) return;

  const boundedValue = Math.min(100, Math.max(0, value));
  bar.style.width = `${boundedValue}%`;
});
