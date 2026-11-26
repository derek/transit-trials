/* Interactive demos for the "How transits work" page and the home-page hero.
   Plain canvas, no libraries. Physics: a dark disk crossing a limb-darkened
   star, integrated numerically; durations assume a 10-day orbit around a
   main-sequence star (mass in solar units roughly equal to radius). */
(function () {
  'use strict';
  var REDUCED = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var EARTH = 0.009168;           // Earth radius in solar radii
  var C = {};

  function readColors() {
    var cs = getComputedStyle(document.documentElement);
    ['bg', 'bg2', 'card', 'line', 'text', 'muted', 'faint', 'accent', 'star', 's1', 's2', 'grid', 'bad', 'good', 'warn'].forEach(function (k) {
      C[k] = cs.getPropertyValue('--' + k).trim();
    });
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
      var c = setup(cv), g = c.ctx, box = { x: 72, y: opts.hero ? c.h * 0.58 : 14, w: c.w - 92, h: (opts.hero ? c.h * 0.42 : c.h) - 58 };
      if (!opts.hero) { g.clearRect(0, 0, c.w, c.h); g.fillStyle = C.bg2; g.fillRect(0, 0, c.w, c.h); }
      var fmin = Math.min.apply(null, st.model.f), depth = 1 - fmin;
      var lo = -Math.max(depth * 1.25, 0.00012) * 100, hi = -lo * 0.18;
      var hpr = hoursPerRadius(st.rs), xr = [-X * hpr, X * hpr];
      var a = axes(g, box, xr, [lo, hi], ticks(xr[0], xr[1], 6), ticks(lo, hi, opts.hero ? 2 : 4),
        'Hours from mid-transit (10-day orbit)', 'Brightness change', pct);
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
    function frame(ts) {
      if (st.playing) {
        if (st.last) st.t = (st.t + (ts - st.last) / (opts.hero ? 9000 : 7000)) % 1;
        st.last = ts; draw();
      } else st.last = 0;
      requestAnimationFrame(frame);
    }
    recompute();
    return { st: st, sync: sync, draw: draw, start: function () { sync(); requestAnimationFrame(frame); } };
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
    function frame(ts) { if (st.last) st.t = (st.t + (ts - st.last) / 9000) % 1; st.last = ts; draw(); requestAnimationFrame(frame); }
    if (REDUCED) { st.t = 0.25; draw(); } else requestAnimationFrame(frame);
    redraws.push(draw);
  }

  function initHero() {
    var cv = document.getElementById('herocanvas');
    if (!cv) return;
    var lab = transitLab({ scene: 'herocanvas', curve: 'herocanvas', hero: true });
    lab.st.rs = 0.9; lab.st.rp = 12; lab.st.b = 0.25;
    lab.start();
    redraws.push(lab.draw);
  }

  document.addEventListener('themechange', function () { readColors(); redraws.forEach(function (f) { f(); }); });
  var rt;
  window.addEventListener('resize', function () { clearTimeout(rt); rt = setTimeout(function () { redraws.forEach(function (f) { f(); }); }, 120); });
  readColors();
  initHero(); initLab(); initFold(); initBlend();
})();
