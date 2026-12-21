/* Share / Like / Comments on a blog post, and the Share popup for products (product page and the "Choose where to buy" popups).
 *
 *  - On a product page only the Share popup is used (the round button on the photo and the Share button open it):
 *    "Copy link" and the phone's own share sheet work the same way. There is no Like or Comments there.
 *
 *  - The Share button floats in the corner while you read and opens a popup with WhatsApp, Telegram, Facebook, X, Email,
 *    "Copy link" and the phone's own share sheet. The links themselves are plain links and work without this file;
 *    without it the buttons simply jump to the share bar at the end of the article.
 *  - The floating button hides itself while an ad, the share bar, the comments or the footer are on screen,
 *    so it can never sit over an ad or a button.
 *  - Like and Comments need the comment storage (functions/api/social.js). The page asks it for the numbers;
 *    if it is not connected (or the site is opened from a plain file / other hosting) those parts stay hidden.
 *  - Everything a visitor wrote is put on the page as plain text, never as HTML.
 */
(function () {
  'use strict';
  var root = document.querySelector('[data-social]'); // a blog post
  var sheet = document.getElementById('share-sheet'); // a blog post or a product page
  if (!root && !sheet) return;
  var src = root || sheet;

  var slug = root ? root.dataset.slug : '';
  var api = root ? root.dataset.api : '';
  var title = src.dataset.title || document.title;
  var canonical = document.querySelector('link[rel="canonical"]');
  var url = src.dataset.url || (canonical && canonical.href) || location.href;
  var T = {};
  try { T = JSON.parse(src.dataset.ui || '{}'); } catch (e) { /* defaults below */ }
  var $ = function (sel, scope) { return (scope || document).querySelector(sel); };
  var msgs = document.querySelectorAll('[data-social-msg]');

  function say(text) {
    for (var i = 0; i < msgs.length; i++) msgs[i].textContent = text || '';
    clearTimeout(say.t);
    if (text) say.t = setTimeout(function () { for (var j = 0; j < msgs.length; j++) msgs[j].textContent = ''; }, 3500);
  }

  /* ---------- count this visit (for "Trending" on the blog cover) ----------
   * Once a day per post and visitor, and only after the page has been open for a few seconds. Nothing about the
   * visitor is sent: only the post's name. If the counting service is not connected, nothing happens. */
  (function () {
    var viewsApi = root && root.dataset.views;
    if (!viewsApi) return;
    var KEY = 'vc-seen';
    var today = new Date().toISOString().slice(0, 10);
    var seen = {};
    try { seen = JSON.parse(localStorage.getItem(KEY) || '{}') || {}; } catch (e) { seen = {}; }
    if (seen[slug] === today) return;
    function send() {
      fetch(viewsApi, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ slug: slug }), credentials: 'same-origin' })
        .then(function (r) {
          if (!r.ok) return;
          seen[slug] = today;
          var keep = {};
          Object.keys(seen).forEach(function (k) { if (seen[k] === today) keep[k] = today; });
          keep[slug] = today;
          try { localStorage.setItem(KEY, JSON.stringify(keep)); } catch (e) { /* private mode: may count again tomorrow */ }
        })
        .catch(function () { /* not connected: fine */ });
    }
    setTimeout(function () {
      if (!document.hidden) return send();
      document.addEventListener('visibilitychange', function once() {
        if (document.hidden) return;
        document.removeEventListener('visibilitychange', once);
        send();
      });
    }, 8000);
  })();

  /* ---------- share popup + floating button ---------- */
  var canDialog = !!(sheet && typeof sheet.showModal === 'function');
  var enc = encodeURIComponent;

  // The Share buttons of a product (on the photo, in the button row, in the "Choose where to buy" popup) all open this one
  // popup. Each says which product it is for; the popup's title and links are pointed at it first.
  function aimShare(newTitle, newUrl) {
    title = newTitle;
    url = newUrl;
    var sub = sheet.querySelector('.sheet-ttl p');
    if (sub) sub.textContent = newTitle;
    Array.prototype.forEach.call(sheet.querySelectorAll('a.share-item[data-tpl]'), function (a) {
      a.href = a.dataset.tpl.split('%7BT%7D').join(enc(newTitle)).split('%7BU%7D').join(enc(newUrl));
    });
    say('');
  }
  document.addEventListener('click', function (e) {
    var b = e.target.closest('[data-share-product]');
    if (!b || !sheet) return;
    if (e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    e.preventDefault();
    aimShare(b.dataset.shareTitle || title, b.dataset.shareUrl || url);
    if (canDialog) { if (!sheet.open) sheet.showModal(); } else { sheet.setAttribute('open', ''); }
  });

  document.addEventListener('click', function (e) {
    var opener = e.target.closest('[data-share-open]');
    if (!opener || !canDialog) return; // no popup support: the link just jumps to the share bar
    if (e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    e.preventDefault();
    if (!sheet.open) sheet.showModal();
  });
  if (canDialog) {
    sheet.addEventListener('click', function (e) {
      // the dimmed backdrop is the dialog element itself; the close button and any share link also close it
      if (e.target === sheet || e.target.closest('[data-close]')) { sheet.close(); return; }
      var link = e.target.closest('a.share-item');
      if (link) setTimeout(function () { if (sheet.open) sheet.close(); }, 250);
    });
  }

  var canShare = typeof navigator.share === 'function';
  function nativeShare() {
    return navigator.share({ title: title, text: title, url: url }).catch(function () { /* closed without sharing */ });
  }
  Array.prototype.forEach.call(document.querySelectorAll('[data-share-native]'), function (b) {
    if (!canShare) return;
    b.hidden = false;
    b.addEventListener('click', function () { if (sheet && sheet.open) sheet.close(); nativeShare(); });
  });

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
  Array.prototype.forEach.call(document.querySelectorAll('[data-copy]'), function (b) {
    b.hidden = false;
    b.addEventListener('click', function () {
      copyText(url).then(function () { say(T.copied || 'Link copied'); }, function () { say(url); });
    });
  });

  /* the floating button: only while reading the article itself */
  var fab = document.querySelector('.share-fab');
  if (fab) {
    var busy = new Set(); // things on screen that the button must stay away from
    var pastTop = false;
    var paintFab = function () { fab.classList.toggle('is-away', !pastTop || busy.size > 0); };
    var scrollQueued = false;
    window.addEventListener('scroll', function () {
      if (scrollQueued) return;
      scrollQueued = true;
      requestAnimationFrame(function () {
        scrollQueued = false;
        var past = window.pageYOffset > 260;
        if (past !== pastTop) { pastTop = past; paintFab(); }
      });
    }, { passive: true });
    pastTop = window.pageYOffset > 260;
    if ('IntersectionObserver' in window) {
      var io = new IntersectionObserver(function (entries) {
        entries.forEach(function (en) { en.isIntersecting ? busy.add(en.target) : busy.delete(en.target); });
        paintFab();
      }, { rootMargin: '90px 0px 90px 0px' });
      Array.prototype.forEach.call(document.querySelectorAll('.ad, .social, .comments, .foot'), function (el) { io.observe(el); });
    } else {
      paintFab();
    }
  }

  if (!root) return; // a product page has the share popup only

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
          formMsg.className = 'form-msg is-good';
          if (r.pending === false) {
            // published at once: show it in the list now
            formMsg.textContent = T.live || T.thanks;
            ask('GET').then(function (j) { if (j && j.ok) paintComments(j.comments || []); }).catch(function () {});
          } else {
            formMsg.textContent = T.thanks;
          }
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
