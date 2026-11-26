# Cheap triage gates (G0b-G4) on a search shortlist; logs the first failed gate per star.
# usage: python3 gates.py shortlist.csv vetcache.jsonl gate_log.csv
import pandas as pd,json,numpy as np,sys,os,vet,gatelib
from multiprocessing import Pool
sl=pd.read_csv(sys.argv[1]); cache=sys.argv[2]; out=sys.argv[3]
tic=pd.read_csv('targets_M10.csv').set_index('ID')
tce=pd.read_csv('tce_all.csv'); tceP=tce.groupby('ticid').tce_period.apply(list).to_dict()
toi=pd.read_csv('toi.csv'); ct=pd.read_csv('ctoi.csv'); ps=pd.read_csv('ps.csv'); ps['tic']=ps.tic_id.str.replace('TIC ','').astype(float)
known={}
for t,P in list(zip(toi['TIC ID'],toi['Period (days)']))+list(zip(ct['TIC ID'],ct['Period (days)']))+list(zip(ps.tic,ps.pl_orbper)):
    if t==t: known.setdefault(int(t),[]).append(P)
LCDIR=os.environ.get('LCDIR','lcs')
def f(r):
    try: return vet.vet(int(r[0]),float(r[1]),lcdir=LCDIR)
    except Exception as e: return dict(tic=int(r[0]),err=str(e))
done={}
if os.path.exists(cache):
    for l in open(cache): o=json.loads(l); done[o['tic']]=o
todo=[(t,p) for t,p in zip(sl.tic,sl.P) if t not in done]
with Pool(4) as p, open(cache,'a') as fo:
    for o in p.imap_unordered(f,todo): fo.write(json.dumps(o)+'\n'); done[o['tic']]=o
rows=[]
for t,sde in zip(sl.tic,sl.sde):
    V=done[t]; R=dict(tic=t,sde=sde,P=V.get('P'),t0=V.get('t0'),depth_ppm=V.get('depth_ppm'),snr=V.get('snr'),dur_h=V.get('dur_h'),ntr=V.get('ntr'))
    if 'err' in V: R['fail']='error'; rows.append(R); continue
    st=tic.loc[t]; fail,der=gatelib.evaluate(V,dict(rad=st.rad,mass=st.mass),tceP.get(t,[]),known.get(t,[]))
    R.update(der); R.update(Tmag=st.Tmag,Rs=st.rad,contratio=st.contratio,fail=fail); rows.append(R)
d=pd.DataFrame(rows); d.to_csv(out,index=False)
print(len(d)); print(d.fail.value_counts().to_string())
pd.set_option('display.width',250)
print(d[d.fail=='PASS'].sort_values('snr',ascending=False).to_string())
