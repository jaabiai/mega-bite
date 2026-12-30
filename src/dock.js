/* The floating switch at the bottom of the screen: Shop | Blog | Lyrics and a "back to top" arrow, so a visitor deep down a page
   never has to scroll up to change section (markup: dockHtml in build.js, looks: ".dock" in style.css).
   It appears after a little scrolling and steps aside while a filled ad is passing the strip where it sits, while the keyboard is
   open for a text field, and when the page is short.
   Add ?dockdebug to a page's address to see a line at the top with what it is thinking. */
(function () {
  'use strict';
  var dock = document.getElementById('dock');
  if (!dock) return;
  var up = dock.querySelector('.dock-up');
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var queued = false;
  var info = {};
  var dbg = null;

  if (document.querySelector('.share-fab')) dock.classList.add('has-fab'); // posts have a Share button in the right corner
  if (/[?&]dockdebug\b/.test(location.search)) { dbg = document.createElement('div'); dbg.className = 'dock-debug'; document.body.appendChild(dbg); }

  // a filled ad crossing the strip the switch sits in (collapsed / unfilled ads have no height and do not count)
  function adInStrip() {
    var h = window.innerHeight;
    var top = h - Math.max(70, dock.offsetHeight + 40);
    var ads = document.querySelectorAll('.ad');
    for (var i = 0; i < ads.length; i++) {
      var r = ads[i].getBoundingClientRect();
      if (r.height > 30 && r.bottom > top && r.top < h) return true;
    }
    return false;
  }

  // the keyboard is open for a text field (iPhone keeps the focus after a tap elsewhere, so the keyboard itself is the test)
  function typing() {
    var el = document.activeElement;
    if (!el || !/^(INPUT|TEXTAREA)$/.test(el.tagName)) return false;
    if (el.tagName === 'INPUT' && /^(button|submit|checkbox|radio|range|color|file|image|reset)$/.test(el.type)) return false;
    var vv = window.visualViewport;
    return !!(vv && vv.height < window.innerHeight - 120);
  }

  function paint() {
    var y = window.pageYOffset || document.documentElement.scrollTop || 0;
    var tall = document.documentElement.scrollHeight > window.innerHeight * 1.4;
    var past = y > 240;
    var ad = past ? adInStrip() : false;
    var kb = typing();
    dock.classList.toggle('is-away', !(past && tall) || ad || kb);
    if (dbg) {
      var r = dock.getBoundingClientRect();
      var cs = window.getComputedStyle(dock);
      var vv = window.visualViewport;
      var hit = document.elementFromPoint(window.innerWidth / 2, r.top + r.height / 2);
      dbg.textContent =
        'dock: y=' + Math.round(y) + ' past=' + past + ' tall=' + tall + ' ad=' + ad + ' keyboard=' + kb + ' shown=' + !dock.classList.contains('is-away') +
        '\nwin=' + window.innerWidth + 'x' + window.innerHeight + ' vv=' + (vv ? Math.round(vv.height) : '-') +
        ' dockTop=' + Math.round(r.top) + ' dockBottom=' + Math.round(r.bottom) + ' op=' + cs.opacity + ' vis=' + cs.visibility +
        ' hit=' + (hit ? hit.tagName + '.' + String(hit.className).slice(0, 18) : '-');
    }
  }

  function schedule() {
    if (queued) return;
    queued = true;
    requestAnimationFrame(function () { queued = false; paint(); });
  }

  window.addEventListener('scroll', schedule, { passive: true });
  window.addEventListener('resize', schedule);
  window.addEventListener('load', schedule);
  window.addEventListener('pageshow', schedule);
  if (window.visualViewport) window.visualViewport.addEventListener('resize', schedule);
  document.addEventListener('focusin', schedule);
  document.addEventListener('focusout', schedule);
  setInterval(paint, 1500); // ads fill in a little after the page is ready, and a missed event must never leave it stuck

  if (up) up.addEventListener('click', function () {
    window.scrollTo({ top: 0, behavior: reduce ? 'auto' : 'smooth' });
  });

  paint();
})();
