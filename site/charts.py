"""Static SVG charts for the website: one renderer per chart type in charts.json.

Chart types (the reusable set a case can use):
  xy   dots with error bars, one or more series; `facets: true` stacks one panel per series
  sky  a to-scale map of the stars around the target on the TESS pixel grid

Colours come from CSS classes (s1, s2, ...), so light and dark themes are handled
by the stylesheet. Each data point carries data-* attributes for the hover layer
in static/app.js, and every chart also gets a plain data table (see table()).
"""
import html
import math

W = 460          # design width; charts scale with their container
FONT = 12.5


def esc(s):
    return html.escape(str(s), quote=True)


def nice_ticks(lo, hi, n=5):
    if hi <= lo:
        hi = lo + 1
    raw = (hi - lo) / max(n, 1)
    mag = 10 ** math.floor(math.log10(raw))
    step = min((1, 2, 2.5, 5, 10), key=lambda m: abs(m * mag - raw)) * mag
    start = math.ceil(lo / step - 1e-9) * step
    ticks, v = [], start
    while v <= hi + step * 1e-6:
        ticks.append(0.0 if abs(v) < step * 1e-6 else v)
        v += step
    return ticks, step


def fmt(v, step):
    if step >= 1 and abs(step - round(step)) < 1e-9:
        return f'{v:,.0f}'.replace(',', ' ') if abs(v) >= 10000 else f'{v:.0f}'
    d = min(4, max(0, -math.floor(math.log10(step) + 1e-9))) if step < 1 else 0
    if abs(step * 10 ** d - round(step * 10 ** d)) > 1e-6:
        d += 1
    return f'{v:.{d}f}'


def _minus(s):
    return s.replace('-', '−')


def _extent(series, key, err=False):
    vals = []
    for s in series:
        ys = s[key]
        es = s.get('e') if err else None
        for i, v in enumerate(ys):
            if v is None:
                continue
            e = (es[i] if es and es[i] is not None else 0) if err else 0
            vals += [v - e, v + e]
    return (min(vals), max(vals)) if vals else (0, 1)


def _panel(series_list, chart, x0, y0, pw, ph, xlim, ylim, xt, xstep, color_idx, show_x, out, label=None):
    def X(v):
        return x0 + (v - xlim[0]) / (xlim[1] - xlim[0]) * pw

    def Y(v):
        return y0 + ph - (v - ylim[0]) / (ylim[1] - ylim[0]) * ph

    yt, ystep = nice_ticks(ylim[0], ylim[1], 4 if ph < 150 else 5)
    for v in yt:
        if not (ylim[0] <= v <= ylim[1]):
            continue
        out.append(f'<line class="grid" x1="{x0}" x2="{x0 + pw}" y1="{Y(v):.1f}" y2="{Y(v):.1f}"/>')
        out.append(f'<text class="tick" x="{x0 - 7}" y="{Y(v) + 4:.1f}" text-anchor="end">{_minus(fmt(v, ystep))}</text>')
    for v in xt:
        if not (xlim[0] <= v <= xlim[1]):
            continue
        out.append(f'<line class="tickmark" x1="{X(v):.1f}" x2="{X(v):.1f}" y1="{y0 + ph}" y2="{y0 + ph + 4}"/>')
        if show_x:
            lab = f'{v:.0f}' if chart.get('xfmt') == 'year' else _minus(fmt(v, xstep))
            out.append(f'<text class="tick" x="{X(v):.1f}" y="{y0 + ph + 18}" text-anchor="middle">{lab}</text>')
    if chart.get('zero') and ylim[0] < 0 < ylim[1]:
        out.append(f'<line class="zero" x1="{x0}" x2="{x0 + pw}" y1="{Y(0):.1f}" y2="{Y(0):.1f}"/>')
    for m in chart.get('marks', []):
        if xlim[0] <= m['x'] <= xlim[1]:
            out.append(f'<line class="mark" x1="{X(m["x"]):.1f}" x2="{X(m["x"]):.1f}" y1="{y0}" y2="{y0 + ph}"/>')
            out.append(f'<text class="marklabel" x="{X(m["x"]) + 5:.1f}" y="{y0 + ph - 7}">{esc(m["label"])}</text>')
    out.append(f'<line class="axis" x1="{x0}" x2="{x0 + pw}" y1="{y0 + ph}" y2="{y0 + ph}"/>')
    if label:
        out.append(f'<text class="facet" x="{x0 + 6}" y="{y0 + 14}">{esc(label)}</text>')
    unit = chart.get('ylabel', '')
    for s, ci in zip(series_list, color_idx):
        n = len(s['x'])
        rad = 2.6 if n <= 80 else (2.1 if n <= 200 else 1.6)
        es = s.get('e')
        g = [f'<g class="s{ci}">']
        if es and n <= 260:
            for x, y, e in zip(s['x'], s['y'], es):
                if y is None or e is None or e <= 0:
                    continue
                g.append(f'<line class="err" x1="{X(x):.1f}" x2="{X(x):.1f}" y1="{Y(y - e):.1f}" y2="{Y(y + e):.1f}"/>')
        for i, (x, y) in enumerate(zip(s['x'], s['y'])):
            if y is None:
                continue
            e = es[i] if es and es[i] is not None else None
            tip = f'{esc(s["name"])}|{x:g}|{y:g}' + (f'|{e:g}' if e else '|')
            g.append(f'<circle class="pt" cx="{X(x):.1f}" cy="{Y(y):.1f}" r="{rad}" data-tip="{tip}"/>')
        g.append('</g>')
        out.append(''.join(g))


