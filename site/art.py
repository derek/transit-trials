"""Artist's impressions for the case pages, drawn from each case's own numbers.

One SVG per case, written by the site build (no network, no image model, nothing random between
builds: the star field is seeded by the TIC number).

What is real and what is imagined is tracked while drawing, and the caption says both:
  * real: the star's colour (from its temperature), how big the bodies are next to each other,
    how many stars there are, and how warm a candidate would be (from its orbit).
  * imagined: surfaces, cloud bands, the viewpoint. Nobody has seen any of these objects as more
    than a point of light.

Where the numbers come from, first match wins:
  1. `art:` in case.yaml (optional): `scene`, `stars: [{teff, radius, mass, unseen}]`, `source`.
  2. `data/star.json` in the case folder (the toolkit's star fit: Teff, radius, mass).
  3. The case's own facts ("0.70 solar radii", "K dwarf", "1.64 Earth radii", "13.17 days").
  4. A neutral default, and the caption then says that part is a guess.

The verdict changes the picture: an unconfirmed or weak candidate is labelled "if it is there", and a ruled-out
case shows what the signal turned out to be, not the planet it is not.
"""
import json
import math
import os
import random
import re
from html import escape

W, H = 1200, 560
SCENES = ('planet', 'pair', 'triple', 'quad', 'background', 'dust')
RSUN_AU = 0.00465047
REARTH_RSUN = 0.0091577


class ArtError(Exception):
    pass


# ---------- numbers ----------
def _num(s):
    return float(str(s).replace(',', ''))


TYPE_TEFF = (            # plain-language star types used in the facts, coolest words first
    (r'\bM\d? ?(red )?dwarf|red dwarf', 3300), (r'K[- ]type giant', 4700), (r'K[- ]type dwarf|K dwarf|orange dwarf', 4700),
    (r'F/G', 6000), (r'G[- ]type|G dwarf|Sun-like', 5750), (r'F[- ]type', 6500),
)


def ms_radius(teff):
    """Rough size of an ordinary (main-sequence) star of this temperature, in Suns."""
    if teff < 3900:
        return max(0.1, 0.6 * (teff / 3900.0) ** 4)
    return (teff / 5772.0) ** 1.6


def ms_mass(teff):
    return max(0.08, ms_radius(teff) ** 1.1)


def mass_teff(mass):
    return 5772.0 * mass ** 0.55 if mass > 0.6 else 3900.0 * (mass / 0.6) ** 0.25


def star_from_case(c, case_dir):
    """The host (or brightest) star: {teff, radius, mass, how: {key: 'measured'|'type'|'guess'}}."""
    s, how = {}, {}
    sj = os.path.join(case_dir, 'data', 'star.json') if case_dir else None
    if sj and os.path.exists(sj):
        d = json.load(open(sj, encoding='utf-8'))
        mid = lambda v: v[1] if isinstance(v, list) and len(v) == 3 else v
        m = re.match(r'([\d.]+)', str((d.get('inputs') or {}).get('Teff', '')))
        if m:
            s['teff'], how['teff'] = float(m.group(1)), 'measured'
        for key, name in (('R_sun', 'radius'), ('M_sun', 'mass')):
            if isinstance(mid(d.get(key)), (int, float)):
                s[name], how[name] = float(mid(d[key])), 'measured'
    rows = [f for f in c.get('facts', []) + (c.get('star') or {}).get('rows', [])
            if re.search(r'star|type', str(f.get('label', '')), re.I) and not re.search(r'density|source|culprit', str(f.get('label', '')), re.I)]
    text = ' ; '.join(str(f.get('value', '')) for f in rows)
    if 'teff' not in s:
        m = re.search(r'(?:([\d,]{4,6})\s*(?:-|–|to)\s*)?([\d,]{4,6}) K\b', text)
        if m:       # a range ("6,100-6,500 K") is drawn at its middle
            s['teff'] = (_num(m.group(1)) + _num(m.group(2))) / 2 if m.group(1) else _num(m.group(2))
            how['teff'] = 'measured'
        else:
            for pat, t in TYPE_TEFF:
                if re.search(pat, text, re.I):
                    s['teff'], how['teff'] = t, 'type'
                    break
    if 'radius' not in s:
        m = re.search(r'([\d.]+)(?: ± [\d.]+)? (?:solar|Sun) radii', text)
        if m:
            s['radius'], how['radius'] = float(m.group(1)), 'measured'
    if 'mass' not in s:
        m = re.search(r'([\d.]+)(?: ± [\d.]+)? (?:solar|Sun) masses', text)
        if m:
            s['mass'], how['mass'] = float(m.group(1)), 'measured'
    return fill_star(s, how)


def fill_star(s, how=None):
    how = dict(how or {k: 'measured' for k in s if k in ('teff', 'radius', 'mass')})
    s = dict(s)
    if 'teff' not in s:
        if 'mass' in s:
            s['teff'], how['teff'] = mass_teff(s['mass']), 'estimate'
        else:
            s['teff'], how['teff'] = 5772.0, 'guess'
    if 'radius' not in s:
        s['radius'] = s['mass'] ** 0.9 if 'mass' in s else ms_radius(s['teff'])
        how['radius'] = 'estimate' if how['teff'] != 'guess' else 'guess'
    if 'mass' not in s:
        s['mass'], how['mass'] = ms_mass(s['teff']), 'estimate'
    s['how'] = how
    return s


def fact(c, label_pat, value_pat):
    for f in c.get('facts', []):
        if re.search(label_pat, str(f.get('label', '')), re.I):
            m = re.search(value_pat, str(f.get('value', '')) + ' ; ' + str(f.get('note', '')))
            if m:
                return m
    return None


def planet_from_case(c, star):
    """Size, period and warmth of a candidate, from the facts. Missing pieces stay missing."""
    p = {}
    m = fact(c, r'^size', r'([\d.]+)(?: ± [\d.]+)?(?: \([^)]*\))?(?: to [\d.]+)? Earth radii')
    if m:
        p['radius'] = float(m.group(1))
    m = fact(c, r'^period', r'([\d.]+)(?: ± [\d.]+)? days')
    if m:
        p['period'] = float(m.group(1))
    m = fact(c, r'sunlight|temperature', r'([\d,]+) K\b')
    if m:
        p['teq'], p['teq_how'] = _num(m.group(1)), 'measured'
    if 'period' in p:       # Kepler's third law: how far out an orbit of this length is
        p['a_au'] = (star['mass'] * (p['period'] / 365.25) ** 2) ** (1 / 3.0)
        p['a_over_r'] = p['a_au'] / (star['radius'] * RSUN_AU)
        if 'teq' not in p:
            p['teq'] = star['teff'] * math.sqrt(1 / (2 * p['a_over_r']))
            p['teq_how'] = 'estimate'
    return p


