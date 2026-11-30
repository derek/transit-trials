import json, sys, math, collections, pandas as pd
rows = [json.loads(l) for l in open(sys.argv[1])]
out = []
for r in rows:
    fn = r['key'].split('#')[0]; s = fn.split('/')[1] if fn.startswith('searches') else fn.split(':')[0]
    if 'error' in r:
        out.append(dict(search=s, tic=r['tic'], invert=r['invert'], status='unmeasured', why=r['error'][:80])); continue
    V = r['vet']; oc = {o[0]: o[1] for o in r['outcomes']}
    nonpass = [g for g, o in oc.items() if o != 'pass' and g not in ('G0b_known', 'G0b_tce')]
    rel = math.sqrt(V['oot_chi2']) / V['snr'] if V.get('oot_chi2') and V.get('snr') else float('nan')
    out.append(dict(search=s, tic=r['tic'], invert=r['invert'], P=V['P'], sde=V.get('sde'), snr=V.get('snr'),
                    c2=V.get('oot_chi2'), cr=V.get('oot_chi2_red'), rel=rel, oot=oc.get('G1_oot'),
                    status='passes every gate' if not nonpass else ('fails G0 only' if nonpass == ['G0_stat'] else 'fails'),
                    nonpass=';'.join(nonpass)))
D = pd.DataFrame(out); D.to_csv(sys.argv[2], index=False)
print(D.groupby(['invert', 'status']).size())
print('G1_oot now passes:', (D.oot == 'pass').sum(), 'of', D.oot.notna().sum())
print(D[D.oot == 'pass'][['search', 'tic', 'invert', 'P', 'snr', 'c2', 'cr', 'rel', 'nonpass']].to_string())
print(D.groupby(['search', 'invert']).agg(n=('tic', 'size'), oot_pass=('oot', lambda s: (s == 'pass').sum()),
      all_pass=('status', lambda s: (s == 'passes every gate').sum()), unm=('status', lambda s: (s == 'unmeasured').sum())).to_string())
