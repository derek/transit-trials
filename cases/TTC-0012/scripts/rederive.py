# Re-derive every headline number from raw output files (not from summaries).
import pandas as pd,numpy as np,json,gzip
D='/mnt/project-files/discovery-tess-planets/single-transit/data/'
t=pd.read_csv(D+'targets.csv'); ev=[json.loads(l) for l in gzip.open(D+'events.jsonl.gz','rt')]
R=pd.read_csv(D+'triage_all.csv'); A=pd.read_csv(D+'triage_A1.csv'); I=pd.read_csv(D+'inject.csv')
out=[]
out.append(f"stars searched: {len(ev)} (targets file {len(t)}), sector light curves: {int(t.nsec.sum())}")
for k in ('dip','inv'):
    x=R[R.run==k]; out.append(f"{k}: events SES>=7: {len(x)}, pass C/K/P gates: {(x.fail=='PASS').sum()}")
inv=A[(A.run=='inv')]; out.append(f"null (inverted) events SES>=12 passing gates: {len(inv)}; asteroid gate: {inv.A1.value_counts().to_dict()}")
thr=inv[inv.A1!='FAIL'].ses.max(); out.append(f"null maximum SES after all gates (UNMEASURED counted as surviving): {thr:.1f}")
dip=A[(A.run=='dip')&(A.A1=='PASS')&(A.ses>thr)]
out.append(f"real dips above null max: {len(dip)} events on {dip.tic.nunique()} stars: "+'; '.join(f"TIC {r.tic} SES {r.ses:.1f} depth {r.depth*1e6:.0f} ppm dur {r.dur_h} h Rp {r.Rp:.1f} Re" for r in dip.itertuples()))
dA=A[(A.run=='dip')]; out.append(f"real dips SES>=12 removed by asteroid gate: {(dA.A1=='FAIL').sum()} of {len(dA)}")
I['ok']=(I.fail=='PASS')&(I.ses>thr)
for lo,hi in [(5e-4,1e-3),(1e-3,2e-3),(2e-3,4e-3),(4e-3,1e-2)]:
    x=I[(I.dep>lo)&(I.dep<=hi)]; out.append(f"injected depth {lo*1e6:.0f}-{hi*1e6:.0f} ppm: n={len(x)} found {x.found.mean():.2f}, pass gates {(x.fail=='PASS').mean():.2f}, pass gates & SES>{thr:.0f} {x.ok.mean():.2f}")
# candidate, from the raw light curve
z=np.load('lc/193980106.npz'); g=(z['q']==0); tt=z['t'][g]; f=z['f'][g]
TC=3575.8466; inn=np.abs(tt-TC)<0.12; side=(np.abs(tt-TC)>0.25)&(np.abs(tt-TC)<1.0)
out.append(f"TIC 193980106 depth from raw PDCSAP (|dt|<2.9 h vs 6-24 h baseline): {(np.median(f[side])-np.median(f[inn]))*1e6:.0f} ppm, n_in={inn.sum()}")
q=np.load('c1/qlp_event.npz'); inn=np.abs(q['t']-TC)<0.12; side=(np.abs(q['t']-TC)>0.25)&(np.abs(q['t']-TC)<1.0)
out.append(f"TIC 193980106 depth from raw QLP SAP: {(np.median(q['f'][side])-np.median(q['f'][inn]))*1e6:.0f} ppm")
p=json.load(open(D+'pix.json')); out.append(f"pixel host fit: best {p['host_ranking'][0]['source_id']} (sep {p['host_ranking'][0]['sep']}\"), next-best worse by dchi2 {p['dchi2_next_vs_best']:.0f}; control dchi2 {p['control_best_host'][2]}; diff-image centroid offset {p['offset_arcsec']:.1f}\"")
F=json.load(open(D+'fit.json')); out.append(f"fit: P {F['P_days'][1]:.0f} (+{F['P_days'][2]-F['P_days'][1]:.0f}/-{F['P_days'][1]-F['P_days'][0]:.0f}) d, 5-95% {F['P_5_95'][0]:.0f}-{F['P_5_95'][1]:.0f} d; k {F['k'][1]:.4f}; b {F['b'][1]:.2f}; Rp {F['Rp_earth'][1]:.2f} Re = {F['Rp_jup'][1]:.2f} RJ; R* {F['star']['R'][0]:.3f}+-{F['star']['R'][1]:.3f}; rho* {F['star']['rho_sun'][0]:.2f}+-{F['star']['rho_sun'][1]:.2f} solar; shortest P allowed by coverage {F['shortest_allowed_P']:.1f} d")
n=pd.read_csv(D+'neighbours_s83.csv'); out.append(f"s83 neighbour light curves within 15': {len(n)}, max dip at event time {n.depth_ppm.max():.0f} ppm (target 7000)")
open(D+'../numbers.md','w').write('# Numbers re-derived from raw files (scripts/rederive.py)\n\n'+'\n'.join('- '+x for x in out)+'\n'); print('\n'.join(out))
