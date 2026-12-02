"""For each picked star, what did the toolkit make of NASA's planet-like signal? (TTS-0145, NASA leftovers batch 2)
  python3 nasa_match.py BATCH_JSON RUN_DIR OUT_JSON
Looks for a search peak within 1% of NASA's period at ratios 1, 1/2, 2, 1/3, 3 (strongest score first) and lists the
cheap vetting tests that triage row failed (G0b = already on a known list). Reports only; judges nothing."""
import sys, json, glob, gzip, os
B, RUN, OUT = sys.argv[1:4]
b = json.load(open(B))
def rows(*pats):
    out = []
    for pat in pats:
        for f in sorted(glob.glob(os.path.join(RUN, pat))):
            op = gzip.open if f.endswith('.gz') else open
            out += [json.loads(l) for l in op(f, 'rt')]
    return out
S = {r['tic']: r for r in rows('search_[0-9]*.jsonl', 'search.jsonl.gz')}
T = rows('triage.jsonl', 'triage.jsonl.gz')
res = []
for st in b['stars']:
    if st['outcome'] != 'planet-like': continue
    tic = st['tic']
    sig = st.get('picked_signal') or next(s for s in st['nasa_signals'] if not s['eb_flag'] and s['mes'] >= 10 and s['n_transits'] >= 3
                                         and 0.5 <= s['radius_re'] <= 6 and s['period'] > 0.5)
    P = sig['period']
    hit = None
    for p in sorted(S.get(tic, {}).get('peaks', []), key=lambda p: -p['sde']):
        for ratio in (1, 0.5, 2, 1 / 3, 3):
            if abs(p['P'] / (P * ratio) - 1) < 0.01:
                hit = dict(P=round(p['P'], 4), sde=round(p['sde'], 1), mode=p.get('mode'), ratio=round(ratio, 3)); break
        if hit: break
    fails = None
    if hit:
        tr = [r for r in T if r['tic'] == tic and 'vet' in r and abs(r['vet']['P'] / hit['P'] - 1) < 0.002]
        if tr: fails = sorted({o[0] for o in tr[0]['outcomes'] if o[1] != 'pass'})
    res.append(dict(row=st['row'], tic=tic, nasa_P=P, nasa_mes=sig['mes'], nasa_rp=sig['radius_re'],
                    nasa_biggest_rp=max(s['radius_re'] for s in st['nasa_signals']), diplo_peak=hit,
                    gate_fails_at_that_period=fails))
json.dump(res, open(OUT, 'w'), indent=1)
for r in res: print(r['row'], r['tic'], r['nasa_P'], round(r['nasa_rp'], 1), round(r['nasa_biggest_rp'], 1), r['diplo_peak'], r['gate_fails_at_that_period'])
