import json,glob,os,sys,numpy as np,pandas as pd
cfg={237926599:('4673166452342224768','rv','4673166452341867136'),4206066:('3220388296975929984','t42B','3220388198192519424'),177037840:('5281932432524980352','rv',None),25154148:('4668849975849543424','rv',None)}
out={}
for tic,(nid,root,tid) in cfg.items():
    base=os.path.expanduser(f'~/work/{root}/{tic}')
    st=json.load(open(f'{base}/star.json')); tid=str(int(st['inputs']['gaia_dr3']))
    def stat(fn):
        h=pd.read_csv(fn,dtype={'source_id':str}); ct=float(h[h.source_id==tid].chi2.iloc[0]); cn=float(h[h.source_id==nid].chi2.iloc[0]); return cn-ct   # >0: target favoured
    real=stat(f'{base}/hostfit3_none.csv')
    rows={'target':[],'nbr':[]}
    for fn in sorted(glob.glob(f'{base}/hostfit3_*_o*_x1.0.csv')):
        k='nbr' if '/hostfit3_nbr' in fn else 'target'; rows[k].append(round(stat(fn),1))
    r=dict(real_stat=round(real,1),fakes_on_target=rows['target'],fakes_on_neighbour=rows['nbr'],neighbour=nid,
           note='statistic = chi2(neighbour hosts dip) - chi2(target hosts dip); positive favours the target. Fakes at 1.0x the real depth (same lost light), different orbital phases.')
    for k in ('target','nbr'):
        v=np.array(rows[k]); 
        if len(v)>1: r[f'{k}_mean']=float(v.mean()); r[f'{k}_sd']=float(v.std(ddof=1)); r[f'real_minus_{k}_in_sd']=float((real-v.mean())/max(v.std(ddof=1),1))
    out[tic]=r; print(tic,json.dumps(r))
json.dump(out,open(os.path.expanduser('~/work/rv/cal_summary.json'),'w'),indent=1)
