/* Orbit player for a case page with two eclipsing pairs (a 2+2 quadruple; cases/TTC-NNNN/quad-sim.json).
   Plain canvas, no libraries. The data file gives three orbits: pair A (star Ab round star Aa), pair B
   (star Bb round star Ba) and the outer orbit (pair B's centre round pair A's centre), each as a fixed
   ellipse that turns slowly at the rate the data file gives. This script only places the four stars on
   those ellipses and adds up the light an observer on the -z side (Earth) would see; it does no gravity. */
(function () {
  'use strict';
  var host = document.getElementById('quad-sim');
  if (!host) return;
  var REDUCED = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var TAU = 2 * Math.PI, RSUN_AU = 1 / 215.032, BTJD = 2457000;
  var C = {};

  function readColors() {
    var cs = getComputedStyle(document.documentElement);
    ['bg', 'bg2', 'card', 'line', 'text', 'muted', 'faint', 'accent', 'star', 's1', 's2', 's3', 'grid'].forEach(function (k) {
      C[k] = cs.getPropertyValue('--' + k).trim();
    });
  }
  function setup(canvas, minH) {
    if (!canvas.dataset.aw) { canvas.dataset.aw = canvas.getAttribute('width'); canvas.dataset.ah = canvas.getAttribute('height'); }
    var aw = +canvas.dataset.aw, ah = +canvas.dataset.ah;
    var w = Math.round(canvas.clientWidth || aw);
    var h = Math.max(Math.round(w * ah / aw), Math.min(ah, minH || 0));
    var dpr = Math.min(window.devicePixelRatio || 1, 2);
    if (canvas._w !== w || canvas._h !== h) {
      canvas._w = w; canvas._h = h; canvas.width = w * dpr; canvas.height = h * dpr; canvas.style.height = h + 'px';
    }
    var ctx = canvas.getContext('2d');
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, w, h);
    return { ctx: ctx, w: w, h: h };
  }

  // ---- orbits ----
  function wrap(a) { a = (a + Math.PI) % TAU; if (a < 0) a += TAU; return a - Math.PI; }
  function kepler(M, e) {
    M = wrap(M);
    var E = M + e * Math.sin(M);
    for (var i = 0; i < 8; i++) E -= (E - e * Math.sin(E) - M) / (1 - e * Math.cos(E));
    return E;
  }
  // Position on an orbit at time t (BTJD); x, y on the sky, z away from Earth (the convention of the paper's angles).
  function place(o, t) {
    var M = o.M0 + TAU * (t - o.t0) / o.P, w = o.w + o.dw * (t - o.t0);
    var E = kepler(M, o.e);
    var xo = o.a * (Math.cos(E) - o.e), yo = o.a * Math.sqrt(1 - o.e * o.e) * Math.sin(E);
    var cw = Math.cos(w), sw = Math.sin(w), ci = Math.cos(o.i), si = Math.sin(o.i), cO = Math.cos(o.O), sO = Math.sin(o.O);
    var x1 = cw * xo - sw * yo, y1 = sw * xo + cw * yo;
    return [cO * x1 - sO * y1 * ci, sO * x1 + cO * y1 * ci, y1 * si];
  }
  function ellipse(o, t, k) {       // the whole orbit as it is shaped at time t, for drawing
    var pts = [], w = o.w + o.dw * (t - o.t0);
    var cw = Math.cos(w), sw = Math.sin(w), ci = Math.cos(o.i), si = Math.sin(o.i), cO = Math.cos(o.O), sO = Math.sin(o.O);
    for (var j = 0; j <= 120; j++) {
      var E = TAU * j / 120, xo = o.a * (Math.cos(E) - o.e), yo = o.a * Math.sqrt(1 - o.e * o.e) * Math.sin(E);
      var x1 = cw * xo - sw * yo, y1 = sw * xo + cw * yo;
      pts.push([k * (cO * x1 - sO * y1 * ci), k * (sO * x1 + cO * y1 * ci), k * y1 * si]);
    }
    return pts;
  }

  function start(D) {
    var O = D.orbits, m = D.masses, R = D.radii, L = D.light, U1 = D.limb[0], U2 = D.limb[1];
    var mA = m[0] + m[1], mB = m[2] + m[3], mAll = mA + mB;
    var names = D.names, y0 = D.years[0], y1 = D.years[1];
    function yearOf(t) { return 2000 + (t + BTJD - 2451544.5) / 365.25; }
    function timeOf(y) { return (y - 2000) * 365.25 + 2451544.5 - BTJD; }

    // ---- the light Earth sees: limb-darkened discs ----
    var NRING = 48;
    function blocked(d, rBack, rFront) {            // share of the back star's light hidden by the front star
      if (d >= rBack + rFront) return 0;
      var sum = 0;
      for (var i = 0; i < NRING; i++) {
        var q = (i + 0.5) / NRING, r = rBack * Math.sqrt(q), arc;
        if (r <= rFront - d) arc = 1;
        else if (r >= d + rFront || r <= d - rFront) arc = 0;
        else arc = Math.acos(Math.max(-1, Math.min(1, (r * r + d * d - rFront * rFront) / (2 * r * d)))) / Math.PI;
        var mu = Math.sqrt(1 - q);
        sum += arc * (1 - U1 * (1 - mu) - U2 * (1 - mu) * (1 - mu));
      }
      return sum / NRING / (1 - U1 / 3 - U2 / 6);
    }
    // light lost in one pair: p = second star relative to first (solar radii, z away from Earth)
    function lost(p, j) {
      var d = Math.sqrt(p[0] * p[0] + p[1] * p[1]);
      if (d >= R[j] + R[j + 1]) return 0;
      return p[2] < 0 ? L[j] * blocked(d, R[j], R[j + 1]) : L[j + 1] * blocked(d, R[j + 1], R[j]);
    }
    function lightAt(t) {
      var a = lost(place(O.A, t), 0), b = lost(place(O.B, t), 2);
      return { f: 1 - a - b, a: a, b: b };
    }
    // the next line-up of each pair after time t (searched on a fine grid, then refined)
    function nextEclipse(o, j, t) {
      var step = 0.02, prev = null;
      for (var s = t; s < t + o.P * 1.05; s += step) {
        var p = place(o, s), d = Math.sqrt(p[0] * p[0] + p[1] * p[1]);
        if (d < R[j] + R[j + 1]) { if (prev === null) prev = s; }
        else if (prev !== null) return { t: (prev + s) / 2, front: p[2] < 0 ? names[j + 1] : names[j] };
      }
      return null;
    }

    // ---- state ----
    var S = { t: timeOf(Math.min(Math.max(+host.dataset.start || D.start_year, y0), y1)), pace: 2, playing: false,
              yaw: -0.9, pitch: 1.2, earth: false, last: 0, visible: true, drag: null };
    var el = {
      wide: host.querySelector('[data-orbit="wide"]'), sky: host.querySelector('[data-orbit="sky"]'),
      lc: host.querySelector('[data-orbit="curve"]'), read: host.querySelector('[data-orbit="readout"]'),
      play: host.querySelector('[data-orbit="play"]'), year: host.querySelector('[data-orbit="year"]'),
      yearOut: host.querySelector('[data-orbit="year-out"]'), view: host.querySelector('[data-orbit="view"]'),
      pace: host.querySelectorAll('[data-orbit="pace"]')
    };
    el.year.min = y0; el.year.max = y1; el.year.step = 0.01;

    function view(p) {                              // world -> screen (right, up, towards the viewer)
      var q = [p[0], p[1], -p[2]];                  // z towards Earth
      if (S.earth) return q;
      var cy = Math.cos(S.yaw), sy = Math.sin(S.yaw), cp = Math.cos(S.pitch), sp = Math.sin(S.pitch);
      var x = q[0] * cy + q[2] * sy, z = -q[0] * sy + q[2] * cy;
      return [x, q[1] * cp - z * sp, q[1] * sp + z * cp];
    }
    function disc(ctx, x, y, r, fill, ring, alpha) {
      ctx.globalAlpha = alpha || 1;
      ctx.beginPath(); ctx.arc(x, y, r, 0, TAU); ctx.fillStyle = fill; ctx.fill();
      ctx.globalAlpha = 1;
      if (ring) { ctx.lineWidth = 1.5; ctx.strokeStyle = ring; ctx.stroke(); }
    }
    function label(ctx, text, x, y, align, colour, weight) {
      ctx.font = (weight || '500') + ' 12.5px system-ui, -apple-system, "Segoe UI", sans-serif';
      ctx.textAlign = align || 'left'; ctx.textBaseline = 'middle';
      ctx.lineWidth = 3; ctx.strokeStyle = C.bg2; ctx.lineJoin = 'round'; ctx.strokeText(text, x, y);
      ctx.fillStyle = colour || C.muted; ctx.fillText(text, x, y);
    }
    function scaled(p, s) { return [p[0] * s, p[1] * s, p[2] * s]; }
    function add(a, b) { return [a[0] + b[0], a[1] + b[1], a[2] + b[2]]; }

    // where the four stars are at time t, in AU from the balance point
    function bodies(t) {
      var out = place(O.AB, t);                     // pair B's centre relative to pair A's
      var cA = scaled(out, -mB / mAll), cB = scaled(out, mA / mAll);
      var rA = scaled(place(O.A, t), RSUN_AU), rB = scaled(place(O.B, t), RSUN_AU);
      return { cA: cA, cB: cB, rA: rA, rB: rB,
               stars: [add(cA, scaled(rA, -m[1] / mA)), add(cA, scaled(rA, m[0] / mA)),
                       add(cB, scaled(rB, -m[3] / mB)), add(cB, scaled(rB, m[2] / mB))] };
    }

    function drawWide() {
      var g = setup(el.wide, 300), ctx = g.ctx, cx = g.w / 2, cy = g.h / 2 + 6;
      var reach = O.AB.a * (1 + O.AB.e) * Math.max(mA, mB) / mAll + 0.3;
      var sc = Math.min(g.w, g.h * 1.1) / 2 / reach * 0.92;
      function px(p) { var v = view(p); return [cx + v[0] * sc, cy - v[1] * sc, v[2]]; }
      function ring(pts, off, colour, width, dash) {
        ctx.beginPath();
        pts.forEach(function (p, j) { var q = px(add(p, off)); if (j) ctx.lineTo(q[0], q[1]); else ctx.moveTo(q[0], q[1]); });
        ctx.setLineDash(dash || []); ctx.lineWidth = width; ctx.strokeStyle = colour; ctx.stroke(); ctx.setLineDash([]);
      }
      var b = bodies(S.t);
      ring(ellipse(O.AB, S.t, -mB / mAll), [0, 0, 0], C.s1, 1.2, [4, 4]);      // path of pair A's centre
      ring(ellipse(O.AB, S.t, mA / mAll), [0, 0, 0], C.s2, 1.2, [4, 4]);       // path of pair B's centre
      ring(ellipse(O.A, S.t, RSUN_AU), add(b.cA, scaled(b.rA, -m[1] / mA * 0)), C.faint, 1, []);
      ring(ellipse(O.B, S.t, RSUN_AU), add(b.cB, [0, 0, 0]), C.faint, 1, []);
      var c0 = px([0, 0, 0]);
      ctx.strokeStyle = C.faint; ctx.lineWidth = 1.2;
      ctx.beginPath(); ctx.moveTo(c0[0] - 4, c0[1]); ctx.lineTo(c0[0] + 4, c0[1]); ctx.moveTo(c0[0], c0[1] - 4); ctx.lineTo(c0[0], c0[1] + 4); ctx.stroke();
      var e3 = view([0, 0, -1]), gx = g.w - 40, gy = g.h - 62, ex = e3[0] * 30, ey = -e3[1] * 30, len = Math.sqrt(ex * ex + ey * ey);
      ctx.strokeStyle = C.accent; ctx.fillStyle = C.accent; ctx.lineWidth = 1.8;
      if (len < 7) { ctx.beginPath(); ctx.arc(gx, gy, 7, 0, TAU); ctx.stroke(); ctx.beginPath(); ctx.arc(gx, gy, 2.2, 0, TAU); ctx.fill(); }
      else {
        var ux = ex / len, uy = ey / len, bx = gx + ex / 2, by = gy + ey / 2;
        ctx.beginPath(); ctx.moveTo(gx - ex / 2, gy - ey / 2); ctx.lineTo(bx, by); ctx.stroke();
        ctx.beginPath(); ctx.moveTo(bx + ux * 7, by + uy * 7); ctx.lineTo(bx - uy * 4.5, by + ux * 4.5); ctx.lineTo(bx + uy * 4.5, by - ux * 4.5); ctx.closePath(); ctx.fill();
      }
      label(ctx, len < 7 ? 'you are looking from Earth' : 'to Earth', g.w - 12, g.h - 34, 'right', C.accent, '600');
      var cols = [C.s1, C.s1, C.s2, C.s2], al = [1, 0.62, 1, 0.62];
      b.stars.map(function (p, j) { return { p: px(p), j: j }; })
        .sort(function (u, v) { return u.p[2] - v.p[2]; })
        .forEach(function (s) { disc(ctx, s.p[0], s.p[1], Math.max(R[s.j] * RSUN_AU * sc * 4, 3.5), cols[s.j], C.bg2, al[s.j]); });
      var pa = px(b.cA), pb = px(b.cB), off = O.A.a * RSUN_AU * sc + 12;
      label(ctx, 'pair A (' + D.periods[0].toFixed(1) + ' days)', pa[0] + (pa[0] > cx ? -off : off), pa[1], pa[0] > cx ? 'right' : 'left', C.text, '600');
      label(ctx, 'pair B (' + D.periods[1].toFixed(1) + ' days)', pb[0] + (pb[0] > cx ? -off : off), pb[1], pb[0] > cx ? 'right' : 'left', C.text, '600');
      label(ctx, String(Math.floor(yearOf(S.t))), 12, 18, 'left', C.text, '700');
      label(ctx, S.earth ? 'As seen from Earth, drag to turn' : 'Angled view, drag to turn', g.w - 12, 18, 'right', C.faint);
      label(ctx, 'Orbits to scale; stars drawn ' + (g.w < 420 ? 'larger' : 'four times their size'), 12, g.h - 14, 'left', C.faint);
    }

    // each pair as Earth sees it, to scale: two panels side by side
    var ext = [O.A, O.B].map(function (o) { var r = 0; ellipse(o, o.t0, 1).forEach(function (p) { r = Math.max(r, Math.abs(p[0])); }); return r; });
    function drawSky() {
      var g = setup(el.sky, 170), ctx = g.ctx, gap = 14, pw = (g.w - gap - 16) / 2;
      [[O.A, 0, C.s1, 'Pair A'], [O.B, 2, C.s2, 'Pair B']].forEach(function (P, n) {
        var o = P[0], j = P[1], x0 = 8 + n * (pw + gap), k = (pw / 2 - 10) / (ext[n] + R[j + 1]), cx = x0 + pw / 2, cy = 30 + (g.h - 30) / 2;
        ctx.beginPath();
        ellipse(o, S.t, 1).forEach(function (p, i) { if (i) ctx.lineTo(cx + p[0] * k, cy - p[1] * k); else ctx.moveTo(cx + p[0] * k, cy - p[1] * k); });
        ctx.lineWidth = 1; ctx.strokeStyle = C.faint; ctx.stroke();
        var p = place(o, S.t), f = m[j + 1] / (m[j] + m[j + 1]);
        var s1 = function () { disc(ctx, cx - p[0] * f * k * 0, cy, R[j] * k, P[2]); };
        var s2 = function () { disc(ctx, cx + p[0] * k, cy - p[1] * k, R[j + 1] * k, P[2], null, 0.62); };
        if (p[2] < 0) { s1(); s2(); } else { s2(); s1(); }
        label(ctx, P[3] + (g.w < 560 ? ', to scale' : ' from Earth, to scale'), x0, 14, 'left', C.faint);
      });
    }

    // brightness over the last stretch of days, as Earth would see it
    function drawCurve() {
      var g = setup(el.lc, 190), ctx = g.ctx, padL = 46, padR = 10, padT = 30, padB = 26;
      var span = S.pace >= 20 ? 120 : S.pace >= 2 ? 40 : 10, n = Math.round(Math.min(g.w * 2, 1600));
      var pw = g.w - padL - padR, ph = g.h - padT - padB, top = 20;
      function X(t) { return padL + (t - (S.t - span)) / span * pw; }
      function Y(f) { return padT + (1.004 - f) / (top / 100 + 0.004) * ph; }
      ctx.strokeStyle = C.grid; ctx.lineWidth = 1;
      [0, 5, 10, 15, 20].forEach(function (v) {
        ctx.beginPath(); ctx.moveTo(padL, Y(1 - v / 100)); ctx.lineTo(padL + pw, Y(1 - v / 100)); ctx.stroke();
        if (v % 10 === 0) label(ctx, (100 - v) + '%', padL - 6, Y(1 - v / 100), 'right', C.faint);
      });
      var prev = null;
      for (var s = 0; s <= n; s++) {
        var t = S.t - span + span * s / n, l = lightAt(t), x = X(t), y = Y(l.f);
        if (prev) {
          ctx.beginPath(); ctx.moveTo(prev[0], prev[1]); ctx.lineTo(x, y);
          ctx.strokeStyle = l.a > 0 && l.b > 0 ? C.text : l.a > 0 ? C.s1 : l.b > 0 ? C.s2 : C.muted;
          ctx.lineWidth = l.a > 0 || l.b > 0 ? 2.2 : 1.6; ctx.stroke();
        }
        prev = [x, y];
      }
      disc(ctx, X(S.t), Y(lightAt(S.t).f), 4.5, C.text, C.bg2);
      label(ctx, (g.w < 560 ? 'All four stars, last ' : 'Brightness of all four stars together, the last ') + span + ' days', padL, 12, 'left', C.muted, '600');
      label(ctx, '−' + span + ' days', padL, g.h - 10, 'left', C.faint);
      label(ctx, 'now', padL + pw, g.h - 10, 'right', C.faint);
    }

    var lastRead = '', lastCheck = -1e9, nextA = null, nextB = null;
    function fmtDate(t) {
      var d = new Date((t + BTJD - 2440587.5) * 86400000);
      return d.toISOString().slice(0, 10);
    }
    function readout() {
      var y = yearOf(S.t), yr = Math.floor(y), l = lightAt(S.t);
      var when = y < D.measured_years[0] ? 'the model run backwards' : y > D.measured_years[1] + 1 ? 'the model’s forecast' : 'within the years with measured eclipses';
      if (Math.abs(S.t - lastCheck) > 0.5) { nextA = nextEclipse(O.A, 0, S.t); nextB = nextEclipse(O.B, 2, S.t); lastCheck = S.t; }
      var now = l.a > 0 && l.b > 0 ? 'Both pairs are eclipsing at the same moment: the light is ' + ((1 - l.f) * 100).toFixed(1) + '% down.'
        : l.a > 0 ? 'Pair A is eclipsing: the light is ' + ((1 - l.f) * 100).toFixed(1) + '% down.'
        : l.b > 0 ? 'Pair B is eclipsing: the light is ' + ((1 - l.f) * 100).toFixed(1) + '% down.'
        : 'No eclipse right now.';
      var txt = fmtDate(S.t) + ', ' + when + '. ' + now;
      if (S.pace <= 2 && nextA && nextB) txt += ' Next eclipses: pair A on ' + fmtDate(nextA.t) + ', pair B on ' + fmtDate(nextB.t) + '.';
      if (txt !== lastRead) { lastRead = txt; el.read.textContent = txt; }
      el.yearOut.textContent = yr;
      if (document.activeElement !== el.year || S.playing) el.year.value = y.toFixed(2);
    }

    function draw() { drawWide(); drawSky(); drawCurve(); readout(); }
    function tick(now) {
      if (!S.playing) return;
      var dt = Math.min((now - S.last) / 1000, 0.1); S.last = now;
      if (S.visible) {
        S.t += S.pace * dt;
        if (S.t >= timeOf(y1)) S.t = timeOf(y0);
        draw();
      }
      requestAnimationFrame(tick);
    }
    function setPlaying(on) {
      S.playing = on; el.play.textContent = on ? 'Pause' : 'Play'; el.play.setAttribute('aria-pressed', on ? 'true' : 'false');
      if (on) { S.last = performance.now(); requestAnimationFrame(tick); }
    }

    el.play.addEventListener('click', function () { setPlaying(!S.playing); });
    el.year.addEventListener('input', function () { S.t = timeOf(+el.year.value); if (!S.playing) draw(); });
    Array.prototype.forEach.call(el.pace, function (r) {
      r.addEventListener('change', function () { if (r.checked) { S.pace = +r.value; if (!S.playing) draw(); } });
      if (r.checked) S.pace = +r.value;
    });
    el.view.addEventListener('click', function () {
      S.earth = !S.earth; el.view.textContent = S.earth ? 'Angled view' : 'View from Earth'; if (!S.playing) draw();
    });
    el.wide.addEventListener('pointerdown', function (e) { S.drag = { x: e.clientX, y: e.clientY }; el.wide.setPointerCapture(e.pointerId); });
    el.wide.addEventListener('pointermove', function (e) {
      if (!S.drag) return;
      if (S.earth) { S.earth = false; el.view.textContent = 'View from Earth'; S.yaw = 0; S.pitch = 0; }
      S.yaw += (e.clientX - S.drag.x) * 0.01;
      S.pitch = Math.max(-1.57, Math.min(1.57, S.pitch + (e.clientY - S.drag.y) * 0.01));
      S.drag = { x: e.clientX, y: e.clientY };
      if (!S.playing) draw();
    });
    ['pointerup', 'pointercancel'].forEach(function (n) { el.wide.addEventListener(n, function () { S.drag = null; }); });
    el.wide.addEventListener('keydown', function (e) {
      var k = { ArrowLeft: [-0.1, 0], ArrowRight: [0.1, 0], ArrowUp: [0, -0.1], ArrowDown: [0, 0.1] }[e.key];
      if (!k) return;
      e.preventDefault(); S.earth = false; el.view.textContent = 'View from Earth';
      S.yaw += k[0]; S.pitch = Math.max(-1.57, Math.min(1.57, S.pitch + k[1])); if (!S.playing) draw();
    });

    if ('IntersectionObserver' in window) {
      new IntersectionObserver(function (en) { S.visible = en[0].isIntersecting; }).observe(host);
    }
    var again;
    window.addEventListener('resize', function () { clearTimeout(again); again = setTimeout(function () { if (!S.playing) draw(); }, 120); });
    new MutationObserver(function () { readColors(); if (!S.playing) draw(); }).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
    window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', function () { readColors(); if (!S.playing) draw(); });

    readColors();
    host.hidden = false;
    draw();
    host._quad = { state: S, lightAt: lightAt, timeOf: timeOf, draw: draw };   // for tests and screenshots
    if (!REDUCED) setPlaying(true);
  }

  fetch(host.dataset.src).then(function (r) { return r.json(); }).then(start).catch(function () { host.hidden = true; });
})();
