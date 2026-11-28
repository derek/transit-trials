"""Re-derive every headline number of the run-3 report from the raw output files (not from any summary)."""
import json,pandas as pd,numpy as np,os,gzip
D=os.path.join(os.path.dirname(__file__),'..','data')
def J(name):
    fn=f'{D}/{name}'
    op=open if os.path.exists(fn) else (lambda f:gzip.open(f+'.gz','rt'))
    return [json.loads(l) for l in op(fn)]
R=J('res_K.jsonl'); I1=J('res_K_inv.jsonl'); I2=J('res_K_inv2.jsonl')
T=pd.read_csv(f'{D}/targets3.csv')
print('stars in sample',len(T),'| searched',len(R),'errors',sum('err' in r for r in R),'| null v1',len(I1),'| null v2',len(I2))
mx=lambda r:max(p['dchi'] for p in r['peaks'])
i1={r['tic']:mx(r) for r in I1}; i2={r['tic']:mx(r) for r in I2}
null1=max(i1[r['tic']]/mx(r) for r in R); null2=max(i2[r['tic']]/mx(r) for r in R)
print('null max bump/dip ratio: v1 %.1f  v2 %.1f'%(null1,null2))
a=pd.read_csv(f'{D}/allpeaks.csv')
s=a[(a.ratio>null1)&a.g0]
print('signals above null max passing G0: %d in %d stars; new: %d'%(len(s),s.tic.nunique(),s.new.sum()))
for k in sorted(s.knownwhy.str.split(' P=').str[0].str[7:40].unique()): print('   ',k)
c=a[(a.ratio>2)&a.g0]; print('ratio>2 & G0: %d signals; already known %d; new %d'%(len(c),(~c.new).sum(),c.new.sum()))
g=pd.read_csv(f'{D}/gate_r2.csv'); g=g.merge(a[['tic','P','new']].rename(columns={'P':'Ps'}),on='tic',how='left')
gr=pd.read_csv(f'{D}/gate_r2.csv'); print('vetted new-at-the-time signals',len(gr),'PASS',(gr.result=='PASS').sum())
print('   first failed gate:',gr.result.str.split(':').str[0].value_counts().to_dict())
k=pd.read_csv(f'{D}/gate_known.csv'); print('known planets/candidates through same gates: %d of %d pass'%((k.result=='PASS').sum(),len(k)))
print('   median/mean single-transit depth, passing known: %.2f-%.2f'%(k[k.result=="PASS"].med_over_mean.min(),k[k.result=="PASS"].med_over_mean.max()))

# strongest signals: stars whose best peak has dip/bump ratio > 5 and passes G0 season/contrast cuts
b=a[(a['rank']==0)&a.g0&(a.ratio>5)]
print('stars with best-peak ratio>5 passing G0 cuts: %d; already known at that period (n/m<=10): %d'%(len(b),(~b.new).sum()))
# completeness: TOIs with planet-like dispositions in the sample, recovered as any of the 5 peaks
toi=pd.read_csv(f'{D}/toi_used.csv'); toi=toi[toi['TIC ID'].isin(T.ID)&toi['TFOPWG Disposition'].isin(['PC','CP','KP','APC'])]
rec=0
for t,P in zip(toi['TIC ID'],toi['Period (days)']):
    pk=a[a.tic==t].P.values
    if P==P and P>0 and len(pk) and min(min(abs(x/P*m-1) for m in [1,2,.5,3,1/3]) for x in pk)<0.003: rec+=1
print('TOI planet candidates (PC/CP/KP/APC) in sample: %d; recovered among the top 5 peaks: %d'%(len(toi),rec))
b=a[(a['rank']==0)&(a.ratio>5)]
print('stars with best-peak ratio>5 (no G0 cut): %d; already known at that period: %d'%(len(b),(~b.new).sum()))
