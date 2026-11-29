"""Triage gates for the Gaia DR4 light-curve transit search. Fail-closed: a missing,
NaN or empty input makes the gate FAIL (never PASS). Thresholds marked NULL are set
from the flux-inverted null run (see PROCESS_NOTES.md) and must be re-derived from the
raw null output for every run, never copied.

Gate names (GA = Gaia light curve; same spirit as the TESS G0-G7 gates):
 GA0  search: SNR above null threshold; >= 3 separate transit events; >= 4 in-transit points
 GA0b known: not in DR4 vari_planetary_transit, not a DR4/DR3 eclipsing binary, not TOI/CTOI/
      confirmed planet, not SPOC TCE (period match incl. harmonics, 0.3%), no VSX variable < 5"
 GA1  robustness: leave-one-event-out SNR > 0.6 x threshold; no event > 50% of signal;
      both halves of the time series show the dip (each half SNR > 2)
 GA2  binary checks: odd/even depths agree < 3 sigma; no secondary at phase 0.5 > 3 sigma
 GA3  Gaia artefacts: period not within 0.5% of a scanning-law period (6 h spin harmonics,
      63 d precession harmonics); out-of-transit chi2/dof < 3
 GA3b asteroids: no known asteroid (V <= 20.5) within 15" at any in-transit epoch (SkyBoT,
      observer Gaia = 258); service down = unmeasured = cannot pass
 GA4  CCD check (DR4 only): in-transit dips present in >= 7 of 9 AF CCDs; no single CCD
      carries > 40% of the dip (a cosmic ray or bad column)
 GA5  colour: BP and RP depths agree with G depth within 3 sigma (an achromatic dip)
 GA6  physical: implied radius < 2.2 Jupiter radii (bigger = eclipsing binary track);
      duration 0.25-2 x expected for the star
 GA7  neighbours: no Gaia source within 3" bright enough to make the dip; RUWE < 1.4;
      ipd_frac_multi_peak < 10
 GA8  independent data: the dip shows in TESS (FFI) or ZTF at a Gaia-allowed period
"""
import numpy as np

HARM = [1, 2, .5, 3, 1 / 3]
SPIN = 0.25; PREC = 63.0

def _n(x):
    try: x = float(x)
    except Exception: return np.nan
    return x

def _match(P, L, tol=0.003):
    return any(_n(Q) > 0 and min(abs(P / _n(Q) * m - 1) for m in HARM) < tol for Q in (L or []))

def scan_alias(P, tol=0.005):
    cands = [SPIN * k / m for k in range(1, 9) for m in range(1, 5)] + [PREC / k for k in range(1, 40)]
    return any(abs(P / c - 1) < tol for c in cands)

def evaluate(c, v, ctx, thr):
    """c: search result dict, v: vet() dict, ctx: dict with catalogue/star info, thr: dict of
    null-derived thresholds (thr['snr']). Returns (first failed gate or 'PASS', derived)."""
    P = _n(c.get('P')); snr = _n(c.get('snr')); T = _n(thr.get('snr'))
    oe = abs(_n(v.get('odd')) - _n(v.get('even'))) / np.hypot(_n(v.get('odd_e')), _n(v.get('even_e')))
    sec = _n(v.get('sec')) / _n(v.get('sec_e'))
    dep = _n(c.get('depth')); Rs = _n(ctx.get('rstar'))
    Rp_rj = np.sqrt(dep) * Rs * 9.73 if dep > 0 else np.nan
    dexp = _n(ctx.get('dur_expected')); dr = _n(c.get('dur')) / dexp
    ccd_n = ctx.get('ccd_n_dip'); ccd_max = ctx.get('ccd_max_frac')
    G = [
        ('GA0 SNR above null threshold', snr > T),
        ('GA0 >=3 events', _n(v.get('n_ev')) >= 3),
        ('GA0 >=4 in-transit points', _n(c.get('n_in')) >= 4),
        ('GA0b not in DR4 Gaia transit list', ctx.get('in_dr4_pt') is False),
        ('GA0b not a catalogued EB', ctx.get('in_eb_cat') is False),
        ('GA0b not TOI/CTOI/known planet', ctx.get('known_checked') is True and not _match(P, ctx.get('known_periods'))),
        ('GA0b not SPOC TCE', ctx.get('tce_checked') is True and not _match(P, ctx.get('tce_periods'))),
        ('GA0b no VSX variable <5"', ctx.get('vsx_checked') is True and ctx.get('vsx_hit') is False),
        ('GA1 leave-one-event-out', _n(v.get('loo_min_snr')) > 0.6 * T),
        ('GA1 no event >50%', _n(v.get('max_ev_frac')) < 0.5),
        ('GA1 both halves SNR>2', _n(v.get('h1_snr')) > 2 and _n(v.get('h2_snr')) > 2),
        ('GA2 odd-even <3 sigma', oe < 3),
        ('GA2 no secondary >3 sigma', sec < 3),
        ('GA3 not a scan-law period', P > 0 and not scan_alias(P)),
        ('GA3 OOT chi2<3', _n(v.get('oot_chi2')) < 3),
        ('GA3b no known asteroid at dip times', ctx.get('asteroid_checked') is True and ctx.get('asteroid_hit') is False),
        ('GA4 dip in >=7 of 9 CCDs', _n(ccd_n) >= 7),
        ('GA4 no CCD >40% of dip', _n(ccd_max) < 0.4),
        ('GA5 achromatic (BP,RP within 3 sigma)', _n(ctx.get('color_dev_sig')) < 3),
        ('GA6 radius <2.2 RJ', Rp_rj < 2.2),
        ('GA6 duration ratio 0.25-2', 0.25 < dr < 2),
        ('GA7 no blending neighbour <3"', ctx.get('nb_checked') is True and ctx.get('nb_can_host') is False),
        ('GA7 RUWE<1.4', _n(ctx.get('ruwe')) < 1.4),
        ('GA7 ipd_frac_multi_peak<10', _n(ctx.get('ipd_multi')) < 10),
    ]
    fail = next((n for n, ok in G if not ok), 'PASS')
    return fail, dict(oe_sig=oe, sec_sig=sec, Rp_rj=Rp_rj, dur_ratio=dr, ngates=len(G))


