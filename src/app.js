/* "Where to buy" popup, search, category/store filter and sort. No dependencies. */
(() => {
  'use strict';

  const $ = (sel, root = document) => root.querySelector(sel);
  const $$ = (sel, root = document) => Array.from(root.querySelectorAll(sel));

  // ----- popup: opens from any element with data-open="<dialog id>" -----
  // Cards and slides are real links to the product page; here we open the popup instead.
  document.addEventListener('click', (event) => {
    const opener = event.target.closest('[data-open]');
    if (opener) {
      // Ctrl/Cmd/Shift-click ("open in new tab") keeps the normal link behaviour.
      if (event.button || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      const dialog = document.getElementById(opener.dataset.open);
      if (dialog) {
        event.preventDefault();
        if (typeof dialog.showModal === 'function') dialog.showModal();
        else dialog.setAttribute('open', '');
        refreshLive(dialog);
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

  // ----- live prices (optional) -----
  // When a popup / product page with Amazon or Flipkart offers is shown, ask /api/prices for the price
  // they report right now. If that fails (not deployed, no keys, offline) the built-in prices stay.
  const apiUrl = document.body.dataset.liveApi || '';
  let liveUi = {};
  try { liveUi = JSON.parse(document.body.dataset.liveUi || '{}'); } catch { /* keep defaults */ }
  const liveSeen = new WeakMap(); // container -> time of the last successful check
  const liveBusy = new WeakSet();
  let liveBroken = false;

  const rupees = (n) => `${liveUi.cur || '₹'}${Number(n).toLocaleString('en-IN', { maximumFractionDigits: 2 })}`;
  const stamp = (iso) => {
    try {
      const t = new Date(iso).toLocaleString('en-IN', { day: 'numeric', month: 'long', year: 'numeric', hour: 'numeric', minute: '2-digit', hour12: true, timeZone: liveUi.tz || 'Asia/Kolkata' });
      return `${t.replace(' at ', ', ')}${(liveUi.tz || 'Asia/Kolkata') === 'Asia/Kolkata' ? ' IST' : ''}`;
    } catch { return new Date(iso).toLocaleString(); }
  };

  function applyLive(box, data) {
    const list = $('.sheet-list, .compare', box);
    if (!list) return;
    const rows = Array.from(list.children);
    let newest = '';
    rows.forEach((row) => {
      const hit = row.dataset.ref && data.items && data.items[row.dataset.ref];
      if (!hit) return;
      const cell = $('.s-price, .c-price', row);
      if (!cell) return;
      const ok = Number(hit.price) > 0 && hit.inStock !== false;
      row.dataset.price = ok ? String(hit.price) : '';
      cell.textContent = '';
      if (ok) cell.textContent = rupees(hit.price);
      else {
        const span = document.createElement('span');
        span.className = 'muted';
        span.textContent = liveUi.out || 'Out of stock';
        cell.append(span);
      }
      if (hit.updated && hit.updated > newest) newest = hit.updated;
    });

    // cheapest first (rows without a price last, otherwise keep their order), then the "best price" marks
    const price = (row) => (row.dataset.price === '' ? Infinity : Number(row.dataset.price));
    const order = new Map(rows.map((row, i) => [row, i]));
    rows.sort((a, b) => (price(a) === price(b) ? order.get(a) - order.get(b) : price(a) < price(b) ? -1 : 1));
    list.append(...rows);
    const priced = rows.filter((row) => price(row) !== Infinity);
    const min = priced.length ? price(priced[0]) : Infinity;
    const max = priced.length ? price(priced[priced.length - 1]) : Infinity;
    const showBest = priced.length >= 2 && max > min;
    rows.forEach((row) => {
      const best = showBest && price(row) === min;
      row.classList.toggle('is-best', best);
      let tag = $('.tag-best', row);
      if (best && !tag) {
        tag = document.createElement('span');
        tag.className = 'tag-best';
        tag.textContent = liveUi.best || 'Best price';
        ($('.s-txt', row) || $('.c-store', row) || row).append(tag);
      } else if (!best && tag) tag.remove();
    });
    const save = $('[data-save]', box);
    if (save) {
      save.hidden = !showBest;
      if (showBest) save.textContent = (liveUi.save || '').replace('{amount}', rupees(max - min));
    }
    const asof = $('[data-asof]', box);
    if (asof && newest && liveUi.asof) asof.textContent = `${liveUi.asof.replace('{date}', stamp(newest))} `;
  }

  async function refreshLive(box) {
    if (!apiUrl || liveBroken || !box || !box.hasAttribute('data-live') || liveBusy.has(box)) return;
    if (Date.now() - (liveSeen.get(box) || 0) < 600000) return; // checked in the last 10 minutes
    const refs = Array.from(new Set($$('[data-ref]', box).map((row) => row.dataset.ref)));
    if (!refs.length) return;
    liveBusy.add(box);
    const note = $('[data-live-note]', box);
    if (note) { note.textContent = liveUi.checking || ''; note.hidden = !liveUi.checking; }
    try {
      const res = await fetch(`${apiUrl}?ids=${encodeURIComponent(refs.join(','))}`, { signal: AbortSignal.timeout(8000), headers: { accept: 'application/json' } });
      if (res.status === 404 || res.status === 405 || res.status === 503) liveBroken = true; // no live service here
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      applyLive(box, await res.json());
      liveSeen.set(box, Date.now());
    } catch {
      /* keep the built-in prices */
    } finally {
      liveBusy.delete(box);
      if (note) note.hidden = true;
    }
  }

  // product pages show their prices straight away, so check them as soon as the page is ready
  if (document.body.classList.contains('is-product')) refreshLive($('.buy-box[data-live]'));

  // ----- product page: thumbnails swap the main image -----
  const thumbs = $$('.thumb');
  thumbs.forEach((btn) => {
    btn.addEventListener('click', () => {
      const main = $('#main-img');
      if (main) main.src = btn.dataset.src;
      thumbs.forEach((t) => t.setAttribute('aria-current', String(t === btn)));
    });
  });

  // ----- home page: new-arrivals slideshow in the cover -----
  const box = $('#slides');
  if (box) {
    const slides = $$('.slide', box);
    const dots = $$('.slide-dot');
    const still = window.matchMedia('(prefers-reduced-motion: reduce)');
    const DELAY = 4200;
    let index = 0;
    let timer = null;

    const show = (n) => {
      const next = (n + slides.length) % slides.length;
      if (next === index) return;
      index = next;
      slides.forEach((slide, i) => {
        slide.classList.toggle('is-active', i === index);
        slide.setAttribute('aria-hidden', String(i !== index));
        slide.tabIndex = i === index ? 0 : -1;
      });
      dots.forEach((d, i) => d.setAttribute('aria-current', String(i === index)));
    };
    const stop = () => { clearInterval(timer); timer = null; };
    const play = () => {
      stop();
      if (slides.length < 2 || still.matches) return;
      timer = setInterval(() => {
        if (document.hidden || document.querySelector('dialog[open]')) return;
        show(index + 1);
      }, DELAY);
    };

    dots.forEach((d, i) => d.addEventListener('click', () => { show(i); play(); }));
    box.parentElement.addEventListener('pointerenter', (e) => { if (e.pointerType === 'mouse') stop(); });
    box.parentElement.addEventListener('pointerleave', (e) => { if (e.pointerType === 'mouse') play(); });
    box.addEventListener('focusin', stop);
    box.addEventListener('focusout', play);
    // swipe left / right on touch screens
    let startX = null;
    box.addEventListener('touchstart', (e) => { startX = e.touches[0].clientX; stop(); }, { passive: true });
    box.addEventListener('touchend', (e) => {
      if (startX !== null) {
        const dx = e.changedTouches[0].clientX - startX;
        if (Math.abs(dx) > 40) show(index + (dx < 0 ? 1 : -1));
      }
      startX = null;
      play();
    }, { passive: true });
    still.addEventListener?.('change', play);
    play();
  }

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
