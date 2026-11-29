// Case page: picture switch, "Dig deeper" drawers that open in place (with #links), and the bar that
// appears once the name has scrolled away. Without JavaScript every drawer and picture simply shows.
(function () {
  'use strict';
  var doc = document.documentElement;
  doc.classList.add('js');

  // ---- picture switch: Sky photo / What TESS saw / Movie
  var pic = document.querySelector('.casepic');
  var sw = pic && pic.querySelector('.picswitch');
  if (sw) {
    var btns = sw.querySelectorAll('button');
    var panels = pic.querySelectorAll('.picpanel');
    if (panels.length > 1) sw.hidden = false;
    btns.forEach(function (b) {
      b.addEventListener('click', function () {
        btns.forEach(function (x) { x.setAttribute('aria-pressed', String(x === b)); });
        panels.forEach(function (p) {
          var on = p.dataset.pic === b.dataset.pic;
          p.classList.toggle('on', on);
          var v = p.querySelector('video');
          if (!v) return;
          if (on) { var go = v.play(); if (go && go.catch) go.catch(function () {}); }  // starts when picked (muted, so browsers allow it)
          else v.pause();
        });
      });
    });
  }

  // The movie's own buttons stay hidden until the pointer is over it, it has keyboard focus, or it is tapped
  // (Derek, 29 Nov 2026). Without JavaScript they always show.
  document.querySelectorAll('.casemovie video').forEach(function (v) {
    var hold = false;
    v.controls = false;
    function show(on) { v.controls = on || hold; }
    v.addEventListener('mouseenter', function () { show(true); });
    v.addEventListener('mouseleave', function () { show(false); });
    v.addEventListener('focus', function () { hold = true; show(true); });
    v.addEventListener('blur', function () { hold = false; show(false); });
    v.addEventListener('touchstart', function () { hold = true; show(true); }, { passive: true });
    v.tabIndex = 0;
  });

  // ---- drawers
  var drawers = Array.prototype.slice.call(document.querySelectorAll('.drawer'));
  var tiles = document.querySelectorAll('.deeptiles a[data-open]');
  // Old addresses from before the redesign land in the drawer that now holds them.
  var alias = { see: 'measurements', maybe: 'measurements', fpp: 'odds', literature: 'sources', origin: 'sources',
    history: 'record', versions: 'record', download: 'record', record: 'record', predictions: 'worth-following-up',
    'follow-up': 'next' };

  function setOpen(id) {
    drawers.forEach(function (d) { d.classList.toggle('open', d.id === id); });
    tiles.forEach(function (t) { t.setAttribute('aria-expanded', String(t.dataset.open === id)); });
  }
  tiles.forEach(function (t) { t.setAttribute('aria-expanded', 'false'); });

  function go(hash, scroll) {
    var id = decodeURIComponent((hash || '').replace(/^#/, ''));
    if (!id) return;
    var el = document.getElementById(id);
    if (!el && alias[id]) el = document.getElementById(alias[id]);
    if (!el) return;
    var drawer = el.closest('.drawer');
    if (drawer) setOpen(drawer.id);
    else if (el.closest('#deeper') === null) { /* a section outside the drawers: leave drawers as they are */ }
    // Open any closed <details> on the way to the target, and the target itself.
    for (var p = el; p; p = p.parentElement) { if (p.tagName === 'DETAILS') p.open = true; }
    if (scroll !== false) setTimeout(function () { el.scrollIntoView({ block: 'start' }); }, 30);
  }

  document.addEventListener('click', function (e) {
    var a = e.target.closest('a');
    if (!a) return;
    if (a.classList.contains('drawer-close')) {
      e.preventDefault();
      setOpen(null);
      history.replaceState(null, '', '#deeper');
      document.getElementById('deeper').scrollIntoView({ block: 'start' });
      return;
    }
    var key = a.dataset.open;
    if (key) {
      e.preventDefault();
      var d = document.getElementById(key);
      if (d && d.classList.contains('open') && a.closest('.deeptiles')) {   // a second click on the tile closes it
        setOpen(null);
        history.replaceState(null, '', '#deeper');
        return;
      }
      history.pushState(null, '', '#' + key);
      go('#' + key);
    }
  });
  window.addEventListener('hashchange', function () { go(location.hash); });
  if (location.hash) go(location.hash);

  // Printing or saving as PDF shows everything.
  window.addEventListener('beforeprint', function () {
    document.querySelectorAll('.question, .moreplan, #else details, .drawer details').forEach(function (d) { d.open = true; });
  });

  // ---- the bar with the name and section links, once the top of the page has scrolled away
  var bar = document.querySelector('.casebar');
  var hero = document.querySelector('.casehero');
  if (bar && hero && 'IntersectionObserver' in window) {
    new IntersectionObserver(function (es) {
      var show = !es[0].isIntersecting;
      bar.classList.toggle('show', show);
      bar.inert = !show;
    }, { rootMargin: '-80px 0px 0px 0px' }).observe(hero);
    bar.inert = true;
  }
})();
