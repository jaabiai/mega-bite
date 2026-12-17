/* Search, category filter and the "collection" sheet. No dependencies. */
(() => {
  'use strict';

  const grid = document.getElementById('grid');
  if (!grid) return;

  const cards = Array.from(grid.querySelectorAll('.card'));
  const feedAds = Array.from(grid.querySelectorAll('[data-feed]'));
  const input = document.getElementById('q');
  const chips = Array.from(document.querySelectorAll('.chip'));
  const empty = document.getElementById('empty');
  const rail = document.getElementById('chips');
  const next = document.getElementById('chips-next');
  let category = '';

  function apply() {
    const term = input ? input.value.trim().toLowerCase() : '';
    let shown = 0;
    for (const card of cards) {
      const match = (!category || card.dataset.cat === category) && (!term || card.dataset.search.includes(term));
      card.hidden = !match;
      if (match) shown++;
    }
    // In-feed ads only make sense in the unfiltered list.
    const filtering = Boolean(category || term);
    feedAds.forEach((el) => { el.hidden = filtering; });
    if (empty) empty.hidden = shown !== 0;
  }

  if (input) input.addEventListener('input', apply);

  chips.forEach((chip) => {
    chip.addEventListener('click', () => {
      category = chip.dataset.cat || '';
      chips.forEach((c) => c.setAttribute('aria-pressed', String(c === chip)));
      apply();
      chip.scrollIntoView({ block: 'nearest', inline: 'center', behavior: 'smooth' });
    });
  });

  if (rail && next) {
    const sync = () => { next.hidden = rail.scrollLeft + rail.clientWidth >= rail.scrollWidth - 4; };
    next.addEventListener('click', () => rail.scrollBy({ left: rail.clientWidth * 0.7, behavior: 'smooth' }));
    rail.addEventListener('scroll', sync, { passive: true });
    window.addEventListener('resize', sync);
    sync();
  }

  // Collections open in a native <dialog> sheet.
  document.addEventListener('click', (event) => {
    const opener = event.target.closest('[data-open]');
    if (opener) {
      const dialog = document.getElementById(opener.dataset.open);
      if (dialog) {
        if (typeof dialog.showModal === 'function') dialog.showModal();
        else dialog.setAttribute('open', '');
      }
      return;
    }
    const closer = event.target.closest('[data-close]');
    if (closer) {
      const dialog = closer.closest('dialog');
      if (dialog) (dialog.close ? dialog.close() : dialog.removeAttribute('open'));
      return;
    }
    // A click on the dimmed backdrop targets the <dialog> element itself.
    if (event.target instanceof HTMLDialogElement) event.target.close();
  });
})();
