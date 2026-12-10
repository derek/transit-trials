import numpy as np, sys
D='/mnt/project-files/dr4-explore/728670102601913728/'
P0,C0,HW=109.15,60000.0,22.0
def nights(t,d):
    n=np.round(t); u=np.unique(n); return np.array([t[n==x].mean() for x in u]),np.array([d[n==x].max() for x in u])
def inwin(t,P=P0,c=C0,hw=HW):
    ph=((t-c)/P+0.5)%1-0.5; return np.abs(ph)*P<=hw
def fisher(a,b,c,d):
    from scipy.stats import fisher_exact
    return fisher_exact([[a,b],[c,d]],alternative='greater')[1]
def report(name,t,d,thr=0.3):
    tn,dn=nights(t,d); dim=dn>=thr; w=inwin(tn)
    a,b=(dim&w).sum(),(~dim&w).sum(); c,dd=(dim&~w).sum(),(~dim&~w).sum()
    print('%-22s nights %3d | inside window dimmed %d/%d (%.0f%%) | outside %d/%d (%.0f%%) | one-sided Fisher p=%.3g'%(name,len(tn),a,a+b,100*a/max(a+b,1),c,c+dd,100*c/max(c+dd,1),fisher(a,b,c,dd)))
    return tn,dim
import csv
rows=list(csv.DictReader(open(D+'combined_dimming.csv')))
for band in (['GaiaG'],['ZTFg','ZTFr'],['GaiaG','ZTFg','ZTFr']):
    t=np.array([float(r['mjd']) for r in rows if r['band'] in band]); d=np.array([float(r['dmag_below_baseline']) for r in rows if r['band'] in band])
    tn,dim=report('+'.join(band),t,d)
# scan: is 109.15 special? for all-data, scan P 20-400 with centre free, same duty (40%)
t=np.array([float(r['mjd']) for r in rows]); d=np.array([float(r['dmag_below_baseline']) for r in rows]); tn,dn=nights(t,d); dim=dn>=0.3
def best_stat(tn,dim,Ps):
    out=[]
    for P in Ps:
        best=0
        for c in np.linspace(0,P,40,endpoint=False):
            w=inwin(tn,P,c,0.2015*P)
            if w.sum()<5 or (~w).sum()<5: continue
            s=dim[w].mean()-dim[~w].mean()
            best=max(best,s)
        out.append(best)
    return np.array(out)
Ps=np.exp(np.linspace(np.log(20),np.log(400),600)); S=best_stat(tn,dim,Ps)
k=np.argsort(S)[::-1][:6]; print('scan (centre free, 40%% duty): top periods',[(round(Ps[i],1),round(S[i],2)) for i in k])
i109=np.argmin(abs(Ps-109.15)); print('at 109.15 d: contrast %.2f, rank %d of %d'%(S[i109],(S>S[i109]).sum()+1,len(Ps)))
rng=np.random.default_rng(3); mx=[]
for j in range(100): mx.append(best_stat(tn,rng.permutation(dim),Ps[::6]).max())
print('shuffle null max contrast: median %.2f, 95%% %.2f'%(np.median(mx),np.percentile(mx,95)))
# WISE visits
for m,lab in [(55330,'normal'),(55520,'DIP'),(56794,'normal'),(56985,'normal'),(57153,'normal'),(57347,'normal'),(57512,'DIP'),(57712,'DIP'),(57873,'normal'),(58078,'normal'),(58236,'normal'),(58442,'normal'),(58600,'slight'),(58808,'normal'),(58965,'normal'),(59173,'normal'),(59331,'slight'),(59538,'normal'),(59696,'normal'),(59905,'normal'),(60060,'normal'),(60269,'normal'),(60427,'slight')]:
    ph=((m-C0)/P0+0.5)%1-0.5; print('WISE visit %d %-6s offset from window centre %+5.0f d %s'%(m,lab,ph*P0,'IN' if abs(ph*P0)<=HW else 'out'))
