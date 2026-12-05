"""Chance test + triage for slice 2 leads (same rule as TTS-0165 s05, applied to all leads alike; a sorting rule for follow-up,
not a frozen gate): real chance p <= 0.05, at least 3 separate eclipses at 3 sigma, and the upside-down copy shows no peak at
Gaia's period (p > 0.10) OR only a clearly weaker one (its search score at most half the real score; fixed 5 Dec 2026, because
real eclipsing pairs with a secondary eclipse also give a shallow flipped peak: tools/gaia_edgeon/README.md). Writes leads.csv."""
import json, math, sys, numpy as np, pandas as pd
import os; sys.path.insert(0, os.path.join(os.environ.get('TT_REPO', '/home/user/transit-trials'), 'tools', 'gaia_edgeon'))  # TT_REPO = your clone of derek/transit-trials
from helpers import passes_triage
S = pd.read_csv('stars.csv').set_index('tic'); S = S[S.index.isin([json.loads(l)['tic'] for l in open('step3.jsonl')])]
rows = []
for l in open('step3.jsonl'):
    o = json.loads(l); t = o['tic']; r, n = o['real'], o['null']; s = S.loc[t]
    sig = [e for e, d, m in o['events'] if d > 3 * o['sd'] / m ** .5]
    rule = passes_triage(r['p'], n['p'], r['snr'], n['snr'], len(sig))
    rows.append(dict(tic=t, gaia_P=s.gaia_P, solution=s.solution_type, incl=s.incl, G=s.G, TESS_pattern=s.which, P_fit=r['P'], snr_at_gaia_P=r['snr'],
        chance_p_real=r['p'], chance_p_upside_down=n['p'], snr_upside_down=n['snr'], n_eclipses_3sigma=len(sig), depth_pct=100*o['depth'] if o['depth'] is not None else np.nan, sec_phase05_pct=100*o['sec05'] if o['sec05'] is not None else np.nan,
        odd_pct=100*o['odd'] if o['odd'] is not None else np.nan, even_pct=100*o['even'] if o['even'] is not None else np.nan, dur_h=r['dur']*24,
        class_after_lists=s.cls, why=s.why, passes_triage_rule=bool(rule)))
d = pd.DataFrame(rows).sort_values('chance_p_real'); d.round(4).to_csv('leads.csv', index=False)
pd.set_option('display.width', 250); print(d.drop(columns=['solution','why','incl']).round(3).to_string())
