/* The floating switch at the bottom of the screen: Shop | Blog | Lyrics and a "back to top" arrow, so a visitor deep down a page
   never has to scroll up to change section (markup: dockHtml in build.js, looks: ".dock" in style.css).
   It appears after the first screen of scrolling and steps aside (like the Share button) while an ad is passing the strip where
   it sits, while a form field has the keyboard, and when the page is short. */
(function () {
  'use strict';
  var dock = document.getElementById('dock');
  if (!dock) return;
  var up = dock.querySelector('.dock-up');
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var busy = new Set(); // ads inside the strip the dock sits in
  var typing = false;
  var past = false;
  var io = null;
  var queued = false;

  if (document.querySelector('.share-fab')) dock.classList.add('has-fab'); // posts have a Share button in the right corner

  function paint() {
    var tall = document.documentElement.scrollHeight > window.innerHeight * 1.6;
    dock.classList.toggle('is-away', !(past && tall) || busy.size > 0 || typing);
  }

  function onScroll() {
    if (queued) return;
    queued = true;
    requestAnimationFrame(function () {
      queued = false;
      var now = window.pageYOffset > 360;
      if (now !== past) { past = now; paint(); }
    });
  }

  function watchAds() {
    if (!('IntersectionObserver' in window)) return;
    if (io) io.disconnect();
    busy.clear();
    // the root is only the bottom strip of the screen (as tall as the dock plus some air), so an ad counts when it crosses that strip
    var strip = Math.max(70, dock.offsetHeight + 40);
    io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) { en.isIntersecting ? busy.add(en.target) : busy.delete(en.target); });
      paint();
    }, { rootMargin: '-' + Math.max(0, window.innerHeight - strip) + 'px 0px 0px 0px' });
    Array.prototype.forEach.call(document.querySelectorAll('.ad'), function (el) { io.observe(el); });
  }

  window.addEventListener('scroll', onScroll, { passive: true });
  var rz;
  window.addEventListener('resize', function () { clearTimeout(rz); rz = setTimeout(function () { watchAds(); paint(); }, 200); });
  document.addEventListener('focusin', function (e) {
    if (e.target && /^(INPUT|TEXTAREA|SELECT)$/.test(e.target.tagName)) { typing = true; paint(); }
  });
  document.addEventListener('focusout', function () { typing = false; paint(); });

  if (up) up.addEventListener('click', function () {
    window.scrollTo({ top: 0, behavior: reduce ? 'auto' : 'smooth' });
  });

  past = window.pageYOffset > 360;
  watchAds();
  paint();
})();
