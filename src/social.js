/* Share / Like / Comments on a blog post.
 *
 *  - Share links (WhatsApp, Telegram, ...) are plain links in the page and work without this file.
 *    Here we add: the phone's own share sheet ("Share…"), "Copy link", and the small Share button at the top.
 *  - Like and Comments need the comment storage (functions/api/social.js). The page asks it for the numbers;
 *    if it is not connected (or the site is opened from a plain file / other hosting) those parts stay hidden.
 *  - Everything a visitor wrote is put on the page as plain text, never as HTML.
 */
(function () {
  'use strict';
  var root = document.querySelector('[data-social]');
  if (!root) return;

  var slug = root.dataset.slug;
  var api = root.dataset.api;
  var title = root.dataset.title || document.title;
  var canonical = document.querySelector('link[rel="canonical"]');
  var url = root.dataset.url || (canonical && canonical.href) || location.href;
  var T = {};
  try { T = JSON.parse(root.dataset.ui || '{}'); } catch (e) { /* defaults below */ }
  var $ = function (sel, scope) { return (scope || document).querySelector(sel); };
  var msg = $('[data-social-msg]');

  function say(text) {
    if (!msg) return;
    msg.textContent = text || '';
    clearTimeout(say.t);
    if (text) say.t = setTimeout(function () { msg.textContent = ''; }, 3500);
  }

  /* ---------- share ---------- */
  var canShare = typeof navigator.share === 'function';
  function nativeShare() {
    return navigator.share({ title: title, text: title, url: url }).catch(function () { /* closed without sharing */ });
  }

  var nativeBtn = $('[data-share-native]');
  if (nativeBtn && canShare) {
    nativeBtn.hidden = false;
    nativeBtn.addEventListener('click', nativeShare);
  }

  var topBtn = $('[data-share-top]');
  if (topBtn) {
    topBtn.addEventListener('click', function (e) {
      e.preventDefault();
      if (canShare) return nativeShare();
      root.scrollIntoView({ behavior: 'smooth', block: 'center' });
    });
  }

  var copyBtn = $('[data-copy]');
  function copyText(text) {
    if (navigator.clipboard && navigator.clipboard.writeText) return navigator.clipboard.writeText(text);
    return new Promise(function (resolve, reject) {
      var ta = document.createElement('textarea');
      ta.value = text;
      ta.setAttribute('readonly', '');
      ta.style.cssText = 'position:fixed;top:0;left:0;opacity:0';
      document.body.appendChild(ta);
      ta.select();
      try { document.execCommand('copy') ? resolve() : reject(); } catch (err) { reject(err); }
      document.body.removeChild(ta);
    });
  }
  if (copyBtn) {
    copyBtn.hidden = false;
    copyBtn.addEventListener('click', function () {
      copyText(url).then(function () { say(T.copied || 'Link copied'); }, function () { say(url); });
    });
  }

  /* ---------- like + comments (only when the storage answers) ---------- */
  function ask(method, body) {
    return fetch(api + (method === 'GET' ? '?slug=' + encodeURIComponent(slug) : ''), {
      method: method,
      headers: body ? { 'content-type': 'application/json' } : undefined,
      body: body ? JSON.stringify(body) : undefined,
      credentials: 'same-origin'
    }).then(function (r) {
      return r.json().then(function (j) { j.status = r.status; return j; });
    });
  }

  var LIKED_KEY = 'vc-liked';
  function likedList() { try { return JSON.parse(localStorage.getItem(LIKED_KEY) || '[]'); } catch (e) { return []; } }
  function rememberLike() {
    try {
      var l = likedList();
      if (l.indexOf(slug) < 0) l.push(slug);
      localStorage.setItem(LIKED_KEY, JSON.stringify(l.slice(-300)));
    } catch (e) { /* private mode: the heart just resets next visit */ }
  }

  var likeBtn = $('[data-like]');
  var likeCount = $('[data-like-count]');
  function showLikes(n) {
    if (likeCount) likeCount.textContent = n > 0 ? String(n) : '';
  }
  function markLiked() {
    if (!likeBtn) return;
    likeBtn.setAttribute('aria-pressed', 'true');
    likeBtn.disabled = true;
    var label = likeBtn.querySelector('.lt');
    if (label && T.liked) label.textContent = T.liked;
  }

  var commentsBox = $('[data-comments]');
  var list = $('[data-comment-list]');
  var none = $('[data-no-comments]');
  var total = $('[data-comment-total]');
  var jump = $('[data-comment-jump]');
  var jumpCount = $('[data-comment-count]');

  function paintComments(items) {
    if (!list) return;
    list.textContent = '';
    items.forEach(function (c) {
      var li = document.createElement('li');
      var head = document.createElement('p');
      head.className = 'c-head';
      var who = document.createElement('strong');
      who.textContent = c.n;
      var when = document.createElement('span');
      when.textContent = c.d;
      head.appendChild(who);
      head.appendChild(when);
      var body = document.createElement('p');
      body.className = 'c-body';
      body.textContent = c.t;
      li.appendChild(head);
      li.appendChild(body);
      list.appendChild(li);
    });
    if (none) none.hidden = items.length > 0;
    var n = items.length ? String(items.length) : '';
    if (total) total.textContent = n ? '(' + n + ')' : '';
    if (jumpCount) jumpCount.textContent = n;
  }

  ask('GET').then(function (j) {
    if (!j || !j.ok) return;
    if (likeBtn) {
      likeBtn.hidden = false;
      showLikes(j.likes);
      if (likedList().indexOf(slug) >= 0) markLiked();
      likeBtn.addEventListener('click', function () {
        if (likeBtn.disabled) return;
        likeBtn.disabled = true;
        ask('POST', { type: 'like', slug: slug }).then(function (r) {
          if (r.ok) { showLikes(r.likes); rememberLike(); markLiked(); return; }
          likeBtn.disabled = false;
          say(r.status === 429 ? T.slow : T.fail);
        }, function () { likeBtn.disabled = false; say(T.fail); });
      });
    }
    if (commentsBox) {
      commentsBox.hidden = false;
      if (jump) jump.hidden = false;
      paintComments(j.comments || []);
    }
  }).catch(function () { /* storage not connected: Like and Comments stay hidden */ });

  var form = $('[data-comment-form]');
  var formMsg = $('[data-form-msg]');
  if (form) {
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var btn = form.querySelector('button[type="submit"]');
      var data = new FormData(form);
      var name = String(data.get('name') || '').trim();
      var text = String(data.get('text') || '').trim();
      formMsg.className = 'form-msg';
      if (!name) { formMsg.textContent = T.name; formMsg.className = 'form-msg is-bad'; return; }
      if (text.length < 3) { formMsg.textContent = T.text; formMsg.className = 'form-msg is-bad'; return; }
      btn.disabled = true;
      ask('POST', { type: 'comment', slug: slug, name: name, text: text, hp: String(data.get('website') || '') }).then(function (r) {
        if (r.ok) {
          form.reset();
          formMsg.textContent = T.thanks;
          formMsg.className = 'form-msg is-good';
          return;
        }
        formMsg.textContent = r.status === 429 ? T.slow : T[r.error] || T.fail;
        formMsg.className = 'form-msg is-bad';
        btn.disabled = false;
      }, function () {
        formMsg.textContent = T.fail;
        formMsg.className = 'form-msg is-bad';
        btn.disabled = false;
      }).then(function () { setTimeout(function () { btn.disabled = false; }, 4000); });
    });
  }
})();
