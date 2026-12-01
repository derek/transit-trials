/* Transit player for a case page. Plain canvas, no libraries.
   The numbers come from the page (data-anim, written by site/build.py from the case's facts and charts.json):
   the measured dip depth and length, the star's colour, and the real stacked light curve.
   Top: the dip as it would look up close. Bottom: the real measurements, with a cursor sweeping through
   them in step, and the simple model curve drawn so far.
   mode "planet": a dark disc of the measured size crosses the star.
   mode "blend":  the target shines on, while a far fainter pair beside it eclipses; diluted, that deep
                  eclipse becomes the small dip that was measured. */
(function () {
  'use strict';
  var host = document.getElementById('transit-anim');
  if (!host) return;
  var A = JSON.parse(host.dataset.anim);
  var REDUCED = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var top = host.querySelector('[data-t="sky"]'), bot = host.querySelector('[data-t="curve"]');
  var btn = host.querySelector('[data-t="play"]'), out = host.querySelector('[data-t="readout"]');
  var C = {}, U1 = 0.4, U2 = 0.25;
  var xs = A.fold.x, ys = A.fold.y;
  var T0 = Math.min.apply(null, xs), T1 = Math.max.apply(null, xs);
  var half = A.dur / 2;
  // path across the disc: planet mode assumes a central crossing; the blend pair is near-grazing (V shape)
  var K = A.mode === 'planet' ? Math.min(A.k, 0.5) : 0.85, B = A.mode === 'planet' ? 0 : 1.55;
  var chord = Math.sqrt(Math.max((1 + K) * (1 + K) - B * B, 1e-6));
  var t = T0, playing = !REDUCED, last = null, visible = true, running = false;

  function colors() {
    var cs = getComputedStyle(document.documentElement);
    ['bg', 'card', 'line', 'text', 'muted', 'faint', 'accent', 'grid', 'bad', 'star'].forEach(function (k) {
      C[k] = cs.getPropertyValue('--' + k).trim();
    });
  }
  function setup(cv) {
    if (!cv.dataset.aw) { cv.dataset.aw = cv.getAttribute('width'); cv.dataset.ah = cv.getAttribute('height'); }
    var w = Math.round(cv.clientWidth || +cv.dataset.aw), h = Math.round(w * cv.dataset.ah / cv.dataset.aw);
    var dpr = Math.min(window.devicePixelRatio || 1, 2);
    if (cv._w !== w) { cv._w = w; cv.width = w * dpr; cv.height = h * dpr; cv.style.height = h + 'px'; }
    var ctx = cv.getContext('2d'); ctx.setTransform(dpr, 0, 0, dpr, 0, 0); ctx.clearRect(0, 0, w, h);
    return { ctx: ctx, w: w, h: h };
  }
  function pos(tt) { return { x: tt / half * chord / 1, y: B }; }      // planet centre in star radii
  // fraction of a limb-darkened star hidden by a disc of radius K at (x, y): a small numerical integral
  var GRID = (function () {
    var g = [], n = 48, tot = 0;
    for (var i = 0; i < n; i++) for (var j = 0; j < n; j++) {
      var x = (i + .5) / n * 2 - 1, y = (j + .5) / n * 2 - 1, r2 = x * x + y * y;
      if (r2 > 1) continue;
      var mu = Math.sqrt(1 - r2), I = 1 - U1 * (1 - mu) - U2 * (1 - mu) * (1 - mu);
      g.push([x, y, I]); tot += I;
    }
    g.forEach(function (p) { p[2] /= tot; });
    return g;
  })();
  function hidden(tt) {
    var p = pos(tt), s = 0;
    if (Math.abs(p.x) > 1 + K + .05) return 0;
    for (var i = 0; i < GRID.length; i++) {
      var dx = GRID[i][0] - p.x, dy = GRID[i][1] - p.y;
      if (dx * dx + dy * dy < K * K) s += GRID[i][2];
    }
    return s;
  }
  var DEEP = 0; for (var q = -1; q <= 1; q += .01) DEEP = Math.max(DEEP, hidden(q * half));
  function model(tt) { return -A.depth * 100 * hidden(tt) / DEEP; }      // percent, scaled to the measured depth

  function disc(ctx, x, y, r, col, glow) {
    if (glow) { var g = ctx.createRadialGradient(x, y, r * .9, x, y, r * 1.6); g.addColorStop(0, col + '55'); g.addColorStop(1, col + '00');
      ctx.fillStyle = g; ctx.beginPath(); ctx.arc(x, y, r * 1.6, 0, 7); ctx.fill(); }
    var g2 = ctx.createRadialGradient(x - r * .15, y - r * .15, 0, x, y, r);
    g2.addColorStop(0, '#fffaf0'); g2.addColorStop(.35, col); g2.addColorStop(1, shade(col, .55));
    ctx.fillStyle = g2; ctx.beginPath(); ctx.arc(x, y, r, 0, 7); ctx.fill();
  }
  function shade(hex, f) {
    var n = parseInt(hex.slice(1), 16), r = n >> 16, g = n >> 8 & 255, b = n & 255;
    return 'rgb(' + Math.round(r * f) + ',' + Math.round(g * f) + ',' + Math.round(b * f) + ')';
  }

  function drawSky() {
    var s = setup(top), ctx = s.ctx, w = s.w, h = s.h;
    ctx.fillStyle = '#060914'; ctx.fillRect(0, 0, w, h);
    var p = pos(t);
    if (A.mode === 'planet') {
      var R = Math.min(h * .38, w * .2), cx = w / 2, cy = h / 2;
      disc(ctx, cx, cy, R, A.colour, true);
      if (Math.abs(p.x) < 1 + K + .6) {
        ctx.fillStyle = '#05070d'; ctx.beginPath(); ctx.arc(cx + p.x * R, cy + p.y * R, Math.max(K * R, 1.5), 0, 7); ctx.fill();
      }
      ctx.fillStyle = '#c9d2e6'; ctx.font = '13px system-ui, sans-serif';
      ctx.fillText('The star, ' + A.star_r.toFixed(2) + ' Sun radii', 12, h - 12);
    } else {
      var Rt = h * .3, tx = w * .3, ty = h / 2;
      disc(ctx, tx, ty, Rt, A.colour, true);
      // the faint pair, far behind, drawn small; the magnifier shows the eclipse
      var px = w * .72, py = h / 2, Rp = h * .14;
      ctx.strokeStyle = '#5a6788'; ctx.setLineDash([]); ctx.lineWidth = 1;
      ctx.beginPath(); ctx.arc(px, py, Rp * 2.4, 0, 7); ctx.stroke();
      disc(ctx, px, py, Rp, '#ffb070', false);
      if (Math.abs(p.x) < 1 + K + .6) disc(ctx, px + p.x * Rp, py + p.y * Rp, Rp * K, '#ff9a55', false);
      ctx.fillStyle = '#c9d2e6'; ctx.font = '13px system-ui, sans-serif';
      ctx.fillText('The target star', tx - 45, h - 12);
      ctx.fillText('A pair ' + A.ratio + '× fainter, ' + A.sep + '″ away (magnified)', Math.max(px - 140, w * .45), h - 12);
    }
  }
  function drawCurve() {
    var s = setup(bot), ctx = s.ctx, w = s.w, h = s.h, L = 46, R = 12, T = 12, Bm = 32;
    var ymin = Math.min.apply(null, ys), ymax = Math.max.apply(null, ys);
    ymin = Math.min(ymin, -A.depth * 100) * 1.1; ymax = Math.max(ymax, A.depth * 40);
    var X = function (v) { return L + (v - T0) / (T1 - T0) * (w - L - R); };
    var Y = function (v) { return T + (ymax - v) / (ymax - ymin) * (h - T - Bm); };
    ctx.strokeStyle = C.grid; ctx.lineWidth = 1; ctx.fillStyle = C.muted; ctx.font = '12px system-ui, sans-serif';
    ctx.beginPath(); ctx.moveTo(L, Y(0)); ctx.lineTo(w - R, Y(0)); ctx.stroke();
    ctx.textAlign = 'right'; ctx.fillText('0%', L - 6, Y(0) + 4);
    ctx.fillText((-A.depth * 100).toFixed(A.depth < .01 ? 2 : 1) + '%', L - 6, Y(-A.depth * 100) + 4);
    ctx.beginPath(); ctx.setLineDash([2, 4]); ctx.moveTo(L, Y(-A.depth * 100)); ctx.lineTo(w - R, Y(-A.depth * 100)); ctx.stroke(); ctx.setLineDash([]);
    ctx.textAlign = 'center';
    for (var hr = Math.ceil(T0); hr <= T1; hr++) ctx.fillText((hr > 0 ? '+' : '') + hr, X(hr), h - 14);
    ctx.fillText('hours from the middle of the dip', (L + w - R) / 2, h - 1);
    for (var i = 0; i < xs.length; i++) {                     // the real measurements
      ctx.fillStyle = xs[i] <= t ? C.text : C.faint; ctx.globalAlpha = xs[i] <= t ? .95 : .35;
      ctx.beginPath(); ctx.arc(X(xs[i]), Y(ys[i]), 2.6, 0, 7); ctx.fill();
    }
    ctx.globalAlpha = 1; ctx.strokeStyle = C.accent; ctx.lineWidth = 2.2; ctx.beginPath();
    for (var tt = T0; tt <= t; tt += (T1 - T0) / 300) { var yy = Y(model(tt)); if (tt === T0) ctx.moveTo(X(tt), yy); else ctx.lineTo(X(tt), yy); }
    ctx.stroke();
    ctx.strokeStyle = C.muted; ctx.lineWidth = 1; ctx.beginPath(); ctx.moveTo(X(t), T); ctx.lineTo(X(t), h - Bm); ctx.stroke();
    if (out) out.textContent = (t >= 0 ? '+' : '−') + Math.abs(t).toFixed(1) + ' h: brightness ' + model(t).toFixed(A.depth < .01 ? 3 : 2) + '% (model)';
  }
  function draw() { drawSky(); drawCurve(); }
  function frame(ts) {
    if (!playing || !visible) { last = null; running = false; return; }
    if (last !== null) { t += (ts - last) / 1000 * (T1 - T0) / 7; if (t > T1) t = T0; }
    last = ts; draw(); requestAnimationFrame(frame);
  }
  // Ask for frames only while playing and on screen (scrolled away, the player costs no CPU or battery).
  function go() { if (playing && visible && !running) { running = true; requestAnimationFrame(frame); } }
  // Scrub by dragging (the project lead, 1 Dec 2026): a mouse or a finger on either picture moves the animation to that point.
  // The chart maps its own time axis; the star picture maps its full width. Dragging pauses; Play carries on from there.
  function seek(cv, ev) {
    var r = cv.getBoundingClientRect(), x = ev.clientX - r.left;
    var f = cv === bot ? (x - 46) / (r.width - 46 - 12) : x / r.width;
    t = T0 + Math.min(1, Math.max(0, f)) * (T1 - T0);
    draw();
  }
  [top, bot].forEach(function (cv) {
    var dragging = false;
    cv.addEventListener('pointerdown', function (ev) {
      dragging = true; try { cv.setPointerCapture(ev.pointerId); } catch (e) { /* no active pointer to capture */ }
      playing = false; btn.textContent = 'Play'; btn.setAttribute('aria-pressed', 'false');
      seek(cv, ev);
    });
    cv.addEventListener('pointermove', function (ev) { if (dragging) seek(cv, ev); });
    ['pointerup', 'pointercancel'].forEach(function (n) { cv.addEventListener(n, function () { dragging = false; }); });
  });
  btn.addEventListener('click', function () {
    playing = !playing; btn.textContent = playing ? 'Pause' : 'Play'; btn.setAttribute('aria-pressed', playing);
    go();
  });
  colors();
  if (REDUCED) { t = 0; btn.textContent = 'Play'; } else { btn.textContent = 'Pause'; btn.setAttribute('aria-pressed', 'true'); }
  draw();
  if ('IntersectionObserver' in window) {
    visible = false;
    new IntersectionObserver(function (en) { visible = en[en.length - 1].isIntersecting; go(); }).observe(host);
  }
  go();
  window.addEventListener('resize', draw);
  if (window.matchMedia) window.matchMedia('(prefers-color-scheme: light)').addEventListener('change', function () { colors(); draw(); });
  new MutationObserver(function () { colors(); draw(); }).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
})();
