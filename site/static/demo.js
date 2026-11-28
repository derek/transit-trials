/* Interactive demos for the "How transits work" page and the home-page hero.
   Eight labs: dip, fold, null run, blend, pixels, odd/even, single dip, eclipse timing.
   Plain canvas, no libraries. Physics: a dark disk crossing a limb-darkened
   star, integrated numerically; durations assume a 10-day orbit around a
   main-sequence star (mass in solar units roughly equal to radius). */
(function () {
  'use strict';
  var REDUCED = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  // Run tick(ms since last frame) on every frame, but only while el is on screen: an animation
  // scrolled out of view stops asking for frames, so it costs no CPU or battery, and picks up
  // where it left off when it scrolls back. Browsers without IntersectionObserver just keep running.
  function animate(el, tick) {
    var on = !('IntersectionObserver' in window), id = 0, last = 0;
    function frame(ts) { var dt = last ? Math.min(ts - last, 100) : 0; last = ts; tick(dt); id = requestAnimationFrame(frame); }
    function run(v) {
      if (v === on && (id || !v)) return;
      on = v;
      if (v) { last = 0; id = requestAnimationFrame(frame); } else { cancelAnimationFrame(id); id = 0; }
    }
    if (on) run(true);
    else new IntersectionObserver(function (en) { run(en[en.length - 1].isIntersecting); }).observe(el);
  }
  var EARTH = 0.009168;           // Earth radius in solar radii
  var C = {};

  // Colours come from the stylesheet's custom properties. If the script runs before the
  // stylesheet has applied (slow network, a page restored from the back/forward cache), they
  // read as empty strings and the canvas silently falls back to black lines on black.
  // So: report whether they were found, and read them again until they are.
  function readColors() {
    var cs = getComputedStyle(document.documentElement);
    ['bg', 'bg2', 'card', 'line', 'text', 'muted', 'faint', 'accent', 'star', 's1', 's2', 'grid', 'bad', 'good', 'warn'].forEach(function (k) {
      C[k] = cs.getPropertyValue('--' + k).trim();
    });
    return !!(C.text && C.bg);
  }

  var redraws = [];
  function setup(canvas) {
    if (!canvas.dataset.aw) { canvas.dataset.aw = canvas.getAttribute('width'); canvas.dataset.ah = canvas.getAttribute('height'); }
    var aw = +canvas.dataset.aw, ah = +canvas.dataset.ah;
    var w = Math.round(canvas.clientWidth || aw);
    var h = Math.max(Math.round(w * ah / aw), Math.min(ah, 220));   // keep text readable on phones
    var dpr = Math.min(window.devicePixelRatio || 1, 2);
    if (canvas._w !== w || canvas._h !== h) {
      canvas._w = w; canvas._h = h; canvas.width = w * dpr; canvas.height = h * dpr; canvas.style.height = h + 'px';
    }
    var ctx = canvas.getContext('2d');
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    return { ctx: ctx, w: w, h: h };
  }

  function rng(seed) {
    var a = seed >>> 0;
    return function () {
      a |= 0; a = a + 0x6D2B79F5 | 0;
      var t = Math.imul(a ^ a >>> 15, 1 | a);
      t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
      return ((t ^ t >>> 14) >>> 0) / 4294967296;
    };
  }
  function gauss(r) { return Math.sqrt(-2 * Math.log(r() + 1e-12)) * Math.cos(6.283185 * r()); }

  // ---- transit model ----
  var U1 = 0.4, U2 = 0.26;
  function intensity(r2, ld) {
    if (r2 >= 1) return 0;
    if (!ld) return 1;
    var mu = Math.sqrt(1 - r2);
    return 1 - U1 * (1 - mu) - U2 * (1 - mu) * (1 - mu);
  }
  function flux(x, b, k, ld) {
    var d = Math.sqrt(x * x + b * b);
    if (d >= 1 + k) return 1;
    var total = ld ? Math.PI * (1 - U1 / 3 - U2 / 6) : Math.PI;
    var NR = 16, NT = 36, sum = 0;
    for (var i = 0; i < NR; i++) {
      var r = k * Math.sqrt((i + 0.5) / NR);          // equal-area rings
      for (var j = 0; j < NT; j++) {
        var th = 6.283185 * (j + 0.5) / NT;
        var px = x + r * Math.cos(th), py = b + r * Math.sin(th);
        sum += intensity(px * px + py * py, ld);
      }
    }
    return 1 - sum * (Math.PI * k * k / (NR * NT)) / total;
  }
  function curve(b, k, ld, X, n) {
    var xs = [], fs = [];
    for (var i = 0; i < n; i++) { var x = -X + 2 * X * i / (n - 1); xs.push(x); fs.push(flux(x, b, k, ld)); }
    return { x: xs, f: fs };
  }
  function hoursPerRadius(rs) { return 1.956 * Math.pow(rs, 2 / 3); }

  function starColor(rs) {
    if (rs < 0.3) return ['#ffb37a', '#e2603a'];
    if (rs < 0.65) return ['#ffcf8f', '#ee8a3c'];
    if (rs < 1.15) return ['#fff1c9', '#f5b94e'];
    return ['#f4f6ff', '#c7d6ff'];
  }

  function drawStar(ctx, cx, cy, R, rs, ld) {
    var col = starColor(rs);
    var glow = ctx.createRadialGradient(cx, cy, R * 0.9, cx, cy, R * 1.5);
    glow.addColorStop(0, col[1] + '55'); glow.addColorStop(1, col[1] + '00');
    ctx.fillStyle = glow; ctx.beginPath(); ctx.arc(cx, cy, R * 1.5, 0, 7); ctx.fill();
    var g = ctx.createRadialGradient(cx, cy, 0, cx, cy, R);
    g.addColorStop(0, col[0]); g.addColorStop(0.7, col[0]); g.addColorStop(1, ld ? col[1] : col[0]);
    ctx.fillStyle = g; ctx.beginPath(); ctx.arc(cx, cy, R, 0, 7); ctx.fill();
  }

  function axes(ctx, box, xr, yr, xt, yt, xlabel, ylabel, yfmt) {
    ctx.font = '12px system-ui, sans-serif'; ctx.lineWidth = 1;
    var X = function (v) { return box.x + (v - xr[0]) / (xr[1] - xr[0]) * box.w; };
    var Y = function (v) { return box.y + box.h - (v - yr[0]) / (yr[1] - yr[0]) * box.h; };
    ctx.strokeStyle = C.grid; ctx.fillStyle = C.muted; ctx.textAlign = 'right'; ctx.textBaseline = 'middle';
    yt.forEach(function (v) { ctx.beginPath(); ctx.moveTo(box.x, Y(v)); ctx.lineTo(box.x + box.w, Y(v)); ctx.stroke(); ctx.fillText(yfmt(v), box.x - 6, Y(v)); });
    ctx.textAlign = 'center'; ctx.textBaseline = 'top';
    xt.forEach(function (v) { ctx.fillText(String(v).replace('-', '−'), X(v), box.y + box.h + 5); });
    ctx.fillStyle = C.text;
    ctx.fillText(xlabel, box.x + box.w / 2, box.y + box.h + 22);
    ctx.save(); ctx.translate(11, box.y + box.h / 2); ctx.rotate(-Math.PI / 2); ctx.textBaseline = 'middle'; ctx.fillText(ylabel, 0, 0); ctx.restore();
    return { X: X, Y: Y };
  }
  function ticks(lo, hi, n) {
    var raw = (hi - lo) / n, mag = Math.pow(10, Math.floor(Math.log10(raw)));
    var step = [1, 2, 2.5, 5, 10].map(function (m) { return m * mag; }).reduce(function (a, b) { return Math.abs(b - raw) < Math.abs(a - raw) ? b : a; });
    var out = [];
    for (var v = Math.ceil(lo / step - 1e-9) * step; v <= hi + step * 1e-6; v += step) out.push(+v.toFixed(6));
    return out;
  }
  function pct(v) {
    var a = Math.abs(v);
    return (a === 0 ? '0' : a < 0.095 ? v.toFixed(3) : a < 0.95 ? v.toFixed(2) : v.toFixed(1)).replace('-', '−') + '%';
  }
  function describeDepth(d) {       // d as a fraction
    return d < 0.001 ? Math.round(d * 1e6) + ' parts per million' : (d * 100).toFixed(d < 0.01 ? 2 : 1) + '%';
  }

  // ---- lab 1: make a dip ----
  function transitLab(opts) {
    var scene = document.getElementById(opts.scene), cv = document.getElementById(opts.curve);
    if (!scene && !cv) return null;
    var st = { rs: 1, rp: 11.2, b: 0.2, ld: true, t: REDUCED ? 0.5 : 0, playing: !REDUCED, model: null };
    function k() { return st.rp * EARTH / st.rs; }
    function span() { return Math.max(1.9, 1 + k() + 0.45); }
    function recompute() { st.model = curve(st.b, k(), st.ld, span(), 181); }
    function draw() {
      var kk = k(), X = span(), x = -X + 2 * X * st.t;
      if (scene) {
        var s = setup(scene), ctx = s.ctx;
        ctx.clearRect(0, 0, s.w, s.h); ctx.fillStyle = C.bg2; ctx.fillRect(0, 0, s.w, s.h);
        var sh = opts.hero ? s.h * 0.56 : s.h;
        var R = Math.min(sh * 0.36, 40 + 62 * Math.sqrt(st.rs / 1.5)) / Math.max(1, kk * 0.75);
        var cx = s.w / 2, cy = sh / 2 + 6;
        drawStar(ctx, cx, cy, R, st.rs, st.ld);
        ctx.strokeStyle = C.faint; ctx.setLineDash([3, 5]); ctx.lineWidth = 1;
        ctx.beginPath(); ctx.moveTo(0, cy - st.b * R); ctx.lineTo(s.w, cy - st.b * R); ctx.stroke(); ctx.setLineDash([]);
        ctx.fillStyle = '#05070c'; ctx.beginPath(); ctx.arc(cx + x * R, cy - st.b * R, Math.max(kk * R, 1.2), 0, 7); ctx.fill();
        ctx.strokeStyle = C.faint; ctx.lineWidth = 0.8; ctx.stroke();
        if (!opts.hero) {
          ctx.fillStyle = C.muted; ctx.font = '12px system-ui, sans-serif'; ctx.textAlign = 'left'; ctx.textBaseline = 'top';
          ctx.fillText('What is happening (to scale)', 10, 10);
        }
      }
      var c = setup(cv), g = c.ctx, box = opts.hero ? { x: 58, y: c.h * 0.6, w: c.w - 116, h: c.h * 0.4 - 58 } : { x: 72, y: 14, w: c.w - 92, h: c.h - 58 };
      if (!opts.hero) { g.clearRect(0, 0, c.w, c.h); g.fillStyle = C.bg2; g.fillRect(0, 0, c.w, c.h); }
      var fmin = Math.min.apply(null, st.model.f), depth = 1 - fmin;
      var lo = -Math.max(depth * 1.25, 0.00012) * 100, hi = -lo * 0.18;
      var hpr = hoursPerRadius(st.rs), xr = [-X * hpr, X * hpr];
      var a = axes(g, box, xr, [lo, hi], ticks(xr[0], xr[1], 6), ticks(lo, hi, opts.hero ? 2 : 4),
        'Hours from mid-transit (10-day orbit)', opts.hero ? '' : 'Brightness change', pct);
      if (opts.hero) {   // the side label would push the chart off-centre, so it goes above the chart instead
        g.fillStyle = C.muted; g.font = '12px system-ui, sans-serif'; g.textAlign = 'left'; g.textBaseline = 'bottom';
        g.fillText('Brightness change', 12, box.y - 10);
      }
      g.strokeStyle = C.s1; g.lineWidth = 2.5; g.lineJoin = 'round'; g.beginPath();
      st.model.x.forEach(function (xx, i) { var px = a.X(xx * hpr), py = a.Y((st.model.f[i] - 1) * 100); if (i) g.lineTo(px, py); else g.moveTo(px, py); });
      g.stroke();
      var fnow = flux(x, st.b, kk, st.ld);
      g.fillStyle = C.star; g.strokeStyle = C.bg2; g.lineWidth = 2;
      g.beginPath(); g.arc(a.X(x * hpr), a.Y((fnow - 1) * 100), 6, 0, 7); g.fill(); g.stroke();
      return depth;
    }
    function readout() {
      var el = document.getElementById(opts.readout);
      if (!el) return;
      var kk = k(), depth = 1 - Math.min.apply(null, st.model.f), txt;
      var hpr = hoursPerRadius(st.rs);
      if (st.b >= 1 + kk) txt = 'No transit: the planet passes above the star’s disk and blocks nothing. Most planets are like this from where we sit, which is why transit searches need so many stars.';
      else {
        var chord = Math.sqrt(Math.max(0, (1 + kk) * (1 + kk) - st.b * st.b)) * 2 * hpr;
        var shape = st.b > 1 - kk ? 'V-shaped: it only grazes the edge, so the true size is hidden' : (st.b > 0.7 ? 'rounded, crossing near the edge' : 'flat-bottomed, crossing near the centre');
        txt = 'Depth ' + describeDepth(depth) + ', lasting about ' + (chord < 10 ? chord.toFixed(1) : Math.round(chord)) + ' hours. Shape: ' + shape + '.';
        if (st.rp > 22) txt += ' An object this large is a small star or brown dwarf, not a planet.';
        else if (depth < 0.0003) txt += ' TESS would need to stack many transits of a bright star to see this.';
      }
      el.textContent = txt;
    }
    function sync() { recompute(); readout(); draw(); }
    function tick(dt) {
      if (!st.playing) return;
      st.t = (st.t + dt / (opts.hero ? 9000 : 7000)) % 1; draw();
    }
    recompute();
    return { st: st, sync: sync, draw: draw, start: function () { sync(); animate(scene, tick); } };
  }

  function bind(id, out, fn, label) {
    var el = document.getElementById(id), o = document.getElementById(out);
    if (!el) return null;
    function go() { var v = +el.value; fn(v); if (o) o.textContent = label(v); el.setAttribute('aria-valuetext', label(v)); }
    el.addEventListener('input', go);
    return { el: el, go: go, set: function (v) { el.value = v; go(); } };
  }

  function initLab() {
    var lab = transitLab({ scene: 'labscene', curve: 'labcurve', readout: 'labreadout' });
    if (!lab) return;
    var st = lab.st;
    var planetName = function (rp) {
      return rp.toFixed(rp < 10 ? 1 : 0) + ' × Earth' + (rp < 1.6 ? ' (rocky)' : rp < 4.2 ? ' (sub-Neptune)' : rp < 8 ? ' (Neptune-like)' : rp < 16 ? ' (Jupiter-like)' : rp < 22 ? ' (inflated giant)' : ' (star-sized)');
    };
    var cStar = bind('c-star', 'o-star', function (v) { st.rs = v; lab.sync(); }, function (v) { return v.toFixed(2) + ' × Sun' + (v < 0.6 ? ' (red dwarf)' : v < 0.9 ? ' (orange dwarf)' : v < 1.2 ? ' (Sun-like)' : ' (hotter than the Sun)'); });
    var cPl = bind('c-planet', 'o-planet', function (v) { st.rp = Math.pow(10, v); lab.sync(); }, function (v) { return planetName(Math.pow(10, v)); });
    var cB = bind('c-b', 'o-b', function (v) { st.b = v; lab.sync(); }, function (v) { return v.toFixed(2) + (v < 0.05 ? ' (dead centre)' : v > 1 ? ' (centre passes outside the disk)' : v > 0.85 ? ' (near the edge)' : ''); });
    var ld = document.getElementById('c-ld');
    ld.addEventListener('change', function () { st.ld = ld.checked; lab.sync(); });
    var play = document.getElementById('c-play');
    function setPlay(p) { st.playing = p; play.textContent = p ? 'Pause' : 'Play'; play.setAttribute('aria-pressed', p ? 'true' : 'false'); }
    play.addEventListener('click', function () { setPlay(!st.playing); });
    setPlay(st.playing);
    var presets = {
      earth: [1, 1, 0.2], jupiter: [1, 11.2, 0.2], case1: [0.17, 3.07, 0.23], graze: [1, 55, 1.38]
    };
    document.getElementById('presets').addEventListener('click', function (ev) {
      var b = ev.target.closest('[data-preset]'); if (!b) return;
      var p = presets[b.dataset.preset];
      cStar.set(p[0]); cPl.set(Math.log10(p[1])); cB.set(p[2]);
    });
    cStar.set(1); cPl.set(Math.log10(11.2)); cB.set(0.2);
    lab.start();
    redraws.push(lab.draw);
  }

  // ---- lab 2: phase folding ----
  function initFold() {
    var cv = document.getElementById('foldcurve');
    if (!cv) return;
    var st = { n: 1, depth: 1, noise: 2, f: 1, seed: 7 };
    var M = 48, HALF = 6, DUR = 2.4, P = 120;       // samples per orbit, hours
    function model(h, depth) {
      var a = Math.abs(h), ing = 0.35, half = DUR / 2;
      if (a >= half) return 0;
      if (a <= half - ing) return -depth;
      return -depth * (half - a) / ing;
    }
    function draw() {
      var c = setup(cv), g = c.ctx, box = { x: 72, y: 14, w: c.w - 92, h: c.h - 58 };
      g.clearRect(0, 0, c.w, c.h); g.fillStyle = C.bg2; g.fillRect(0, 0, c.w, c.h);
      var nb = 36, sum = new Float64Array(nb), cnt = new Float64Array(nb), raw = [];
      var keep = Math.max(1, Math.ceil(st.n * M / 1400));
      for (var i = 0; i < st.n; i++) {
        var r = rng(st.seed * 1000 + i), shift = i * (st.f - 1) * P;
        for (var j = 0; j < M; j++) {
          var h = -HALF + (j + r()) * 2 * HALF / M;
          // a wrong period slides each orbit's dip sideways; wrap it inside the window
          var hh = h, dipAt = ((shift + HALF) % (2 * HALF) + 2 * HALF) % (2 * HALF) - HALF;
          var y = model(((hh - dipAt + HALF) % (2 * HALF) + 2 * HALF) % (2 * HALF) - HALF, st.depth) + gauss(r) * st.noise;
          var bi = Math.min(nb - 1, Math.floor((hh + HALF) / (2 * HALF) * nb));
          sum[bi] += y; cnt[bi]++;
          if ((i * M + j) % keep === 0) raw.push([hh, y]);
        }
      }
      var yr = Math.max(st.noise * 2.6, st.depth * 1.4) / Math.sqrt(Math.min(st.n, 6));
      yr = Math.max(yr, st.depth * 1.5, 0.3);
      var a = axes(g, box, [-HALF, HALF], [-yr, yr * 0.7], ticks(-HALF, HALF, 6), ticks(-yr, yr * 0.7, 5), 'Hours from the expected mid-transit', 'Brightness change', pct);
      g.save(); g.beginPath(); g.rect(box.x, box.y, box.w, box.h); g.clip();
      g.fillStyle = C.faint; g.globalAlpha = st.n > 20 ? 0.25 : 0.5;
      raw.forEach(function (p) { g.fillRect(a.X(p[0]) - 1, a.Y(p[1]) - 1, 2, 2); });
      g.globalAlpha = 1;
      g.strokeStyle = C.s2; g.lineWidth = 2; g.setLineDash([5, 4]); g.beginPath();
      for (var x = -HALF; x <= HALF; x += 0.05) { var py = a.Y(model(x, st.depth)); if (x === -HALF) g.moveTo(a.X(x), py); else g.lineTo(a.X(x), py); }
      g.stroke(); g.setLineDash([]);
      g.fillStyle = C.s1; g.strokeStyle = C.bg2; g.lineWidth = 1.5;
      for (var b = 0; b < nb; b++) if (cnt[b]) { g.beginPath(); g.arc(a.X(-HALF + (b + 0.5) * 2 * HALF / nb), a.Y(sum[b] / cnt[b]), 4.2, 0, 7); g.fill(); g.stroke(); }
      g.restore();
      var nin = M * DUR / (2 * HALF) * st.n, snr = st.depth / (st.noise / Math.sqrt(nin));
      var off = Math.abs(st.f - 1) > 0.0009;
      document.getElementById('foldreadout').textContent = off
        ? 'With the wrong period, each orbit’s dip lands in a different place and the stack washes it out.'
        : st.n + (st.n === 1 ? ' orbit' : ' orbits') + ' stacked: the noise on the average is ' + Math.sqrt(st.n).toFixed(1) + ' times smaller than on one orbit. The dip stands out at about ' + snr.toFixed(1) + 'σ' + (snr < 3 ? ', which is indistinguishable from noise.' : snr < 7 ? ', which is suggestive but not enough.' : ', which is a clear detection.');
    }
    bind('f-n', 'o-n', function (v) { st.n = v; draw(); }, function (v) { return String(v); }).go();
    bind('f-depth', 'o-depth', function (v) { st.depth = v; draw(); }, function (v) { return v.toFixed(2) + '%'; }).go();
    bind('f-noise', 'o-noise', function (v) { st.noise = v; draw(); }, function (v) { return v.toFixed(1) + '%'; }).go();
    bind('f-period', 'o-period', function (v) { st.f = v; draw(); }, function (v) { return v.toFixed(3) + (Math.abs(v - 1) < 0.0009 ? ' (correct)' : ''); }).go();
    document.getElementById('f-reseed').addEventListener('click', function () { st.seed++; draw(); });
    redraws.push(draw);
  }

  // ---- lab 3: blended eclipsing binary ----
  function initBlend() {
    var scene = document.getElementById('blendscene'), cv = document.getElementById('blendcurve');
    if (!scene) return;
    var st = { dmag: 5.5, ecl: 20, sep: 23, view: 'blend', t: 0, last: 0 };
    function pair(ph) {         // the faint pair's own light curve, fraction of its light
      var w = 0.035, d1 = st.ecl / 100, d2 = d1 * 0.55;
      var a = Math.abs(ph), b = Math.abs(ph - 0.5);
      if (a < w) return 1 - d1 * (1 - a / w);
      if (b < w) return 1 - d2 * (1 - b / w);
      return 1;
    }
    function frac() { return 1 / (1 + Math.pow(10, 0.4 * st.dmag)); }
    function draw() {
      var s = setup(scene), g = s.ctx, ph = -0.25 + st.t, pf = pair(ph);
      g.clearRect(0, 0, s.w, s.h); g.fillStyle = C.bg2; g.fillRect(0, 0, s.w, s.h);
      var px = 78, cx = s.w / 2, cy = s.h / 2;        // one TESS pixel = 21 arcsec = 78 px
      g.strokeStyle = C.grid; g.lineWidth = 1;
      for (var i = -5; i <= 5; i++) {
        g.beginPath(); g.moveTo(cx + (i + 0.5) * px, 0); g.lineTo(cx + (i + 0.5) * px, s.h); g.stroke();
        g.beginPath(); g.moveTo(0, cy + (i + 0.5) * px); g.lineTo(s.w, cy + (i + 0.5) * px); g.stroke();
      }
      // TESS blur: both stars smear over neighbouring pixels
      var blur = g.createRadialGradient(cx, cy, 0, cx, cy, px * 1.25);
      blur.addColorStop(0, 'rgba(255,214,140,.55)'); blur.addColorStop(1, 'rgba(255,214,140,0)');
      g.fillStyle = blur; g.beginPath(); g.arc(cx, cy, px * 1.25, 0, 7); g.fill();
      g.fillStyle = '#ffe2a8'; g.beginPath(); g.arc(cx, cy, 9, 0, 7); g.fill();
      var ang = 2.42, sx = cx + Math.cos(ang) * st.sep / 21 * px, sy = cy + Math.sin(ang) * st.sep / 21 * px;
      var rr = Math.max(1.6, 9 * Math.pow(10, -0.1 * st.dmag));
      g.globalAlpha = 0.35 + 0.65 * (pf - (1 - st.ecl / 100)) / (st.ecl / 100 || 1);
      g.fillStyle = '#ff9d8a'; g.beginPath(); g.arc(sx, sy, rr, 0, 7); g.fill(); g.globalAlpha = 1;
      g.strokeStyle = C.bad; g.lineWidth = 1.5; g.beginPath(); g.arc(sx, sy, rr + 6, 0, 7); g.stroke();
      g.font = '12px system-ui, sans-serif'; g.fillStyle = C.text; g.textBaseline = 'middle';
      g.textAlign = 'left'; g.fillText('bright target (steady)', cx + 16, cy - 16);
      g.textAlign = sx < 150 ? 'left' : 'right'; g.fillText('faint eclipsing pair', sx + (sx < 150 ? rr + 12 : -rr - 12), sy + 18);
      g.fillStyle = C.muted; g.textAlign = 'left'; g.textBaseline = 'top'; g.fillText('The sky, with TESS pixels (21″ each)', 10, 10);

      var c = setup(cv), k = c.ctx, box = { x: 72, y: 14, w: c.w - 92, h: c.h - 58 };
      k.clearRect(0, 0, c.w, c.h); k.fillStyle = C.bg2; k.fillRect(0, 0, c.w, c.h);
      var f = st.view === 'blend' ? frac() : 1, depth = st.ecl * f;
      var lo = -depth * 1.3, hi = depth * 0.2;
      var a = axes(k, box, [-0.25, 0.75], [lo, hi], [-0.25, 0, 0.25, 0.5, 0.75], ticks(lo, hi, 4), 'Orbital phase of the faint pair', 'Brightness change', pct);
      k.strokeStyle = st.view === 'blend' ? C.s1 : C.s2; k.lineWidth = 2.5; k.lineJoin = 'round'; k.beginPath();
      for (var p = -0.25; p <= 0.7501; p += 0.0025) { var y = a.Y((pair(p) - 1) * 100 * f); if (p === -0.25) k.moveTo(a.X(p), y); else k.lineTo(a.X(p), y); }
      k.stroke();
      k.fillStyle = C.star; k.strokeStyle = C.bg2; k.lineWidth = 2; k.beginPath(); k.arc(a.X(ph), a.Y((pf - 1) * 100 * f), 6, 0, 7); k.fill(); k.stroke();
    }
    function readout() {
      var f = frac(), d = st.ecl / 100 * f, rp = Math.sqrt(d) * 109.1;
      var t = 'The pair gives ' + (f > 0.1 ? (f * 100).toFixed(0) + '%' : '1/' + Math.round(1 / f)) + ' of the light in the pixel, so its ' + st.ecl + '% eclipse shows up as a ' + describeDepth(d) + ' dip. ';
      t += rp < 25 ? 'Around a Sun-like target that looks like a planet ' + rp.toFixed(1) + ' times the size of Earth.' : 'That is too deep to pass for a planet.';
      if (st.sep < 7) t += ' At under about 7″ the pixel test can no longer separate the two stars; only sharper imaging can.';
      document.getElementById('blendreadout').textContent = t;
    }
    function sync() { readout(); draw(); }
    var a1 = bind('b-dmag', 'o-dmag', function (v) { st.dmag = v; sync(); }, function (v) { return v.toFixed(1) + ' mag (' + Math.round(Math.pow(10, 0.4 * v)) + '× fainter)'; });
    var a2 = bind('b-ecl', 'o-ecl', function (v) { st.ecl = v; sync(); }, function (v) { return v + '%'; });
    var a3 = bind('b-sep', 'o-sep', function (v) { st.sep = v; sync(); }, function (v) { return v + '″'; });
    a1.go(); a2.go(); a3.go();
    document.querySelectorAll('input[name="b-view"]').forEach(function (r) { r.addEventListener('change', function () { st.view = r.value; sync(); }); });
    document.querySelector('[data-blend="case2"]').addEventListener('click', function () { a1.set(5.5); a2.set(20); a3.set(23); });
    if (REDUCED) { st.t = 0.25; draw(); } else animate(scene, function (dt) { st.t = (st.t + dt / 9000) % 1; draw(); });
    redraws.push(draw);
  }

  // ---- shared helpers for the later labs ----
  function pane(cv) {
    var c = setup(cv); c.ctx.clearRect(0, 0, c.w, c.h); c.ctx.fillStyle = C.bg2; c.ctx.fillRect(0, 0, c.w, c.h);
    c.box = { x: 72, y: 14, w: c.w - 92, h: c.h - 58 };
    return c;
  }
  function caption(g, text) {
    g.fillStyle = C.muted; g.font = '12px system-ui, sans-serif'; g.textAlign = 'left'; g.textBaseline = 'top'; g.fillText(text, 10, 9);
  }
  function radios(name, fn) {
    document.querySelectorAll('input[name="' + name + '"]').forEach(function (r) { r.addEventListener('change', function () { if (r.checked) fn(r.value); }); });
  }
  function click(id, fn) { document.getElementById(id).addEventListener('click', fn); }
  function say(id, text) { document.getElementById(id).textContent = text; }
  function trap(h, depth, half, ing) {       // a flat-bottomed dip centred on zero
    var a = Math.abs(h);
    if (a >= half) return 0;
    if (a <= half - ing) return -depth;
    return -depth * (half - a) / ing;
  }
  function num(v, d) { return v.toFixed(d).replace('-', '−'); }

  // ---- lab: the upside-down null run ----
  function initNull() {
    var cv = document.getElementById('nullcurve'), sc = document.getElementById('nullscore');
    if (!cv) return;
    var st = { depth: 0.25, noise: 0.2, restless: false, view: 'up', seed: 3 };
    var N = 1296, DAYS = 27, PTRUE = 3.37, T0 = 1.2, DUR = 3 / 24, NP = 240, res = null;
    function simulate() {
      var r = rng(st.seed * 7919 + 11), y = new Float64Array(N), i;
      for (i = 0; i < N; i++) y[i] = gauss(r) * st.noise;
      if (st.restless) {
        for (var g = 0; g < 16; g++) {          // short glitches, as likely up as down
          var s = Math.floor(r() * N), len = 4 + Math.floor(r() * 12), amp = (r() < 0.5 ? -1 : 1) * (0.8 + 1.2 * r()) * st.noise;
          for (i = s; i < Math.min(N, s + len); i++) y[i] += amp;
        }
      }
      for (i = 0; i < N; i++) {
        var t = (i + 0.5) * DAYS / N, ph = ((t - T0) % PTRUE + PTRUE) % PTRUE;
        if (ph < DUR / 2 || ph > PTRUE - DUR / 2) y[i] -= st.depth;
      }
      var mean = 0; for (i = 0; i < N; i++) mean += y[i] / N;
      for (i = 0; i < N; i++) y[i] -= mean;
      // scatter estimated from the data itself, as a real search has to
      var abs = Array.prototype.map.call(y, Math.abs).sort(function (a, b) { return a - b; }), sig = abs[N >> 1] * 1.4826;
      var per = [], up = [], dn = [];
      for (var k = 0; k < NP; k++) {
        var P = Math.exp(Math.log(1) + (Math.log(12) - Math.log(1)) * k / (NP - 1)), nb = Math.max(4, Math.round(P * 24 / 3));
        var bu = 0, bd = 0;
        for (var off = 0; off < 2; off++) {
          var sum = new Float64Array(nb), cnt = new Float64Array(nb);
          for (i = 0; i < N; i++) {
            var b = Math.floor((((i + 0.5) * DAYS / N / P + off * 0.5 / nb) % 1) * nb);
            sum[b] += y[i]; cnt[b]++;
          }
          for (b = 0; b < nb; b++) if (cnt[b] >= 4) {
            var z = sum[b] / Math.sqrt(cnt[b]) / sig;
            if (-z > bu) bu = -z;
            if (z > bd) bd = z;
          }
        }
        per.push(P); up.push(bu); dn.push(bd);
      }
      var iu = up.indexOf(Math.max.apply(null, up));
      res = { y: y, per: per, up: up, dn: dn, su: up[iu], pu: per[iu], sd: Math.max.apply(null, dn) };
    }
    function draw() {
      var c = pane(cv), g = c.ctx, box = { x: 72, y: 26, w: c.w - 92, h: c.h - 70 };
      var sign = st.view === 'up' ? 1 : -1, yr = Math.max(st.noise * 4.2, st.depth * 1.6, 0.4);
      var a = axes(g, box, [0, DAYS], [-yr, yr], [0, 5, 10, 15, 20, 25], ticks(-yr, yr, 4), 'Days', 'Brightness change', pct);
      caption(g, st.view === 'up' ? 'What was recorded' : 'The same record, flipped upside down');
      g.save(); g.beginPath(); g.rect(box.x, box.y, box.w, box.h); g.clip();
      g.fillStyle = st.view === 'up' ? C.s1 : C.s2; g.globalAlpha = 0.75;
      for (var i = 0; i < N; i++) g.fillRect(a.X((i + 0.5) * DAYS / N) - 1, a.Y(sign * res.y[i]) - 1, 2, 2);
      g.globalAlpha = 1; g.restore();
      if (st.depth > 0) {
        g.fillStyle = C.text;
        for (var t = T0; t < DAYS; t += PTRUE) { var x = a.X(t), yy = sign > 0 ? box.y + box.h : box.y; g.beginPath(); g.moveTo(x, yy - sign * 9); g.lineTo(x - 4, yy - sign * 1); g.lineTo(x + 4, yy - sign * 1); g.fill(); }
      }
      var s = pane(sc), k = s.ctx, top = Math.max(10, res.su * 1.15, res.sd * 1.25);
      var b = axes(k, s.box, [1, 12], [0, top], [1, 2, 4, 6, 8, 10, 12], ticks(0, top, 5), 'Trial period (days)', 'Search score', function (v) { return String(v); });
      function line(arr, col, wd) {
        k.strokeStyle = col; k.lineWidth = wd; k.lineJoin = 'round'; k.beginPath();
        arr.forEach(function (v, i) { if (i) k.lineTo(b.X(res.per[i]), b.Y(v)); else k.moveTo(b.X(res.per[i]), b.Y(v)); });
        k.stroke();
      }
      line(res.dn, C.s2, 1.6); line(res.up, C.s1, 2.2);
      k.strokeStyle = C.s2; k.setLineDash([6, 4]); k.lineWidth = 1.5; k.beginPath(); k.moveTo(s.box.x, b.Y(res.sd)); k.lineTo(s.box.x + s.box.w, b.Y(res.sd)); k.stroke(); k.setLineDash([]);
      k.font = '12px system-ui, sans-serif'; k.textAlign = 'right'; k.textBaseline = 'middle';
      var lab = 'highest score noise alone reached: ' + res.sd.toFixed(1), lw = k.measureText(lab).width;
      k.fillStyle = C.bg2; k.globalAlpha = 0.85; k.fillRect(s.box.x + s.box.w - lw - 10, s.box.y, lw + 10, 18); k.globalAlpha = 1;
      k.fillStyle = C.text; k.fillText(lab, s.box.x + s.box.w - 4, s.box.y + 9);
      k.fillStyle = C.s1; k.strokeStyle = C.bg2; k.lineWidth = 2; k.beginPath(); k.arc(b.X(res.pu), b.Y(res.su), 5.5, 0, 7); k.fill(); k.stroke();
    }
    function readout() {
      var ratio = res.pu / PTRUE, onPeriod = [0.5, 1, 2, 3].some(function (m) { return Math.abs(ratio - m) < 0.03 * m; });
      var su = res.su.toFixed(1), sd = res.sd.toFixed(1), t;
      if (st.depth > 0 && onPeriod && res.su > res.sd * 1.15)
        t = 'Right way up, the best period scores ' + su + ' at ' + res.pu.toFixed(2) + ' days. Upside down, where no dip can be real, nothing scores above ' + sd + '. The dip clears what this star’s noise can do, so it goes on to the falsification tests.';
      else if (st.depth > 0)
        t = 'There is a real dip in this record, but the best score right way up is ' + su + ', and noise alone reaches ' + sd + ' upside down. Nothing here can be claimed. More data would be needed.';
      else
        t = 'No real dip here. Right way up the best score is ' + su + '; upside down it is ' + sd + '. Both are just noise, and any cutoff set below them would let noise through.';
      if (st.restless) t += ' A restless star pushes both scores up, which is why one fixed cutoff for every star does not work.';
      say('nullreadout', t);
    }
    function sync() { simulate(); readout(); draw(); }
    bind('n-depth', 'o-ndepth', function (v) { st.depth = v; sync(); }, function (v) { return v === 0 ? 'none' : v.toFixed(2) + '%'; }).go();
    bind('n-noise', 'o-nnoise', function (v) { st.noise = v; sync(); }, function (v) { return v.toFixed(2) + '%'; }).go();
    var rest = document.getElementById('n-restless');
    rest.addEventListener('change', function () { st.restless = rest.checked; sync(); });
    radios('n-view', function (v) { st.view = v; draw(); });
    click('n-reseed', function () { st.seed++; sync(); });
    redraws.push(draw);
  }

  // ---- lab: find the real source in the pixels ----
  function initPix() {
    var cv = document.getElementById('pixscene');
    if (!cv) return;
    var st = { src: 'neighbour', sep: 30, snr: 12, seed: 5 }, NPX = 7, ANG = 0.62, FAINT = 0.03, SIG = 0.75;
    function psf(cx, cy) {       // light from a star at (cx, cy) landing in each pixel
      var out = new Float64Array(NPX * NPX);
      for (var j = 0; j < NPX; j++) for (var i = 0; i < NPX; i++) {
        var s = 0;
        for (var v = 0; v < 3; v++) for (var u = 0; u < 3; u++) {
          var dx = i - 3 + (u - 1) / 3 - cx, dy = j - 3 + (v - 1) / 3 - cy;
          s += Math.exp(-(dx * dx + dy * dy) / (2 * SIG * SIG));
        }
        out[j * NPX + i] = s / 9;
      }
      return out;
    }
    function image(g, x0, y0, size, data, stretch) {
      var px = size / NPX, mx = Math.max.apply(null, data);
      for (var j = 0; j < NPX; j++) for (var i = 0; i < NPX; i++) {
        var v = Math.max(0, data[j * NPX + i] / mx);
        if (stretch) v = Math.log(1 + 60 * v) / Math.log(61);
        g.fillStyle = 'rgb(' + Math.round(8 + 247 * Math.pow(v, 0.55)) + ',' + Math.round(10 + 205 * Math.pow(v, 0.95)) + ',' + Math.round(18 + 130 * Math.pow(v, 1.7)) + ')';
        g.fillRect(x0 + i * px, y0 + j * px, px + 0.5, px + 0.5);
      }
      g.strokeStyle = 'rgba(255,255,255,.09)'; g.lineWidth = 1;
      for (var q = 0; q <= NPX; q++) { g.beginPath(); g.moveTo(x0 + q * px, y0); g.lineTo(x0 + q * px, y0 + size); g.moveTo(x0, y0 + q * px); g.lineTo(x0 + size, y0 + q * px); g.stroke(); }
    }
    function draw() {
      var c = setup(cv), g = c.ctx;
      g.clearRect(0, 0, c.w, c.h); g.fillStyle = C.bg2; g.fillRect(0, 0, c.w, c.h);
      var gap = c.w < 480 ? 8 : 16, size = Math.min((c.w - gap * 4) / 3, c.h - 40), px = size / NPX;
      var x0 = (c.w - size * 3 - gap * 2) / 2, y0 = Math.max(30, (c.h - size) / 2 + 10);
      var nx = Math.cos(ANG) * st.sep / 21, ny = Math.sin(ANG) * st.sep / 21;
      var pt = psf(0, 0), pn = psf(nx, ny), direct = new Float64Array(NPX * NPX), diff = new Float64Array(NPX * NPX);
      var src = st.src === 'target' ? pt : pn, peak = Math.max.apply(null, src), r = rng(st.seed * 31 + 7), i;
      for (i = 0; i < direct.length; i++) { direct[i] = pt[i] + FAINT * pn[i]; diff[i] = src[i] + gauss(r) * peak / st.snr; }
      var mx = Math.max.apply(null, diff), sx = 0, sy = 0, sw = 0;
      for (i = 0; i < diff.length; i++) if (diff[i] > 0.35 * mx) { sw += diff[i]; sx += diff[i] * (i % NPX - 3); sy += diff[i] * (Math.floor(i / NPX) - 3); }
      var mxc = sx / sw, myc = sy / sw;
      var labels = ['Between dips', 'During a dip', 'Difference'];
      g.font = (c.w < 480 ? '11px' : '12px') + ' system-ui, sans-serif'; g.textBaseline = 'alphabetic';
      for (var p = 0; p < 3; p++) {
        var ox = x0 + p * (size + gap);
        image(g, ox, y0, size, p < 2 ? direct : diff, p < 2);
        g.fillStyle = C.text; g.textAlign = 'center'; g.fillText(labels[p], ox + size / 2, y0 - 9);
        var tx = ox + 3.5 * px, ty = y0 + 3.5 * px, qx = tx + nx * px, qy = ty + ny * px, d = Math.max(5, px * 0.3);
        g.lineWidth = 2; g.strokeStyle = '#ffffff'; g.beginPath(); g.arc(tx, ty, d, 0, 7); g.stroke();
        if (qx < ox + size - 2 && qy < y0 + size - 2) {
          g.strokeStyle = '#ff6b6b'; g.beginPath(); g.moveTo(qx, qy - d); g.lineTo(qx + d, qy); g.lineTo(qx, qy + d); g.lineTo(qx - d, qy); g.closePath(); g.stroke();
        }
        if (p === 2) {
          var mxp = tx + mxc * px, myp = ty + myc * px, L = d + 4;
          g.strokeStyle = '#4da3ff'; g.lineWidth = 2.5; g.beginPath(); g.moveTo(mxp - L, myp); g.lineTo(mxp + L, myp); g.moveTo(mxp, myp - L); g.lineTo(mxp, myp + L); g.stroke();
        }
      }
      var dT = Math.hypot(mxc, myc) * 21, dN = Math.hypot(mxc - nx, myc - ny) * 21, t;
      t = 'The light that went missing is centred ' + Math.round(dT) + '″ from the target and ' + Math.round(dN) + '″ from the neighbour. ';
      if (st.sep < 7 || Math.abs(dT - dN) < 6) t += 'That is too close to call: at this separation or this noise level TESS pixels cannot say which star dims, and only sharper images can.';
      else if (dN < dT) t += 'The dip belongs to the neighbour. Whatever orbits there, the target star has no transit, and the planet reading is ruled out.';
      else t += 'The dip is on the target. This test is passed, though a star hidden within a few arcseconds of the target could still be responsible.';
      say('pixreadout', t);
    }
    radios('p-src', function (v) { st.src = v; draw(); });
    bind('p-sep', 'o-psep', function (v) { st.sep = v; draw(); }, function (v) { return v + '″ (' + (v / 21).toFixed(1) + ' pixels)'; }).go();
    bind('p-snr', 'o-psnr', function (v) { st.snr = v; draw(); }, function (v) { return v < 6 ? 'barely detected' : v < 15 ? 'clear' : 'very clear'; }).go();
    click('p-reseed', function () { st.seed++; draw(); });
    redraws.push(draw);
  }

  // ---- lab: odd against even, and the second eclipse ----
  function initOddEven() {
    var cv = document.getElementById('oecurve');
    if (!cv) return;
    var st = { what: 'pair', ratio: 60, noise: 0.5, view: 'oe', seed: 2 }, D1 = 1;
    function d2() { return st.what === 'pair' ? D1 * st.ratio / 100 : 0; }
    function draw() {
      var c = pane(cv), g = c.ctx, box = c.box, r = rng(st.seed * 577 + 3), lo = -1.7, hi = 0.7, a, i, j, t;
      function dots(xs, ys, col, shape) {
        g.fillStyle = col; g.strokeStyle = C.bg2; g.lineWidth = 1.5;
        xs.forEach(function (x, q) {
          var px = a.X(x), py = a.Y(ys[q]); g.beginPath();
          if (shape) g.rect(px - 3.8, py - 3.8, 7.6, 7.6); else g.arc(px, py, 4.2, 0, 7);
          g.fill(); g.stroke();
        });
      }
      function dashed(fn, x0, x1, col) {
        g.strokeStyle = col; g.lineWidth = 1.6; g.setLineDash([5, 4]); g.beginPath();
        for (var q = 0; q <= 240; q++) { var x = x0 + (x1 - x0) * q / 240, y = a.Y(fn(x)); if (q) g.lineTo(a.X(x), y); else g.moveTo(a.X(x), y); }
        g.stroke(); g.setLineDash([]);
      }
      if (st.view === 'oe') {
        var nb = 24, depth = [D1, st.what === 'pair' ? d2() : D1], sum = [new Float64Array(nb), new Float64Array(nb)], cnt = [new Float64Array(nb), new Float64Array(nb)];
        var ins = [0, 0], inn = [0, 0];
        for (i = 0; i < 12; i++) for (j = 0; j < 48; j++) {
          var h = -6 + (j + r()) / 4, y = trap(h, depth[i % 2], 1.2, 0.35) + gauss(r) * st.noise, b = Math.min(nb - 1, Math.floor((h + 6) / 12 * nb));
          sum[i % 2][b] += y; cnt[i % 2][b]++;
          if (Math.abs(h) < 0.8) { ins[i % 2] += y; inn[i % 2]++; }
        }
        a = axes(g, box, [-6, 6], [lo, hi], [-6, -4, -2, 0, 2, 4, 6], ticks(lo, hi, 5), 'Hours from the middle of each dip', 'Brightness change', pct);
        g.save(); g.beginPath(); g.rect(box.x, box.y, box.w, box.h); g.clip();
        dashed(function (x) { return trap(x, depth[0], 1.2, 0.35); }, -6, 6, C.s1);
        if (depth[1] !== depth[0]) dashed(function (x) { return trap(x, depth[1], 1.2, 0.35); }, -6, 6, C.s2);
        for (var p = 0; p < 2; p++) {
          var xs = [], ys = [];
          for (b = 0; b < nb; b++) if (cnt[p][b]) { xs.push(-6 + (b + 0.5) / 2 + (p ? 0.09 : -0.09)); ys.push(sum[p][b] / cnt[p][b]); }
          dots(xs, ys, p ? C.s2 : C.s1, p);
        }
        g.restore();
        var mo = -ins[0] / inn[0], me = -ins[1] / inn[1], err = st.noise * Math.sqrt(1 / inn[0] + 1 / inn[1]), sg = Math.abs(mo - me) / err;
        t = 'Odd-numbered dips are ' + num(mo, 2) + '% deep and even-numbered ones ' + num(me, 2) + '%. ';
        if (sg >= 3) t += 'They differ by ' + sg.toFixed(1) + 'σ. One planet makes the same dip every time, so these are two different eclipses: a pair of stars, with a true period twice what the search reported.';
        else if (st.what === 'pair') t += 'The difference is only ' + sg.toFixed(1) + 'σ, so this test cannot tell. The pair slips through here' + (st.ratio > 90 ? ' because the two stars are nearly twins, and no amount of data fixes that; other tests have to catch it.' : ' because of the noise. More dips would settle it.');
        else t += 'The difference is ' + sg.toFixed(1) + 'σ, which is nothing. Consistent with one object making every dip. Twin stars would pass too, so this test never stands alone.';
      } else {
        var NB = 80, s2 = new Float64Array(NB), c2 = new Float64Array(NB), sec = 0, nsec = 0, dd = d2();
        for (i = 0; i < 12; i++) for (j = 0; j < 160; j++) {
          var ph = -0.25 + (j + r()) / 160;
          var yy = trap(ph, D1, 0.03, 0.009) + trap(ph - 0.5, dd, 0.03, 0.009) + gauss(r) * st.noise, bb = Math.min(NB - 1, Math.floor((ph + 0.25) * NB));
          s2[bb] += yy; c2[bb]++;
          if (Math.abs(ph - 0.5) < 0.02) { sec += yy; nsec++; }
        }
        a = axes(g, box, [-0.25, 0.75], [lo, hi], [-0.25, 0, 0.25, 0.5, 0.75], ticks(lo, hi, 5), 'Fraction of one orbit (0 = the main dip)', 'Brightness change', pct);
        g.save(); g.beginPath(); g.rect(box.x, box.y, box.w, box.h); g.clip();
        g.fillStyle = C.grid; g.fillRect(a.X(0.47), box.y, a.X(0.53) - a.X(0.47), box.h);
        dashed(function (x) { return trap(x, D1, 0.03, 0.009) + trap(x - 0.5, dd, 0.03, 0.009); }, -0.25, 0.75, C.s2);
        var X2 = [], Y2 = [];
        for (bb = 0; bb < NB; bb++) if (c2[bb]) { X2.push(-0.25 + (bb + 0.5) / NB); Y2.push(s2[bb] / c2[bb]); }
        dots(X2, Y2, C.s1, 0);
        g.restore();
        g.fillStyle = C.text; g.font = '12px system-ui, sans-serif'; g.textAlign = 'center'; g.textBaseline = 'top'; g.fillText('halfway', a.X(0.5), box.y + 4);
        var ms = -sec / nsec, es = st.noise / Math.sqrt(nsec), ss = ms / es;
        t = 'Halfway between the main dips the brightness changes by ' + num(-ms, 2) + '% (give or take ' + es.toFixed(2) + '%). ';
        if (ss >= 3) t += 'That is a second dip, ' + ss.toFixed(1) + 'σ strong. It happens when the companion passes behind the star and its own light is hidden. A planet gives off far too little light for that at this precision, so the companion is a star.';
        else if (dd > 0) t += 'A second eclipse is really there, but at this noise level it does not show. The pair slips through this test for now.';
        else t += 'Nothing there, as expected for a dark companion such as a planet. A star on a tilted or stretched orbit can also hide its second eclipse, so this is one test of several.';
      }
      say('oereadout', t);
    }
    var ratio = bind('e-ratio', 'o-eratio', function (v) { st.ratio = v; draw(); }, function (v) { return v + '% as deep' + (v > 90 ? ' (near twins)' : ''); });
    bind('e-noise', 'o-enoise', function (v) { st.noise = v; draw(); }, function (v) { return v.toFixed(2) + '%'; }).go();
    radios('e-what', function (v) { st.what = v; ratio.el.disabled = v !== 'pair'; draw(); });
    radios('e-view', function (v) { st.view = v; draw(); });
    click('e-reseed', function () { st.seed++; draw(); });
    ratio.go();
    redraws.push(draw);
  }

  // ---- lab: one dip, many possible periods ----
  function initMono() {
    var tl = document.getElementById('monotime'), strip = document.getElementById('monostrip');
    if (!tl) return;
    var WIN = [0, 27, 355, 382, 710, 737, 1090, 1117], LEN = 27, T0 = 13, SPAN = 1150, PMIN = 20, PMAX = 400;
    var st = { p: 100, n: 4 };
    function hit(P) {            // first predicted dip that falls where TESS was watching, or null
      for (var k = Math.ceil(-T0 / P); T0 + k * P <= SPAN; k++) {
        if (!k) continue;
        var t = T0 + k * P;
        for (var w = 0; w < st.n; w++) if (t >= WIN[w] && t <= WIN[w] + LEN) return t;
      }
      return null;
    }
    function draw() {
      var c = pane(tl), g = c.ctx, x0 = 16, w = c.w - 32, mid = c.h * 0.5 + 10, i;
      var X = function (d) { return x0 + d / SPAN * w; };
      caption(g, 'When TESS watched (blocks), over three years');
      g.strokeStyle = C.line; g.lineWidth = 1; g.beginPath(); g.moveTo(x0, mid + 22); g.lineTo(x0 + w, mid + 22); g.stroke();
      g.font = '12px system-ui, sans-serif'; g.fillStyle = C.muted; g.textAlign = 'center'; g.textBaseline = 'top';
      [0, 365, 730, 1095].forEach(function (d, q) { g.fillText(q ? 'year ' + q : 'start', Math.max(X(d), x0 + 14), mid + 28); });
      for (i = 0; i < st.n; i++) { g.fillStyle = C.s1; g.globalAlpha = 0.35; g.fillRect(X(WIN[i]), mid - 22, Math.max(3, X(LEN) - x0), 44); g.globalAlpha = 1; }
      for (var k = Math.ceil(-T0 / st.p); T0 + k * st.p <= SPAN; k++) {
        if (!k) continue;
        var t = T0 + k * st.p, bad = false;
        for (i = 0; i < st.n; i++) if (t >= WIN[i] && t <= WIN[i] + LEN) bad = true;
        var x = X(t);
        g.strokeStyle = bad ? C.bad : C.muted; g.lineWidth = bad ? 2.5 : 1.2; g.setLineDash(bad ? [] : [3, 3]);
        g.beginPath(); g.moveTo(x, mid - 30); g.lineTo(x, mid + 22); g.stroke(); g.setLineDash([]);
        if (bad) { g.beginPath(); g.moveTo(x - 5, mid - 41); g.lineTo(x + 5, mid - 31); g.moveTo(x + 5, mid - 41); g.lineTo(x - 5, mid - 31); g.stroke(); }
      }
      g.fillStyle = C.star; g.strokeStyle = C.bg2; g.lineWidth = 1.5; var xd = X(T0);
      g.beginPath(); g.moveTo(xd, mid - 24); g.lineTo(xd - 7, mid - 38); g.lineTo(xd + 7, mid - 38); g.closePath(); g.fill(); g.stroke();
      g.fillStyle = C.text; g.textAlign = 'left'; g.textBaseline = 'bottom'; g.fillText('the one dip', xd + 11, mid - 27);

      var s = pane(strip), k2 = s.ctx, sx = 24, sw = s.w - 48, base = s.h - 44, tall = base - 46, okCount = 0, tot = 0, minOk = null;
      caption(k2, 'Tall bars: periods still possible');
      var PX = function (P) { return sx + (P - PMIN) / (PMAX - PMIN) * sw; };
      for (var col = 0; col < sw; col++) {
        var P = PMIN + (col + 0.5) / sw * (PMAX - PMIN), ok = hit(P) === null;
        k2.fillStyle = ok ? C.good : C.bad; k2.globalAlpha = ok ? 1 : 0.55;
        var hgt = ok ? tall : tall * 0.22; k2.fillRect(sx + col, base - hgt, 1.05, hgt);
      }
      k2.globalAlpha = 1; k2.font = '12px system-ui, sans-serif'; k2.fillStyle = C.muted; k2.textAlign = 'center'; k2.textBaseline = 'top';
      [20, 100, 200, 300, 400].forEach(function (P) { k2.fillText(P, PX(P), base + 6); });
      k2.fillStyle = C.text; k2.fillText('Orbital period (days)', sx + sw / 2, base + 23);
      var xp = PX(st.p); k2.strokeStyle = C.text; k2.lineWidth = 2; k2.beginPath(); k2.moveTo(xp, base - tall - 6); k2.lineTo(xp, base + 3); k2.stroke();
      k2.beginPath(); k2.moveTo(xp, base - tall - 4); k2.lineTo(xp - 6, base - tall - 14); k2.lineTo(xp + 6, base - tall - 14); k2.closePath(); k2.fill();

      for (var Q = PMIN; Q <= PMAX; Q += 0.25) { tot++; if (hit(Q) === null) { okCount++; if (minOk === null) minOk = Q; } }
      var h = hit(st.p), pt = st.p % 1 ? st.p.toFixed(1) : String(st.p), txt;
      if (h !== null) txt = 'A ' + pt + '-day orbit would have made another dip on day ' + Math.round(h) + ', while TESS was watching. None was seen, so ' + pt + ' days is ruled out. ';
      else txt = 'A ' + pt + '-day orbit puts every other dip in a gap when TESS was looking elsewhere, so it cannot be ruled out. ';
      txt += Math.round(100 * okCount / tot) + '% of periods between 20 and 400 days are still possible' + (minOk !== null ? ', and nothing shorter than ' + Math.round(minOk) + ' days survives.' : '.');
      say('monoreadout', txt);
    }
    bind('m-p', 'o-mp', function (v) { st.p = v; draw(); }, function (v) { return (v % 1 ? v.toFixed(1) : v) + ' days'; }).go();
    bind('m-n', 'o-mn', function (v) { st.n = v; draw(); }, function (v) { return v + (v === 1 ? ' month' : ' months'); }).go();
    redraws.push(draw);
  }

  // ---- lab: a third star shifting eclipse times ----
  function initEtv() {
    var scene = document.getElementById('etvscene'), cv = document.getElementById('etvcurve');
    if (!scene) return;
    var st = { m3: 0.5, p: 2.5, err: 1, t: REDUCED ? 1 : 0, playing: !REDUCED, last: 0 }, YEARS = 8, NPT = 90, M12 = 2;
    function amp() { var mt = M12 + st.m3, a = Math.pow(mt * st.p * st.p, 1 / 3); return { a12: a * st.m3 / mt, a3: a * M12 / mt, min: a * st.m3 / mt * 8.317 }; }
    function oc(T) { return -amp().min * Math.sin(6.283185 * T / st.p); }
    function draw() {
      var A = amp(), T = st.t * YEARS, ph = 6.283185 * T / st.p;
      var s = pane(scene), g = s.ctx, cx = s.w / 2, cy = s.h / 2 - 6, R = Math.min(s.h * 0.36, s.w * 0.3), k = R / Math.max(A.a12, A.a3);
      caption(g, 'Seen from above (not to scale)');
      g.strokeStyle = C.grid; g.lineWidth = 1; g.beginPath(); g.arc(cx, cy, A.a12 * k, 0, 7); g.stroke(); g.beginPath(); g.arc(cx, cy, A.a3 * k, 0, 7); g.stroke();
      g.strokeStyle = C.faint; g.setLineDash([3, 5]); g.beginPath(); g.moveTo(cx - R - 40, cy); g.lineTo(cx + R + 40, cy); g.stroke(); g.setLineDash([]);
      g.strokeStyle = C.muted; g.beginPath(); g.moveTo(cx - 4, cy); g.lineTo(cx + 4, cy); g.moveTo(cx, cy - 4); g.lineTo(cx, cy + 4); g.stroke();
      var px = cx + Math.cos(ph) * A.a12 * k, py = cy + Math.sin(ph) * A.a12 * k, tx = cx - Math.cos(ph) * A.a3 * k, ty = cy - Math.sin(ph) * A.a3 * k;
      var q = T * 40;
      g.fillStyle = '#ffe2a8'; g.beginPath(); g.arc(px + Math.cos(q) * 7, py + Math.sin(q) * 3, 5.5, 0, 7); g.fill();
      g.fillStyle = '#ffb37a'; g.beginPath(); g.arc(px - Math.cos(q) * 7, py - Math.sin(q) * 3, 4.5, 0, 7); g.fill();
      g.fillStyle = st.m3 < 0.6 ? '#e2603a' : st.m3 < 1.1 ? '#f5b94e' : '#c7d6ff'; g.beginPath(); g.arc(tx, ty, 4 + 4 * Math.sqrt(st.m3), 0, 7); g.fill(); g.strokeStyle = C.muted; g.lineWidth = 1; g.stroke();
      g.font = '12px system-ui, sans-serif'; g.fillStyle = C.text; g.textBaseline = 'middle';
      var late = oc(T);
      g.textAlign = px > cx ? 'left' : 'right'; g.fillText('eclipsing pair', px + (px > cx ? 18 : -18), py);
      g.textAlign = 'right'; g.textBaseline = 'top'; g.fillText(Math.abs(late) < 0.05 ? 'on time' : Math.abs(late).toFixed(1) + ' min ' + (late > 0 ? 'late' : 'early'), s.w - 10, 9); g.textBaseline = 'middle';
      g.textAlign = tx > cx ? 'left' : 'right'; g.fillText('third star', tx + (tx > cx ? 14 : -14), ty);
      g.fillStyle = C.muted; g.textAlign = 'center'; g.textBaseline = 'bottom'; g.fillText('↓ to Earth', cx, s.h - 6);

      var c = pane(cv), h = c.ctx, yr = Math.max(A.min * 1.35, st.err * 2.6, 1);
      var a = axes(h, c.box, [0, YEARS], [-yr, yr], [0, 2, 4, 6, 8], ticks(-yr, yr, 4), 'Years of watching', 'Minutes late (+) or early (−)', function (v) { return String(v).replace('-', '−'); });
      h.save(); h.beginPath(); h.rect(c.box.x, c.box.y, c.box.w, c.box.h); h.clip();
      h.strokeStyle = C.muted; h.lineWidth = 1; h.beginPath(); h.moveTo(c.box.x, a.Y(0)); h.lineTo(c.box.x + c.box.w, a.Y(0)); h.stroke();
      h.strokeStyle = C.s2; h.lineWidth = 1.8; h.setLineDash([5, 4]); h.beginPath();
      for (var i = 0; i <= 320; i++) { var tt = YEARS * i / 320, y = a.Y(oc(tt)); if (i) h.lineTo(a.X(tt), y); else h.moveTo(a.X(tt), y); }
      h.stroke(); h.setLineDash([]);
      var r = rng(4242); h.fillStyle = C.s1; h.strokeStyle = C.bg2; h.lineWidth = 1.2;
      for (i = 0; i < NPT; i++) {
        var te = (i + 0.2 + 0.6 * r()) * YEARS / NPT, ge = gauss(r);
        if (te > T) continue;
        h.beginPath(); h.arc(a.X(te), a.Y(oc(te) + ge * st.err), 3.6, 0, 7); h.fill(); h.stroke();
      }
      h.restore();
    }
    function readout() {
      var A = amp(), t = 'The eclipses run up to ' + A.min.toFixed(1) + ' minutes late, then the same amount early, in a cycle ' + st.p.toFixed(1) + ' years long. The third star swings the pair ' + A.a12.toFixed(2) + ' Earth-Sun distances toward and away from us, and the delay is simply the extra time the light takes to arrive.';
      if (A.min < st.err * 0.7) t += ' With this timing error the pattern is lost in the scatter.';
      else if (st.p > YEARS) t += ' Less than one full cycle fits in the record, so a real search could not yet tell this from a slow drift.';
      say('etvreadout', t);
    }
    function sync() { readout(); draw(); }
    bind('t-m3', 'o-tm3', function (v) { st.m3 = v; sync(); }, function (v) { return v.toFixed(2) + ' × Sun' + (v < 0.6 ? ' (red dwarf)' : v > 1.4 ? ' (heavier than either of the pair)' : ''); }).go();
    bind('t-p', 'o-tp', function (v) { st.p = v; sync(); }, function (v) { return v.toFixed(1) + ' years'; }).go();
    bind('t-err', 'o-terr', function (v) { st.err = v; sync(); }, function (v) { return v.toFixed(1) + ' min'; }).go();
    var play = document.getElementById('t-play');
    function setPlay(p) { st.playing = p; play.textContent = p ? 'Pause' : 'Play'; play.setAttribute('aria-pressed', p ? 'true' : 'false'); }
    play.addEventListener('click', function () { if (!st.playing && st.t >= 1) st.t = 0; setPlay(!st.playing); });
    setPlay(st.playing);
    animate(scene, function (dt) {
      if (!st.playing) return;
      st.t = (st.t + dt / 16000) % 1; draw();
    });
    redraws.push(draw);
  }

  function initHero() {
    var cv = document.getElementById('herocanvas');
    if (!cv) return;
    var lab = transitLab({ scene: 'herocanvas', curve: 'herocanvas', hero: true });
    lab.st.rs = 0.9; lab.st.rp = 12; lab.st.b = 0;   // straight across the middle of the star
    lab.start();
    redraws.push(lab.draw);
  }

  function recolor() { readColors(); redraws.forEach(function (f) { f(); }); }
  document.addEventListener('themechange', recolor);
  window.addEventListener('load', recolor);        // stylesheet certainly applied by now
  window.addEventListener('pageshow', recolor);    // back/forward cache restore
  var scheme = window.matchMedia('(prefers-color-scheme: dark)');   // the OS switching light/dark
  if (scheme.addEventListener) scheme.addEventListener('change', recolor); else if (scheme.addListener) scheme.addListener(recolor);
  var tries = 0;
  (function waitForColors() {                       // until the stylesheet's colours can be read
    if (readColors()) { if (tries) recolor(); return; }
    if (++tries < 120) requestAnimationFrame(waitForColors);
  })();
  var rt;
  window.addEventListener('resize', function () { clearTimeout(rt); rt = setTimeout(function () { redraws.forEach(function (f) { f(); }); }, 120); });
  initHero(); initLab(); initFold(); initNull(); initBlend(); initPix(); initOddEven(); initMono(); initEtv();
})();