def xy(chart, cid):
    series = chart['series']
    facets = bool(chart.get('facets')) and len(series) > 1
    ml, mr, mt, mb = 64, 12, 10, 44
    pw = W - ml - mr
    xlo, xhi = _extent(series, 'x')
    pad = (xhi - xlo) * 0.03
    xlim = (xlo - pad, xhi + pad)
    xt, xstep = nice_ticks(xlim[0], xlim[1], 6)
    ylo, yhi = _extent(series, 'y', err=True)
    if chart.get('zero'):
        ylo, yhi = min(ylo, 0), max(yhi, 0)
    pad = (yhi - ylo) * 0.08 or 1
    ylim = (ylo - pad, yhi + pad)
    out = []
    if facets:
        ph, gap = 104, 12
        H = mt + len(series) * ph + (len(series) - 1) * gap + mb
        for i, s in enumerate(series):
            _panel([s], chart, ml, mt + i * (ph + gap), pw, ph, xlim, ylim, xt, xstep, [1],
                   i == len(series) - 1, out, label=s['name'])
    else:
        ph = 236
        H = mt + ph + mb
        _panel(series, chart, ml, mt, pw, ph, xlim, ylim, xt, xstep, list(range(1, len(series) + 1)), True, out)
    out.append(f'<text class="axislabel" x="{ml + pw / 2}" y="{H - 6}" text-anchor="middle">{esc(chart.get("xlabel", ""))}</text>')
    out.append(f'<text class="axislabel" transform="translate(12 {mt + (H - mt - mb) / 2}) rotate(-90)" text-anchor="middle">{esc(chart.get("ylabel", ""))}</text>')
    desc = f'{chart["title"]}. {chart.get("caption", "")}'
    svg = (f'<svg class="chart" viewBox="0 0 {W} {H}" role="img" aria-labelledby="{cid}-t {cid}-d" '
           f'data-xlabel="{esc(chart.get("xlabel", ""))}" data-ylabel="{esc(chart.get("ylabel", ""))}">'
           f'<title id="{cid}-t">{esc(chart["title"])}</title><desc id="{cid}-d">{esc(desc)}</desc>'
           + ''.join(out) + '</svg>')
    legend = ''
    if len(series) > 1 and not facets:
        legend = '<ul class="legend">' + ''.join(
            f'<li><span class="swatch s{i + 1}" aria-hidden="true"></span>{esc(s["name"])}</li>'
            for i, s in enumerate(series)) + '</ul>'
    return svg, legend


