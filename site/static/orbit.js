/* Orbit player for a three-star case page (cases/TTC-NNNN/orbit-sim.json).
   Plain canvas, no libraries. The data file lists, every half year, the fitted
   shape and orientation of two orbits: the eclipsing pair (star 2 around star 1)
   and the outer orbit (third star around the pair's centre of mass). This script
   only places the stars on those ellipses and computes what an observer on the
   +z axis (Earth) would see; it does no gravity of its own. */
(function () {
  'use strict';
  var host = document.getElementById('orbit-sim');
  if (!host) return;
  var REDUCED = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var TAU = 2 * Math.PI, RSUN_AU = 1 / 215.032, HOUR = 1 / 24;
  var PAIR_ZOOM = 6;              // the pair's orbit is drawn this many times larger in the wide view
  var PAIR_PACE = 2;              // days of pair motion shown per second
  var FAST = 365.25;              // calendar days per second in fast-forward
  var FAST_PAIR = 2;              // pair orbits per second in fast-forward (the true rate, about 365/P a second, is a blur)
  var WIN = 4;                    // hours either side of mid-eclipse in the brightness panel (wider for long eclipses, below)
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
  // Position on an orbit; x, y are on the sky, z points at Earth.
  function place(o, M) {
    var E = kepler(M, o.e);
    var xo = o.a * (Math.cos(E) - o.e), yo = o.a * Math.sqrt(1 - o.e * o.e) * Math.sin(E);
    var cw = Math.cos(o.w), sw = Math.sin(o.w), ci = Math.cos(o.i), si = Math.sin(o.i), cO = Math.cos(o.O), sO = Math.sin(o.O);
    var x1 = cw * xo - sw * yo, y1 = sw * xo + cw * yo;
    return [cO * x1 - sO * y1 * ci, sO * x1 + cO * y1 * ci, y1 * si];
  }
  function meanFromTrue(nu, e) {
    var E = 2 * Math.atan2(Math.sqrt(1 - e) * Math.sin(nu / 2), Math.sqrt(1 + e) * Math.cos(nu / 2));
    return E - e * Math.sin(E);
  }

  function start(D) {
    var rows = D.rows, t0 = rows[0][0], step = rows[1][0] - rows[0][0], tEnd = rows[rows.length - 1][0];
    var y0 = D.years[0], y1 = D.years[D.years.length - 1];
    var m = D.masses, m12 = m[0] + m[1], mAll = m12 + m[2];
    var R1 = D.radii[0], R2 = D.radii[1], L = D.light, U1 = D.limb[0], U2 = D.limb[1];
    var mid = rows[Math.floor(rows.length / 2)];   // a long eclipse (TIC 167304040's last about 10 hours) gets a wider window
    WIN = Math.max(4, Math.ceil(1.3 * (R1 + R2) / mid[1] * mid[7] / TAU / HOUR));
    var names = D.names || ['larger star of the pair', 'smaller star of the pair', 'third star'];
    var measured = D.measured_years || [y0, y0];
    function yearOf(t) { return y0 + (t - t0) / step * (D.years[1] - D.years[0]); }
    function timeOf(y) { return t0 + (y - y0) / (D.years[1] - D.years[0]) * step; }

    // Orbit shapes at calendar time t, blended between the two nearest half-year rows.
    function orbitsAt(t) {
      var f = Math.min(Math.max((t - t0) / step, 0), rows.length - 1.000001);
      var k = Math.floor(f), u = f - k, A = rows[k], B = rows[k + 1];
      function lin(j) { return A[j] + u * (B[j] - A[j]); }
      function ang(j) { return A[j] + u * wrap(B[j] - A[j]); }
      function mean(jM, jP) {
        var Ma = A[jM] + TAU * (t - A[0]) / A[jP], Mb = B[jM] + TAU * (t - B[0]) / B[jP];
        return Ma + u * wrap(Mb - Ma);
      }
      return {
        pair: { a: lin(1), e: lin(2), i: lin(3), O: ang(4), w: ang(5), P: lin(7), M: mean(6, 7) },
        outer: { a: lin(8), e: lin(9), i: lin(10), O: ang(11), w: ang(12), P: lin(14), M: mean(13, 14) }
      };
    }

    // ---- what Earth sees: two limb-darkened discs ----
    var NRING = 64;
    function blocked(d, rBack, rFront) {            // share of the back star's light hidden
      if (d >= rBack + rFront) return 0;
      // equal-area rings of the back star; on each, the arc that lies under the front star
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
    function brightness(p) {                        // p = star 2 relative to star 1, solar radii
      var d = Math.sqrt(p[0] * p[0] + p[1] * p[1]);
      if (d >= R1 + R2) return 1;
      return p[2] > 0 ? 1 - L[0] * blocked(d, R1, R2) : 1 - L[1] * blocked(d, R2, R1);
    }
    // The two moments per orbit when the stars line up, and the brightness around each.
    var N_LC = 81;
    function eclipses(pair) {
      return [1, -1].map(function (front) {         // +1: star 2 in front (deep); -1: star 2 behind (shallow)
        var Mc = meanFromTrue(front * Math.PI / 2 - pair.w, pair.e), best = 1, pts = [], at = null;
        for (var s = 0; s < N_LC; s++) {
          var h = -WIN + 2 * WIN * s / (N_LC - 1);
          var p = place(pair, Mc + TAU * h * HOUR / pair.P), fl = brightness(p);
          pts.push(fl);
          if (fl < best) best = fl;
          if (s === (N_LC - 1) / 2) at = p;
        }
        return { M: Mc, flux: pts, depth: 1 - best, at: at };
      });
    }

    // ---- state ----
    var S = { t: timeOf(Math.min(Math.max(+host.dataset.start || 2000, y0), y1)), Mpair: 0, playing: false, fast: true,
              yaw: -1.2, pitch: 1.146, earth: true, last: 0, visible: true, ecl: null, eclT: null, drag: null };
    var el = {
      wide: host.querySelector('[data-orbit="wide"]'), sky: host.querySelector('[data-orbit="sky"]'),
      lc: host.querySelector('[data-orbit="curve"]'), read: host.querySelector('[data-orbit="readout"]'),
      play: host.querySelector('[data-orbit="play"]'), year: host.querySelector('[data-orbit="year"]'),
      yearOut: host.querySelector('[data-orbit="year-out"]'), view: host.querySelector('[data-orbit="view"]'),
      pace: host.querySelectorAll('[data-orbit="pace"]')
    };
    el.year.min = y0; el.year.max = y1; el.year.step = 0.05;
    if (D.pair_only) { S.earth = false; el.view.textContent = 'View from Earth'; }   // edge-on from Earth is a line

    // sky extent of the pair's orbit over the whole span, so the close-up never rescales
    var ext = { x0: 0, x1: 0, y: 0 };
    rows.forEach(function (r, k) {
      if (k % 4) return;
      var o = { a: r[1], e: r[2], i: r[3], O: r[4], w: r[5] };
      for (var j = 0; j < 72; j++) {
        var p = place(o, TAU * j / 72);
        ext.x0 = Math.min(ext.x0, p[0]); ext.x1 = Math.max(ext.x1, p[0]); ext.y = Math.max(ext.y, Math.abs(p[1]));
      }
    });

    function view(p) {                              // world -> screen axes (right, up, towards viewer)
      if (S.earth) return p;
      var cy = Math.cos(S.yaw), sy = Math.sin(S.yaw), cp = Math.cos(S.pitch), sp = Math.sin(S.pitch);
      var x = p[0] * cy + p[2] * sy, z = -p[0] * sy + p[2] * cy;
      return [x, p[1] * cp - z * sp, p[1] * sp + z * cp];
    }
    function disc(ctx, x, y, r, fill, ring) {
      ctx.beginPath(); ctx.arc(x, y, r, 0, TAU); ctx.fillStyle = fill; ctx.fill();
      if (ring) { ctx.lineWidth = 1.5; ctx.strokeStyle = ring; ctx.stroke(); }
    }
    function label(ctx, text, x, y, align, colour, weight) {
      ctx.font = (weight || '500') + ' 12.5px system-ui, -apple-system, "Segoe UI", sans-serif';
      ctx.textAlign = align || 'left'; ctx.textBaseline = 'middle';
      ctx.lineWidth = 3; ctx.strokeStyle = C.bg2; ctx.lineJoin = 'round'; ctx.strokeText(text, x, y);
      ctx.fillStyle = colour || C.muted; ctx.fillText(text, x, y);
    }

    function drawWide(o) {
      if (D.pair_only) return drawPair(o);
      var g = setup(el.wide, 300), ctx = g.ctx, cx = g.w / 2, cy = g.h / 2;
      var reach = o.outer.a * (1 + o.outer.e) * m12 / mAll + 0.3;
      var sc = Math.min(g.w, g.h * 1.1) / 2 / reach * 0.95;
      function px(p) { var v = view(p); return [cx + v[0] * sc, cy - v[1] * sc, v[2]]; }
      function ring(fn, colour, width, dash) {
        ctx.beginPath();
        for (var j = 0; j <= 96; j++) { var q = px(fn(TAU * j / 96)); if (j) ctx.lineTo(q[0], q[1]); else ctx.moveTo(q[0], q[1]); }
        ctx.setLineDash(dash || []); ctx.lineWidth = width; ctx.strokeStyle = colour; ctx.stroke(); ctx.setLineDash([]);
      }
      var f3 = m12 / mAll, fp = -m[2] / mAll;        // third star and pair, either side of the balance point
      function scaled(p, s) { return [p[0] * s, p[1] * s, p[2] * s]; }
      var out = place(o.outer, o.outer.M), pairC = scaled(out, fp), third = scaled(out, f3);
      var rel = scaled(place(o.pair, S.Mpair), RSUN_AU * PAIR_ZOOM);
      var s1 = [pairC[0] - rel[0] * m[1] / m12, pairC[1] - rel[1] * m[1] / m12, pairC[2] - rel[2] * m[1] / m12];
      var s2 = [pairC[0] + rel[0] * m[0] / m12, pairC[1] + rel[1] * m[0] / m12, pairC[2] + rel[2] * m[0] / m12];

      ring(function (M) { return scaled(place(o.outer, M), f3); }, C.star, 1.5);
      ring(function (M) { return scaled(place(o.outer, M), fp); }, C.faint, 1.2, [4, 4]);
      ring(function (M) { var r = scaled(place(o.pair, M), RSUN_AU * PAIR_ZOOM * m[0] / m12); return [pairC[0] + r[0], pairC[1] + r[1], pairC[2] + r[2]]; }, C.s2, 1.2);
      ring(function (M) { var r = scaled(place(o.pair, M), -RSUN_AU * PAIR_ZOOM * m[1] / m12); return [pairC[0] + r[0], pairC[1] + r[1], pairC[2] + r[2]]; }, C.s1, 1.2);

      // balance point and the direction of Earth
      var c0 = px([0, 0, 0]);
      ctx.strokeStyle = C.faint; ctx.lineWidth = 1.2;
      ctx.beginPath(); ctx.moveTo(c0[0] - 4, c0[1]); ctx.lineTo(c0[0] + 4, c0[1]); ctx.moveTo(c0[0], c0[1] - 4); ctx.lineTo(c0[0], c0[1] + 4); ctx.stroke();
      // which way Earth lies, as a small arrow in the corner
      var gx = g.w - 40, gy = g.h - 62, e3 = view([0, 0, 1]), ex = e3[0] * 30, ey = -e3[1] * 30, len = Math.sqrt(ex * ex + ey * ey);
      ctx.strokeStyle = C.accent; ctx.fillStyle = C.accent; ctx.lineWidth = 1.8;
      if (len < 7) {
        ctx.beginPath(); ctx.arc(gx, gy, 7, 0, TAU); ctx.stroke();
        if (e3[2] > 0) { ctx.beginPath(); ctx.arc(gx, gy, 2.2, 0, TAU); ctx.fill(); }
        else { ctx.beginPath(); ctx.moveTo(gx - 5, gy - 5); ctx.lineTo(gx + 5, gy + 5); ctx.moveTo(gx + 5, gy - 5); ctx.lineTo(gx - 5, gy + 5); ctx.stroke(); }
      } else {
        var ux = ex / len, uy = ey / len, ax = gx - ex / 2, ay = gy - ey / 2, bx = gx + ex / 2, by = gy + ey / 2;
        ctx.beginPath(); ctx.moveTo(ax, ay); ctx.lineTo(bx, by); ctx.stroke();
        ctx.beginPath(); ctx.moveTo(bx + ux * 7, by + uy * 7); ctx.lineTo(bx - uy * 4.5, by + ux * 4.5); ctx.lineTo(bx + uy * 4.5, by - ux * 4.5); ctx.closePath(); ctx.fill();
      }
      label(ctx, len < 7 ? (e3[2] > 0 ? 'you are looking from Earth' : 'Earth is straight ahead') : 'to Earth', g.w - 12, g.h - 34, 'right', C.accent, '600');
      var bodies = [
        { p: px(third), r: 9, c: C.star, name: names[2] },
        { p: px(s1), r: 6, c: C.s1 }, { p: px(s2), r: 4.5, c: C.s2 }
      ].sort(function (a, b) { return a.p[2] - b.p[2]; });
      bodies.forEach(function (b) { disc(ctx, b.p[0], b.p[1], b.r, b.c, C.bg2); });
      var t3 = px(third), pc = px(pairC);
      label(ctx, names[2], t3[0], t3[1] - 19, 'center', C.text, '600');
      label(ctx, 'the eclipsing pair', pc[0], pc[1] + (pc[1] > t3[1] ? 1 : -1) * (PAIR_ZOOM * 0.09 * sc + 14), 'center', C.text, '600');
      label(ctx, String(Math.floor(yearOf(S.t))), 12, 18, 'left', C.text, '700');
      label(ctx, S.earth ? 'As seen from Earth, drag to turn' : 'Angled view, drag to turn', g.w - 12, 18, 'right', C.faint);
      label(ctx, 'Pair’s orbit drawn ' + PAIR_ZOOM + '× larger' + (g.w < 420 ? '' : '; stars not to scale'), 12, g.h - 14, 'left', C.faint);
    }

    // A pair with no third star drawn (pair_only): the two stars round their balance point, orbit to scale.
    function drawPair(o) {
      var g = setup(el.wide, 300), ctx = g.ctx, cx = g.w / 2, cy = g.h / 2;
      var reach = o.pair.a * (1 + o.pair.e) * 1.08;
      var sc = Math.min(g.w, g.h * 1.1) / 2 / reach * 0.95;
      function px(p) { var v = view(p); return [cx + v[0] * sc, cy - v[1] * sc, v[2]]; }
      function scaled(p, s) { return [p[0] * s, p[1] * s, p[2] * s]; }
      function ring(f, colour) {
        ctx.beginPath();
        for (var j = 0; j <= 120; j++) { var q = px(scaled(place(o.pair, TAU * j / 120), f)); if (j) ctx.lineTo(q[0], q[1]); else ctx.moveTo(q[0], q[1]); }
        ctx.lineWidth = 1.2; ctx.strokeStyle = colour; ctx.stroke();
      }
      ring(m[0] / m12, C.s2); ring(-m[1] / m12, C.s1);
      var rel = place(o.pair, S.Mpair), s1 = scaled(rel, -m[1] / m12), s2 = scaled(rel, m[0] / m12);
      var c0 = px([0, 0, 0]);
      ctx.strokeStyle = C.faint; ctx.lineWidth = 1.2;
      ctx.beginPath(); ctx.moveTo(c0[0] - 4, c0[1]); ctx.lineTo(c0[0] + 4, c0[1]); ctx.moveTo(c0[0], c0[1] - 4); ctx.lineTo(c0[0], c0[1] + 4); ctx.stroke();
      var bodies = [{ p: px(s1), r: Math.max(R1 * sc, 3), c: C.s1 }, { p: px(s2), r: Math.max(R2 * sc, 2.5), c: C.s2 }]
        .sort(function (a, b) { return a.p[2] - b.p[2]; });
      bodies.forEach(function (b) { disc(ctx, b.p[0], b.p[1], b.r, b.c, C.bg2); });
      var e3 = view([0, 0, 1]);
      label(ctx, S.earth ? 'you are looking from Earth' : 'to Earth', g.w - 12, g.h - 34, 'right', C.accent, '600');
      var gx = g.w - 40, gy = g.h - 62, ex = e3[0] * 30, ey = -e3[1] * 30, len = Math.sqrt(ex * ex + ey * ey);
      ctx.strokeStyle = C.accent; ctx.fillStyle = C.accent; ctx.lineWidth = 1.8;
      if (len < 7) { ctx.beginPath(); ctx.arc(gx, gy, 7, 0, TAU); ctx.stroke(); ctx.beginPath(); ctx.arc(gx, gy, 2.2, 0, TAU); ctx.fill(); }
      else { ctx.beginPath(); ctx.moveTo(gx - ex / 2, gy - ey / 2); ctx.lineTo(gx + ex / 2, gy + ey / 2); ctx.stroke(); }
      label(ctx, S.earth ? 'As seen from Earth, drag to turn' : 'Angled view, drag to turn', g.w - 12, 18, 'right', C.faint);
      label(ctx, 'The pair, to scale', 12, 18, 'left', C.text, '700');
    }

    function drawSky(o, ecl) {
      var g = setup(el.sky, 210), ctx = g.ctx, pad = 14, band = 46;
      var p = place(o.pair, S.Mpair);
      // A close pair of big stars (HD 34001) is already easy to see to scale: one panel, no magnified strip.
      var fitW = (g.w - 2 * pad) / (ext.x1 - ext.x0 + 2 * R1), fitH = (g.h - 34) / (2 * ext.y + 2 * R1);
      if (R2 * Math.min(fitW, fitH) >= 6) {
        var k1 = Math.min(fitW, fitH), ox = g.w / 2 - (ext.x0 + ext.x1) / 2 * k1, oy = 22 + (g.h - 22) / 2;
        ctx.beginPath();
        for (var j = 0; j <= 240; j++) { var q = place(o.pair, TAU * j / 240); if (j) ctx.lineTo(ox + q[0] * k1, oy - q[1] * k1); else ctx.moveTo(ox + q[0] * k1, oy - q[1] * k1); }
        ctx.lineWidth = 1; ctx.strokeStyle = C.faint; ctx.stroke();
        ecl.forEach(function (e) {
          ctx.beginPath(); ctx.arc(ox + e.at[0] * k1, oy - e.at[1] * k1, R2 * k1, 0, TAU);
          ctx.setLineDash([3, 3]); ctx.lineWidth = 1.3; ctx.strokeStyle = C.text; ctx.stroke(); ctx.setLineDash([]);
        });
        var a1 = function () { disc(ctx, ox, oy, R1 * k1, C.s1); }, a2 = function () { disc(ctx, ox + p[0] * k1, oy - p[1] * k1, R2 * k1, C.s2); };
        if (p[2] > 0) { a1(); a2(); } else { a2(); a1(); }
        label(ctx, 'The pair from Earth, to scale', 12, 14, 'left', C.faint);
        ctx.strokeStyle = C.faint; ctx.lineWidth = 1.5; ctx.beginPath(); ctx.moveTo(g.w - pad - 2 * k1, g.h - 10); ctx.lineTo(g.w - pad, g.h - 10); ctx.stroke();
        label(ctx, 'one Sun-width', g.w - pad, g.h - 22, 'right', C.faint);
        return;
      }
      // top band: the whole orbit of the small star around the larger one, to scale
      var sc = (g.w - 2 * pad) / (ext.x1 - ext.x0 + 2 * R2 + 2);
      var cx = pad + (-ext.x0 + R2 + 1) * sc, cy = 22 + band / 2;
      // bottom band: the same view magnified around the larger star
      var top2 = 22 + band + 26, h2 = g.h - top2 - 8, zs = h2 / 5.6, zx = g.w / 2, zy = top2 + h2 / 2, half = (g.w - 2 * pad) / 2 / zs;
      function scene(ox, oy, k, minR) {
        ctx.beginPath();
        for (var j = 0; j <= 240; j++) { var q = place(o.pair, TAU * j / 240); if (j) ctx.lineTo(ox + q[0] * k, oy - q[1] * k); else ctx.moveTo(ox + q[0] * k, oy - q[1] * k); }
        ctx.lineWidth = 1; ctx.strokeStyle = C.faint; ctx.stroke();
        function star1() { disc(ctx, ox, oy, Math.max(R1 * k, minR), C.s1); }
        function star2() { disc(ctx, ox + p[0] * k, oy - p[1] * k, Math.max(R2 * k, minR * 0.75), C.s2); }
        if (p[2] > 0) { star1(); star2(); } else { star2(); star1(); }
      }
      scene(cx, cy, sc, 2.5);
      ctx.strokeStyle = C.accent; ctx.lineWidth = 1.2; var bx0 = Math.max(cx - half * sc, 4), bx1 = Math.min(cx + half * sc, g.w - 4); ctx.strokeRect(bx0, cy - 2.8 * sc - 2, bx1 - bx0, 5.6 * sc + 4);
      ctx.save();
      ctx.beginPath(); ctx.rect(pad, top2, g.w - 2 * pad, h2); ctx.clip();
      scene(zx, zy, zs, 0);
      ecl.forEach(function (e) {                    // where the small star sits at each line-up
        ctx.beginPath(); ctx.arc(zx + e.at[0] * zs, zy - e.at[1] * zs, R2 * zs, 0, TAU);
        ctx.setLineDash([3, 3]); ctx.lineWidth = 1.3; ctx.strokeStyle = C.text; ctx.stroke(); ctx.setLineDash([]);
      });
      ctx.restore();
      ctx.strokeStyle = C.accent; ctx.lineWidth = 1.2; ctx.strokeRect(pad, top2, g.w - 2 * pad, h2);
      label(ctx, 'The pair from Earth, to scale', 12, 14, 'left', C.faint);
      label(ctx, 'Magnified around the larger star', 12, top2 - 12, 'left', C.faint);
      ctx.strokeStyle = C.faint; ctx.lineWidth = 1.5; ctx.beginPath(); ctx.moveTo(g.w - pad - 8 - zs, top2 + h2 - 10); ctx.lineTo(g.w - pad - 8, top2 + h2 - 10); ctx.stroke();
      label(ctx, 'half a Sun-width', g.w - pad - 8, top2 + h2 - 22, 'right', C.faint);
    }

    // brightness panel shows 100% down to 100 - TOP %: 10%, or deeper in 5% steps for a pair whose eclipses
    // go deeper at any time in the span (TIC 167304040's are about 19%)
    var TOP = 10;
    for (var kr = 0; kr < rows.length; kr += 20) {
      eclipses(orbitsAt(rows[kr][0]).pair).forEach(function (e) { TOP = Math.max(TOP, Math.ceil(e.depth * 100 / 5 + 0.1) * 5); });
    }
    function drawCurve(o, ecl) {
      var g = setup(el.lc, 200), ctx = g.ctx, gap = 18, padL = 42, padT = 46, padB = 30;
      var pw = (g.w - padL - gap - 8) / 2, ph = g.h - padT - padB;
      // name each eclipse by its measured depth: near-twin pairs have two almost equal eclipses, and in some
      // pairs the eclipse with the small star behind is the deeper one
      var d0 = ecl[0].depth, d1 = ecl[1].depth, twin = Math.abs(d0 - d1) < 0.15 * Math.max(d0, d1);
      var titles = twin ? ['One eclipse: small star in front', 'Other eclipse: small star behind']
        : d0 >= d1 ? ['Deep eclipse: small star in front', 'Shallow eclipse: small star behind']
        : ['Shallow eclipse: small star in front', 'Deep eclipse: small star behind'];
      ecl.forEach(function (e, n) {
        var x0 = padL + n * (pw + gap);
        function X(h) { return x0 + (h + WIN) / (2 * WIN) * pw; }
        function Y(fl) { return padT + (1.005 - fl) / (TOP / 100 + 0.005) * ph; }
        ctx.strokeStyle = C.grid; ctx.lineWidth = 1;
        [0, 1, 2, 3, 4].forEach(function (k) {
          var v = 1 - k * TOP / 400;
          ctx.beginPath(); ctx.moveTo(x0, Y(v)); ctx.lineTo(x0 + pw, Y(v)); ctx.stroke();
          if (!n && k % 2 === 0) label(ctx, +(v * 100).toFixed(1) + '%', x0 - 6, Y(v), 'right', C.faint);
        });
        [-WIN, 0, WIN].forEach(function (h) { label(ctx, (h > 0 ? '+' : '') + h + ' h', X(h), g.h - 14, h < 0 ? 'left' : h > 0 ? 'right' : 'center', C.faint); });
        ctx.beginPath();
        e.flux.forEach(function (fl, s) { var x = X(-WIN + 2 * WIN * s / (N_LC - 1)); if (s) ctx.lineTo(x, Y(fl)); else ctx.moveTo(x, Y(fl)); });
        ctx.lineWidth = 2.2; ctx.strokeStyle = n ? C.s1 : C.s2; ctx.lineJoin = 'round'; ctx.stroke();
        var hNow = wrap(S.Mpair - e.M) / TAU * o.pair.P / HOUR;
        if (Math.abs(hNow) <= WIN) disc(ctx, X(hNow), Y(brightness(place(o.pair, S.Mpair))), 4.5, C.text, C.bg2);
        label(ctx, g.w < 560 ? titles[n].split(':')[0] : titles[n], x0, 13, 'left', C.muted, '600');
        label(ctx, e.depth < 0.0005 ? 'none' : (e.depth * 100).toFixed(e.depth < 0.01 ? 2 : 1) + '% dimmer', x0, 30, 'left', C.text, '600');
      });
    }

    var lastRead = '';
    function readout(o, ecl) {
      var y = yearOf(S.t), yr = Math.floor(y);
      var when = y < measured[0] ? 'the model run backwards' : y > measured[1] + 1 ? 'the model’s forecast' : 'years TESS has measured';
      var tilt = (o.pair.i * 180 / Math.PI), off = Math.abs(90 - tilt).toFixed(1);
      function pc(d) { return (d * 100).toFixed(d < 0.01 ? 2 : 1) + '%'; }
      var d = ecl[0].depth, s = ecl[1].depth, txt;
      if (d < 0.0005 && s < 0.0005) txt = 'No eclipses from Earth: the two stars pass above and below each other.';
      else if (s < 0.0005) {
        var at = ecl[1].at, hidden = Math.sqrt(at[0] * at[0] + at[1] * at[1]) < R1 + R2;   // the stars do overlap there
        txt = 'One eclipse per orbit dims the light by ' + pc(d) + (hidden
          ? '; at the other the small star goes behind, but it gives too little light for that to show.'
          : '; the other line-up still misses.');
      }
      else if (Math.abs(d - s) < 0.15 * Math.max(d, s)) txt = 'Each orbit has two eclipses of almost the same depth (' + pc(d) + ' and ' + pc(s) + ' dimmer).';
      else if (s > d) txt = 'Each orbit has a deep eclipse (' + pc(s) + ' dimmer, small star behind) and a shallow one (' + pc(d) + ').';
      else txt = 'Each orbit has a deep eclipse (' + pc(d) + ' dimmer) and a shallow one (' + pc(s) + ').';
      txt = yr + ', ' + when + '. ' + txt + ' The pair’s orbit is ' + off + '° away from exactly edge-on.';
      if (txt !== lastRead) { lastRead = txt; el.read.textContent = txt; }
      el.yearOut.textContent = yr;
      if (document.activeElement !== el.year || S.playing) el.year.value = y.toFixed(2);
    }

    function draw() {
      var o = orbitsAt(S.t);
      if (!S.fast) S.Mpair = o.pair.M;
      if (S.eclT === null || Math.abs(S.t - S.eclT) > 12) { S.ecl = eclipses(o.pair); S.eclT = S.t; }
      else S.ecl.forEach(function (e, n) { e.M = meanFromTrue((n ? -1 : 1) * Math.PI / 2 - o.pair.w, o.pair.e); });
      drawWide(o); drawSky(o, S.ecl); drawCurve(o, S.ecl); readout(o, S.ecl);
    }
    function tick(now) {
      if (!S.playing) return;
      var dt = Math.min((now - S.last) / 1000, 0.1); S.last = now;
      if (S.visible) {
        var o = orbitsAt(S.t);
        S.Mpair += S.fast ? TAU * FAST_PAIR * dt : TAU * PAIR_PACE * dt / o.pair.P;   // the speed setting drives every panel
        S.t += (S.fast ? FAST : PAIR_PACE) * dt;
        if (S.t >= tEnd) { S.t = t0; S.eclT = null; }
        draw();
      }
      requestAnimationFrame(tick);
    }
    function setPlaying(on) {
      S.playing = on; el.play.textContent = on ? 'Pause' : 'Play'; el.play.setAttribute('aria-pressed', on ? 'true' : 'false');
      if (on) { S.last = performance.now(); requestAnimationFrame(tick); }
    }

    el.play.addEventListener('click', function () { setPlaying(!S.playing); });
    el.year.addEventListener('input', function () { S.t = timeOf(+el.year.value); S.eclT = null; if (!S.playing) draw(); });
    Array.prototype.forEach.call(el.pace, function (r) {
      r.addEventListener('change', function () { if (r.checked) { S.fast = r.value === 'fast'; if (!S.playing) draw(); } });
      if (r.checked) S.fast = r.value === 'fast';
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
    host._orbit = { state: S, eclipsesAt: function (y) { return eclipses(orbitsAt(timeOf(y)).pair); } };   // for tests
    if (!REDUCED) setPlaying(true);
  }

  if (window.ORBIT_SIM) start(window.ORBIT_SIM);
  else fetch(host.dataset.src).then(function (r) { return r.json(); }).then(start).catch(function () { host.hidden = true; });
})();
