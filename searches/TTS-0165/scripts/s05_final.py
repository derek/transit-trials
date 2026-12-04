"""Combine the checks into data/leads.csv and numbers.json. Run from the search folder: python3 scripts/s05_final.py.
Triage rule for 'holds up so far' (set by the helper on 4 Dec after seeing the chance-test numbers, applied to all 15 alike;
it is a sorting rule for follow-up, not a frozen gate): real-sky chance p <= 0.05, upside-down chance p > 0.10, and at least
3 separate eclipses measured at 3 sigma or more."""
import json, math, numpy as np, pandas as pd
S = pd.read_csv('../TTS-0152/data/stars.csv'); S = S[S.cls.str.startswith('uncat')].set_index('tic')
N = pd.read_csv('data/neighbours_dr3.csv').set_index('tic'); E = pd.read_csv('data/gaia_dr3_eb_cone.csv').set_index('tic')
rows = []
for l in open('data/chance_test.jsonl'):
    o = json.loads(l); t = o['tic']; r, n = o['real'], o['null']; s = S.loc[t]
    sig = [e for e, d, m in o['events'] if d > 3 * o['sd'] / m ** .5]
    rule = r['p'] <= 0.05 and n['p'] > 0.10 and len(sig) >= 3
    rows.append(dict(tic=t, gaia_P=s.gaia_P, solution=s.solution_type, incl=s.incl, G=s.G, TESS_pattern_0152=s.which, P_fit=r['P'],
                     dip_spacing_d=r['P'], snr_at_gaia_P=r['snr'], chance_p_real=r['p'], chance_p_upside_down=n['p'], decoy_median_snr=r['dec_med'],
                     n_eclipses_3sigma=len(sig), depth_pct=100 * o['depth'], sec_phase05_pct=100 * o['sec05'], odd_pct=100 * (o['odd'] or float('nan')) if o['odd'] is not None else np.nan,
                     even_pct=100 * (o['even'] or float('nan')) if o['even'] is not None else np.nan, dur_h=r['dur'] * 24, passes_triage_rule=bool(rule),
                     max_neighbour_light_share=N.loc[t].max_nb_share, brightest_neighbour=N.loc[t].nb_brightest, dr3_eb_within_120=int(E.loc[t].n) if E.loc[t].n == E.loc[t].n else None))
d = pd.DataFrame(rows)
d.round(4).to_csv('data/leads.csv', index=False)
k = int(d.passes_triage_rule.sum()); n = len(d)
def wilson(k, n, z=1.96):
    p = k / n; den = 1 + z * z / n; c = (p + z * z / (2 * n)) / den; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den; return round(c - h, 3), round(c + h, 3)
json.dump(dict(leads=n, pass_rule=k, pass_rule_range95=wilson(k, n), decoys_per_star=150, min_possible_p=round(1 / 151, 4),
               pass_list=d[d.passes_triage_rule].tic.tolist()), open('numbers.json', 'w'), indent=1)
print(d[['tic', 'chance_p_real', 'chance_p_upside_down', 'n_eclipses_3sigma', 'passes_triage_rule']].to_string()); print(open('numbers.json').read())
