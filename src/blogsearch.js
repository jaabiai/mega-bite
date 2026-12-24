/* Search box on the blog list pages. The list of all posts (/blog-search.json) is loaded the first time someone types,
 * and the words are looked up in the title, short text, topic and first lines of each post. No dependencies. */
(function () {
  'use strict';
  var input = document.getElementById('bq');
  var list = document.getElementById('blist');
  var box = document.getElementById('bresults');
  var grid = document.getElementById('bgrid');
  var count = document.getElementById('bcount');
  if (!input || !list || !box || !grid || !count) return;

  var data = null;
  var failed = false;
  var loading = false;
  var timer = 0;

  function norm(s) { return String(s || '').normalize('NFC').toLowerCase(); }

  function load() {
    if (data || loading) return;
    loading = true;
    fetch(input.getAttribute('data-src'), { credentials: 'omit' })
      .then(function (r) { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); })
      .then(function (list) {
        data = list.map(function (p) { p._t = norm(p.t); p._h = norm([p.t, p.d, p.l, p.x].join(' ')); return p; });
        loading = false;
        run();
      })
      .catch(function () { loading = false; failed = true; run(); });
  }

  function tile(p) {
    var li = document.createElement('li');
    li.className = 'tile';
    var a = document.createElement('a');
    a.className = 'tile-link';
    a.href = (input.getAttribute('data-src') || '').replace(/(blog|lyrics)-search\.json.*$/, '') + 'blog/' + p.s + '/';
    var img = document.createElement('span');
    img.className = 'tile-img';
    if (p.i) {
      var im = document.createElement('img');
      im.src = p.i; im.alt = ''; im.width = 1200; im.height = 675; im.loading = 'lazy'; im.decoding = 'async';
      img.appendChild(im);
    } else {
      var ph = document.createElement('span');
      ph.className = 'tile-ph';
      ph.setAttribute('aria-hidden', 'true');
      img.appendChild(ph);
    }
    var body = document.createElement('span');
    body.className = 'tile-body';
    if (p.l) { var tg = document.createElement('span'); tg.className = 'tile-tag'; tg.textContent = p.l; body.appendChild(tg); }
    var h = document.createElement('h2'); h.textContent = p.t; body.appendChild(h);
    if (p.d) { var d = document.createElement('span'); d.className = 'tile-desc'; d.textContent = p.d; body.appendChild(d); }
    if (p.dt) { var dt = document.createElement('span'); dt.className = 'tile-date'; dt.textContent = p.dt; body.appendChild(dt); }
    a.appendChild(img); a.appendChild(body); li.appendChild(a);
    return li;
  }

  function run() {
    var q = norm(input.value).trim();
    if (!q) { box.hidden = true; list.hidden = false; return; }
    list.hidden = true;
    box.hidden = false;
    grid.textContent = '';
    if (failed) { count.textContent = input.getAttribute('data-fail'); return; }
    if (!data) { load(); return; }
    var terms = q.split(/\s+/);
    var found = data.filter(function (p) { return terms.every(function (t) { return p._h.indexOf(t) >= 0; }); });
    // posts with the words in the title come first (the list is already newest first)
    var inTitle = function (p) { return terms.every(function (t) { return p._t.indexOf(t) >= 0; }); };
    found = found.filter(inTitle).concat(found.filter(function (p) { return !inTitle(p); }));
    if (!found.length) { count.textContent = input.getAttribute('data-none'); return; }
    count.textContent = found.length === 1 ? input.getAttribute('data-one') : input.getAttribute('data-many').replace('{n}', String(found.length));
    var frag = document.createDocumentFragment();
    found.slice(0, 60).forEach(function (p) { frag.appendChild(tile(p)); });
    grid.appendChild(frag);
  }

  input.addEventListener('focus', load);
  input.addEventListener('input', function () { clearTimeout(timer); timer = setTimeout(run, 120); });
  input.addEventListener('search', run); // the clear (x) button of the field
  // /blog/?q=word opens with the search filled in
  var m = /[?&]q=([^&]*)/.exec(location.search);
  if (m) { try { input.value = decodeURIComponent(m[1].replace(/\+/g, ' ')); } catch (e) { /* ignore */ } run(); }
})();
