/* Language picker: the page is translated automatically by Google Translate's website translator.
 * Nothing from Google is loaded until a visitor picks a language (or picked one earlier on this device):
 *   - the choice is kept in the browser's local storage ("vc-lang") and in the "googtrans" cookie, which the translator reads
 *   - English also translates: the posts are mostly Malayalam, so "English" turns their Malayalam text into English.
 *     "Show original text" removes the choice, the cookie and the translator again
 * No dependencies. */
(function () {
  'use strict';
  var KEY = 'vc-lang';
  var COOKIE = 'googtrans';
  // The source language is "auto": the posts are mostly Malayalam but the pages say "en", and with a fixed "en" the translator
  // left the Malayalam text alone for some languages (Hindi) while English text was translated.
  var SRC = 'auto';
  var sheet = document.getElementById('lang-sheet');
  if (!sheet) return;

  var items = Array.prototype.slice.call(sheet.querySelectorAll('[data-lang]'));
  var codes = items.map(function (b) { return b.getAttribute('data-lang'); }).filter(function (c) { return c !== 'en'; });

  var saved = '';
  try { saved = localStorage.getItem(KEY) || ''; } catch (e) { /* storage blocked */ }
  if (codes.indexOf(saved) < 0 && saved !== 'en') saved = '';
  // does this page have Malayalam text (posts, post lists)? Then "English" has something to translate.
  var main = document.getElementById('main');
  var hasMl = !!main && /[\u0D00-\u0D7F]/.test(main.textContent || '');
  var orig = sheet.querySelector('[data-lang-orig]');

  function cookie(value, days) {
    var base = COOKIE + '=' + value + '; path=/; max-age=' + (days ? days * 86400 : 0) + '; SameSite=Lax';
    document.cookie = base;
    // the translator also writes it for the whole domain; keep both in step
    var host = location.hostname;
    if (host && host.indexOf('.') > 0 && !/^\d+(\.\d+){3}$/.test(host)) document.cookie = base + '; domain=.' + host.replace(/^www\./, '');
  }

  function loadTranslator() {
    if (window.__vcTranslate) return;
    window.__vcTranslate = true;
    var box = document.createElement('div');
    box.id = 'gt-el';
    box.setAttribute('aria-hidden', 'true');
    document.body.appendChild(box);
    window.vcTranslateInit = function () {
      new window.google.translate.TranslateElement({ pageLanguage: SRC, includedLanguages: codes.concat('en').join(','), autoDisplay: false }, 'gt-el');
    };
    var s = document.createElement('script');
    s.src = 'https://translate.google.com/translate_a/element.js?cb=vcTranslateInit';
    s.async = true;
    document.head.appendChild(s);
  }

  function mark() {
    var now = saved || 'en';
    items.forEach(function (b) {
      var cur = b.getAttribute('data-lang') === now;
      if (cur) b.setAttribute('aria-current', 'true'); else b.removeAttribute('aria-current');
      b.classList.toggle('btn-solid', cur);
      b.classList.toggle('btn-outline', !cur);
    });
    var on = document.documentElement;
    if (saved) on.setAttribute('data-translated', saved); else on.removeAttribute('data-translated');
    if (orig) orig.hidden = !saved;
  }

  function store(code) {
    try {
      if (code) localStorage.setItem(KEY, code); else localStorage.removeItem(KEY);
    } catch (e) { /* storage blocked: the cookie still works */ }
    if (code) cookie('/' + SRC + '/' + code, 365); else cookie('', 0);
  }

  function choose(code) {
    if (code === saved) { sheet.close(); return; }
    // nothing on this page needs English: just remember the choice (it applies on the pages that have Malayalam text)
    if (code === 'en' && !saved && !hasMl) { store('en'); saved = 'en'; mark(); sheet.close(); return; }
    store(code);
    // reload so the page is rebuilt from the original text and then translated
    location.reload();
  }

  function showOriginal() {
    var was = saved;
    store('');
    saved = '';
    if (was && !(was === 'en' && !hasMl)) location.reload(); else { mark(); sheet.close(); }
  }

  document.addEventListener('click', function (e) {
    var open = e.target.closest('[data-lang-open]');
    if (open) {
      e.preventDefault();
      if (typeof sheet.showModal === 'function') { if (!sheet.open) sheet.showModal(); } else sheet.setAttribute('open', '');
      return;
    }
    if (e.target.closest('[data-lang-orig]')) { showOriginal(); return; }
    var pick = e.target.closest('[data-lang]');
    if (pick && sheet.contains(pick)) { choose(pick.getAttribute('data-lang')); return; }
    if (e.target === sheet || (sheet.contains(e.target) && e.target.closest('[data-close]'))) sheet.close();
  });

  mark();
  if (saved === 'en') {
    // English: only the pages with Malayalam text need the translator
    if (hasMl) { cookie('/' + SRC + '/en', 365); loadTranslator(); } else cookie('', 0);
  } else if (saved) {
    cookie('/' + SRC + '/' + saved, 365); // in case the cookie was cleared but the choice was kept
    loadTranslator();
  } else {
    // a leftover cookie from an earlier choice must not translate a page the visitor set back to the original
    if (document.cookie.indexOf(COOKIE + '=') >= 0) cookie('', 0);
  }
})();