def star_r(g):
    return max(1.8, min(11.0, 2.0 + (19.5 - g) * 1.05))


def sky(chart, cid):
    R = chart.get('radius', 60)
    S, m = W, 26
    half = (S - 2 * m) / 2
    cx = cy = S / 2
    k = half / R

    def X(dx):          # east is to the left, as on the sky
        return cx - dx * k

    def Y(dy):
        return cy - dy * k

    out = [f'<clipPath id="{cid}-clip"><rect x="{m}" y="{m}" width="{2 * half}" height="{2 * half}"/></clipPath>',
           f'<rect class="skybg" x="{m}" y="{m}" width="{2 * half}" height="{2 * half}" rx="4"/>',
           f'<g clip-path="url(#{cid}-clip)">']
    px = chart.get('pixel_arcsec', 21)
    n = int(R / px) + 2
    for i in range(-n, n + 1):
        v = (i + 0.5) * px
        out.append(f'<line class="pixgrid" x1="{X(v):.1f}" x2="{X(v):.1f}" y1="{m}" y2="{S - m}"/>')
        out.append(f'<line class="pixgrid" y1="{Y(v):.1f}" y2="{Y(v):.1f}" x1="{m}" x2="{S - m}"/>')
    out.append(f'<rect class="pixhi" x="{X(px / 2):.1f}" y="{Y(px / 2):.1f}" width="{px * k:.1f}" height="{px * k:.1f}"/>')
    stars = sorted(chart['stars'], key=lambda s: s['g'])
    for s in stars:
        role = s.get('role', 'neighbour')
        r = star_r(s['g'])
        sep = math.hypot(s['dx'], s['dy'])
        name = {'target': 'Target star', 'culprit': 'Real source of the dip'}.get(role, 'Neighbour')
        tip = f'{name}|Gaia G {s["g"]:.1f}|{sep:.0f}" from target'
        out.append(f'<circle class="star {role} pt" cx="{X(s["dx"]):.1f}" cy="{Y(s["dy"]):.1f}" r="{r:.1f}" data-tip2="{esc(tip)}"/>')
    for p in chart.get('points', []):
        x, y = X(p['dx']), Y(p['dy'])
        out.append(f'<path class="cen pt" d="M{x - 4:.1f} {y:.1f}h8M{x:.1f} {y - 4:.1f}v8" data-tip2="{esc("Missing light, " + p.get("label", ""))}|{math.hypot(p["dx"], p["dy"]):.0f}&quot; from target|"/>')
    out.append('</g>')
    for s in stars:
        if s.get('role') in ('target', 'culprit'):
            r = star_r(s['g']) + 5
            x, y = X(s['dx']), Y(s['dy'])
            out.append(f'<circle class="ring {s["role"]}" cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}"/>')
            lab = 'target' if s['role'] == 'target' else 'real source'
            anchor, lx = ('start', x + r + 5) if x < S * 0.62 else ('end', x - r - 5)
            ly = y - r - 3 if s['role'] == 'target' else y + r + 14
            out.append(f'<text class="starlabel" x="{lx:.1f}" y="{ly:.1f}" text-anchor="{anchor}">{lab}</text>')
    # scale bar and compass
    bar = px * k
    out.append(f'<line class="axis" x1="{m + 10}" x2="{m + 10 + bar:.1f}" y1="{S - m - 12}" y2="{S - m - 12}"/>')
    out.append(f'<text class="tick" x="{m + 10}" y="{S - m - 18}">1 TESS pixel = {px}″</text>')
    out.append(f'<text class="tick" x="{cx}" y="{m - 8}" text-anchor="middle">North</text>')
    out.append(f'<text class="tick" x="{m - 6}" y="{cy}" text-anchor="middle" transform="rotate(-90 {m - 6} {cy})">East</text>')
    desc = f'{chart["title"]}. {chart.get("caption", "")}'
    svg = (f'<svg class="chart sky" viewBox="0 0 {S} {S}" role="img" aria-labelledby="{cid}-t {cid}-d">'
           f'<title id="{cid}-t">{esc(chart["title"])}</title><desc id="{cid}-d">{esc(desc)}</desc>'
           + ''.join(out) + '</svg>')
    items = ['<li><span class="swatch star-target" aria-hidden="true"></span>Target</li>',
             '<li><span class="swatch star-neighbour" aria-hidden="true"></span>Other Gaia stars (bigger = brighter)</li>']
    if any(s.get('role') == 'culprit' for s in stars):
        items.insert(1, '<li><span class="swatch star-culprit" aria-hidden="true"></span>Real source</li>')
    if chart.get('points'):
        items.append('<li><span class="swatch cross" aria-hidden="true">+</span>Where the light goes missing, per sector</li>')
    return svg, '<ul class="legend">' + ''.join(items) + '</ul>'