# Verdicts-table test names for each gate label above (added 2026-11-28, Gaia focus A3; rows in
# shared-data/verdicts/tests.csv, group gaia_lc). When recording: a gate that failed only because
# its input was missing, NaN or an outage is written as outcome 'unmeasured' (not 'fail'); it
# still stops the candidate, because evaluate() is fail-closed.
GATE_TESTS = {
    'GA0 SNR above null threshold': 'gaia_lc.ga0_snr',
    'GA0 >=3 events': 'gaia_lc.ga0_events',
    'GA0 >=4 in-transit points': 'gaia_lc.ga0_points',
    'GA0b not in DR4 Gaia transit list': 'gaia_lc.ga0b_dr4_transit_list',
    'GA0b not a catalogued EB': 'gaia_lc.ga0b_eb_catalogue',
    'GA0b not TOI/CTOI/known planet': 'gaia_lc.ga0b_known_planet',
    'GA0b not SPOC TCE': 'gaia_lc.ga0b_spoc_tce',
    'GA0b no VSX variable <5"': 'gaia_lc.ga0b_vsx',
    'GA1 leave-one-event-out': 'gaia_lc.ga1_leave_one_out',
    'GA1 no event >50%': 'gaia_lc.ga1_max_event',
    'GA1 both halves SNR>2': 'gaia_lc.ga1_halves',
    'GA2 odd-even <3 sigma': 'gaia_lc.ga2_odd_even',
    'GA2 no secondary >3 sigma': 'gaia_lc.ga2_secondary',
    'GA3 not a scan-law period': 'gaia_lc.ga3_scan_period',
    'GA3 OOT chi2<3': 'gaia_lc.ga3_oot_chi2',
    'GA3b no known asteroid at dip times': 'gaia_lc.ga3b_asteroid',
    'GA4 dip in >=7 of 9 CCDs': 'gaia_lc.ga4_ccd_count',
    'GA4 no CCD >40% of dip': 'gaia_lc.ga4_ccd_max',
    'GA5 achromatic (BP,RP within 3 sigma)': 'gaia_lc.ga5_colour',
    'GA6 radius <2.2 RJ': 'gaia_lc.ga6_radius',
    'GA6 duration ratio 0.25-2': 'gaia_lc.ga6_duration',
    'GA7 no blending neighbour <3"': 'gaia_lc.ga7_neighbour',
    'GA7 RUWE<1.4': 'gaia_lc.ga7_ruwe',
    'GA7 ipd_frac_multi_peak<10': 'gaia_lc.ga7_ipd_multi',
}
GA8_TEST = 'gaia_lc.ga8_independent'      # GA8 runs after evaluate(), on TESS FFI / ZTF data
N6_TEST = 'gaia.dr4_in_transit'           # pre-registered N6 (in-transit Gaia snapshots)
