import numpy as np, csv
from scipy.stats import fisher_exact
D='/mnt/project-files/dr4-explore/728670102601913728/'
r=list(csv.DictReader(open(D+'catalina_csdr2.csv')))
print(r[0].keys(), set(x['MasterID'] for x in r))
t=np.array([float(x['MJD']) for x in r]); m=np.array([float(x['Mag']) for x in r]); e=np.array([float(x['Magerr']) for x in r])
base=np.median(m); print('n',len(t),'mjd %.0f-%.0f'%(t.min(),t.max()),'median V %.2f faintest %.2f'%(base,m.max()))
n=np.round(t); u=np.unique(n); tn=np.array([t[n==x].mean() for x in u]); mn=np.array([np.median(m[n==x]) for x in u])
d=mn-base; dim=d>=0.3
print('nights',len(tn),'dimmed >=0.3:',dim.sum(),'(%.0f%%)'%(100*dim.mean()),' deepest %.2f mag'%d.max())
P,C,HW=109.15,60000.0,22.0
def inw(t,P=P,C=C,hw=HW): return np.abs(((t-C)/P+0.5)%1-0.5)*P<=hw
for lab,sel in [('all 2005-2016',tn>0),('2005-2011',tn<55927),('2012-2016',tn>=55927)]:
    w=inw(tn)&sel; o=(~inw(tn))&sel
    a,b,c,dd=(dim&w).sum(),(~dim&w).sum(),(dim&o).sum(),(~dim&o).sum()
    print('%-14s inside %d/%d (%.0f%%)  outside %d/%d (%.0f%%)  Fisher one-sided p=%.2g'%(lab,a,a+b,100*a/(a+b),c,c+dd,100*c/(c+dd),fisher_exact([[a,b],[c,dd]],alternative='greater')[1]))
# blind scan on Catalina alone
def scan(tn,dim,Ps):
    out=[]
    for P in Ps:
        best=0
        for c in np.linspace(0,P,40,endpoint=False):
            w=inw(tn,P,c,0.2015*P)
            if w.sum()<8 or (~w).sum()<8: continue
            best=max(best,dim[w].mean()-dim[~w].mean())
        out.append(best)
    return np.array(out)
Ps=np.exp(np.linspace(np.log(20),np.log(400),600)); S=scan(tn,dim,Ps); k=np.argsort(S)[::-1][:6]
print('Catalina-only blind scan top periods:',[(round(Ps[i],1),round(S[i],2)) for i in k])
i=np.argmin(abs(Ps-109.15)); print('at 109.15: %.2f rank %d/600'%(S[i],(S>S[i]).sum()+1))
rng=np.random.default_rng(5); mx=[scan(tn,rng.permutation(dim),Ps[::6]).max() for j in range(100)]
print('shuffle null max: median %.2f 95%% %.2f'%(np.median(mx),np.percentile(mx,95)))
# finer: best period with phase fixed to the chart's centre, Catalina only
Pf=np.linspace(100,120,401); s=[dim[inw(tn,p)].mean()-dim[~inw(tn,p)].mean() for p in Pf]; j=int(np.argmax(s)); print('centre fixed at MJD 60000: best P %.2f contrast %.2f; at 109.15: %.2f'%(Pf[j],s[j],s[int(np.argmin(abs(Pf-109.15)))]))