def table(chart):
    """Plain-HTML data table behind each chart (accessible alternative)."""
    if chart['type'] == 'sky':
        rows = ''.join(
            f'<tr><td>{esc(s.get("role", "neighbour"))}</td><td>{s["dx"]:.1f}</td><td>{s["dy"]:.1f}</td>'
            f'<td>{math.hypot(s["dx"], s["dy"]):.1f}</td><td>{s["g"]:.2f}</td></tr>'
            for s in sorted(chart['stars'], key=lambda s: math.hypot(s['dx'], s['dy'])))
        return ('<table class="data"><thead><tr><th>Star</th><th>East (″)</th><th>North (″)</th>'
                '<th>Distance (″)</th><th>Gaia G</th></tr></thead><tbody>' + rows + '</tbody></table>')
    rows = []
    for s in chart['series']:
        es = s.get('e') or [None] * len(s['x'])
        for x, y, e in zip(s['x'], s['y'], es):
            if y is None:
                continue
            rows.append(f'<tr><td>{esc(s["name"])}</td><td>{x:g}</td><td>{y:g}</td><td>{"" if e is None else f"{e:g}"}</td></tr>')
    return (f'<table class="data"><thead><tr><th>Series</th><th>{esc(chart.get("xlabel", "x"))}</th>'
            f'<th>{esc(chart.get("ylabel", "y"))}</th><th>± (1σ)</th></tr></thead><tbody>' + ''.join(rows) + '</tbody></table>')


def render(chart, cid):
    svg, legend = (sky if chart['type'] == 'sky' else xy)(chart, cid)
    return {'svg': svg, 'legend': legend, 'table': table(chart), 'title': chart['title'],
            'caption': chart.get('caption', ''), 'id': cid, 'type': chart['type'],
            'npoints': sum(len(s['x']) for s in chart.get('series', [])) or len(chart.get('stars', []))}


def funnel(stages, cid):
    """Horizontal bars on a log scale: how many stars or signals remain at each stage."""
    rowh, lab = 42, 0
    H = len(stages) * rowh + 6
    top = max(s['n'] for s in stages)
    lmax = math.log10(top + 1)
    out = []
    for i, s in enumerate(stages):
        y = i * rowh
        w = (math.log10(s['n'] + 1) / lmax) * (W - 8) if s['n'] > 0 else 0
        out.append(f'<text class="flabel" x="0" y="{y + 13}">{esc(s["label"])}</text>')
        out.append(f'<rect class="ftrack" x="0" y="{y + 19}" width="{W - 8}" height="14" rx="4"/>')
        if w > 0:
            out.append(f'<rect class="fbar" x="0" y="{y + 19}" width="{max(w, 6):.1f}" height="14" rx="4"/>')
        out.append(f'<text class="fnum" x="{W - 8}" y="{y + 13}" text-anchor="end">{s["n"]:,}</text>')
    desc = '; '.join(f'{s["label"]}: {s["n"]:,}' for s in stages)
    return (f'<svg class="chart funnel" viewBox="0 0 {W} {H}" role="img" aria-label="{esc(desc)}">'
            + ''.join(out) + '</svg>')
