"""H-0173 test, step 1 (analysis of saved files only; no archive calls, no rule change).
Reads the saved chance-test files of Gaia edge-on eclipse slices 1-5 and lists:
 A) stars that fail the TTS-0165 triage rule ONLY on its upside-down condition
    (real chance p <= 0.05, >= 3 eclipses at 3 sigma, upside-down chance p <= 0.10);
 B) the cost side: the same rules applied to the flipped copies (flipped copy as the 'signal', real copy as its control).
Rules compared (fixed before looking at the numbers, see README "Plan"):
  old   : upside-down p > 0.10
  depth : upside-down p > 0.10 OR flipped depth at most half the real primary depth ("primary-depth-only match")
  score : upside-down p > 0.10 OR flipped search score at most half the real score (tools/gaia_edgeon fix 2)
Eclipse counts exist only for the real copies, so for flipped copies the >= 3 eclipses condition is not applied (upper bound)."""
import json, sys, pandas as pd
R = '/home/user/transit-trials/searches/'
SL = {1: 'TTS-0165/data/chance_test.jsonl', 2: 'TTS-0169/data/chance_test.jsonl', 3: 'TTS-0170/data/chance_test.jsonl',
      4: 'TTS-0172/data/step3.jsonl', 5: 'TTS-0173/data/step3.jsonl'}
def ok_null(p_null, sig, ctl, ratio=0.5):
    return p_null > 0.10 or (sig is not None and ctl is not None and ctl > 0 and abs(sig) <= ratio * ctl)
rows = []
for k, f in SL.items():
    seen = set()
    for l in open(R + f):
        o = json.loads(l); t = o['tic']
        if t in seen: continue
        seen.add(t); r, n = o['real'], o['null']
        n3 = sum(1 for e, d, m in o['events'] if d > 3 * o['sd'] / m ** .5)
        rd, nd = r.get('depth'), n.get('depth')
        real_core = r['p'] <= 0.05 and n3 >= 3
        rows.append(dict(slice=k, source=f.split('/')[0], tic=t, n_ecl_3sig=n3, p_real=r['p'], p_null=n['p'], snr_real=r['snr'], snr_null=n['snr'],
            depth_real=rd, depth_null=nd, depth_ratio=(nd / rd if rd and nd is not None else None), score_ratio=n['snr'] / r['snr'],
            old=real_core and n['p'] > 0.10, depth=real_core and ok_null(n['p'], nd, rd), score=real_core and ok_null(n['p'], n['snr'], r['snr']),
            fails_only_updown=real_core and n['p'] <= 0.10,
            # flipped copy judged as if it were the signal (real copy is its control); eclipse count not applied
            flip_old=n['p'] <= 0.05 and r['p'] > 0.10, flip_depth=n['p'] <= 0.05 and ok_null(r['p'], rd, nd), flip_score=n['p'] <= 0.05 and ok_null(r['p'], r['snr'], n['snr'])))
d = pd.DataFrame(rows); d.round(5).to_csv(sys.argv[1] if len(sys.argv) > 1 else 'data/all_chance_rows.csv', index=False)
print('stars per slice', d.groupby('slice').size().to_dict(), 'total', len(d))
for c in ['old', 'depth', 'score', 'fails_only_updown', 'flip_old', 'flip_depth', 'flip_score']: print(c, int(d[c].sum()))
pd.set_option('display.width', 250)
print(d[d.fails_only_updown][['slice', 'source', 'tic', 'n_ecl_3sig', 'p_real', 'p_null', 'snr_real', 'snr_null', 'depth_real', 'depth_null', 'depth_ratio', 'score_ratio', 'depth', 'score']].round(4).to_string())
