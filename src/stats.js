/*
 * Anonymous site statistics (see functions/api/stats.js and the page /stats/).
 * Sends a few tiny counters: "a page was opened", "a product was opened", "Buy now was pressed", "something was searched".
 * No cookies, no ID, nothing is written to the visitor's browser. Visitors with Do Not Track / Global Privacy Control on
 * are not counted. The owner can switch counting off on his own phone from /stats/ (so testing does not fill the numbers).
 */
(() => {
  'use strict';
  const api = document.body.dataset.stats;
  if (!api) return;
  const dnt = navigator.doNotTrack === '1' || window.doNotTrack === '1' || navigator.globalPrivacyControl === true;
  let mine = false;
  try {
    mine = localStorage.getItem('vc-no-count') === '1';
  } catch {
    /* private mode: count normally */
  }
  if (dnt || mine) return;

  let dead = false; // the server says there is nowhere to store the numbers: stop sending
  const send = (event) => {
    if (dead) return;
    try {
      fetch(api, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(event), keepalive: true, credentials: 'omit' })
        .then((res) => {
          if (res.status === 404 || res.status === 405 || res.status === 503) dead = true;
        })
        .catch(() => {});
    } catch {
      /* never get in the way of the page */
    }
  };

  const path = (() => {
    let p = location.pathname.replace(/index\.html$/, '');
    if (!p.endsWith('/')) p += '/';
    return p;
  })();
  const section = document.documentElement.dataset.sec || 'shop';
  const here = location.hostname.replace(/^www\./, '').toLowerCase();

  // where the visit came from: ?src=youtube (or utm_source / ref) in the link wins, then the page the link was on
  const SOURCES = [
    [/(^|\.)google\./, 'google'], [/(^|\.)bing\.com$/, 'bing'], [/duckduckgo\.com$/, 'duckduckgo'], [/(^|\.)yahoo\./, 'yahoo'],
    [/(^|\.)(youtube\.com|youtu\.be)$/, 'youtube'], [/(^|\.)instagram\.com$/, 'instagram'], [/(^|\.)(facebook\.com|fb\.com|fb\.me)$/, 'facebook'],
    [/(^|\.)(t\.co|twitter\.com|x\.com)$/, 'x'], [/(^|\.)(t\.me|telegram\.org)$/, 'telegram'], [/(^|\.)(whatsapp\.com|wa\.me)$/, 'whatsapp'],
    [/(^|\.)pinterest\./, 'pinterest'], [/(^|\.)(amazon\.|amzn\.)/, 'amazon'], [/(^|\.)flipkart\./, 'flipkart'],
  ];
  const sourceOf = () => {
    try {
      const q = new URLSearchParams(location.search);
      const tag = (q.get('src') || q.get('utm_source') || q.get('ref') || '').toLowerCase().replace(/[^a-z0-9.-]/g, '').slice(0, 40);
      if (tag) return tag;
    } catch {
      /* ignore */
    }
    if (!document.referrer) return 'direct';
    let host;
    try {
      host = new URL(document.referrer).hostname.replace(/^www\./, '').toLowerCase();
    } catch {
      return 'direct';
    }
    if (host === here) return null; // moving around inside the site: a page view, not a new visit
    for (const [re, name] of SOURCES) if (re.test(host)) return name;
    return host.slice(0, 40);
  };

  const navType = (() => {
    try {
      const n = performance.getEntriesByType('navigation')[0];
      return n ? n.type : 'navigate';
    } catch {
      return 'navigate';
    }
  })();

  let sent = false;
  const pageView = () => {
    if (sent) return;
    sent = true;
    if (navType === 'reload' || navType === 'back_forward') return; // the same page again is not new
    const src = sourceOf();
    send({ k: 'pv', p: path, s: section, v: src ? 1 : 0, r: src || '' });
    if (document.body.classList.contains('is-product') && document.body.dataset.slug) send({ k: 'open', slug: document.body.dataset.slug });
  };
  const start = () => setTimeout(() => (document.visibilityState === 'hidden' ? document.addEventListener('visibilitychange', pageView, { once: true }) : pageView()), 900);
  if (document.readyState === 'complete') start();
  else window.addEventListener('load', start, { once: true });

  const STORES = [[/amazon\.|amzn\./, 'amazon'], [/flipkart\.|fkrt\./, 'flipkart'], [/meesho\./, 'meesho']];
  const storeOf = (host) => {
    for (const [re, name] of STORES) if (re.test(host)) return name;
    return host.replace(/^www\./, '');
  };

  const onClick = (event) => {
    if (event.type === 'auxclick' && event.button !== 1) return;
    const t = event.target;
    if (!(t instanceof Element)) return;
    const a = t.closest('a[href]');
    if (a) {
      let url;
      try {
        url = new URL(a.href, location.href);
      } catch {
        return;
      }
      if (/^https?:$/.test(url.protocol) && url.hostname.replace(/^www\./, '') !== here) {
        const dialog = a.closest('dialog[data-slug]');
        const slug = dialog ? dialog.dataset.slug : document.body.classList.contains('is-product') ? document.body.dataset.slug || '' : '';
        const buyLink = /\b(sponsored)\b/.test(a.rel || '') && (a.dataset.store || dialog || document.body.classList.contains('is-product'));
        if (slug && buyLink) send({ k: 'buy', slug, store: a.dataset.store || storeOf(url.hostname) });
        else send({ k: 'out', p: path, h: url.hostname });
        return;
      }
    }
    if (event.type !== 'click' || event.button) return;
    const opener = t.closest('[data-open]');
    if (opener && !(event.metaKey || event.ctrlKey || event.shiftKey || event.altKey)) {
      const dialog = document.getElementById(opener.dataset.open);
      if (dialog && dialog.dataset.slug) send({ k: 'open', slug: dialog.dataset.slug });
      return;
    }
    const cart = t.closest('[data-cart]');
    if (cart && cart.dataset.cart) {
      send({ k: 'cart', slug: cart.dataset.cart });
      return;
    }
    const fav = t.closest('[data-fav]');
    if (fav && fav.dataset.fav && fav.getAttribute('aria-pressed') !== 'true') send({ k: 'wish', slug: fav.dataset.fav }); // only adding counts
  };
  document.addEventListener('click', onClick, true);
  document.addEventListener('auxclick', onClick, true);

  // what people type into the search boxes (after they stop typing for a moment)
  const watch = (input, scope) => {
    if (!input) return;
    let timer = 0;
    let last = '';
    let sentCount = 0;
    input.addEventListener('input', () => {
      clearTimeout(timer);
      timer = setTimeout(() => {
        const term = input.value.trim().toLowerCase().replace(/\s+/g, ' ');
        if (term.length < 2 || term === last || sentCount >= 5) return;
        last = term;
        sentCount++;
        send({ k: 'q', sc: scope, t: term });
      }, 1600);
    });
  };
  watch(document.getElementById('q'), 'shop');
  watch(document.getElementById('bq'), section === 'lyrics' ? 'lyrics' : 'blog');
})();
