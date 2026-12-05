"""Helper rules for the hourly Gaia edge-on-orbit eclipse hunts (TTS-0152 line, slices TTS-0165 ... TTS-0175).

Two sorting rules that are NOT DIPLO gates (they decide which stars get looked at first, nothing is passed or failed
by them), fixed on 5 Dec 2026 after the same weakness showed up in slices TTS-0173, 0174 and 0175:

1. `known_eb_lists()`: the cheap catalogue cross-match also reads the two lists that the hourly scripts used to miss,
   matching by TIC number and by position (never by period alone):
     - TESS Ten Thousand vetted eclipsing binaries (Kostov+2025, VizieR J/ApJS/279/50 table3; table2 is only the
       900k target list and says nothing about eclipses),
     - the SuperWASP false-positive catalogue (Schanche+2019, VizieR J/MNRAS/488/4905 table2).
   VizieR is read from the Harvard copy first and Strasbourg second; the answer says which one was used. If neither
   answers, the result is UNMEASURED (never "not in the list").
2. `passes_triage()`: the upside-down condition of the triage rule accepts a flipped-copy peak that is clearly weaker
   than the real one (flipped search score at most half the real score), because a real eclipsing pair with a
   secondary eclipse also gives a shallow peak when flipped.
"""
import io

import numpy as np
import requests

MIRRORS = (('Harvard', 'https://vizier.cfa.harvard.edu/viz-bin/asu-tsv'),
           ('Strasbourg', 'https://vizier.cds.unistra.fr/viz-bin/asu-tsv'))
T10K = 'J/ApJS/279/50/table3'
SWASP = 'J/MNRAS/488/4905/table2'
CONE_ARCSEC = 3.0
EPOCH_SHIFT_YR = -17.5      # Gaia DR4 epoch (2017.5 -> J2016 positions are used by the samples) back to the J2000 of the lists


class Unmeasured(Exception):
    """No mirror answered with a table: the list could not be read. Never a pass."""


def parse_tsv(text):
    """VizieR asu-tsv text -> list of dicts. No table lines at all (only # comments) means no rows; HTML or anything
    else that is not a table raises ValueError (an answer we cannot read is never "no rows")."""
    if text.lstrip().startswith('<'): raise ValueError('HTML, not a VizieR table: ' + text[:60].replace('\n', ' '))
    lines = [l for l in text.splitlines() if l.strip() and not l.startswith('#')]
    if not lines: return []
    if '\t' not in lines[0] and len(lines) > 1: raise ValueError('not a VizieR table: ' + lines[0][:80])
    head = [h.strip() for h in lines[0].split('\t')]
    dash = next((i for i, l in enumerate(lines[1:4], 1) if set(l.replace('\t', '').replace(' ', '')) <= set('-')), None)
    body = lines[dash + 1:] if dash else lines[1:]
    out = []
    for l in body:
        cells = [c.strip() for c in l.split('\t')]
        if len(cells) == len(head): out.append(dict(zip(head, cells)))
    return out


def query(source, params, get=requests.get, timeout=90):
    """(rows, mirror name). Tries the mirrors in order; raises Unmeasured when none gives a table."""
    errs = []
    for name, url in MIRRORS:
        try:
            r = get(url, params={'-source': source, '-out.all': 1, '-out.max': 5, **params}, timeout=timeout)
            if getattr(r, 'status_code', 200) != 200: raise ValueError(f'HTTP {r.status_code}')
            return parse_tsv(r.text), name
        except Exception as e:
            errs.append(f'{name}: {type(e).__name__}: {e}'[:120])
    raise Unmeasured('; '.join(errs))


def j2000(ra, dec, pmra, pmdec):
    """Move a Gaia-epoch position (mas/yr proper motions) back to the J2000 epoch the lists use."""
    pmra = 0.0 if pmra is None or not np.isfinite(pmra) else pmra
    pmdec = 0.0 if pmdec is None or not np.isfinite(pmdec) else pmdec
    d = dec + pmdec * EPOCH_SHIFT_YR / 3.6e6
    return ra + pmra * EPOCH_SHIFT_YR / 3.6e6 / np.cos(np.radians(dec)), d


def known_eb_lists(tic, ra, dec, pmra=0.0, pmdec=0.0, get=requests.get):
    """Cross-match one star with the TESS Ten Thousand vetted EB list (by TIC, then by 3" position) and the SuperWASP
    false-positive catalogue (by 3" position). Returns dict(tess10k='', swasp='', xmatch_status, xmatch_source).
    tess10k / swasp are '' when the list was read and the star is not in it; xmatch_status starts with UNMEASURED
    when a list could not be read (then the empty strings mean nothing)."""
    out = dict(tess10k='', swasp='', xmatch_status='measured', xmatch_source='')
    r2, d2 = j2000(ra, dec, pmra, pmdec); pos = {'-c': f'{r2:.6f} {d2:+.6f}', '-c.rs': CONE_ARCSEC}
    used, bad = set(), []
    try:
        rows, m = query(T10K, {'TIC': str(int(tic))}, get); used.add(m)
        if not rows:
            rows, m = query(T10K, dict(pos), get); used.add(m)
            rows = [x for x in rows if x.get('TIC')]
        if rows:
            x = rows[0]; out['tess10k'] = f"TESS Ten Thousand vetted EB (Kostov+2025 table3) TIC {x.get('TIC')} P={x.get('Per')} d, primary depth {x.get('Depth-pri')} ppt"
    except Unmeasured as e: bad.append(f'TESS Ten Thousand: {e}')
    try:
        rows, m = query(SWASP, dict(pos), get); used.add(m)
        if rows:
            x = rows[0]; out['swasp'] = f"SuperWASP false-positive catalogue (Schanche+2019) {x.get('SWASP')} flag {x.get('Flag')}/{x.get('Ffollowup')} P={x.get('Per')} d"
    except Unmeasured as e: bad.append(f'SuperWASP: {e}')
    out['xmatch_source'] = '+'.join(sorted(used))
    if bad: out['xmatch_status'] = ('UNMEASURED ' + ' | '.join(bad))[:300]
    return out


def passes_triage(p_real, p_null, snr_real, snr_null, n_eclipses_3sigma, ratio=0.5):
    """The sorting rule for follow-up. Real-sky chance p <= 0.05 and at least 3 separate eclipses at 3 sigma, and the
    upside-down copy either shows no peak at Gaia's period (p > 0.10) or only a clearly weaker one (search score at
    most `ratio` times the real score; 0.5 was fixed before looking at the replay, see tools/gaia_edgeon/README.md)."""
    if not (np.isfinite(p_real) and np.isfinite(p_null) and np.isfinite(snr_real) and np.isfinite(snr_null)): return False
    return bool(p_real <= 0.05 and n_eclipses_3sigma >= 3 and (p_null > 0.10 or snr_null <= ratio * snr_real))