def round_sig(x, n=2):
    if abs(x) < 100:
        return int(round(x))
    k = 10 ** (int(math.floor(math.log10(abs(x)))) - n + 1)
    return int(round(x / k) * k)


def warmth(teq):
    if teq is None:
        return 'unknown'
    return 'cold' if teq < 200 else 'temperate' if teq < 330 else 'warm' if teq < 900 else 'hot' if teq < 1500 else 'scorching'


def size_class(r):
    if r is None:
        return 'unknown'
    return 'rocky' if r < 1.8 else 'subneptune' if r < 4 else 'neptune' if r < 8 else 'giant'


SIZE_WORDS = {'rocky': 'a rocky world a bit bigger than Earth', 'subneptune': 'a small gas-wrapped world, between Earth and Neptune in size',
              'neptune': 'a Neptune-to-Saturn sized world', 'giant': 'a gas giant about the size of Jupiter', 'unknown': 'a world of unknown size'}


def size_words(cls, r):
    """The caption's size phrase. A rocky world is worded from its measured radius, so a body smaller than
    Earth is never called bigger (TTC-0025, 0.77 Earth radii)."""
    if cls == 'rocky' and r is not None:
        if r < 0.9:
            return 'a rocky world a little smaller than Earth'
        if r < 1.15:
            return 'a rocky world about the size of Earth'
    if cls == 'giant' and r is not None:     # Saturn is 9.4 and Jupiter 11.2 Earth radii (TTC-0012 at 8.5, TTC-0015 at 18)
        if r < 9.5:
            return 'a gas giant about the size of Saturn'
        if r < 13.5:
            return 'a gas giant about the size of Jupiter'
        if r < 15:
            return 'a gas giant a little bigger than Jupiter'
        return 'a gas giant much bigger than Jupiter, larger than almost any known planet'
    return SIZE_WORDS[cls]


WARM_WORDS = {'cold': 'cold', 'temperate': 'temperate', 'warm': 'warm', 'hot': 'hot', 'scorching': 'scorching', 'unknown': ''}


# ---------- colour ----------
def blackbody(teff):
    t = max(1500.0, min(12000.0, teff)) / 100.0
    if t <= 66:
        r, g = 255.0, 99.47 * math.log(t) - 161.12
        b = 0.0 if t <= 19 else 138.52 * math.log(t - 10) - 305.04
    else:
        r, g, b = 329.7 * (t - 60) ** -0.1332, 288.12 * (t - 60) ** -0.0755, 255.0
    return tuple(max(0.0, min(255.0, v)) for v in (r, g, b))


def star_rgb(teff):
    """Blackbody colour, pushed a little away from white so cool and hot stars read differently."""
    return tuple(max(0.0, min(255.0, 255 - (255 - v) * 2.1)) for v in blackbody(teff))


def mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def hexc(c):
    return '#%02x%02x%02x' % tuple(int(round(max(0, min(255, v)))) for v in c)


WHITE, BLACK = (255, 255, 255), (0, 0, 0)
SOLAR_PLANETS = (('Mercury', 0.387, '#b9b2a8'), ('Venus', 0.723, '#e8cf9a'), ('Earth', 1.0, '#6fa8ff'), ('Mars', 1.524, '#d9764a'))

PLANET_PALETTES = {     # band colours, lightest first; picked by size class and warmth
    ('giant', 'cool'): ['#e9dcc3', '#c9a57a', '#f1e8d6', '#a9825c', '#dcc7a2'],
    ('giant', 'warm'): ['#d9b58a', '#a8683f', '#e6cfa6', '#7d4a30', '#c08a58'],
    ('giant', 'hot'): ['#8a4034', '#3a2030', '#c2603a', '#2a1826', '#a04c30'],
    ('neptune', 'cool'): ['#9fd0e6', '#5c9ccc', '#c2e3f0', '#3f78b0', '#7fb8dc'],
    ('neptune', 'warm'): ['#c9b79a', '#8d7f86', '#ddd0b8', '#6f6478', '#b09c88'],
    ('neptune', 'hot'): ['#8c4a58', '#4a2a44', '#b8664a', '#34203a', '#96503e'],
    ('subneptune', 'cool'): ['#8fd3d8', '#4f9fb8', '#b8e6e6', '#3d86a8', '#73bfd0'],
    ('subneptune', 'warm'): ['#b9a4c4', '#806d9c', '#d0c0d8', '#655684', '#9d88b0'],
    ('subneptune', 'hot'): ['#96586a', '#55325a', '#c07a52', '#3c2444', '#a2604a'],
    ('rocky', 'cool'): ['#8fa3ad', '#5e7480', '#a9b9bf', '#4a606c', '#7b909a'],
    ('rocky', 'warm'): ['#b08a68', '#7a5a44', '#c4a482', '#5e4434', '#9a765a'],
    ('earth', 'cool'): ['#2f6fc4', '#4a9a64', '#e8eef5', '#2a62b0', '#3f8f5a', '#dfe8f2'],
    ('rocky', 'hot'): ['#6a3c32', '#34201e', '#a8502a', '#221416', '#7c4030'],
}


