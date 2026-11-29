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

  // case filters and order. Each choice is kept in the address (?sort=updated&verdict=survives), so a reload or a
  // shared link shows the same view. Choices left on their default stay out of the address. replaceState keeps
  // clicks out of the back button's history; back and forward still restore the view kept in each address.
  var list = document.getElementById('caselist');
  if (list) {
    var state = {};
    var count = document.getElementById('casecount');
    var controls = [];   // {param, def, values, set(value)}
    // Possible planets and star systems sit side by side (29 Nov 2026); each group keeps its own count, and says so
    // when the filters leave it empty. The Type and Status filters are no longer shown (simpler page), but an old
    // ?kind= or ?verdict= link still narrows the list, with a way back to every case.
    var hiddenNames = {};   // {param: {value: label}} for the filters kept only for old links
    document.querySelectorAll('.chips[data-filter][hidden]').forEach(function (g) {
      var names = hiddenNames[g.dataset.filter] = {};
      g.querySelectorAll('.chip').forEach(function (b) { names[b.dataset.value] = b.textContent; });
    });
    function apply() {
      var n = 0, cards = list.querySelectorAll('.casecard');
      cards.forEach(function (c) {
        // Ruled-out cases are hidden unless asked for with ?verdict=convicted (29 Nov 2026); their pages stay.
        var ok = (c.dataset.verdict !== 'convicted' || state.verdict === 'convicted') &&
          Object.keys(state).every(function (k) { return !state[k] || c.dataset[k] === state[k]; });
        c.hidden = !ok;
        if (ok) n++;
      });
      list.querySelectorAll('.casegroup').forEach(function (g) {
        var shown = g.querySelectorAll('.casecard:not([hidden])').length;
        g.querySelector('[data-groupcount]').textContent = shown;
        g.querySelector('.grp-empty').hidden = shown > 0;
      });
      var listed = Array.prototype.filter.call(cards, function (c) { return c.dataset.verdict !== 'convicted'; }).length;
      count.hidden = n === listed && state.verdict !== 'convicted';   // the line shows only while a filter narrows the list
      count.textContent = 'Showing ' + n + ' of ' + listed + ' cases.';
      var outLink = document.getElementById('ruledout-link');
      if (outLink) outLink.hidden = state.verdict === 'convicted';
      var only = Object.keys(hiddenNames).filter(function (k) { return state[k]; });
      if (only.length) {
        count.textContent = 'Showing only ' + only.map(function (k) { return (hiddenNames[k][state[k]] || state[k]).toLowerCase(); }).join(', ') +
          ': ' + n + (state.verdict === 'convicted' ? ' cases. ' : ' of ' + listed + ' cases. ');
        var all = document.createElement('button');
        all.type = 'button';
        all.textContent = state.verdict === 'convicted' ? 'Back to every case' : 'Show every case';
        all.addEventListener('click', function () { controls.forEach(function (ctl) { if (hiddenNames[ctl.param]) ctl.set(''); }); });
        count.appendChild(all);
      }
    }
    function valuesOf(group) {
      return Array.prototype.map.call(group.querySelectorAll('.chip'), function (c) { return c.dataset.value; });
    }
    // In the address, "All" is spelled "all" (only needed when a group's default is not "All").
    function toParam(v) { return v === '' ? 'all' : v; }
    function fromParam(v) { return v === 'all' ? '' : v; }
    function writeURL() {
      var q = new URLSearchParams(location.search);
      controls.forEach(function (ctl) {
        if (ctl.value === ctl.def) q.delete(ctl.param); else q.set(ctl.param, toParam(ctl.value));
      });
      var s = q.toString();
      var url = location.pathname + (s ? '?' + s : '') + location.hash;
      if (url !== location.pathname + location.search + location.hash) history.replaceState(history.state, '', url);
    }
    function readURL() {
      var q = new URLSearchParams(location.search);
      controls.forEach(function (ctl) {
        var v = q.has(ctl.param) ? fromParam(q.get(ctl.param)) : ctl.def;
        if (ctl.values.indexOf(v) < 0) v = ctl.def;   // an unknown value (old link, typo) falls back to the default
        ctl.set(v, true);
      });
      apply();
    }
    // Each filter is a row of buttons on wide screens and a drop-down on phones; the two stay in step.
    document.querySelectorAll('.chips[data-filter]').forEach(function (group) {
      var select = group.querySelector('select');
      var values = valuesOf(group);
      var d = group.dataset.default || '';
      var ctl = { param: group.dataset.filter, def: values.indexOf(d) >= 0 ? d : '', values: values, value: '' };
      ctl.set = function (value, quiet) {
        ctl.value = value;
        state[group.dataset.filter] = value;
        group.querySelectorAll('.chip').forEach(function (c) { c.setAttribute('aria-pressed', c.dataset.value === value ? 'true' : 'false'); });
        if (select) { select.value = value; select.classList.toggle('on', !!value); }
        if (!quiet) { apply(); writeURL(); }
      };
      controls.push(ctl);
      group.addEventListener('click', function (ev) {
        var b = ev.target.closest('.chip');
        if (b) ctl.set(b.dataset.value);
      });
      if (select) select.addEventListener('change', function () { ctl.set(select.value); });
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
      var sortValues = valuesOf(sorter).filter(function (v) { return keys[v]; });
      var sortCtl = { param: 'sort', def: sortValues[0], values: sortValues, value: sortValues[0] };
      sortCtl.set = function (by, quiet) {
        sortCtl.value = by;
        var cards = Array.prototype.slice.call(list.querySelectorAll('.casecard'));
        cards.sort(function (a, b) {
          var x = keys[by](a), y = keys[by](b);
          for (var i = 0; i < x.length; i++) { if (x[i] < y[i]) return -1; if (x[i] > y[i]) return 1; }
          return 0;
        });
        cards.forEach(function (c) { c.parentNode.appendChild(c); });   // each card stays in its own group
        sorter.querySelectorAll('.chip').forEach(function (c) { c.setAttribute('aria-pressed', c.dataset.value === by ? 'true' : 'false'); });
        if (sel) sel.value = by;
        if (!quiet) writeURL();
      };
      controls.unshift(sortCtl);   // sort= comes first in the address
      sorter.addEventListener('click', function (ev) { var b = ev.target.closest('.chip'); if (b) sortCtl.set(b.dataset.value); });
      if (sel) sel.addEventListener('change', function () { sortCtl.set(sel.value); });
    }
    readURL();
    writeURL();   // tidy the address: drop unknown values and spelled-out defaults
    // Back/forward between addresses on this page (e.g. a #link, or links that differ only in ?...) re-reads the address.
    window.addEventListener('popstate', readURL);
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
