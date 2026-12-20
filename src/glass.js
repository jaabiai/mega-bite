/* Liquid-glass behaviour. Pure decoration: the site works the same without this file.
 *
 *  1. Touching glass is like touching water: a ring ripples out from your finger and the button
 *     squashes, then wobbles back like a drop of jelly.
 *  2. A menu or a row of category buttons that scrolls sideways bends away at both ends, like
 *     words wrapped around a glass cylinder.
 *
 * Both are switched off for people who asked their phone for less motion.
 */
(function () {
  'use strict';

  /* ---------- 0. the blog menu row: a soft veil appears behind it only while it is stuck at the top ---------- */
  var menuRow = document.querySelector('.blog-menu');
  if (menuRow) {
    var stuckQueued = false;
    var checkStuck = function () {
      stuckQueued = false;
      menuRow.classList.toggle('is-stuck', window.pageYOffset > 0 && menuRow.getBoundingClientRect().top <= 1);
    };
    window.addEventListener('scroll', function () {
      if (stuckQueued) return;
      stuckQueued = true;
      requestAnimationFrame(checkStuck);
    }, { passive: true });
    checkStuck();
  }

  if (window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches) return;

  /* ---------- 1. touch: ripple + jelly ---------- */
  var SEL = '.tabs a,.bar-nav a,.blog-menu a,.chip,.btn,.tag,.size-chip,.pager a,.q-btn,.fav,.sheet-close,.chips-next,.share-fab,.share-item';
  var down = null;

  function ripple(el, e) {
    if (getComputedStyle(el).position === 'static') return;
    var r = el.getBoundingClientRect();
    var size = Math.max(r.width, r.height) * 2.4;
    var wrap = document.createElement('span');
    var ring = document.createElement('i');
    wrap.className = 'lg-rip';
    ring.style.cssText = 'left:' + (e.clientX - r.left) + 'px;top:' + (e.clientY - r.top) + 'px;width:' + size + 'px;height:' + size + 'px';
    wrap.appendChild(ring);
    el.appendChild(wrap);
    setTimeout(function () { if (wrap.parentNode) wrap.parentNode.removeChild(wrap); }, 950);
  }

  function release(e) {
    if (!down) return;
    var el = down;
    down = null;
    el.classList.remove('lg-down');
    if (e.type === 'pointerup') {
      el.classList.remove('lg-jelly');
      void el.offsetWidth; // restart the wobble if it is still running
      el.classList.add('lg-jelly');
    }
  }

  document.addEventListener('pointerdown', function (e) {
    if (e.button > 0 || !e.target.closest) return;
    var el = e.target.closest(SEL);
    if (!el || el.disabled) return;
    if (down) release({ type: 'pointercancel' });
    down = el;
    el.classList.remove('lg-jelly');
    el.classList.add('lg-down');
    ripple(el, e);
  }, { passive: true });
  document.addEventListener('pointerup', release, { passive: true });
  document.addEventListener('pointercancel', release, { passive: true });
  document.addEventListener('animationend', function (e) {
    if (e.animationName === 'lg-jelly') e.target.classList.remove('lg-jelly');
  });

  /* ---------- 2. rows that scroll sideways bend away at the ends ---------- */
  function strip(box, itemSel) {
    var items = [].slice.call(box.querySelectorAll(itemSel));
    var queued = false;

    function flat(it) {
      if (!it.classList.contains('lg-bend')) return;
      it.classList.remove('lg-bend');
      it.style.removeProperty('--bend');
      it.style.removeProperty('--bs');
    }

    function run() {
      queued = false;
      var can = box.scrollWidth > box.clientWidth + 2;
      var b = box.getBoundingClientRect();
      var mid = b.left + b.width / 2;
      var half = b.width / 2 || 1;
      items.forEach(function (it) {
        if (!can) return flat(it);
        var r = it.getBoundingClientRect();
        var t = (r.left + r.width / 2 - mid) / half; // -1 at the left end, +1 at the right end
        var k = Math.min(1, Math.max(0, (Math.abs(t) - 0.45) / 0.6));
        if (k < 0.02) return flat(it);
        it.classList.add('lg-bend');
        it.style.setProperty('--bend', (t > 0 ? -1 : 1) * 48 * k + 'deg');
        it.style.setProperty('--bs', (1 - 0.1 * k).toFixed(3));
      });
    }

    function queue() {
      if (queued) return;
      queued = true;
      requestAnimationFrame(run);
    }

    box.addEventListener('scroll', queue, { passive: true });
    window.addEventListener('resize', queue);
    window.addEventListener('load', queue);
    queue();
  }

  function init() {
    var menu = document.querySelector('.blog-menu-in');
    if (menu) strip(menu, 'a');
    var chips = document.getElementById('chips');
    if (chips) strip(chips, '.chip');
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
