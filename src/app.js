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
        const sc = $('.sheet-scroll', dialog);
        if (sc) sc.scrollTop = 0; // a product always opens at its pictures
        $$('.gal-track', dialog).forEach((t) => { t.scrollLeft = 0; galSync(t); }); // ...starting with the first photo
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
      if (ok) {
        cell.textContent = rupees(hit.price);
        // the store's MRP (struck through) and how far the live price is below it
        const mrp = Number(row.dataset.mrp);
        const pct = mrp > hit.price ? Math.floor(((mrp - hit.price) / mrp) * 100) : 0;
        if (pct >= 5) {
          const off = document.createElement('span');
          off.className = 's-off';
          const was = document.createElement('s');
          was.textContent = rupees(mrp);
          const word = document.createElement('b');
          word.textContent = (liveUi.off || '{n}% off').replace('{n}', String(pct));
          off.append(was, ' ', word);
          cell.append(off);
        }
      } else {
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

  // ----- photo galleries (the popup and the product page) -----
  // The photos sit side by side in one row that is swiped with a finger (native scroll-snap). The arrows (for a mouse),
  // the "2 / 9" counter and the small thumbnails follow along, and a thumbnail or an arrow moves the row.
  const galRoot = (el) => el.closest('.sheet-gal, .gallery');
  const galThumbs = (root) => $$('.sg-thumb, .thumb', root);
  const galIndex = (track) => (track.clientWidth ? Math.max(0, Math.min(track.children.length - 1, Math.round(track.scrollLeft / track.clientWidth))) : 0);
  const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
  // A product video is the last slide of the gallery. It is only a picture with a play button until the button is pressed:
  // then the YouTube player (youtube-nocookie.com) is put in its place, and it is taken out again when another slide is shown.
  function galPlay(box) {
    if (!box || box.classList.contains('is-playing') || !box.dataset.yt) return;
    box.dataset.orig = box.innerHTML;
    const frame = document.createElement('iframe');
    frame.src = `https://www.youtube-nocookie.com/embed/${box.dataset.yt}?autoplay=1&rel=0&playsinline=1&modestbranding=1`;
    frame.title = box.dataset.title || 'Video';
    frame.allow = 'autoplay; encrypted-media; picture-in-picture; fullscreen';
    frame.referrerPolicy = 'strict-origin-when-cross-origin';
    frame.setAttribute('allowfullscreen', '');
    const close = document.createElement('button');
    close.type = 'button';
    close.className = 'gv-close';
    close.setAttribute('aria-label', box.dataset.closelabel || 'Close video');
    close.textContent = `\u2715 ${box.dataset.closelabel || 'Close video'}`; // text, so it is not mistaken for the popup's own close button
    box.textContent = '';
    box.append(frame, close);
    box.classList.add('is-playing');
  }
  function galStop(box) {
    if (!box || !box.classList.contains('is-playing')) return;
    box.innerHTML = box.dataset.orig || '';
    box.classList.remove('is-playing');
  }
  function galSync(track) {
    const root = galRoot(track);
    if (!root) return;
    const i = galIndex(track);
    $$('.gal-video.is-playing', track).forEach((box) => { if (box !== track.children[i]) galStop(box); });
    const n = track.children.length;
    const count = $('.gal-count', root);
    if (count) count.textContent = `${i + 1} / ${n}`;
    const prev = $('.gal-nav.slide-nav--prev', root);
    const next = $('.gal-nav.slide-nav--next', root);
    if (prev) prev.disabled = i <= 0;
    if (next) next.disabled = i >= n - 1;
    const thumbs = galThumbs(root);
    thumbs.forEach((t, k) => t.setAttribute('aria-current', String(k === i)));
    const cur = thumbs[i];
    const strip = cur && cur.parentElement;
    if (strip && strip.scrollWidth > strip.clientWidth) strip.scrollTo({ left: cur.offsetLeft - (strip.clientWidth - cur.offsetWidth) / 2, behavior: reduceMotion.matches ? 'auto' : 'smooth' });
  }
  function galGo(track, i) {
    const n = track.children.length;
    const to = Math.max(0, Math.min(n - 1, i));
    track.scrollTo({ left: to * track.clientWidth, behavior: reduceMotion.matches ? 'auto' : 'smooth' });
  }
  let galFrame = 0;
  document.addEventListener(
    'scroll',
    (event) => {
      const track = event.target && event.target.classList && event.target.classList.contains('gal-track') ? event.target : null;
      if (!track || galFrame) return;
      galFrame = requestAnimationFrame(() => { galFrame = 0; galSync(track); });
    },
    true,
  );
  // keyboard: left / right arrows move the photos of the open popup (or of the product page)
  document.addEventListener('keydown', (event) => {
    if ((event.key !== 'ArrowLeft' && event.key !== 'ArrowRight') || event.altKey || event.ctrlKey || event.metaKey || event.shiftKey) return;
    if (event.target.closest && event.target.closest('input, textarea, select, [contenteditable]')) return;
    const track = $('dialog[open] .gal-track') || (document.querySelector('dialog[open]') ? null : $('.gallery .gal-track'));
    if (!track || track.children.length < 2) return;
    event.preventDefault();
    galGo(track, galIndex(track) + (event.key === 'ArrowRight' ? 1 : -1));
  });
  document.addEventListener('close', (event) => { if (event.target instanceof HTMLDialogElement) $$('.gal-video.is-playing', event.target).forEach(galStop); }, true);
  document.addEventListener('click', (event) => {
    const play = event.target.closest('.gv-play');
    if (play) {
      if (event.button || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return; // "open in new tab" keeps the link
      event.preventDefault();
      galPlay(play.closest('.gal-video'));
      return;
    }
    if (event.target.closest('.gv-close')) { galStop(event.target.closest('.gal-video')); return; }
    const nav = event.target.closest('.gal-nav');
    if (nav) {
      const track = $('.gal-track', galRoot(nav));
      if (track) galGo(track, galIndex(track) + (nav.classList.contains('slide-nav--prev') ? -1 : 1));
      return;
    }
    const t = event.target.closest('.sg-thumb, .thumb');
    if (!t) return;
    const root = galRoot(t);
    const track = root && $('.gal-track', root);
    if (track) galGo(track, galThumbs(root).indexOf(t));
  });
  // ----- cover slideshow (shop home and blog) -----
  // Slides change by themselves. On the blog, "trending" slides are swapped in from the view counts (see below).
  // An ad slide (only when AdSense is set up) is shown a little longer, hides the dots while it is on screen, and
  // asks AdSense for its ad only when it is shown for the first time; if no ad comes (ad blocker, no ad to show)
  // the slide is simply removed.
  const box = $('#slides');
  if (box) {
    let slides = $$('.slide', box);
    const dots = $$('.slide-dot');
    const frame = box.parentElement;
    const still = window.matchMedia('(prefers-reduced-motion: reduce)');
    const DELAY = 4200;
    const AD_DELAY = 7500;
    const isAd = (slide) => slide.hasAttribute('data-ad-slide');
    let index = 0;
    let timer = null;

    const paint = () => {
      slides.forEach((slide, i) => {
        slide.classList.toggle('is-active', i === index);
        slide.setAttribute('aria-hidden', String(i !== index));
        if (!isAd(slide)) slide.tabIndex = i === index ? 0 : -1;
      });
      const content = slides.filter((slide) => !isAd(slide));
      dots.forEach((d, k) => d.setAttribute('aria-current', String(content[k] === slides[index])));
      frame.classList.toggle('is-ad', isAd(slides[index]));
    };

    // Only with ?adsdebug in the address: a plain text list under the cover that says what each ad slide did and why it was
    // removed (not over anything, nothing for ordinary visitors). For finding out why an ad does not show on a phone.
    const debug = /[?&]adsdebug\b/.test(location.search);
    let debugBox = null;
    const t0 = Date.now();
    const note = (text) => {
      if (!debug) return;
      if (!debugBox) {
        debugBox = document.createElement('pre');
        debugBox.style.cssText = 'margin:8px 12px;padding:8px;font:11px/1.4 monospace;white-space:pre-wrap;background:#fff;color:#000;border:1px solid #999';
        (frame.closest('.cover') || frame).insertAdjacentElement('afterend', debugBox);
      }
      debugBox.textContent += ((Date.now() - t0) / 1000).toFixed(1) + 's ' + text + '\n';
    };
    const dropAd = (slide, why = '?') => {
      note('ad slide ' + (slides.filter((s) => isAd(s)).indexOf(slide) + 1) + ' removed: ' + why);
      const at = slides.indexOf(slide);
      if (at < 0) return;
      slides = slides.filter((s) => s !== slide);
      slide.remove();
      if (at < index) index -= 1;
      index = Math.max(0, Math.min(index, slides.length - 1));
      paint();
      play();
    };

    // The ad slide has no <ins> until it is shown (see build.js, adSlideHtml). AdSense fills the first unfilled <ins> in the
    // page for each push(), so the <ins> is made, put in and pushed in one go, once the AdSense script is ready and every
    // ad that is part of the page has had its push: then the new one is the only one left to fill.
    // If Google has no ad for the first ad unit, the same request is made once more with a second unit (data-ad-alt, the
    // wide-ad unit that fills on the page) before the slide is given up; ?adsdebug shows which unit answered.
    const libReady = () => {
      const lib = window.adsbygoogle;
      return !!(lib && (lib.loaded || lib.push !== Array.prototype.push)); // the script is ready once it has replaced the plain array's push
    };
    const askAd = (slide) => {
      if (slide.dataset.asked) return;
      slide.dataset.asked = '1';
      const slots = [slide.dataset.adSlot, slide.dataset.adAlt].filter((v, k, all) => v && all.indexOf(v) === k);
      const giveUp = Date.now() + 4000;
      const request = (n) => {
        const slot = slots[n];
        const tag = '…' + slot.slice(-4);
        const ins = document.createElement('ins');
        ins.className = 'adsbygoogle';
        ins.style.display = 'block';
        ins.setAttribute('data-ad-client', slide.dataset.adClient || '');
        ins.setAttribute('data-ad-slot', slot);
        ins.setAttribute('data-ad-format', 'horizontal');
        ins.setAttribute('data-full-width-responsive', 'false');
        $('.ad-box', slide).appendChild(ins);
        note('ad asked for (unit ' + tag + '), room ' + $('.slide-ad', slide).clientWidth + 'x' + $('.slide-ad', slide).clientHeight);
        try { window.adsbygoogle.push({}); } catch { dropAd(slide, 'push failed'); return; }
        let over = false;
        let timer5;
        const watch = new MutationObserver(() => {
          const st = ins.getAttribute('data-ad-status');
          if (st === 'unfilled') end('Google had no ad to show (unfilled)');
          else if (st === 'filled') end('', true);
        });
        const end = (why, ok) => {
          if (over) return;
          over = true;
          watch.disconnect();
          clearTimeout(timer5);
          if (ok) { note('ad slide filled (unit ' + tag + '), ' + ins.clientWidth + 'x' + ins.clientHeight); return; }
          if (n + 1 < slots.length && slide.isConnected) { note('unit ' + tag + ': ' + why + ' — trying the other unit'); ins.remove(); request(n + 1); return; }
          dropAd(slide, why);
        };
        watch.observe(ins, { attributes: true, attributeFilter: ['data-ad-status'] });
        if (ins.getAttribute('data-ad-status') === 'filled') end('', true);
        else if (ins.getAttribute('data-ad-status') === 'unfilled') end('Google had no ad to show (unfilled)');
        timer5 = setTimeout(() => { if (ins.isConnected && !ins.querySelector('iframe')) end('no answer in 5 s'); }, 5000);
      };
      const go = () => {
        if (!slide.isConnected) return;
        if (!slide.classList.contains('is-active')) { delete slide.dataset.asked; return; } // moved on: ask again when it is next shown
        if (!libReady()) {
          if (Date.now() < giveUp) setTimeout(go, 250); else dropAd(slide, 'AdSense script not ready');
          return;
        }
        request(0);
      };
      go();
    };

    // an ad is never cut off or covered: if the room reserved for it on this screen cannot hold a 100 px tall ad plus its
    // label (a very small phone, a short cover), the ad slide is simply skipped
    const adFits = (slide) => {
      const room = $('.slide-ad', slide);
      return !!room && room.clientHeight >= 120 && room.clientWidth >= 280;
    };
    const show = (n, hops = 0) => {
      const next = (n + slides.length) % slides.length;
      if (next === index) return;
      // the AdSense script is not loaded yet (slow connection): pass this ad slide by, it stays in the show for its next turn
      if (isAd(slides[next]) && !libReady() && hops < slides.length) {
        note('ad slide skipped for now: AdSense script not loaded yet');
        return show(next + (n < index ? -1 : 1), hops + 1);
      }
      index = next;
      paint();
      if (isAd(slides[index])) {
        if (adFits(slides[index])) askAd(slides[index]);
        else dropAd(slides[index], 'not enough room: ' + $('.slide-ad', slides[index]).clientWidth + 'x' + $('.slide-ad', slides[index]).clientHeight + ' (needs 280x120)');
      }
    };
    const stop = () => { clearTimeout(timer); timer = null; };
    const tick = () => {
      if (!document.hidden && !document.querySelector('dialog[open]')) show(index + 1);
      play();
    };
    const play = () => {
      stop();
      if (slides.length < 2 || still.matches) return;
      timer = setTimeout(tick, isAd(slides[index]) ? AD_DELAY : DELAY);
    };

    dots.forEach((d, k) => d.addEventListener('click', () => {
      const target = slides.filter((slide) => !isAd(slide))[k];
      if (target) show(slides.indexOf(target));
      resume();
    }));
    // a mouse resting on the cover pauses it (touch screens never "hover", so they keep playing)
    let mouseIn = false;
    const resume = () => { if (mouseIn) stop(); else play(); };
    frame.addEventListener('pointerenter', (e) => { if (e.pointerType === 'mouse') { mouseIn = true; stop(); } });
    frame.addEventListener('pointerleave', (e) => { if (e.pointerType === 'mouse') { mouseIn = false; play(); } });
    // previous / next buttons and the arrow keys
    const go = (step) => { show(index + step); resume(); };
    $('.slide-nav--prev', frame)?.addEventListener('click', () => go(-1));
    $('.slide-nav--next', frame)?.addEventListener('click', () => go(1));
    box.addEventListener('keydown', (e) => {
      if (e.key === 'ArrowLeft') { go(-1); e.preventDefault(); }
      else if (e.key === 'ArrowRight') { go(1); e.preventDefault(); }
    });
    box.addEventListener('focusin', stop);
    box.addEventListener('focusout', play);
    // swipe left / right on touch screens
    let startX = null;
    let startY = null;
    box.addEventListener('touchstart', (e) => { startX = e.touches[0].clientX; startY = e.touches[0].clientY; stop(); }, { passive: true });
    box.addEventListener('touchend', (e) => {
      if (startX !== null) {
        const dx = e.changedTouches[0].clientX - startX;
        const dy = e.changedTouches[0].clientY - startY;
        // a mostly sideways move of a thumb's width counts as a swipe (up / down is the page scrolling)
        if (Math.abs(dx) > 36 && Math.abs(dx) > Math.abs(dy) * 1.2) show(index + (dx < 0 ? 1 : -1));
      }
      startX = null;
      resume();
    }, { passive: true });
    box.addEventListener('touchcancel', () => { startX = null; resume(); }, { passive: true });
    still.addEventListener?.('change', play);
    play();

    // blog: swap the stand-ins for the posts people are really reading right now
    const trendApi = box.dataset.trendApi;
    const trendIndex = box.dataset.trendIndex;
    if (trendApi && trendIndex) {
      const base = box.dataset.trendBase || '/blog/';
      const label = box.dataset.trendLabel || 'Trending';
      const swap = (slot, item, tries = 0) => {
        if (slot.classList.contains('is-active') && tries < 8) { setTimeout(() => swap(slot, item, tries + 1), 1500); return; }
        slot.href = base + item.s + '/';
        slot.dataset.slug = item.s;
        slot.dataset.kind = 'trend';
        slot.setAttribute('aria-label', item.t);
        $$('img', slot).forEach((img) => { img.src = item.i; });
        const tag = $('.slide-tag', slot);
        if (tag) {
          tag.classList.add('is-trending');
          const word = $('.lt', tag);
          if (word) word.textContent = label;
        }
      };
      const read = (url) => fetch(url).then((r) => (r.ok ? r.json() : null)).catch(() => null);
      Promise.all([read(trendApi), read(trendIndex)]).then(([trend, list]) => {
        if (!trend || !trend.ok || !Array.isArray(trend.top) || !Array.isArray(list)) return;
        const byName = new Map(list.map((x) => [x.s, x]));
        const latest = new Set(slides.filter((s) => s.dataset.kind === 'latest').map((s) => s.dataset.slug));
        const picks = trend.top.map((x) => byName.get(x.slug)).filter((x) => x && !latest.has(x.s));
        slides.filter((s) => s.hasAttribute('data-swap')).forEach((slot, i) => { if (picks[i]) swap(slot, picks[i]); });
      });
    }
  }

  // ----- wishlist, cart and recently viewed -----
  // The lists live in this browser only (localStorage); nothing is sent anywhere. /catalog.json says what each
  // saved product is (name, photo, prices, store links), so any shop page can show them.
  (() => {
    if (!document.body.dataset.catalog) return;
    let T = {};
    try { T = JSON.parse(document.body.dataset.listUi || '{}'); } catch { /* keep defaults */ }
    const KEY = 'vcshopy:lists:v1';
    const SLUG = /^[a-z0-9][a-z0-9-]{0,119}$/;
    const MAX_RECENT = 12;
    const HEART = '<svg class="i-heart" viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M20.8 4.6a5.5 5.5 0 0 0-7.8 0L12 5.7l-1-1.1a5.5 5.5 0 0 0-7.8 7.8l1 1.1L12 21.2l7.8-7.7 1-1.1a5.5 5.5 0 0 0 0-7.8z"/></svg>';
    const current = document.body.dataset.slug || '';

    const read = () => {
      const empty = { wish: [], cart: {}, recent: [] };
      try {
        const j = JSON.parse(localStorage.getItem(KEY) || '{}');
        const list = (a) => [...new Set((Array.isArray(a) ? a : []).filter((x) => typeof x === 'string' && SLUG.test(x)))];
        const cart = {};
        if (j.cart && typeof j.cart === 'object') {
          for (const [k, v] of Object.entries(j.cart)) if (SLUG.test(k)) cart[k] = Math.min(99, Math.max(1, Math.floor(Number(v)) || 1));
        }
        return { wish: list(j.wish), cart, recent: list(j.recent).slice(0, MAX_RECENT) };
      } catch { return empty; }
    };
    let state = read();
    const save = () => { try { localStorage.setItem(KEY, JSON.stringify(state)); } catch { /* private mode: the list lasts until the page closes */ } };

    let catalog = null; // slug -> product, once /catalog.json has loaded
    let failed = false;
    const catalogUrl = new URL(document.body.dataset.catalog, location.href);
    const here = (path) => new URL(String(path).replace(/^\//, ''), catalogUrl).href;
    const known = (slug) => !catalog || catalog.has(slug);

    const money = (n) => `${T.cur || '₹'}${Number(n).toLocaleString('en-IN', { maximumFractionDigits: 2 })}`;
    const el = (tag, cls, text) => {
      const e = document.createElement(tag);
      if (cls) e.className = cls;
      if (text !== undefined) e.textContent = text;
      return e;
    };
    // words inside glass buttons get the little "lens" (class lt, see style.css)
    const lt = (text) => el('span', 'lt', text);
    const btn = (cls, text, attrs = {}) => {
      const b = el('button', cls, /\bbtn\b/.test(cls) ? undefined : text);
      if (/\bbtn\b/.test(cls) && text) b.append(lt(text));
      b.type = 'button';
      Object.entries(attrs).forEach(([k, v]) => b.setAttribute(k, v));
      return b;
    };
    const photo = (p, cls) => {
      const a = el('a', cls);
      a.href = here(p.u);
      const img = el('img');
      img.src = here(p.i);
      img.alt = '';
      img.loading = 'lazy';
      img.width = 120;
      img.height = 120;
      a.append(img);
      return a;
    };

    // --- changing the lists
    const toggleWish = (slug) => {
      state.wish = state.wish.includes(slug) ? state.wish.filter((x) => x !== slug) : [slug, ...state.wish];
      save();
      render();
    };
    const addCart = (slug) => { if (!state.cart[slug]) state.cart[slug] = 1; save(); render(); };
    const setQty = (slug, n) => {
      if (!state.cart[slug]) return;
      state.cart[slug] = Math.min(99, Math.max(1, n));
      save();
      render();
    };
    const removeCart = (slug) => { delete state.cart[slug]; save(); render(); };
    const viewed = (slug) => {
      if (!SLUG.test(slug)) return;
      state.recent = [slug, ...state.recent.filter((x) => x !== slug)].slice(0, MAX_RECENT);
      save();
      renderStrips();
    };
    const openPanel = (kind) => {
      $$('dialog[open]').forEach((d) => d.close());
      const d = document.getElementById(`panel-${kind}`);
      if (d) (d.showModal ? d.showModal() : d.setAttribute('open', ''));
    };

    // --- showing them
    function syncButtons() {
      $$('[data-fav]').forEach((b) => {
        const on = state.wish.includes(b.dataset.fav);
        b.setAttribute('aria-pressed', String(on));
        const text = $('[data-fav-text]', b);
        if (text) text.textContent = on ? T.savedWish : T.addWish;
        else {
          b.setAttribute('aria-label', on ? T.removeWish : T.addWish);
          b.title = on ? T.removeWish : T.addWish;
        }
      });
      $$('[data-cart]').forEach((b) => {
        const n = state.cart[b.dataset.cart] || 0;
        b.classList.toggle('is-on', n > 0);
        const text = $('[data-cart-text]', b);
        if (text) text.textContent = n ? `${T.inCart} · ${n}` : T.addCart;
      });
      const wishN = state.wish.filter(known).length;
      const cartN = Object.entries(state.cart).filter(([s]) => known(s)).reduce((sum, [, q]) => sum + q, 0);
      $$('[data-count="wish"]').forEach((e) => { e.textContent = String(wishN); e.hidden = !wishN; });
      $$('[data-count="cart"]').forEach((e) => { e.textContent = String(cartN); e.hidden = !cartN; });
    }

    const message = (box, text) => { box.replaceChildren(el('p', 'panel-empty', text)); };

    function renderWishPanel(box) {
      if (!catalog) return message(box, failed ? T.fail : '');
      const items = state.wish.map((s) => catalog.get(s)).filter(Boolean);
      if (!items.length) return message(box, T.wishEmpty);
      const ul = el('ul', 'list');
      items.forEach((p) => {
        const li = el('li', 'list-row');
        const main = el('div', 'l-main');
        const title = el('a', 'l-title', p.t);
        title.href = here(p.u);
        main.append(title);
        if (p.p !== null) main.append(el('p', 'l-price', (T.from || '{price}').replace('{price}', money(p.p))));
        const actions = el('div', 'l-actions');
        const add = btn('btn btn-solid btn-sm', '', { 'data-cart': p.s });
        const addText = el('span', 'lt', T.addCart);
        addText.setAttribute('data-cart-text', '');
        add.append(addText);
        actions.append(add, btn('btn btn-outline btn-sm', T.remove, { 'data-unwish': p.s }));
        main.append(actions);
        li.append(photo(p, 'l-media'), main);
        ul.append(li);
      });
      box.replaceChildren(ul);
    }

    function renderCartPanel(box) {
      if (!catalog) return message(box, failed ? T.fail : '');
      const items = Object.entries(state.cart).map(([s, qty]) => ({ p: catalog.get(s), qty })).filter((x) => x.p);
      if (!items.length) return message(box, T.cartEmpty);
      const ul = el('ul', 'list');
      let total = 0;
      let unpriced = 0;
      items.forEach(({ p, qty }) => {
        if (p.p !== null) total += p.p * qty;
        else unpriced += 1;
        const li = el('li', 'list-row');
        const main = el('div', 'l-main');
        const title = el('a', 'l-title', p.t);
        title.href = here(p.u);
        main.append(title);
        if (p.p !== null) main.append(el('p', 'l-price', `${money(p.p)} × ${qty} = ${money(p.p * qty)}`));
        const qtyBox = el('div', 'qty');
        qtyBox.setAttribute('role', 'group');
        qtyBox.setAttribute('aria-label', T.qty);
        const minus = btn('', '−', { 'data-qty': '-1', 'data-for': p.s, 'aria-label': '−' });
        minus.disabled = qty <= 1;
        qtyBox.append(minus, el('span', '', String(qty)), btn('', '+', { 'data-qty': '1', 'data-for': p.s, 'aria-label': '+' }));
        const actions = el('div', 'l-actions');
        actions.append(qtyBox, btn('btn btn-outline btn-sm', T.remove, { 'data-uncart': p.s }));
        main.append(actions);
        // the stores, cheapest first: each product is bought on the store's own site
        const stores = p.o.slice().sort((a, b) => (a.p === null) - (b.p === null) || (a.p || 0) - (b.p || 0));
        const buy = el('div', 'l-actions l-buy');
        stores.forEach((o, i) => {
          const a = el('a', `btn btn-sm ${i === 0 ? 'btn-solid' : 'btn-outline'}`);
          a.append(lt((T.buyOn || 'Buy on {store}').replace('{store}', o.n)));
          a.href = o.l;
          a.target = '_blank';
          a.rel = 'sponsored nofollow noopener';
          buy.append(a);
        });
        main.append(buy);
        li.append(photo(p, 'l-media'), main);
        ul.append(li);
      });
      const sum = el('div', 'cart-sum');
      if (total > 0) {
        const line = el('p', 'cart-total');
        line.append(document.createTextNode(`${T.estTotal}: `), el('strong', '', money(total)));
        sum.append(line, el('p', 'cart-note', T.estNote));
      }
      if (unpriced) sum.append(el('p', 'cart-note', (T.unpriced || '').replace('{n}', String(unpriced))));
      sum.append(el('p', 'cart-note', T.cartNote), btn('cart-clear', T.clearAll, { 'data-clear': 'cart' }));
      box.replaceChildren(ul, sum);
    }

    function renderStrips() {
      if (!catalog) return;
      [['wish', state.wish], ['recent', state.recent]].forEach(([kind, slugs]) => {
        const sec = $(`[data-strip="${kind}"]`);
        if (!sec) return;
        const row = $('.strip-row', sec);
        const items = slugs.filter((s) => s !== current).map((s) => catalog.get(s)).filter(Boolean);
        row.replaceChildren();
        sec.hidden = !items.length;
        items.forEach((p) => {
          const wrap = el('div', 'mini-wrap');
          const a = photo(p, 'mini');
          const box = el('span', 'mini-media');
          box.append(a.firstChild);
          a.replaceChildren(box, el('span', 'mini-title', p.t));
          wrap.append(a);
          if (kind === 'wish') {
            const heart = btn('fav', '', { 'data-fav': p.s, 'aria-pressed': 'true' });
            heart.innerHTML = HEART; // a fixed icon, no data from outside
            wrap.append(heart);
          }
          row.append(wrap);
        });
      });
      syncButtons();
    }

    function render() {
      syncButtons();
      const wish = $('[data-panel="wish"]');
      const cart = $('[data-panel="cart"]');
      if (wish) renderWishPanel(wish);
      if (cart) renderCartPanel(cart);
      renderStrips();
    }

    document.addEventListener('click', (event) => {
      const t = event.target.closest('[data-fav],[data-cart],[data-unwish],[data-uncart],[data-qty],[data-clear],[data-open][data-slug]');
      if (!t) return;
      const plain = !(event.button || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey);
      if (t.dataset.open && t.dataset.slug) { if (plain) viewed(t.dataset.slug); return; }
      if (t.dataset.fav) { event.preventDefault(); toggleWish(t.dataset.fav); return; }
      if (t.dataset.cart) {
        event.preventDefault();
        if (state.cart[t.dataset.cart]) openPanel('cart');
        else addCart(t.dataset.cart);
        return;
      }
      if (t.dataset.unwish) { state.wish = state.wish.filter((x) => x !== t.dataset.unwish); save(); render(); return; }
      if (t.dataset.uncart) { removeCart(t.dataset.uncart); return; }
      if (t.dataset.qty) { setQty(t.dataset.for, (state.cart[t.dataset.for] || 1) + Number(t.dataset.qty)); return; }
      if (t.dataset.clear === 'cart') { state.cart = {}; save(); render(); return; }
      if (t.dataset.clear === 'recent') { state.recent = []; save(); render(); }
    });

    window.addEventListener('storage', (event) => {
      if (event.key !== KEY) return;
      state = read();
      render();
    });

    syncButtons();
    if (current) viewed(current);
    fetch(catalogUrl, { credentials: 'omit' })
      .then((res) => { if (!res.ok) throw new Error(`HTTP ${res.status}`); return res.json(); })
      .then((list) => { catalog = new Map(list.map((p) => [p.s, p])); render(); })
      .catch(() => { failed = true; render(); });
  })();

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
  const feedAds = $$('[data-feed-ad]', grid);
  let category = '';
  let offersOnly = false; // the "Top offers" chip: only products with a discount, biggest first
  let kind = ''; // "More like this": only the products of this type (data-type on the cards)
  const kindbar = $('#kindbar');
  const kindText = $('#kindbar-text');

  const priceOf = (card) => (card.dataset.price === '' ? Infinity : Number(card.dataset.price));
  const byOrder = (a, b) => Number(a.dataset.order) - Number(b.dataset.order);
  const sorters = {
    low: (a, b) => {
      const pa = priceOf(a);
      const pb = priceOf(b);
      if (pa === pb) return byOrder(a, b);
      return pa < pb ? -1 : 1; // products without a price go last
    },
    off: (a, b) => Number(b.dataset.off) - Number(a.dataset.off) || byOrder(a, b), // biggest discount first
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

    // ads between the products only make sense in the normal order
    const plain = !term && !store && !category && !kind && !offersOnly && !sorters[sort];
    for (const ad of feedAds) ad.hidden = !plain;

    let shown = 0;
    for (const card of cards) {
      const match =
        (!category || card.dataset.cat === category) &&
        (!kind || card.dataset.type === kind) &&
        (!offersOnly || Number(card.dataset.off) > 0) &&
        (!store || card.dataset.stores.split(' ').includes(store)) &&
        (!term || card.dataset.search.includes(term));
      card.hidden = !match;
      if (match) shown++;
    }

    if (sorters[sort]) grid.append(...cards.slice().sort(sorters[sort]));
    else grid.append(...original);


    if (count) {
      count.textContent = offersOnly && count.dataset.offers ? count.dataset.offers.replace('{n}', String(shown)) : shown === 1 ? count.dataset.one : count.dataset.many.replace('{n}', String(shown));
    }
    if (empty) empty.hidden = shown !== 0;
  }

  function setKind(slug, label) {
    kind = slug || '';
    if (!kindbar) return;
    kindbar.hidden = !kind;
    if (kindText && kind) kindText.textContent = (kindbar.dataset.tpl || '{type}').replace('{type}', label || '');
  }

  function selectChip(chip) {
    category = chip.dataset.cat || '';
    offersOnly = chip.hasAttribute('data-offers');
    // "Top offers" sorts by discount (and says so in the sort box); leaving it puts the sorting back
    if (sortSel && offersOnly) sortSel.value = 'off';
    else if (sortSel && sortSel.value === 'off' && chip.dataset.fromChip) sortSel.value = 'new';
    chips.forEach((c) => c.setAttribute('aria-pressed', String(c === chip)));
  }

  if (input) input.addEventListener('input', apply);
  if (sortSel) sortSel.addEventListener('change', apply);
  if (storeSel) storeSel.addEventListener('change', apply);
  chips.forEach((chip) => {
    chip.addEventListener('click', () => {
      setKind('');
      chip.dataset.fromChip = '1';
      selectChip(chip);
      delete chip.dataset.fromChip;
      apply();
      chip.scrollIntoView({ block: 'nearest', inline: 'center', behavior: 'smooth' });
      // so the change is seen at once: the chips go to the top of the screen with the first (biggest) offers right below
      if (offersOnly) { const wrap = chip.closest('.chips-wrap'); if (wrap) wrap.scrollIntoView({ block: 'start', behavior: 'smooth' }); }
    });
  });

  // "More like this" (in the popup of a product): show only the same kind of products, right here.
  // Other pages follow the link to /?type=... instead.
  document.addEventListener('click', (event) => {
    const link = event.target.closest('a[data-more]');
    if (!link || event.button || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    $$('dialog[open]').forEach((d) => d.close());
    if (input) input.value = '';
    if (storeSel) storeSel.value = '';
    if (chips[0]) selectChip(chips[0]);
    setKind(link.dataset.more, link.dataset.label);
    apply();
    try { history.replaceState(null, '', `${location.pathname}?type=${encodeURIComponent(link.dataset.more)}`); } catch { /* not important */ }
    (kindbar || grid).scrollIntoView({ block: 'start', behavior: 'smooth' });
  });
  if (kindbar) {
    $('#kindbar-clear').addEventListener('click', () => {
      setKind('');
      apply();
      try { history.replaceState(null, '', location.pathname); } catch { /* not important */ }
    });
  }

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
  const wantedKind = params.get('type');
  if (wantedKind) {
    const first = cards.find((c) => c.dataset.type === wantedKind);
    if (first) {
      setKind(wantedKind, first.dataset.typeLabel);
      if (kindbar) {
        const show = () => kindbar.scrollIntoView({ block: 'start' });
        show();
        window.addEventListener('load', show, { once: true });
      }
    }
  }
  if (params.has('q') || wanted || kind) apply();
})();
