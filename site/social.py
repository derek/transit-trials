"""Share-card pictures (Open Graph / Twitter cards), 1200x630, drawn at build time with Pillow.

One default card for the whole site, one per case (catalogue name, case number, tier, headline) and one per search,
all from the same data as the pages, so a new case or search gets its card with no extra step. Nothing here
reads the network. The fonts are Inter (SIL Open Font License, social/fonts/LICENSE.txt).
"""
import hashlib
import os
import random

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, 'social', 'fonts')
W, H = 1200, 630
BG, BG2, CARD, LINE = (11, 15, 26), (20, 27, 45), (20, 27, 45), (42, 53, 80)
TEXT, MUTED, STAR, ACCENT = (233, 237, 246), (169, 180, 203), (245, 194, 107), (127, 178, 255)
TONES = {   # tier -> (text colour, pill colour), the site's own good / warn / bad / grey
    'strong': ((62, 207, 100), (18, 48, 28)), 'survives': ((62, 207, 100), (18, 48, 28)),
    'weak': ((242, 181, 58), (58, 44, 12)), 'lead': ((242, 181, 58), (58, 44, 12)),
    'convicted': ((255, 122, 122), (59, 22, 22)), 'established': (TEXT, (42, 53, 80)),
}
_fonts = {}


def font(weight, size):
    key = (weight, size)
    if key not in _fonts:
        _fonts[key] = ImageFont.truetype(os.path.join(FONTS, f'Inter-{weight}.otf'), size)
    return _fonts[key]


def wrap(draw, text, fnt, width, lines):
    """Break text into at most `lines` lines no wider than `width`; the last line ends in an ellipsis if cut."""
    words, out, cur = str(text).split(), [], ''
    for i, w in enumerate(words):
        trial = f'{cur} {w}'.strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
            continue
        out.append(cur)
        cur = w
        if len(out) == lines:
            break
    else:
        out.append(cur)
        return out
    rest = ' '.join([cur] + words[i + 1:])
    last = out[lines - 1] if len(out) >= lines else cur
    last = f'{last} {rest}'.strip() if len(out) < lines else last + ' ' + rest
    while draw.textlength(last + '…', font=fnt) > width and ' ' in last:
        last = last.rsplit(' ', 1)[0]
    out = out[:lines - 1] + [last + '…']
    return out


def background(seed):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    rnd = random.Random(int(hashlib.sha1(seed.encode()).hexdigest()[:8], 16))
    for _ in range(170):
        x, y, r = rnd.randrange(W), rnd.randrange(H - 150), rnd.choice((1, 1, 1, 2))
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, rnd.randrange(50, 190)))
    return img, d


def curve(d, dips):
    """The light curve along the bottom: a steady line with dips, the thing every search looks for."""
    base, pts = 570, []
    for x in range(0, W + 1, 4):
        y = base
        for c, depth, w in dips:
            u = abs(x - c) / w
            if u < 1:
                y += depth * (1 - u ** 4) ** 2 if u > 0.0 else depth
        pts.append((x, y))
    d.line(pts, fill=(127, 178, 255, 200), width=3, joint='curve')


def mark(d, x, y, s=36):
    """The site's brand mark: a star with a dark planet crossing it."""
    k = s / 32
    d.ellipse((x + 4 * k, y + 4 * k, x + 28 * k, y + 28 * k), fill=STAR)
    d.line((x + 4.6 * k, y + 21.5 * k, x + 19 * k, y + 17.3 * k), fill=BG, width=max(2, round(1.8 * k)))
    d.ellipse((x + 14.9 * k, y + 12.6 * k, x + 24.1 * k, y + 21.8 * k), fill=BG)


def pill(d, x, y, text, tone, size=26):
    fnt = font('Bold', size)
    tw = d.textlength(text, font=fnt)
    fg, bg = tone
    d.rounded_rectangle((x, y, x + tw + 40, y + size + 24), radius=(size + 24) // 2, fill=bg)
    d.text((x + 20, y + 11), text, font=fnt, fill=fg)
    return x + tw + 40


def card(path, *, eyebrow, title, sub, tier=None, tone=None, text='', dips=((860, 34, 110),), seed='transit-trials'):
    img, d = background(seed)
    curve(d, dips)
    mark(d, 64, 54, 40)
    d.text((116, 58), 'Transit Trials', font=font('Bold', 28), fill=TEXT)
    ef = font('Bold', 22)
    d.text((W - 64 - d.textlength(eyebrow.upper(), font=ef), 62), eyebrow.upper(), font=ef, fill=MUTED)
    tf = font('Bold', 104 if len(title) <= 12 else 80 if len(title) <= 22 else 60)
    d.text((64, 150), title, font=tf, fill=TEXT)
    y = 150 + tf.size + 22
    if sub:
        d.text((64, y), sub, font=font('Regular', 32), fill=MUTED)
        y += 58
    if tier:
        pill(d, 64, y, tier, tone or TONES['lead'])
        y += 82
    if text:
        bf = font('Regular', 30)
        for line in wrap(d, text, bf, 1000, max(1, min(3, (500 - y) // 42 + 1))):
            d.text((64, y), line, font=bf, fill=TEXT)
            y += 42
    os.makedirs(os.path.dirname(path), exist_ok=True)
    img.save(path, 'PNG', optimize=True)


def dips_for(kind):
    """A hint of what was seen: one dip for a planet or lone dip, two unequal eclipses for a star system."""
    if kind in ('triple-star', 'multiple-star', 'eclipsing-binary', 'quadruple-star'):
        return ((700, 44, 90), (1010, 20, 90))
    return ((860, 26, 110),)


def make_all(out_dir, site, cases, runs):
    """Write every card under out_dir/social/. Returns the number written."""
    base = os.path.join(out_dir, 'social')
    card(os.path.join(base, 'default.png'), eyebrow='Public record', title='Transit Trials',
         sub='', text=site['tagline'], seed='default')
    n = 1
    for c in cases:
        tier = site['verdicts'][c['verdict']]['label']
        card(os.path.join(base, 'cases', f'{c["slug"]}.png'), eyebrow=c['kind_label'] + ' · ' + c['number'],
             title=c['name'], sub=c['number'], tier=tier, tone=TONES.get(c['verdict']), text=c['headline'],
             dips=dips_for(c['kind']), seed=c['slug'])
        n += 1
    for r in runs:
        card(os.path.join(base, 'searches', f'{r["slug"]}.png'), eyebrow='Search · ' + r['number'],
             title=r['name'], sub='', text=str(r['result']).rstrip('.') + '.', seed=r['slug'])
        n += 1
    return n
