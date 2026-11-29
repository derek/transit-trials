/* The 3D map at the bottom of the Cases page: every case placed around the Sun from Gaia distances.
   Plain canvas, no library. Drag to turn, pinch or scroll to zoom, tap or click a star for its case.
   The flat rings lie in the disc of the Milky Way; x points toward its centre. Data comes from the page
   (script#starmap-data, written by site/build.py case_map). It redraws only when something changes. */
(function () {
  'use strict';
  var box = document.querySelector('[data-starmap]');
  var dataEl = document.getElementById('starmap-data');
  if (!box || !dataEl) return;
  var data = JSON.parse(dataEl.textContent);
  var stars = data.stars;
  if (!stars.length) return;
  var canvas = box.querySelector('canvas');
  var ctx = canvas.getContext('2d');
  var tip = box.querySelector('.sm-tip');
  var card = box.querySelector('.sm-card');
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  box.classList.add('sm-live');

  var dists = stars.map(function (s) { return s.ly; }).sort(function (a, b) { return a - b; });
  var far = dists[dists.length - 1];
  var most = dists[Math.floor((dists.length - 1) * 0.9)];   // the first view fits nine cases in ten; zoom out for the rest
  var RINGS = [100, 250, 500, 1000, 2000, 4000, 6000, 10000, 20000].filter(function (r, i, a) {
    return r <= far * 1.15 || (i && a[i - 1] <= far * 1.15 && a[i - 1] < far);
  });
  var R = RINGS[RINGS.length - 1];
  var D = R * 3.2;                       // camera distance for the perspective, in light-years

  // Start with the long axis of the cloud of cases across the screen, which is wider than it is tall.
  var sxx = 0, syy = 0, sxy = 0;
  stars.forEach(function (s) { sxx += s.xyz[0] * s.xyz[0]; syy += s.xyz[1] * s.xyz[1]; sxy += s.xyz[0] * s.xyz[1]; });
  var START = { yaw: -0.5 * Math.atan2(2 * sxy, sxx - syy), pitch: 0.8, zoom: 1, ox: 0, oy: 0 };
  var view = Object.assign({}, START);
  var W = 0, H = 0, dpr = 1, col = {}, hover = null, chosen = null, names = true;
  var spinning = !reduce, visible = false, queued = false, last = 0;

  function readColours() {
    var cs = getComputedStyle(box);
    ['--card', '--card2', '--line', '--grid', '--text', '--muted', '--faint', '--star', '--s1', '--s2', '--accent', '--bg']
      .forEach(function (k) { col[k] = cs.getPropertyValue(k).trim() || '#888'; });
  }

  function size() {
    var r = canvas.getBoundingClientRect();
    dpr = Math.min(window.devicePixelRatio || 1, 2);
    W = r.width; H = r.height;
    refit();
    canvas.width = Math.round(W * dpr); canvas.height = Math.round(H * dpr);
    draw();
  }

  // Scale (pixels per light-year at zoom 1) that fits the nearest nine cases in ten in the first view.
  var fit = 1;
  function refit() {
    var cy = Math.cos(START.yaw), sy = Math.sin(START.yaw), cp = Math.cos(START.pitch), sp = Math.sin(START.pitch);
    var fx = 1, fy = 1;
    stars.forEach(function (s) {
      if (s.ly > most) return;
      var p = s.xyz, x1 = p[0] * cy - p[1] * sy, y1 = p[0] * sy + p[1] * cy;
      fx = Math.max(fx, Math.abs(x1)); fy = Math.max(fy, Math.abs(y1 * sp + p[2] * cp));
    });
    fit = Math.min((W / 2 - 40) / fx, (H / 2 - 50) / fy) * 0.85;
  }
  function base() { return fit; }

  // World (light-years) -> screen. Returns [x, y, depth, perspective factor].
  function project(p) {
    var cy = Math.cos(view.yaw), sy = Math.sin(view.yaw), cp = Math.cos(view.pitch), sp = Math.sin(view.pitch);
    var x1 = p[0] * cy - p[1] * sy, y1 = p[0] * sy + p[1] * cy;
    var up = y1 * sp + p[2] * cp, depth = -y1 * cp + p[2] * sp;
    var k = D / (D - depth);
    var s = base() * view.zoom * k;
    return [W / 2 + view.ox + x1 * s, H / 2 + view.oy - up * s, depth, k];
  }

  function line(a, b) { ctx.moveTo(a[0], a[1]); ctx.lineTo(b[0], b[1]); }

  function fmt(n) { return n.toLocaleString('en-US'); }

  function drawPlanet(x, y, r, hot) {
    ctx.beginPath(); ctx.arc(x, y, r, 0, 7); ctx.fillStyle = col['--star']; ctx.fill();
    ctx.beginPath(); ctx.arc(x + r * 0.45, y + r * 0.12, r * 0.36, 0, 7); ctx.fillStyle = col['--bg']; ctx.fill();
    if (hot) { ctx.beginPath(); ctx.arc(x, y, r + 4, 0, 7); ctx.strokeStyle = col['--accent']; ctx.lineWidth = 2; ctx.stroke(); }
  }

  function drawSystem(x, y, r, hot) {
    var q = r * 0.62;
    [[-0.55, -0.35, 1, '--star'], [0.6, -0.4, 0.8, '--s2'], [0.05, 0.6, 0.7, '--s1']].forEach(function (d) {
      ctx.beginPath(); ctx.arc(x + d[0] * r, y + d[1] * r, q * d[2], 0, 7); ctx.fillStyle = col[d[3]]; ctx.fill();
    });
    if (hot) { ctx.beginPath(); ctx.arc(x, y, r + 5, 0, 7); ctx.strokeStyle = col['--accent']; ctx.lineWidth = 2; ctx.stroke(); }
  }

  var shown = [];                        // [star, x, y] as last drawn, for hit testing
  function draw() {
    queued = false;
    if (!W) return;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, W, H);
    ctx.font = '12px ' + (getComputedStyle(document.body).fontFamily || 'sans-serif');
    ctx.textBaseline = 'middle';

    // Distance rings in the Milky Way's disc, each labelled in light-years.
    ctx.lineWidth = 1;
    var lastPx = 0, ringBoxes = [];
    RINGS.forEach(function (r) {
      var px = r * base() * view.zoom;
      if (px < 18) return;                          // too small to see at this zoom
      ctx.beginPath();
      for (var i = 0; i <= 96; i++) {
        var a = i / 96 * Math.PI * 2, s = project([r * Math.cos(a), r * Math.sin(a), 0]);
        if (i) ctx.lineTo(s[0], s[1]); else ctx.moveTo(s[0], s[1]);
      }
      ctx.strokeStyle = col['--line']; ctx.stroke();
      if (px - lastPx < 45) return;                  // label only rings far enough apart to read
      lastPx = px;
      var at = project([r * Math.cos(-2.4), r * Math.sin(-2.4), 0]);
      ctx.fillStyle = col['--faint']; ctx.textAlign = 'center';
      ctx.lineWidth = 3; ctx.strokeStyle = col['--card']; ctx.strokeText(fmt(r) + ' ly', at[0], at[1]); ctx.lineWidth = 1;
      ctx.fillText(fmt(r) + ' ly', at[0], at[1]);
      var rw = ctx.measureText(fmt(r) + ' ly').width;
      ringBoxes.push([at[0] - rw / 2, at[1] - 8, at[0] + rw / 2, at[1] + 8]);
    });
    // Arrow toward the centre of the Milky Way (+x), from the outer ring outward.
    var a0 = project([most * 0.2, 0, 0]), a1 = project([most * 1.15, 0, 0]);
    ctx.beginPath(); line(a0, a1); ctx.strokeStyle = col['--faint']; ctx.setLineDash([4, 5]); ctx.stroke(); ctx.setLineDash([]);
    var ang = Math.atan2(a1[1] - a0[1], a1[0] - a0[0]);
    ctx.beginPath(); ctx.moveTo(a1[0], a1[1]);
    ctx.lineTo(a1[0] - 9 * Math.cos(ang - 0.4), a1[1] - 9 * Math.sin(ang - 0.4));
    ctx.lineTo(a1[0] - 9 * Math.cos(ang + 0.4), a1[1] - 9 * Math.sin(ang + 0.4));
    ctx.closePath(); ctx.fillStyle = col['--faint']; ctx.fill();
    var lab = project([most * 1.22, 0, 0]);
    ctx.textAlign = lab[0] < W / 2 + view.ox - 10 ? 'right' : lab[0] > W / 2 + view.ox + 10 ? 'left' : 'center';
    var labAlign = ctx.textAlign;
    ctx.fillStyle = col['--muted'];
    ctx.fillText('Toward the centre of the Milky Way', lab[0], lab[1]);

    // Stars, far ones first so near ones sit on top.
    var pts = stars.map(function (s) { return [s, project(s.xyz), project([s.xyz[0], s.xyz[1], 0])]; });
    pts.sort(function (a, b) { return a[1][2] - b[1][2]; });
    ctx.lineWidth = 1;
    pts.forEach(function (p) {                       // a thin line down to the disc shows height above or below it
      ctx.beginPath(); line(p[1], p[2]); ctx.strokeStyle = col['--line']; ctx.stroke();
      ctx.beginPath(); ctx.arc(p[2][0], p[2][1], 1.5, 0, 7); ctx.fillStyle = col['--line']; ctx.fill();
    });
    // The Sun.
    var sun = project([0, 0, 0]);
    var glow = ctx.createRadialGradient(sun[0], sun[1], 0, sun[0], sun[1], 16);
    glow.addColorStop(0, col['--star']); glow.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.beginPath(); ctx.arc(sun[0], sun[1], 16, 0, 7); ctx.fillStyle = glow; ctx.fill();
    ctx.beginPath(); ctx.arc(sun[0], sun[1], 5, 0, 7); ctx.fillStyle = col['--star']; ctx.fill();

    shown = [];
    pts.forEach(function (p) {
      var s = p[0], q = p[1], r = Math.max(4, Math.min(9, 6 * q[3]));
      var hot = s === hover || s === chosen;
      (s.g === 'planets' ? drawPlanet : drawSystem)(q[0], q[1], r, hot);
      shown.push([s, q[0], q[1], r]);
    });
    // Names, nearest first; a name that would overlap one already written is left out.
    var sunW = 30, taken = [[sun[0] - 9 - sunW, sun[1] - 20, sun[0] + 6, sun[1] + 6]];
    var cw = ctx.measureText('Toward the centre of the Milky Way').width;
    var cx0 = labAlign === 'right' ? lab[0] - cw : labAlign === 'center' ? lab[0] - cw / 2 : lab[0];
    taken.push([cx0, lab[1] - 8, cx0 + cw, lab[1] + 8]);
    taken = taken.concat(ringBoxes);
    var order = shown.slice().reverse();
    order.sort(function (a, b) { return (b[0] === hover || b[0] === chosen) - (a[0] === hover || a[0] === chosen); });
    order.forEach(function (o) {
      var s = o[0], hot = s === hover || s === chosen;
      if (!names && !hot) return;
      var t = s.name, w = ctx.measureText(t).width, x = o[1] + o[3] + 5, y = o[2];
      var b = [x - 2, y - 8, x + w + 2, y + 8];
      if (!hot && taken.some(function (k) { return b[0] < k[2] && b[2] > k[0] && b[1] < k[3] && b[3] > k[1]; })) return;
      taken.push(b);
      ctx.textAlign = 'left';
      ctx.lineWidth = 3; ctx.strokeStyle = col['--card']; ctx.strokeText(t, x, y);
      ctx.fillStyle = hot ? col['--text'] : col['--muted']; ctx.fillText(t, x, y);
    });
    // The Sun's name goes on last, so nothing covers it.
    ctx.font = '600 13px ' + (getComputedStyle(document.body).fontFamily || 'sans-serif');
    ctx.textAlign = 'right'; ctx.lineWidth = 3; ctx.strokeStyle = col['--card'];
    ctx.strokeText('Sun', sun[0] - 9, sun[1] - 11); ctx.fillStyle = col['--text']; ctx.fillText('Sun', sun[0] - 9, sun[1] - 11);
  }

  function redraw() { if (!queued) { queued = true; requestAnimationFrame(draw); } }

  // Slow turn while on screen until someone touches it (never with reduced motion).
  function spin(t) {
    if (!spinning || !visible) { last = 0; return; }
    if (last) view.yaw += Math.min(t - last, 50) * 0.00006;
    last = t; draw(); requestAnimationFrame(spin);
  }
  function stopSpin() { spinning = false; }

  function nearest(x, y, reach) {
    var best = null, bd = reach * reach;
    shown.forEach(function (o) {
      var d = (o[1] - x) * (o[1] - x) + (o[2] - y) * (o[2] - y);
      if (d <= bd) { bd = d; best = o; }
    });
    return best;
  }

  function where(e) { var r = canvas.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; }

  function zoomAt(f, x, y) {
    hover = null; tip.hidden = true;
    var z = Math.max(0.5, Math.min(view.zoom * f, 40));
    f = z / view.zoom;
    var cx = W / 2 + view.ox, cy = H / 2 + view.oy;  // keep the point under the finger or cursor still
    view.ox += (x - cx) * (1 - f); view.oy += (y - cy) * (1 - f);
    view.zoom = z;
    redraw();
  }

  function showTip(o) {
    if (!o) { tip.hidden = true; return; }
    var s = o[0];
    tip.textContent = s.name + ' · ' + s.kind + ' · about ' + fmt(s.ly) + ' light-years';
    tip.hidden = false;
    var tw = tip.offsetWidth;
    tip.style.left = Math.max(4, Math.min(o[1] - tw / 2, W - tw - 4)) + 'px';
    tip.style.top = Math.max(4, o[2] - 40) + 'px';
  }

  function showCard(s) {
    chosen = s;
    if (!s) { card.hidden = true; redraw(); return; }
    card.querySelector('.sm-name').textContent = s.name;
    card.querySelector('.sm-sub').textContent = s.n + ' · ' + s.id;
    card.querySelector('.sm-kind').textContent = s.kind + ', about ' + fmt(s.ly) + ' light-years from the Sun';
    card.querySelector('a').href = box.dataset.root + s.href;
    card.querySelector('a').textContent = 'Open the ' + s.name + ' case';
    card.hidden = false;
    redraw();
  }

  // Pointers: one finger or the mouse turns the map, two fingers pinch to zoom (and move it).
  var ptrs = new Map(), downAt = null, moved = 0, pinch = null;
  canvas.addEventListener('pointerdown', function (e) {
    stopSpin();
    canvas.setPointerCapture(e.pointerId);
    ptrs.set(e.pointerId, where(e));
    if (ptrs.size === 1) { downAt = where(e); moved = 0; }
    if (ptrs.size === 2) {
      var p = Array.from(ptrs.values());
      pinch = { d: Math.hypot(p[0][0] - p[1][0], p[0][1] - p[1][1]), m: [(p[0][0] + p[1][0]) / 2, (p[0][1] + p[1][1]) / 2] };
      moved = 99;
    }
  });
  canvas.addEventListener('pointermove', function (e) {
    var at = where(e);
    if (!ptrs.has(e.pointerId)) {                   // a mouse just passing over: name the star under it
      if (e.pointerType === 'mouse') {
        var o = nearest(at[0], at[1], 14), s = o ? o[0] : null;
        canvas.style.cursor = s ? 'pointer' : 'grab';
        if (s !== hover) { hover = s; showTip(o); redraw(); }
      }
      return;
    }
    var prev = ptrs.get(e.pointerId);
    ptrs.set(e.pointerId, at);
    if (ptrs.size === 1) {
      var dx = at[0] - prev[0], dy = at[1] - prev[1];
      moved += Math.abs(dx) + Math.abs(dy);
      if (moved > 4) {
        view.yaw += dx * 0.008;
        view.pitch = Math.max(-1.5, Math.min(1.5, view.pitch + dy * 0.008));
        hover = null; showTip(null);
        redraw();
      }
    } else if (ptrs.size === 2 && pinch) {
      var p = Array.from(ptrs.values());
      var d = Math.hypot(p[0][0] - p[1][0], p[0][1] - p[1][1]), m = [(p[0][0] + p[1][0]) / 2, (p[0][1] + p[1][1]) / 2];
      view.ox += m[0] - pinch.m[0]; view.oy += m[1] - pinch.m[1];
      if (pinch.d > 0) zoomAt(d / pinch.d, m[0], m[1]);
      pinch = { d: d, m: m };
      redraw();
    }
  });
  function up(e) {
    if (!ptrs.has(e.pointerId)) return;
    ptrs.delete(e.pointerId);
    if (ptrs.size < 2) pinch = null;
    if (ptrs.size === 0 && moved <= 4 && downAt) {          // a tap or click, not a drag
      var o = nearest(downAt[0], downAt[1], e.pointerType === 'mouse' ? 14 : 24);
      if (o && e.pointerType === 'mouse') { window.location.href = box.dataset.root + o[0].href; return; }
      showCard(o ? o[0] : null);
    }
    if (ptrs.size === 1) { downAt = null; moved = 99; }
  }
  canvas.addEventListener('pointerup', up);
  canvas.addEventListener('pointercancel', function (e) { ptrs.delete(e.pointerId); pinch = null; });
  canvas.addEventListener('pointerleave', function (e) {
    if (e.pointerType === 'mouse' && !ptrs.size) { hover = null; showTip(null); redraw(); }
  });
  canvas.addEventListener('wheel', function (e) {
    e.preventDefault(); stopSpin();
    var at = where(e);
    zoomAt(Math.exp(-e.deltaY * (e.deltaMode === 1 ? 0.05 : 0.0015)), at[0], at[1]);
  }, { passive: false });

  // Keyboard: arrows turn, + and - zoom, 0 resets.
  canvas.addEventListener('keydown', function (e) {
    var k = e.key, done = true;
    if (k === 'ArrowLeft') view.yaw -= 0.1;
    else if (k === 'ArrowRight') view.yaw += 0.1;
    else if (k === 'ArrowUp') view.pitch = Math.max(-1.5, view.pitch - 0.1);
    else if (k === 'ArrowDown') view.pitch = Math.min(1.5, view.pitch + 0.1);
    else if (k === '+' || k === '=') zoomAt(1.25, W / 2 + view.ox, H / 2 + view.oy);
    else if (k === '-') zoomAt(0.8, W / 2 + view.ox, H / 2 + view.oy);
    else if (k === '0') Object.assign(view, START);
    else done = false;
    if (done) { e.preventDefault(); stopSpin(); redraw(); }
  });

  box.querySelector('[data-sm="in"]').addEventListener('click', function () { stopSpin(); zoomAt(1.5, W / 2 + view.ox, H / 2 + view.oy); });
  box.querySelector('[data-sm="out"]').addEventListener('click', function () { stopSpin(); zoomAt(1 / 1.5, W / 2 + view.ox, H / 2 + view.oy); });
  box.querySelector('[data-sm="reset"]').addEventListener('click', function () { stopSpin(); Object.assign(view, START); showCard(null); redraw(); });
  var nb = box.querySelector('[data-sm="names"]');
  nb.addEventListener('click', function () { names = !names; nb.setAttribute('aria-pressed', String(names)); redraw(); });
  card.querySelector('.sm-close').addEventListener('click', function () { showCard(null); });

  readColours();
  if (window.ResizeObserver) new ResizeObserver(size).observe(canvas); else window.addEventListener('resize', size);
  size();
  // Colours follow the light/dark switch.
  new MutationObserver(function () { readColours(); redraw(); }).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
  if (window.matchMedia) window.matchMedia('(prefers-color-scheme: light)').addEventListener('change', function () { readColours(); redraw(); });
  if (window.IntersectionObserver) {
    new IntersectionObserver(function (en) {
      visible = en[0].isIntersecting;
      if (visible && spinning) requestAnimationFrame(spin);
    }).observe(canvas);
  }
})();
