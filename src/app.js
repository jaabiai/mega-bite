/* "Where to buy" popup, search, category/store filter and sort. No dependencies. */
(() => {
  'use strict';

  const $ = (sel, root = document) => root.querySelector(sel);
  const $$ = (sel, root = document) => Array.from(root.querySelectorAll(sel));

  // ----- popup: opens from any element with data-open="<dialog id>" -----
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

  // ----- product page: thumbnails swap the main image -----
  const thumbs = $$('.thumb');
  thumbs.forEach((btn) => {
    btn.addEventListener('click', () => {
      const main = $('#main-img');
      if (main) main.src = btn.dataset.src;
      thumbs.forEach((t) => t.setAttribute('aria-current', String(t === btn)));
    });
  });

  // ----- home page: search, filters, sort -----
  const grid = $('#grid');
  if (!grid) return;

  const input = $('#q');
  const sortSel = $('#sort');
  const storeSel = $('#store');
  const count = $('#count');
  const empty = $('#empty');
  const chips = $$('.chip');
  const rail = $('#chips');
  const next = $('#chips-next');
  const original = Array.from(grid.children); // cards and in-feed ads, in their built order
  const cards = $$('.card', grid);
  const feedAds = $$('[data-feed]', grid);
  let category = '';

  const priceOf = (card) => (card.dataset.price === '' ? Infinity : Number(card.dataset.price));
  const byOrder = (a, b) => Number(a.dataset.order) - Number(b.dataset.order);
  const sorters = {
    low: (a, b) => {
      const pa = priceOf(a);
      const pb = priceOf(b);
      if (pa === pb) return byOrder(a, b);
      return pa < pb ? -1 : 1; // products without a price go last
    },
    high: (a, b) => {
      const pa = priceOf(a);
      const pb = priceOf(b);
      if (pa === pb) return byOrder(a, b);
      if (pa === Infinity) return 1;
      if (pb === Infinity) return -1;
      return pb - pa;
    },
  };

  function apply() {
    const term = (input ? input.value : '').trim().toLowerCase();
    const store = storeSel ? storeSel.value : '';
    const sort = sortSel ? sortSel.value : 'new';

    let shown = 0;
    for (const card of cards) {
      const match =
        (!category || card.dataset.cat === category) &&
        (!store || card.dataset.stores.split(' ').includes(store)) &&
        (!term || card.dataset.search.includes(term));
      card.hidden = !match;
      if (match) shown++;
    }

    if (sorters[sort]) grid.append(...cards.slice().sort(sorters[sort]));
    else grid.append(...original);

    // In-feed ads only make sense in the default, unfiltered list.
    const customised = Boolean(category || store || term || sort !== 'new');
    feedAds.forEach((el) => { el.hidden = customised; });

    if (count) {
      count.textContent = shown === 1 ? count.dataset.one : count.dataset.many.replace('{n}', String(shown));
    }
    if (empty) empty.hidden = shown !== 0;
  }

  function selectChip(chip) {
    category = chip.dataset.cat || '';
    chips.forEach((c) => c.setAttribute('aria-pressed', String(c === chip)));
  }

  if (input) input.addEventListener('input', apply);
  if (sortSel) sortSel.addEventListener('change', apply);
  if (storeSel) storeSel.addEventListener('change', apply);
  chips.forEach((chip) => {
    chip.addEventListener('click', () => {
      selectChip(chip);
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

  // Links like /?q=watch or /?cat=Kitchen (breadcrumbs on product pages).
  const params = new URLSearchParams(window.location.search);
  if (input && params.get('q')) input.value = params.get('q');
  const wanted = params.get('cat');
  if (wanted) {
    const chip = chips.find((c) => c.dataset.cat === wanted);
    if (chip) selectChip(chip);
  }
  if (params.has('q') || wanted) apply();
})();
