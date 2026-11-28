/* Small progressive enhancements: theme toggle, chart hover, case filters.
   The site reads fine with JavaScript off. */
(function () {
  'use strict';
  var root = document.documentElement;

  // theme toggle (remembers the choice; otherwise follows the OS)
  var btn = document.getElementById('theme');
  if (btn) btn.addEventListener('click', function () {
    var dark = root.dataset.theme ? root.dataset.theme === 'dark'
      : !window.matchMedia('(prefers-color-scheme: light)').matches;
    root.dataset.theme = dark ? 'light' : 'dark';
    try { localStorage.setItem('tt-theme', root.dataset.theme); } catch (e) {}
    document.dispatchEvent(new Event('themechange'));
  });

  // chart hover: nearest point, shown in one shared tooltip
  var tip = document.getElementById('tip');
  function fmt(v) { return String(v).replace('-', '−'); }
  function show(svg, pt, ev) {
    var hot = svg.querySelector('.hot');
    if (hot) hot.classList.remove('hot');
    pt.classList.add('hot');
    var html;
    if (pt.dataset.tip2) {
      var q = pt.dataset.tip2.split('|');
      html = '<b>' + q[0] + '</b>' + q.slice(1).filter(Boolean).join('<br>');
    } else {
      var p = pt.dataset.tip.split('|');
      html = '<b>' + p[0] + '</b>' + (svg.dataset.xlabel || 'x') + ': ' + fmt(p[1]) + '<br>' +
        (svg.dataset.ylabel || 'y') + ': ' + fmt(p[2]) + (p[3] ? ' ± ' + p[3] : '');
    }
    tip.innerHTML = html;
    tip.hidden = false;
    var x = Math.min(ev.clientX + 14, window.innerWidth - tip.offsetWidth - 8);
    var y = ev.clientY - tip.offsetHeight - 12;
    tip.style.left = Math.max(8, x) + 'px';
    tip.style.top = (y < 8 ? ev.clientY + 18 : y) + 'px';
  }
  function hide(svg) {
    tip.hidden = true;
    var hot = svg.querySelector('.hot');
    if (hot) hot.classList.remove('hot');
  }
  document.querySelectorAll('svg.chart').forEach(function (svg) {
    var pts = Array.prototype.slice.call(svg.querySelectorAll('.pt'));
    if (!pts.length) return;
    var cache = null;
    function near(ev) {
      if (!cache) cache = pts.map(function (p) { var r = p.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; });
      var best = -1, bd = 1e9;
      for (var i = 0; i < cache.length; i++) {
        var dx = cache[i][0] - ev.clientX, dy = cache[i][1] - ev.clientY, d = dx * dx + dy * dy * 0.25;
        if (d < bd) { bd = d; best = i; }
      }
      if (best >= 0 && bd < 60 * 60) show(svg, pts[best], ev); else hide(svg);
    }
    svg.addEventListener('pointermove', near);
    svg.addEventListener('pointerdown', near);
    svg.addEventListener('pointerleave', function () { hide(svg); });
    window.addEventListener('scroll', function () { cache = null; }, { passive: true });
    window.addEventListener('resize', function () { cache = null; });
  });

  // case filters
  var list = document.getElementById('caselist');
  if (list) {
    var state = {};
    var count = document.getElementById('casecount');
    function apply() {
      var n = 0, cards = list.querySelectorAll('.casecard');
      cards.forEach(function (c) {
        var ok = Object.keys(state).every(function (k) { return !state[k] || c.dataset[k] === state[k]; });
        c.hidden = !ok;
        if (ok) n++;
      });
      count.textContent = n === cards.length ? 'Showing all ' + n + ' cases.' : 'Showing ' + n + ' of ' + cards.length + ' cases.';
    }
    // Each filter is a row of buttons on wide screens and a drop-down on phones; the two stay in step.
    document.querySelectorAll('.chips[data-filter]').forEach(function (group) {
      var select = group.querySelector('select');
      function choose(value) {
        state[group.dataset.filter] = value;
        group.querySelectorAll('.chip').forEach(function (c) { c.setAttribute('aria-pressed', c.dataset.value === value ? 'true' : 'false'); });
        if (select) { select.value = value; select.classList.toggle('on', !!value); }
        apply();
      }
      group.addEventListener('click', function (ev) {
        var b = ev.target.closest('.chip');
        if (b) choose(b.dataset.value);
      });
      if (select) select.addEventListener('change', function () { choose(select.value); });
      // Start on the group's default (e.g. our own finds that survive); "All" is one click away.
      var d = group.dataset.default;
      if (d && group.querySelector('.chip[data-value="' + d + '"]')) choose(d);
    });
    // Order: most interesting (the page's own order, worked out at build time), newest change, newest case, or search.
    var sorter = document.querySelector('.chips[data-sort]');
    if (sorter) {
      var sel = sorter.querySelector('select');
      var keys = {
        place: function (c) { return [+c.dataset.place]; },
        updated: function (c) { return [-(+c.dataset.updated.replace(/-/g, '')), +c.dataset.place]; },
        num: function (c) { return [-(+c.dataset.num.replace(/\D/g, ''))]; },   // newest case first
        search: function (c) { return [c.dataset.search, c.dataset.num]; }
      };
      function order(by) {
        var cards = Array.prototype.slice.call(list.querySelectorAll('.casecard'));
        cards.sort(function (a, b) {
          var x = keys[by](a), y = keys[by](b);
          for (var i = 0; i < x.length; i++) { if (x[i] < y[i]) return -1; if (x[i] > y[i]) return 1; }
          return 0;
        });
        cards.forEach(function (c) { list.appendChild(c); });
        sorter.querySelectorAll('.chip').forEach(function (c) { c.setAttribute('aria-pressed', c.dataset.value === by ? 'true' : 'false'); });
        if (sel) sel.value = by;
      }
      sorter.addEventListener('click', function (ev) { var b = ev.target.closest('.chip'); if (b) order(b.dataset.value); });
      if (sel) sel.addEventListener('change', function () { order(sel.value); });
    }
  }
})();

/* A link to a #section that sits inside a closed fold (a data source card, a folded table) opens the fold. */
(function () {
  function openTarget() {
    var id = decodeURIComponent(location.hash.slice(1));
    var el = id && document.getElementById(id);
    if (!el) return;
    for (var d = el; d; d = d.parentElement) { if (d.tagName === 'DETAILS') d.open = true; }
    el.scrollIntoView();
  }
  window.addEventListener('hashchange', openTarget);
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', openTarget); else openTarget();
})();
