/* Nested-orbits player for a system of three or more stars (cases/TTC-NNNN/system-sim.json).
   Sky views from the file's overview, then one canvas per level, each at its real relative speed. */
(function () {
  'use strict';
  var host = document.getElementById('system-sim');
  if (!host) return;
  var TAU = 2 * Math.PI;
  var REDUCED = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  function el(tag, cls, html) { var e = document.createElement(tag); if (cls) e.className = cls; if (html != null) e.innerHTML = html; return e; }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function kep(M, e) { var E = M; for (var i = 0; i < 8; i++) E = E - (E - e * Math.sin(E) - M) / (1 - e * Math.cos(E)); return [Math.cos(E) - e, Math.sqrt(1 - e * e) * Math.sin(E)]; }
  function fmt(d) { if (d < 1.5) return (d * 24).toFixed(1) + ' hours'; if (d < 400) return d.toFixed(1) + ' days'; var y = d / 365.25; if (y < 1000) return y.toFixed(1) + ' years'; return Math.round(y).toLocaleString() + ' years'; }
  function dot(x, y, r, c, label, dx, dy, anchor) { return '<circle cx="' + x + '" cy="' + y + '" r="' + r + '" fill="' + c + '"/><text x="' + (x + dx) + '" y="' + (y + dy) + '" fill="#e9edf6" font-size="11" text-anchor="' + (anchor || 'start') + '">' + esc(label) + '</text>'; }
  function ring(x, y, r) { return '<circle cx="' + x + '" cy="' + y + '" r="' + r + '" fill="none" stroke="#2a3550" stroke-dasharray="3 3"/>'; }
  function line(x1, y1, x2, y2) { return '<line x1="' + x1 + '" y1="' + y1 + '" x2="' + x2 + '" y2="' + y2 + '" stroke="#2a3550"/>'; }
  function txt(x, y, s, anchor) { return '<text x="' + x + '" y="' + y + '" fill="#a9b4cb" font-size="11"' + (anchor ? ' text-anchor="' + anchor + '"' : '') + '>' + esc(s) + '</text>'; }
  function fig(title, sub, body, scale) {
    var f = el('figure');
    f.innerHTML = '<svg viewBox="0 0 300 300" role="img" aria-label="' + esc(title) + '">' + body + txt(12, 288, scale) + '</svg><figcaption class="small"><b>' + esc(title) + '</b><br>' + esc(sub) + '</figcaption>';
    return f;
  }

  function start(D) {
    var ov = D.overview, g1 = ov.group1, fld = ov.field;
    // sky views (east is left)
    var rad = Math.PI / 180, s = 1.75, cx = 230, cy = 230;
    var gx = cx - fld.sep_arcsec * Math.sin(fld.pa_deg * rad) * s, gy = cy - fld.sep_arcsec * Math.cos(fld.pa_deg * rad) * s;
    var b1 = dot(cx, cy, 5, '#f5c26b', 'group 1: four stars', -10, 18, 'end') + dot(gx, gy, 4, '#ff8a5b', 'group 2: three stars', 8, -8) + line(cx, cy, gx, gy) +
      txt((cx + gx) / 2 + 10, (cy + gy) / 2 + 14, fld.sep_arcsec + '" (' + fld.au.toLocaleString() + ' AU)') + txt(12, 20, 'N up, E left');
    var k = 100, sx = 150 - g1.star4_sep * Math.sin(g1.star4_pa * rad) * k, sy = 200 - g1.star4_sep * Math.cos(g1.star4_pa * rad) * k;
    var b2 = ring(150, 200, 22) + dot(150, 200, 5, '#f5c26b', 'the three tight stars', 10, 22) + txt(150, 170, '17.4 d pair + 505 d third body', 'middle') +
      dot(sx, sy, 4, '#d96a3a', 'star 4, red dwarf', 18, 4) + line(150, 200, sx, sy) + txt((150 + sx) / 2 + 8, (200 + sy) / 2 + 40, g1.star4_sep + '" (' + g1.star4_au + ' AU)');
    var bx = 150 - 0.429 * 210, by = 150 + 0.0385 * 210;
    var b3 = dot(150, 150, 5, '#ff8a5b', 'A', 10, 4) + ring(150, 150, 26) + dot(176, 135, 3, '#ffb89c', "A's companion, 477 d", 6, -2) + dot(bx, by, 5, '#ff8a5b', 'B', -10, 4, 'end') + line(150, 150, bx, by) +
      txt(150 + (bx - 150) / 2, 172, ov.group2.b_sep + '" (' + ov.group2.b_au + ' AU)', 'middle');
    var sky = el('div', 'sysgrid');
    sky.appendChild(fig('Whole field', 'Two groups, 114 arcseconds apart', b1, 'dots not to scale'));
    sky.appendChild(fig('Group 1, zoomed in', 'Four stars: the tight pair, a third on 505 d, and star 4 (probably bound)', b2, 'about 2.6 arcseconds across'));
    sky.appendChild(fig('Group 2, zoomed in', "Three stars: A with a 477 d companion, and twin B (preprint candidate, checked in Gaia DR4)", b3, 'about 1.2 arcseconds across'));
    host.appendChild(sky);
    var tb = '<table><tr><th>#</th><th>Star</th><th>How we know</th><th>Confidence</th></tr>';
    D.stars.forEach(function (r) { tb += '<tr><td>' + r.map(esc).join('</td><td>') + '</td></tr>'; });
    host.appendChild(el('div', 'small', tb + '</table>'));
    // controls
    var ctl = el('div', 'sysctl', '<button type="button" class="btn primary" data-sys="play" aria-pressed="false">Pause</button><label>Time speed <input data-sys="speed" type="range" min="-1" max="8" step="0.01" value="1.5"></label><span data-sys="rate" class="small"></span>');
    host.appendChild(ctl);
    var grid = el('div', 'sysgrid'); host.appendChild(grid);
    var P = D.panels;
    P.forEach(function (p, i) {
      var d = el('div', 'syspn');
      d.innerHTML = '<b>' + esc(p.title) + '</b> <span class="small">(' + (p.fit ? 'fitted' : 'estimate') + ')</span><div class="small">' + esc(p.sub) + '</div><canvas width="520" height="360" role="img" aria-label="' + esc(p.title) + '"></canvas>' +
        '<div class="small">One orbit: ' + fmt(p.P) + '; size about ' + (p.a >= 100 ? Math.round(p.a).toLocaleString() : p.a.toPrecision(2)) + ' AU. <span class="sysnow"></span></div>';
      grid.appendChild(d); p.cv = d.querySelector('canvas'); p.now = d.querySelector('.sysnow'); p.ph = i * 1.3;
    });
    var t = 0, play = !REDUCED, last = 0;
    var btn = ctl.querySelector('[data-sys=play]'), sp = ctl.querySelector('[data-sys=speed]'), rd = ctl.querySelector('[data-sys=rate]');
    btn.textContent = play ? 'Pause' : 'Play';
    function draw(p) {
      var c = p.cv, x = c.getContext('2d'), W = c.width, H = c.height; x.clearRect(0, 0, W, H);
      var pos = kep(TAU * (t / p.P) + p.ph, p.e);
      var rx = pos[0] * Math.cos(p.w) - pos[1] * Math.sin(p.w), ry = pos[0] * Math.sin(p.w) + pos[1] * Math.cos(p.w);
      var f2 = p.m1 / (p.m1 + p.m2), f1 = -p.m2 / (p.m1 + p.m2), sc = (H * 0.42) / (1 + p.e), cx = W / 2, cy = H / 2;
      x.strokeStyle = '#2a3550'; x.lineWidth = 1;
      [f1, f2].forEach(function (f) {
        x.beginPath();
        for (var k = 0; k <= 120; k++) { var q = kep(TAU * k / 120, p.e), qx = q[0] * Math.cos(p.w) - q[1] * Math.sin(p.w), qy = q[0] * Math.sin(p.w) + q[1] * Math.cos(p.w); var X = cx + f * qx * sc, Y = cy + f * qy * sc; k ? x.lineTo(X, Y) : x.moveTo(X, Y); }
        x.stroke();
      });
      function star(sx, sy, col, r, lab, halo) {
        if (halo) { x.strokeStyle = '#3a4a70'; x.setLineDash([3, 3]); x.beginPath(); x.arc(sx, sy, r + 9, 0, TAU); x.stroke(); x.setLineDash([]); }
        x.fillStyle = col; x.beginPath(); x.arc(sx, sy, r, 0, TAU); x.fill();
        x.fillStyle = '#e9edf6'; x.font = '12px system-ui'; var right = sx > W - 90; x.textAlign = right ? 'right' : 'left'; x.fillText(lab, sx + (right ? -r - 6 : r + 6), sy - r - 4);
      }
      star(cx + f1 * rx * sc, cy + f1 * ry * sc, p.c1, p.m1 > 1 ? 8 : 7 * Math.sqrt(p.m1 / 0.7), p.l1, p.halo);
      star(cx + f2 * rx * sc, cy + f2 * ry * sc, p.c2, p.both ? 7 : 6 * Math.sqrt(p.m2 / 0.7) + 1.5, p.l2, false);
      var n = t / p.P; p.now.textContent = n >= 1 ? n.toFixed(n < 10 ? 1 : 0) + ' orbits so far' : (n * 100).toFixed(n < 0.1 ? 2 : 0) + '% of one orbit';
    }
    function frame(ts) {
      if (!last) last = ts; var dt = (ts - last) / 1000; last = ts; var rate = Math.pow(10, +sp.value);
      if (play) t += rate * dt;
      rd.textContent = fmt(rate) + ' of real time per second; elapsed ' + fmt(t);
      P.forEach(draw); requestAnimationFrame(frame);
    }
    btn.addEventListener('click', function () { play = !play; btn.textContent = play ? 'Pause' : 'Play'; btn.setAttribute('aria-pressed', String(!play)); });
    host._system = { panels: P };   // for tests
    requestAnimationFrame(frame);
  }
  fetch(host.dataset.src).then(function (r) { return r.json(); }).then(start).catch(function () { host.hidden = true; });
})();
