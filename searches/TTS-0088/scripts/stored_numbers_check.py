import sys, os, json, gzip, glob, math, pandas as pd
TT='/home/user/transit-trials'
sys.path.insert(0,TT+'/tools'); sys.path.insert(0,TT+'/tools/transit/..')
files = sorted(glob.glob(TT+'/searches/TTS-*/data/**/triage*.jsonl*', recursive=True)) + \
        sorted(glob.glob(TT+'/searches/TTS-*/data/**/null_triage.jsonl*', recursive=True))
rows=[]
for p in files:
    op = gzip.open if p.endswith('.gz') else open
    inv_file = 'inv' in os.path.basename(p) or 'null' in os.path.basename(p)
    with op(p,'rt') as fh:
        for line in fh:
            try: r=json.loads(line)
            except: continue
            if 'vet' not in r or 'outcomes' not in r: continue
            oc = {o[0]:o[1] for o in r['outcomes']}
            nonpass = [g for g,o in oc.items() if o!='pass']
            V=r['vet']
            rows.append(dict(file=os.path.relpath(p,TT), search=p.split('/')[5], tic=r['tic'], invert=bool(r.get('invert', inv_file)),
                P=V.get('P'), sde=V.get('sde'), mode=V.get('search_mode'), snr=V.get('snr'), c2=V.get('oot_chi2'), cr=V.get('oot_chi2_red'),
                dup_of=r.get('dup_of'), oot=oc.get('G1_oot'), nonpass=';'.join(nonpass), gates=';'.join(oc)))
D=pd.DataFrame(rows); D.to_csv('triage_rows.csv',index=False)
D['oot_only'] = D.nonpass=='G1_oot'
def v7(r):
    c2,cr,snr=r.c2,r.cr,r.snr
    if not (c2==c2): return 'unmeasured'
    if c2<3: return 'pass'
    rel = math.sqrt(c2)/snr if snr==snr and snr>0 else float('nan')
    return 'pass' if (cr==cr and cr<3 and rel==rel and rel<0.03) else 'fail'
O=D[D.oot_only].copy(); O['v7']=O.apply(v7,axis=1); O['copy']=O.dup_of.notna()
print(len(D), 'rows;', D.oot_only.sum(), 'G1_oot-only')
print(O.groupby(['search','invert']).agg(n=('tic','size'),copies=('copy','sum'),v7pass=('v7',lambda s:(s=='pass').sum()),has_red=('cr',lambda s:s.notna().sum())).to_string())
O.to_csv('oot_only_rows.csv',index=False)
