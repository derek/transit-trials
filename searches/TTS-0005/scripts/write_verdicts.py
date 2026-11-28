import sys,json,pandas as pd,numpy as np,os
sys.path.insert(0,'/mnt/project-files/shared-data'); import verdicts as vd
D='/mnt/project-files/discovery-tess-planets/candidate3/data'
SAMPLE='K-dwarfs'; TV='run3-gates-v1 (dip/bump ratio > 37.2; gates.py)'
R=[json.loads(l) for l in open(f'{D}/res_K.jsonl')]; I1={json.loads(l)['tic']:json.loads(l) for l in open(f'{D}/res_K_inv.jsonl')}
mx=lambda r:max(p['dchi'] for p in r['peaks'])
NULL=max(mx(I1[r['tic']])/mx(r) for r in R)
a=pd.read_csv(f'{D}/allpeaks.csv')
sid=lambda P:f'P={P:.5f}d'
CV='candidate3/scripts (srchk.py, gates.py, applyg.py);model=claude-opus-5-5'
run=vd.Run(sample=SAMPLE,threshold_version=TV,code_version=CV,source='discovery-tess-planets/candidate3/data')
for r in R:
    t=r['tic']; run.add(t,'search.screened','info',value=len(r['peaks']))
    p=r['peaks'][0]; ratio=p['dchi']/mx(I1[t])
    run.add(t,'search.dip_bump_ratio','pass' if ratio>NULL else 'fail',value=ratio,threshold=f'> {NULL:.1f} (null max)',signal_id=sid(p['P']))
for _,x in a[(a.ratio>2)&a.g0].iterrows():
    run.add(x.tic,'novelty.known_object','pass' if x.new else 'fail',value='no match' if x.new else x.knownwhy[:80],
            threshold='TOI/CTOI/planet/SPOC TCE, ratio n/m<=10 within 0.3%',reason='' if x.new else x.knownwhy[:120],signal_id=sid(x.P))
MAP=[('odd/even','vet.odd_even'),('secondary','vet.secondary'),('out-of-transit','vet.oot_chi2'),('rotation','vet.rotation_alias'),
     ('single event','vet.single_event'),('weakest season','vet.season_snr'),('SNR','vet.snr'),('depth<=0','vet.depth_positive'),
     ('median/mean','vet.consistency'),('measurable events','vet.consistency'),('transits','vet.transit_count'),('Rp','vet.size'),('duration','vet.duration'),('centroid','vet.full_battery')]
for f in ['gate_r2.csv','gate_v2extra.csv']:
    for _,g in pd.read_csv(f'{D}/{f}').iterrows():
        why=g.result.split(': ',1)[-1]; test=next((tt for k,tt in MAP if k in why),'vet.full_battery')
        run.add(g.tic,test,'fail',reason=g.result,signal_id=sid(g.P))
        run.add(g.tic,'verdict','fail',reason=f'first failed gate: {g.result}',signal_id=sid(g.P))
run.flush()
nul=vd.Run(sample=SAMPLE,threshold_version=TV,code_version=CV,data_kind='inverted',source='candidate3/data/res_K_inv.jsonl (upside-down null, v1)')
for r in R:
    t=r['tic']; nul.add(t,'search.dip_bump_ratio','info',value=mx(I1[t])/mx(r),reason='bump/dip ratio in flipped light curve (null)')
nul.flush(); print(run.run_id,nul.run_id,'null',NULL)