# ---------- drawing ----------
class Canvas:
    def __init__(self, seed, h=H):
        self.h = h
        self.rng = random.Random(seed)
        self.defs, self.body, self.n = [], [], 0

    def uid(self, p):
        self.n += 1
        return f'{p}{self.n}'

    def add(self, s):
        self.body.append(s)

    def sky(self, hue):
        self.defs.append(
            '<linearGradient id="sky" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0a1022"/>'
            '<stop offset=".6" stop-color="#060914"/><stop offset="1" stop-color="#03050b"/></linearGradient>')
        self.add(f'<rect width="{W}" height="{self.h}" fill="url(#sky)"/>')
        for _ in range(3):      # faint coloured haze, so the sky is not flat
            g = self.uid('n')
            x, y, r = self.rng.uniform(0, W), self.rng.uniform(0, self.h), self.rng.uniform(260, 520)
            col = hexc(mix(hue, (90, 110, 200), self.rng.uniform(.3, .9)))
            self.defs.append(f'<radialGradient id="{g}"><stop offset="0" stop-color="{col}" stop-opacity=".13"/>'
                             f'<stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>')
            self.add(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.0f}" fill="url(#{g})"/>')
        dots = []
        for _ in range(260):
            x, y = self.rng.uniform(0, W), self.rng.uniform(0, self.h)
            r = self.rng.choice((.6, .7, .8, .9, 1.0, 1.2, 1.6))
            o = self.rng.uniform(.25, .95)
            col = self.rng.choice(('#ffffff', '#ffffff', '#cfe0ff', '#ffe9cf'))
            dots.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{col}" opacity="{o:.2f}"/>')
        self.add('<g>' + ''.join(dots) + '</g>')

    def star(self, cx, cy, r, teff, ghost=False, dim=1.0):
        col = star_rgb(teff)
        g, gl, f = self.uid('s'), self.uid('g'), self.uid('f')
        self.defs.append(
            f'<radialGradient id="{g}" cx=".42" cy=".4" r=".75"><stop offset="0" stop-color="{hexc(mix(col, WHITE, .62))}"/>'
            f'<stop offset=".5" stop-color="{hexc(mix(col, WHITE, .18))}"/><stop offset=".85" stop-color="{hexc(col)}"/>'
            f'<stop offset="1" stop-color="{hexc(mix(col, (150, 40, 0), .35))}"/></radialGradient>')
        self.defs.append(
            f'<radialGradient id="{gl}"><stop offset=".3" stop-color="{hexc(col)}" stop-opacity="{.55 * dim:.2f}"/>'
            f'<stop offset=".55" stop-color="{hexc(col)}" stop-opacity="{.16 * dim:.2f}"/>'
            f'<stop offset="1" stop-color="{hexc(col)}" stop-opacity="0"/></radialGradient>')
        if ghost:
            self.add(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r * 2.4:.1f}" fill="url(#{gl})" opacity=".45"/>')
            self.add(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="#05070f" opacity=".55"/>')
            self.add(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="url(#{g})" opacity=".22"/>')
            self.add(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r + 5:.1f}" fill="none" stroke="#e6ecfa" stroke-opacity=".7" '
                     f'stroke-width="2"/>')
            return
        self.add(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r * 2.6:.1f}" fill="url(#{gl})"/>')
        self.add(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="url(#{g})"/>')
        if r >= 30:     # mottled surface
            fr = max(.012, min(.09, 2.4 / r))
            dk = mix(col, (150, 50, 0), .6)
            self.defs.append(
                f'<filter id="{f}" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="{fr:.3f}" '
                f'numOctaves="4" seed="{self.rng.randint(1, 999)}"/><feColorMatrix values="0 0 0 0 {dk[0] / 255:.2f}  0 0 0 0 {dk[1] / 255:.2f}  0 0 0 0 {dk[2] / 255:.2f}  1.9 0 0 0 -.75"/>'
                f'<feComposite in2="SourceGraphic" operator="in"/></filter>')
            self.add(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="#000" filter="url(#{f})" opacity=".55"/>')

    def planet(self, cx, cy, r, look, light=(-1.0, -0.2), ghost=False, glow=None):
        """A lit globe. `look` = (size class, warmth). `light` points from the globe towards its star."""
        cls, warm = look
        tone = 'hot' if warm in ('hot', 'scorching') else 'warm' if warm == 'warm' else 'cool'
        pal = PLANET_PALETTES[(cls if cls != 'unknown' else 'subneptune', tone)]
        clip, sh, dm, at = self.uid('c'), self.uid('h'), self.uid('d'), self.uid('a')
        self.defs.append(f'<clipPath id="{clip}"><circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}"/></clipPath>')
        ln = math.hypot(*light) or 1
        lx, ly = light[0] / ln, light[1] / ln
        self.defs.append(
            f'<radialGradient id="{sh}" cx="{.5 + lx * .42:.2f}" cy="{.5 + ly * .42:.2f}" r=".95">'
            f'<stop offset="0" stop-color="#000" stop-opacity="0"/><stop offset=".45" stop-color="#000" stop-opacity=".12"/>'
            f'<stop offset=".78" stop-color="#02030a" stop-opacity=".8"/><stop offset="1" stop-color="#02030a" stop-opacity=".96"/></radialGradient>')
        self.defs.append(
            f'<filter id="{dm}" x="-10%" y="-10%" width="120%" height="120%"><feTurbulence type="fractalNoise" '
            f'baseFrequency="{.9 / r:.4f} {3.2 / r:.4f}" numOctaves="3" seed="{self.rng.randint(1, 999)}"/>'
            f'<feDisplacementMap in="SourceGraphic" scale="{r * .22:.1f}" xChannelSelector="R" yChannelSelector="G"/></filter>')
        parts = [f'<rect x="{cx - r:.1f}" y="{cy - r:.1f}" width="{2 * r:.1f}" height="{2 * r:.1f}" fill="{pal[0]}"/>']
        n = {'giant': 11, 'neptune': 7, 'subneptune': 5, 'rocky': 0, 'earth': 0}.get(cls, 5)
        if n:
            bands, y = [], cy - r * 1.2
            while y < cy + r * 1.2:
                h = r * 2.4 / n * self.rng.uniform(.5, 1.5)
                o = 1.0 if cls == 'giant' else .55
                bands.append(f'<rect x="{cx - r * 1.4:.1f}" y="{y:.1f}" width="{r * 2.8:.1f}" height="{h + 1:.1f}" '
                             f'fill="{self.rng.choice(pal[1:])}" opacity="{o}"/>')
                y += h
            parts.append(f'<g filter="url(#{dm})" transform="rotate({self.rng.uniform(-14, 14):.1f} {cx:.1f} {cy:.1f})">' + ''.join(bands) + '</g>')
        else:       # rocky: blotches, not bands
            blots = []
            for _ in range(16):
                a, d = self.rng.uniform(0, 6.283), self.rng.uniform(0, r)
                blots.append(f'<ellipse cx="{cx + d * math.cos(a):.1f}" cy="{cy + d * math.sin(a):.1f}" rx="{self.rng.uniform(.12, .4) * r:.1f}" '
                             f'ry="{self.rng.uniform(.08, .25) * r:.1f}" fill="{self.rng.choice(pal[1:])}" opacity=".7"/>')
            parts.append(f'<g filter="url(#{dm})">' + ''.join(blots) + '</g>')
        if tone == 'hot':       # the night side of a very hot world glows on its own
            parts.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="#ff6a2a" opacity="{.28 if warm == "scorching" else .14}"/>')
        parts.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r * 1.02:.1f}" fill="url(#{sh})"/>')
        rim = hexc(glow) if glow else '#bcd8ff'
        self.defs.append(f'<radialGradient id="{at}"><stop offset=".86" stop-color="{rim}" stop-opacity="0"/>'
                         f'<stop offset=".97" stop-color="{rim}" stop-opacity=".5"/><stop offset="1" stop-color="{rim}" stop-opacity="0"/></radialGradient>')
        op = ''
        self.add(f'<g{op}><g clip-path="url(#{clip})">' + ''.join(parts) + '</g>'
                 f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r * 1.06:.1f}" fill="url(#{at})"/></g>')

    def panel(self, x, y, w, h, title):
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="18" fill="#05070f" fill-opacity=".45" stroke="#e6ecfa" stroke-opacity=".3"/>')
        self.add(f'<text x="{x + 24}" y="{y + 36}" font-size="17" letter-spacing="2.5" fill="#e6ecfa" fill-opacity=".8">{title}</text>')

    def lens(self, cx, cy, r, from_xy):
        """A round close-up window, joined by a thin line to the small thing it enlarges. Returns its clip id."""
        clip = self.uid('l')
        self.defs.append(f'<clipPath id="{clip}"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath>')
        fx, fy = from_xy
        d = math.hypot(cx - fx, cy - fy) or 1
        ex, ey = cx - (cx - fx) / d * r, cy - (cy - fy) / d * r
        self.add(f'<line x1="{fx:.1f}" y1="{fy:.1f}" x2="{ex:.1f}" y2="{ey:.1f}" stroke="#e6ecfa" stroke-opacity=".55" stroke-width="1.5"/>')
        self.add(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#05070f"/>')
        return clip

    def lens_rim(self, cx, cy, r):
        self.add(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#e6ecfa" stroke-opacity=".7" stroke-width="2"/>')

    def marker(self, x, y, r):
        self.add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="none" stroke="#e6ecfa" stroke-opacity=".7" stroke-width="1.5"/>')

    def label(self, x, y, text, anchor='start', size=23):
        self.add(f'<text x="{x:.0f}" y="{y:.0f}" text-anchor="{anchor}" font-size="{size}" fill="#e6ecfa" fill-opacity=".9" '
                 f'paint-order="stroke" stroke="#05070f" stroke-width="5" stroke-opacity=".7">{escape(text)}</text>')

    def svg(self, title, desc):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {self.h}" width="{W}" height="{self.h}" role="img" '
                f'font-family="system-ui,-apple-system,Segoe UI,Helvetica,Arial,sans-serif">'
                f'<title>{escape(title)}</title><desc>{escape(desc)}</desc><defs>{"".join(self.defs)}</defs>'
                f'{"".join(self.body)}</svg>\n')


def star_px(radius, lo=95.0, hi=205.0, base=150.0):
    """Bigger stars are drawn bigger, but gently: pictures of different cases are not to one scale."""
    return max(lo, min(hi, base + 75.0 * math.log10(max(radius, .05))))


def describe_star(s):
    t = s['teff']
    word = 'orange-red' if t < 3900 else 'orange' if t < 5200 else 'yellow-white' if t < 6300 else 'white'
    return word, f'{int(round(t, -1)):,} K'


def colour_note(stars):
    hows = {s['how']['teff'] for s in stars}
    if hows == {'guess'}:
        return None
    if 'guess' in hows or 'estimate' in hows or 'type' in hows:
        return 'star colours follow their temperatures, some of them estimates'
    return 'star colour follows its temperature' if len(stars) == 1 else 'star colours follow their temperatures'


# ---------- scenes ----------
def scene_planet(cv, c, star, p):
    lead = c['verdict'] not in ('strong', 'survives', 'established')
    cls, warm = size_class(p.get('radius')), warmth(p.get('teq'))
    ratio = p['radius'] * REARTH_RSUN / star['radius'] if 'radius' in p else None
    imagined = 'imagined' + (', if it is there' if lead else '')

    # two framed panels, one comparison each; a third panel below holds the orbits
    for x, title in ((40, 'AGAINST ITS STAR'), (610, 'AGAINST EARTH')):
        cv.panel(x, 28, 550, 470, title)
    rs = min(150.0, star_px(star['radius']))
    sx, sy = 315.0, 250.0
    cv.star(sx, sy, rs, star['teff'])
    dot = max(1.6, rs * ratio) if ratio else 4.0
    dx, dy = sx + rs * .42, sy + rs * .18
    cv.add(f'<circle cx="{dx:.1f}" cy="{dy:.1f}" r="{dot:.1f}" fill="#06070c"/>')
    if dot < 12:
        cv.marker(dx, dy, dot + 9)
    if ratio:
        cv.label(sx, 468, 'Dark dot: its size against the star, to scale', 'middle', 21)
    r_p = min(125.0, 80.0 * p['radius']) if p.get('radius') else 120.0
    re_ = r_p / p['radius'] if p.get('radius') else 0.0
    earth = re_ >= 3
    gap = 50.0
    left = 885.0 - (2 * r_p + (gap + 2 * re_ if earth else 0)) / 2
    cv.planet(left + r_p, 240.0, r_p, (cls, warm), light=(-1, -.3), glow=star_rgb(star['teff']))
    if earth:       # Earth beside it, same scale and same style, standing on the same line
        cv.planet(left + 2 * r_p + gap + re_, 240.0 + r_p - re_, re_, ('earth', 'temperate'), light=(-1, -.3))
    cv.label(885, 440, c['name'] + (' beside Earth, to scale' if earth else ''), 'middle', 21)
    cv.label(885, 468, 'Its look is ' + imagined, 'middle', 19)
    name = c['name']
    strip = None
    if p.get('a_over_r'):       # two rows to one scale, full width: this system above, the inner Solar System below
        cv.panel(40, 514, 1120, 178, 'ORBITS, TO THE SAME SCALE')
        x0, x1 = 230.0, 1120.0
        ya, yb = 606.0, 652.0
        extent = max(p['a_au'] * 1.12, 0.45)                 # always wide enough to show Mercury
        scale = (x1 - x0 - 16) / extent                       # pixels per Earth-Sun distance
        widths = p['a_over_r'] / 2
        strip = f'{round_sig(widths) if widths >= 10 else round(widths, 1):g} star-widths'
        px = x0 + p['a_au'] * scale
        cv.add(f'<line x1="{px:.1f}" y1="{ya}" x2="{px:.1f}" y2="{yb}" stroke="#e6ecfa" stroke-opacity=".3" stroke-width="1.2" stroke-dasharray="2 5"/>')
        for y, lab in ((ya, 'This system'), (yb, 'Solar System')):
            cv.add(f'<line x1="{x0}" y1="{y}" x2="{x1}" y2="{y}" stroke="#e6ecfa" stroke-opacity=".3" stroke-width="1.2"/>')
            cv.label(x0 - 28, y + 7, lab, 'end', 20)
        cv.star(x0, ya, max(3.0, star['radius'] * RSUN_AU * scale), star['teff'], dim=.6)
        cv.add(f'<circle cx="{px:.1f}" cy="{ya}" r="5" fill="#e6ecfa"/>')
        cv.label(px, ya - 14, name, 'middle' if px < x1 - 90 else 'end', 17)
        cv.star(x0, yb, max(3.0, RSUN_AU * scale), 5772.0, dim=.6)
        for pname, a_p, col in SOLAR_PLANETS:
            if a_p <= extent:
                cv.add(f'<circle cx="{x0 + a_p * scale:.1f}" cy="{yb}" r="4.5" fill="{col}"/>')
                cv.label(x0 + a_p * scale, yb + 27, pname, 'middle', 17)
    real = []
    note = colour_note([star])
    if note:
        word, k = describe_star(star)
        real.append(f'the star\'s {word} colour (about {k})')
    if ratio and star['how']['radius'] == 'measured':
        real.append(f'the dark dot, which is the size {name} would be against its star ({p["radius"]:g} Earth radii against {star["radius"]:.2g} Sun radii)')
    cap = [f'What {name} might look like if it is a planet: {size_words(cls, p.get('radius'))}.']
    if real:
        cap.append('Drawn from the measurements: ' + ' and '.join(real) + '.')
    if p.get('teq'):
        cap.append(f'Its {WARM_WORDS[warm]} look comes from the temperature its orbit implies, roughly {round_sig(p["teq"] - 273.15):,} °C'
                   + (' (a rough estimate)' if p['teq_how'] == 'estimate' else '') + '.')
    if strip:
        au = p['a_au']
        cap.append(f'The bottom panel puts its orbit and the inner Solar System on one scale: it would sit about {strip} from its star, '
                   f'or {round_sig(au * 149.6) if au * 149.6 >= 10 else round(au * 149.6, 1):g} million km '
                   f'({au:.2g} of the Earth-Sun distance; Mercury sits at 0.39)'
                   + (', a rough estimate from a single dip.' if c['kind'] == 'single-transit' else ', worked out from the orbit\'s length and the star\'s mass.'))
    cap.append('Its clouds and colours are imagined: nobody has seen it as more than a dip in the star\'s light.')
    if c['kind'] == 'single-transit':
        cap.append('Only one dip has been seen, so its orbit is a rough estimate.')
    if c['verdict'] == 'lead':
        cap.append('This is still an unconfirmed signal: the dimming may come from another star, and then there is nothing like this here.')
    elif c['verdict'] == 'weak':
        cap.append('This is a weak candidate: it fails some tests, so the dimming may come from something else, and then there is nothing like this here.')
    alt = f'Artist\'s impression: a {describe_star(star)[0]} star with a small dark dot crossing it, an imagined view of {size_words(cls, p.get('radius'))} beside Earth, and its orbit beside the inner Solar System.'
    return ' '.join(cap), alt


def pair_geometry(a, b, period):
    """Separation of two stars in units of the bigger one's radius (Kepler's third law)."""
    if not period:
        return None
    a_au = ((a['mass'] + b['mass']) * (period / 365.25) ** 2) ** (1 / 3.0)
    return a_au / (max(a['radius'], b['radius']) * RSUN_AU)


def draw_pair(cv, a, b, cx, cy, span, sep, rmax=120.0):
    """Two stars on a tilted orbit. To scale when they are close enough to fit; returns (to_scale, positions)."""
    big = max(a['radius'], b['radius'])
    to_scale = sep is not None and sep <= 22
    if to_scale:
        r_unit = min(rmax, span / (sep + 2.2))
        d = sep * r_unit
    else:
        r_unit = min(rmax, span / 5.2)
        d = span - 2.4 * r_unit
    ra, rb = r_unit * a['radius'] / big, r_unit * b['radius'] / big
    q = b['mass'] / (a['mass'] + b['mass'])
    ang = math.radians(24)
    ax, ay = cx - d * q * math.cos(ang), cy + d * q * math.sin(ang) * .32
    bx, by = cx + d * (1 - q) * math.cos(ang), cy - d * (1 - q) * math.sin(ang) * .32
    for rr in (d * q, d * (1 - q)):
        cv.add(f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rr:.1f}" ry="{rr * .32:.1f}" fill="none" stroke="#e6ecfa" '
               f'stroke-opacity=".28" stroke-width="1.3" stroke-dasharray="3 6"/>')
    for s, x, y, r in sorted(((b, bx, by, rb), (a, ax, ay, ra)), key=lambda t: t[2]):
        cv.star(x, y, r, s['teff'], ghost=bool(s.get('unseen')))
    return to_scale, r_unit / big


def scene_pair(cv, c, stars, period):
    a, b = stars[0], stars[1]
    sep = pair_geometry(a, b, period)
    to_scale, _ = draw_pair(cv, a, b, 600, 275, 760, sep)
    cap = [f'The two stars of {c["name"]}' + (f', circling each other every {period:.7g} days.' if period else '.')]
    note = colour_note([a, b])
    known = [s for s in (a, b) if not s.get('unseen')]
    if note:
        cap.append('Drawn from the measurements: the ' + note.replace('star colours follow', 'colours follow')
                   + ' (about ' + ' and '.join(describe_star(s)[1] for s in known) + ')'
                   + ('; sizes and the gap between the stars are to scale, using typical sizes for stars of these temperatures.' if to_scale
                      else '. The gap between them is not to scale.'))
    else:
        cap.append('The stars\' colours and sizes have not been measured, so they are drawn as ordinary Sun-like stars.')
    if any(s.get('unseen') for s in (a, b)):
        cap.append('The faint, outlined star has not been seen directly: its pull on the other star gives it away.')
    cap.append('Surfaces and viewpoint are imagined.')
    if c['verdict'] == 'convicted':
        cap.insert(0, 'What the signal turned out to be: two stars, not a planet.')
    return ' '.join(cap), f'Artist\'s impression: two stars close together on a shared orbit, {describe_star(a)[0]} and {describe_star(b)[0]}.'


def scene_quad(cv, c, stars):
    """Two eclipsing pairs side by side (a 2+2 quadruple): pair A from stars 1-2, pair B from stars 3-4."""
    periods = []
    for lab in ('pair a', 'pair b'):
        m = fact(c, lab, r'([\d.]+) days')
        periods.append(float(m.group(1)) if m else None)
    scale = []
    for (a, b), cx, per, name in (((stars[0], stars[1]), 330, periods[0], 'Pair A'), ((stars[2], stars[3]), 870, periods[1], 'Pair B')):
        to_scale, _ = draw_pair(cv, a, b, cx, 290, 400, pair_geometry(a, b, per), rmax=70)
        scale.append(to_scale)
        cv.label(cx, 470, name + (f', every {per:.4g} days' if per else ''), 'middle')
    cap = [f'{c["name"]}: two pairs of stars, each pair eclipsing, with the two pairs circling each other.']
    note = colour_note(stars)
    if note:
        cap.append('Drawn from the measurements: the ' + note.replace('star colours follow', 'colours follow')
                   + ' (' + ', '.join(describe_star(s)[1] for s in stars) + ')'
                   + ('; sizes and the gap between the two stars of each pair are to scale.' if all(scale)
                      else '; the four stars\' sizes are to scale with each other, but the gaps between them are not.'))
    cap.append('In reality the two pairs are about 13 times farther apart than the two stars of each pair; surfaces and viewpoint are imagined.')
    return ' '.join(cap), 'Artist\'s impression: two pairs of pale yellow-white stars, side by side, each pair on its own tilted orbit.'


def scene_triple(cv, c, stars, period):
    a, b = stars[0], stars[1]
    third = stars[2] if len(stars) > 2 else None
    sep = pair_geometry(a, b, period)
    lead = c['verdict'] not in ('strong', 'survives', 'established')
    if third and not third.get('unseen') and third['radius'] >= max(a['radius'], b['radius']):
        # the third star is the big bright one: put it in front, the pair behind
        to_scale, px = draw_pair(cv, a, b, 360, 225, 430, sep, rmax=95)
        r3 = min(175.0, px * third['radius'])
        cv.star(930, 310, r3, third['teff'])
        cv.label(360, 420, 'The eclipsing pair', 'middle')
        cv.label(930, 310 - r3 - 50, 'The third star', 'middle')
        third_txt = 'The third star is the biggest and brightest of the three, and the three stars\' sizes against each other are to scale.'
    else:
        to_scale, _ = draw_pair(cv, a, b, 420, 300, 600, sep, rmax=105)
        t = dict(third or fill_star({'teff': 4300.0}, {'teff': 'guess'}))
        seen = bool(third) and not third.get('unseen')    # a third star given in art: without 'unseen' has had its light detected (e.g. lines in a spectrum)
        cv.star(1010, 150, 30 if not third else max(18, min(60, 34 * t['radius'])), t['teff'], ghost=not seen)
        cv.label(1010, 228, 'Third star', 'middle')
        cv.label(1010, 256, 'seen in spectra' if seen else 'not seen directly', 'middle', 20)
        cv.label(420, 500, 'The eclipsing pair', 'middle')
        if seen:
            third_txt = 'The third star\'s own light has been seen, in the system\'s spectrum; its colour follows a typical temperature for its mass.'
        else:
            third_txt = ('The third star is drawn faint and outlined because it has not been seen: it shows itself only by shifting the pair\'s eclipse times'
                         + (', and it is still an unconfirmed signal.' if lead else '.') + ' Its colour, size and distance are a guess.')
    cap = [f'{c["name"]}: an eclipsing pair of stars' + (f' (one orbit every {period:.7g} days)' if period else '') + ' with a third star farther out.']
    note = colour_note([s for s in stars if not s.get('unseen')])
    if note:
        cap.append('Drawn from the measurements: ' + note
                   + ('; the pair\'s sizes and the gap between them are to scale, using typical sizes where none is measured.' if to_scale
                      else '. The gap between the pair is not to scale.'))
    else:
        cap.append('The pair\'s colours and sizes have not been measured, so they are drawn as ordinary Sun-like stars.')
    cap.append(third_txt)
    cap.append('The third star\'s distance from the pair is not to scale, and surfaces and viewpoint are imagined.')
    return ' '.join(x for x in cap if x), 'Artist\'s impression: two stars orbiting each other closely, with a third star farther away.'


def scene_background(cv, c, star):
    rs = star_px(star['radius'], lo=80, hi=150, base=120)
    cv.star(300, 300, rs, star['teff'])
    cv.label(300, 300 + rs + 60 if 300 + rs + 60 < 490 else 486, 'The star we were watching: steady', 'middle')
    fx, fy = 742.0, 96.0
    faint = fill_star({'teff': 5600.0}, {'teff': 'guess'})
    cv.star(fx, fy, 3.2, faint['teff'], dim=.8)
    cv.marker(fx, fy, 13)
    lx, ly, lr = 930, 300, 150
    clip = cv.lens(lx, ly, lr, (fx + 8, fy + 10))
    cv.add(f'<g clip-path="url(#{clip})">')
    cv.star(lx - 22, ly, 78, faint['teff'])
    cv.star(lx + 38, ly + 14, 40, 3900.0)
    cv.add('</g>')
    cv.lens_rim(lx, ly, lr)
    cv.label(lx, ly + lr + 38, 'The faint star that really dims', 'middle')
    m = None
    for f in c.get('facts', []):
        m = m or re.search(r'([\d.]+)\s*(?:"|arcseconds) away', str(f.get('value', '')))
    cap = ['What the signal turned out to be: not a planet on the star we were watching, but a much fainter star'
           + (f' {m.group(1)} arcseconds away on the sky' if m else ' close by on the sky')
           + ' that is eclipsed by a companion. TESS\'s blurry pixels mixed the two together.']
    if colour_note([star]):
        cap.append(f'The watched star\'s {describe_star(star)[0]} colour follows its temperature (about {describe_star(star)[1]}).')
    cap.append('The close-up of the faint star and its companion is imagined: only its dimming has been measured.')
    return ' '.join(cap), 'Artist\'s impression: a steady star in front, and a close-up of a faint background star being eclipsed by a companion.'


def scene_dust(cv, c, star):
    """A dimming-star case: a thick, ragged stream of dust on a tilted orbit, crossing the face of its star.

    The dust is drawn opaque (no background stars show through it), dark where it is seen against the star and lit
    tawny by the star where it is seen against the sky, brightest close to the star and fading along the orbit.
    """
    cx, cy, r = 505.0, 262.0, star_px(star['radius'], lo=120.0, hi=190.0, base=158.0)
    tilt = -13.0                                 # the orbit's tilt on the picture, degrees
    rx, ry = 1020.0, 52.0                         # the orbit, seen nearly edge-on
    seed = cv.rng.randint(1, 9999)
    col = star_rgb(star['teff'])
    lit = hexc(mix(mix(col, (214, 150, 84), .72), WHITE, .08))      # dust lit by the star: warm sand
    mid = hexc(mix(col, (120, 78, 44), .85))
    deep = '#17100b'                                                 # dust in its own shadow

    def band(t0, t1, thick, lumps, n=120, grow=1.0):
        """A ribbon along the orbit between angles t0..t1 (degrees; 0-180 is the near side). `lumps` are
        (angle, width in degrees, height 0-1) knots where the stream is thick; between them it thins to a thread."""
        top, bot = [], []
        for i in range(n + 1):
            t = t0 + (t1 - t0) * i / n
            a = math.radians(t)
            x, y = cx + rx * math.cos(a), cy + ry * math.sin(a)
            w = thick * grow * (.08 + min(1.0, sum(h * math.exp(-((t - p) / s) ** 2) for p, s, h in lumps)))
            w *= min(1.0, (i + 1) / 12.0, (n - i + 1) / 12.0)        # taper both ends to a point
            top.append((x, y - w * .56))
            bot.append((x, y + w * .44))
        pts = top + bot[::-1]
        return 'M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in pts) + ' Z'

    box = f'filterUnits="userSpaceOnUse" x="-300" y="-300" width="{W + 600}" height="{cv.h + 600}"'
    rough, wisps, soft, haze = cv.uid('d'), cv.uid('d'), cv.uid('d'), cv.uid('d')
    # ragged, billowing outline: push the ribbon's edge about with slow noise, stretched along the orbit
    warp = (f'<feTurbulence type="fractalNoise" baseFrequency="0.0048 0.0115" numOctaves="5" seed="{seed}" result="n"/>'
            f'<feDisplacementMap in="SourceGraphic" in2="n" scale="{{s}}" xChannelSelector="R" yChannelSelector="G" result="w"/>')
    cv.defs.append(f'<filter id="{rough}" {box}>{warp.format(s=120)}<feGaussianBlur in="w" stdDeviation="2.2"/></filter>')
    # the same outline, with the fill broken into filaments and knots (alpha taken from a finer noise)
    cv.defs.append(
        f'<filter id="{wisps}" {box}>{warp.format(s=120)}'
        f'<feTurbulence type="fractalNoise" baseFrequency="0.0042 0.034" numOctaves="6" seed="{seed + 7}" result="f"/>'
        f'<feColorMatrix in="f" type="matrix" values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  2.9 0 0 0 -1.05" result="a"/>'
        f'<feComposite in="w" in2="a" operator="in"/><feGaussianBlur stdDeviation="1.6"/></filter>')
    cv.defs.append(f'<filter id="{soft}" {box}>{warp.format(s=120)}<feGaussianBlur in="w" stdDeviation="16"/></filter>')
    cv.defs.append(f'<filter id="{haze}" {box}>{warp.format(s=120)}<feGaussianBlur in="w" stdDeviation="7"/></filter>')
    # light falling on the dust: brightest just outside the star's edge, fading with distance along the orbit
    glow, rim, shade, bloom, hot = (cv.uid('d') for _ in range(5))
    # The dust between us and the star shows us its unlit side: dark. Further along the orbit we see more of its lit
    # side, so it brightens away from the star, then fades as the starlight thins out.
    cv.defs.append(
        f'<radialGradient id="{glow}" gradientUnits="userSpaceOnUse" cx="{cx:.0f}" cy="{cy:.0f}" r="{r * 6.4:.0f}">'
        f'<stop offset="0" stop-color="{lit}" stop-opacity="0"/><stop offset="{.95 / 6.4:.3f}" stop-color="{lit}" stop-opacity="0"/>'
        f'<stop offset="{1.45 / 6.4:.3f}" stop-color="{lit}" stop-opacity=".38"/><stop offset="{2.2 / 6.4:.3f}" stop-color="{lit}" stop-opacity=".8"/>'
        f'<stop offset="{3.3 / 6.4:.3f}" stop-color="{mid}" stop-opacity=".5"/><stop offset="{4.8 / 6.4:.3f}" stop-color="{mid}" stop-opacity=".25"/>'
        f'<stop offset="1" stop-color="{mid}" stop-opacity=".1"/></radialGradient>')
    cv.defs.append(
        f'<radialGradient id="{shade}" gradientUnits="userSpaceOnUse" cx="{cx:.0f}" cy="{cy:.0f}" r="{r * 6.4:.0f}">'
        f'<stop offset="0" stop-color="{deep}"/><stop offset="{1.05 / 6.4:.3f}" stop-color="{deep}"/>'
        f'<stop offset="{2.1 / 6.4:.3f}" stop-color="#3a281b"/><stop offset="{3.4 / 6.4:.3f}" stop-color="#261b14"/>'
        f'<stop offset="1" stop-color="#110d0b"/></radialGradient>')
    cv.defs.append(      # limb darkening: the star's edge is dimmer and redder than its middle
        f'<radialGradient id="{rim}"><stop offset="0" stop-color="#b85a12" stop-opacity="0"/><stop offset=".62" stop-color="#b85a12" stop-opacity="0"/>'
        f'<stop offset=".9" stop-color="#c8660f" stop-opacity=".16"/><stop offset="1" stop-color="#9a4208" stop-opacity=".42"/></radialGradient>')
    cv.defs.append(f'<radialGradient id="{hot}" cx=".46" cy=".42"><stop offset="0" stop-color="#fff8e6" stop-opacity=".9"/>'
                   f'<stop offset=".55" stop-color="#ffe9bd" stop-opacity=".5"/><stop offset="1" stop-color="#ffd08a" stop-opacity="0"/></radialGradient>')
    disk = cv.uid('d')
    cv.defs.append(f'<clipPath id="{disk}"><circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}"/></clipPath>')
    rot = f'transform="rotate({tilt} {cx:.0f} {cy:.0f})"'

    lumps = [(85, 8.5, 1.0), (66, 13, .5), (40, 12, .34), (104, 9, .3), (128, 16, .16), (14, 9, .2)]
    # 1. the far side of the stream, a dim thread passing behind the star
    far = band(190, 350, 14, [(270, 60, 1.0)])
    cv.add(f'<g {rot}><path d="{far}" fill="#0b0b11" filter="url(#{rough})"/>'
           f'<path d="{far}" fill="{mid}" opacity=".3" filter="url(#{wisps})"/></g>')
    # 2. the star
    cv.star(cx, cy, r, star['teff'])
    cv.add(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="url(#{rim})"/>')
    # the star is far brighter than anything near it: a hot, near-white middle and a wide glare round it
    cv.defs.append(
        f'<radialGradient id="{bloom}" gradientUnits="userSpaceOnUse" cx="{cx:.0f}" cy="{cy:.0f}" r="{r * 2.3:.0f}">'
        f'<stop offset="0" stop-color="{hexc(mix(col, WHITE, .6))}" stop-opacity=".62"/><stop offset=".3" stop-color="{hexc(mix(col, WHITE, .3))}" stop-opacity=".3"/>'
        f'<stop offset=".62" stop-color="{hexc(col)}" stop-opacity=".09"/><stop offset="1" stop-color="{hexc(col)}" stop-opacity="0"/></radialGradient>')
    cv.add(f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="{r * 2.3:.0f}" fill="url(#{bloom})" style="mix-blend-mode:screen"/>')
    cv.add(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="url(#{hot})" style="mix-blend-mode:screen"/>')
    # 3. the near side: the thick part of the stream, crossing the star's face
    near = band(-4, 184, 235, lumps)
    wide = band(-4, 184, 235, lumps, grow=1.35)
    cv.add(f'<g clip-path="url(#{disk})"><g {rot}>'                                          # thin outskirts, seen against
           f'<path d="{near}" fill="#7d3a12" stroke="#7d3a12" stroke-width="84" stroke-linejoin="round" opacity=".5" filter="url(#{soft})"/>'
           f'<path d="{near}" fill="#5f2a0c" stroke="#5f2a0c" stroke-width="30" stroke-linejoin="round" opacity=".55" filter="url(#{haze})"/>'
           f'</g></g>')                                                                      # the star, redden and dim its light
    cv.add(f'<g {rot}><path d="{near}" fill="url(#{shade})" filter="url(#{rough})"/>'       # opaque body: hides sky and star
           f'<path d="{near}" fill="#6a4226" opacity=".2" filter="url(#{wisps})"/>'          # faint structure in the dark body
           f'<path d="{near}" fill="url(#{glow})" filter="url(#{wisps})"/></g>')             # starlit filaments on it
    m = fact(c, r'rhythm|period|window', r'([\d.]+)(?: ± [\d.]+)? days')
    period = m.group(1) if m else None
    cap = [f'{c["name"]}: a Sun-like star with a thick, uneven stream of dust crossing its face'
           + (f', on an orbit that brings it round about every {period} days.' if period else '.')]
    if colour_note([star]):
        cap.append(f'The star\'s {describe_star(star)[0]} colour follows its measured temperature (about {describe_star(star)[1]}).')
    cap.append('Nobody has seen the dust itself: its shape, its extent and whatever feeds it are imagined. '
               'Only the fading, its colour and the warm infrared glow are measured.')
    return ' '.join(cap), ('Artist\'s impression: a yellow-white star half hidden by a dark, ragged clump of dust; '
                           'the dust trails away along its orbit on both sides, glowing a dull sand colour where the star lights it.')


# ---------- entry point ----------
def default_scene(c):
    if c['kind'] in ('planet-candidate', 'single-transit'):
        return 'planet'
    if c['kind'] in ('triple-star', 'multiple-star'):
        return 'triple'
    if c['kind'] == 'eclipsing-binary':
        return 'pair'
    if c['kind'] == 'dimming-star':
        return 'dust'
    # ruled out: a faint star some way off on the sky, or (no such star named) a stellar companion
    text = json.dumps(c.get('facts', []), ensure_ascii=False, default=str)
    return 'background' if re.search(r'[\d.]+\s*(?:\\"|"|arcseconds) away', text) else 'pair'


def validate(c, where='case.yaml'):
    art = c.get('art')
    if art is None:
        return
    def need(ok, msg):
        if not ok:
            raise ArtError(f'{where}: art: {msg}')
    need(isinstance(art, dict), 'must be a mapping')
    need(set(art) <= {'scene', 'stars', 'source', 'note'}, f'unknown key in {sorted(art)}')
    need(art.get('scene', 'planet') in SCENES, f'scene must be one of {SCENES}')
    if 'stars' in art:
        need(art.get('source'), 'stars need a source: the file their temperatures and sizes come from')
        most = 4 if art.get('scene') == 'quad' else 3
        need(isinstance(art['stars'], list) and 1 <= len(art['stars']) <= most,
             'stars must be a list of one to three stars (four for scene quad)')
        for s in art['stars']:
            need(isinstance(s, dict) and set(s) <= {'teff', 'radius', 'mass', 'unseen'}, 'a star takes teff, radius, mass, unseen')
            need(all(isinstance(s[k], (int, float)) and s[k] > 0 for k in ('teff', 'radius', 'mass') if k in s), 'star numbers must be positive')
            need(1500 <= s.get('teff', 5000) <= 50000, 'teff is a temperature in kelvin')
    if art.get('scene') == 'quad':
        need(len(art.get('stars') or []) == 4, 'scene quad needs four stars: pair A (two), then pair B (two)')


def render(c, case_dir=None):
    """Return {'svg', 'caption', 'alt', 'scene'} for one case (the dict loaded from its case.yaml)."""
    validate(c, f'cases/{c.get("number", c["id"])}/case.yaml')
    art = c.get('art') or {}
    scene = art.get('scene') or default_scene(c)
    if scene == 'planet' and c['verdict'] == 'convicted':
        raise ArtError(f'{c["id"]}: a ruled-out case can\'t be drawn as a planet; show what it turned out to be')
    tic = int(c['id'].split()[1])
    host = star_from_case(c, case_dir)
    given = [fill_star({k: float(v) if k != 'unseen' else v for k, v in s.items()},
                       {k: 'measured' for k in s if k in ('teff', 'radius', 'mass')}) for s in art.get('stars', [])]
    cv = Canvas(tic, 706 if scene == 'planet' else H)
    stars = given or [host]
    cv.sky(star_rgb(stars[0]['teff']))
    m = fact(c, r'period|eclips|inner pair', r'([\d.]+)(?: ± [\d.]+)? days')
    period = float(m.group(1)) if m else None
    if scene == 'planet':
        caption, alt = scene_planet(cv, c, stars[0], planet_from_case(c, stars[0]))
    elif scene == 'background':
        caption, alt = scene_background(cv, c, stars[0])
    elif scene == 'dust':
        caption, alt = scene_dust(cv, c, stars[0])
    elif scene == 'quad':
        caption, alt = scene_quad(cv, c, stars)
    else:
        if not given:           # two temperatures in a fact ("about 5,950 K and 5,630 K") are the two stars
            temps = [_num(t) for f in c.get('facts', []) if re.search(r'star', str(f.get('label', '')), re.I)
                     for t in re.findall(r'([\d,]{4,6}) K\b', str(f.get('value', '')))]
            if len(temps) >= 2:
                stars = [fill_star({'teff': t}) for t in temps[:2]]
        if len(stars) < 2:      # the companion is unmeasured: draw it smaller and cooler, and say so
            comp = fill_star({'teff': min(stars[0]['teff'] - 900, 4800.0) if c['verdict'] == 'convicted' else stars[0]['teff'] - 250},
                             {'teff': 'guess'})
            # in a ruled-out case the companion was never seen, only its pull or its shadow
            comp['unseen'] = c['verdict'] == 'convicted'
            stars = [stars[0], comp]
        caption, alt = (scene_triple if scene == 'triple' else scene_pair)(cv, c, stars, period)
    if re.search(r'\b(is|are) (a |an )?(new |confirmed )?planets?\b', re.sub(r'if it is a planet', '', caption)):
        raise ArtError(f'{c["id"]}: the picture\'s caption must not call the candidate a planet')
    title = f'Artist\'s impression of {c["name"]}'
    return {'svg': cv.svg(title, alt), 'caption': caption, 'alt': alt, 'scene': scene, 'height': cv.h}


if __name__ == '__main__':      # python3 site/art.py <case number, e.g. TTC-0007> > out.svg
    import sys
    import yaml
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    d = os.path.join(root, 'cases', sys.argv[1].strip().upper())
    out = render(yaml.safe_load(open(os.path.join(d, 'case.yaml'), encoding='utf-8')), d)
    sys.stdout.write(out['svg'])
    sys.stderr.write(out['caption'] + '\n')
