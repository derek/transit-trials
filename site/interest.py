"""Order cases by how interesting they are, from each case's own file (weights in site/content/interest.yaml).

Nothing here is kept by hand: a case moves when its file changes. Each case gets a list of plain reasons with
their points, so the page can show why it sits where it does.
"""
import re


class InterestError(ValueError):
    pass


def _num(text):
    m = re.search(r'(\d[\d,]*\.?\d*)', str(text))
    return float(m.group(1).replace(',', '')) if m else None


def _fact(c, *labels):
    for f in c.get('facts', []):
        for lab in labels:
            if f['label'].lower().startswith(lab):
                return f['value']
    return None


def planet_probability(c):
    """The planet probability the site judges by: the mean over five or more runs, otherwise the worst run."""
    tri = c.get('tri')
    if not tri or not tri.get('sets') or c['kind'] not in ('planet-candidate', 'single-transit'):
        return None
    f = tri['head']['vals']['fpp']
    fpp = sum(f) / len(f) if len(f) >= 5 else max(f)
    return max(0.0, 1.0 - fpp)


def extras(c):
    """The extra things a case's facts show, as {key: plain reason}."""
    out = {}
    if c['kind'] == 'triple-star' and _fact(c, 'outer orbit'):
        out['third_star_orbit'] = 'we measured the third star\'s orbit'
    if c.get('orbit_sim'):
        out['orbit_model'] = 'one model of all three orbits fits every eclipse'
    lit = c.get('literature')
    if lit and not lit.get('items'):
        out['nothing_earlier'] = 'no earlier work found on this star'
    if c['kind'] in ('planet-candidate', 'single-transit'):
        sun = _fact(c, 'sunlight received')
        if sun is not None and _num(sun) is not None and 0.25 <= _num(sun) <= 2:
            out['temperate'] = 'gets about as much sunlight as Earth'
        size = _fact(c, 'size')
        if size is not None and 'earth radii' in str(size).lower() and _num(size) is not None and _num(size) < 4:
            out['small'] = 'under 4 times Earth\'s size'
        per = _fact(c, 'period estimate', 'period')
        if per is not None and _num(per) is not None and _num(per) >= 30:
            out['long_orbit'] = 'an orbit of 30 days or more'
    return out


def score(c, cfg):
    """Total points and the reasons behind them, in the order of weight."""
    parts = []
    parts.append((cfg['status'][c['verdict']], 'status: ' + c['verdict_info']['label']))
    parts.append((cfg['origin'][c['origin']], 'origin: ' + c['origin_info']['label']))
    parts.append((cfg['kind'][c['kind']], 'kind: ' + c['kind_label']))
    p = planet_probability(c)
    if p is not None:
        parts.append((round(cfg['planet_probability'] * p, 1), f'planet probability {p:.1%}'))
    for key, why in extras(c).items():
        parts.append((cfg['extras'][key], why))
    cav = sum(1 for t in c['tests'] if t['outcome'] == 'caveat')
    fail = sum(1 for t in c['tests'] if t['outcome'] == 'fail')
    if cav:
        parts.append((cfg['per_caveat'] * cav, f'{cav} test{"s" if cav > 1 else ""} only just passed'))
    if fail:
        parts.append((cfg['per_fail'] * fail, f'{fail} test{"s" if fail > 1 else ""} failed'))
    nudge = (cfg.get('nudges') or {}).get(c['number'])
    if nudge:
        if not str(nudge.get('why', '')).strip() or not isinstance(nudge.get('points'), (int, float)):
            raise InterestError(f'site/content/interest.yaml: the nudge for {c["number"]} needs points and a why')
        parts.append((nudge['points'], 'adjusted by hand: ' + nudge['why']))
    parts = [(pts, why) for pts, why in parts if pts]
    return round(sum(pts for pts, _ in parts), 1), parts


def rank(cases, cfg):
    """Sets c['interest'] = {points, parts, place} on every case. Ruled-out cases come after all others;
    ties go to the lower case number."""
    for k in cfg.get('nudges') or {}:
        if k not in {c['number'] for c in cases}:
            raise InterestError(f'site/content/interest.yaml: nudge for "{k}", which is not a case number')
    for c in cases:
        pts, parts = score(c, cfg)
        c['interest'] = {'points': pts, 'parts': parts}
    order = sorted(cases, key=lambda c: (c['verdict'] == 'convicted', -c['interest']['points'], c['number']))
    for i, c in enumerate(order, 1):
        c['interest']['place'] = i
    return order
