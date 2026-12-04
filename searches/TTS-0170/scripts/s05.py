"""Chance test + triage for slice 2 leads (same rule as TTS-0165 s05, applied to all leads alike; a sorting rule for follow-up,
not a frozen gate): real chance p <= 0.05, upside-down chance p > 0.10, at least 3 separate eclipses at 3 sigma. Writes leads.csv."""
import json, math, numpy as np, pandas as pd
S = pd.read_csv('stars.csv').set_index('tic'); S = S[S.index.isin([json.loads(l)['tic'] for l in open('out/step3.jsonl')])]
rows = []
for l in open('out/step3.jsonl'):
    o = json.loads(l); t = o['tic']; r, n = o['real'], o['null']; s = S.loc[t]
    sig = [e for e, d, m in o['events'] if d > 3 * o['sd'] / m ** .5]
    rule = r['p'] <= 0.05 and n['p'] > 0.10 and len(sig) >= 3
    rows.append(dict(tic=t, gaia_P=s.gaia_P, solution=s.solution_type, incl=s.incl, G=s.G, TESS_pattern=s.which, P_fit=r['P'], snr_at_gaia_P=r['snr'],
        chance_p_real=r['p'], chance_p_upside_down=n['p'], n_eclipses_3sigma=len(sig), depth_pct=100*o['depth'] if o['depth'] is not None else np.nan, sec_phase05_pct=100*o['sec05'] if o['sec05'] is not None else np.nan,
        odd_pct=100*o['odd'] if o['odd'] is not None else np.nan, even_pct=100*o['even'] if o['even'] is not None else np.nan, dur_h=r['dur']*24,
        class_after_lists=s.cls, why=s.why, passes_triage_rule=bool(rule)))
d = pd.DataFrame(rows).sort_values('chance_p_real'); d.round(4).to_csv('leads.csv', index=False)
pd.set_option('display.width', 250); print(d.drop(columns=['solution','why','incl']).round(3).to_string())
