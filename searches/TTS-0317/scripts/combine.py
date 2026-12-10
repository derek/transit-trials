import csv,numpy as np,sys
D='/mnt/project-files/dr4-explore/728670102601913728/'
pts=[]  # mjd, dmag, band
g=list(csv.DictReader(open(D+'dl_EPOCH_PHOTOMETRY.csv')))
for r in g: pts.append((float(r['g_obs_time'])+55197.0, float(r['g_mag'])-14.76,'GaiaG'))
z=list(csv.DictReader(open(D+'ztf_lightcurve.csv')))
for r in z:
    base={'zg':15.235,'zr':14.665}[r['filtercode']]
    pts.append((float(r['mjd']),float(r['mag'])-base,'ZTF'+r['filtercode'][1]))
pts.sort()
with open(D+'combined_dimming.csv','w') as f:
    f.write('mjd,dmag_below_baseline,band\n')
    for p in pts: f.write('%.4f,%.3f,%s\n'%p)
t=np.array([p[0] for p in pts]); d=np.array([p[1] for p in pts])
print('n',len(t),'frac dimmed >0.1 mag: %.2f'%np.mean(d>0.1),' >0.5: %.2f'%np.mean(d>0.5),' >1.5: %.2f'%np.mean(d>1.5))
# per-night dedupe
night=np.round(t*2)/2
u=np.unique(night); tn=np.array([t[night==x].mean() for x in u]); dn=np.array([d[night==x].mean() for x in u])
print('nights',len(tn),'frac dimmed >0.1: %.2f'%np.mean(dn>0.1))
# periodicity: for trial periods, measure how concentrated the dimmed nights are in phase (Rayleigh) and phase-dispersion
flag=dn>0.15
best=[]
Ps=np.exp(np.linspace(np.log(1.5),np.log(1500),60000))
R=np.array([abs(np.mean(np.exp(2j*np.pi*tn[flag]/P))) for P in Ps])
R0=np.array([abs(np.mean(np.exp(2j*np.pi*tn/P))) for P in Ps])  # sampling window
idx=np.argsort(R-R0)[::-1][:1]
order=np.argsort(R)[::-1]
pk=[]
for k in order:
    if all(abs(np.log(Ps[k]/Ps[j]))>0.01 for j in pk): pk.append(k)
    if len(pk)==8: break
print('n dimmed nights',flag.sum())
print('top Rayleigh periods (P, R dimmed, R all-sampling):',[(round(Ps[k],2),round(R[k],2),round(R0[k],2)) for k in pk])
# null: shuffle which nights are dimmed (keeping clusters is hard; simple shuffle)
rng=np.random.default_rng(1); mx=[]
for i in range(200):
    fl=rng.permutation(flag); mx.append(max(abs(np.mean(np.exp(2j*np.pi*tn[fl]/P))) for P in Ps[::30]))
print('shuffle null max R: median %.2f 95%% %.2f 99%% %.2f'%(np.median(mx),np.percentile(mx,95),np.percentile(mx,99)))
# yearly dimmed fraction
for y0 in range(56900,61000,365):
    m=(tn>=y0)&(tn<y0+365)
    if m.sum(): print('mjd %d-%d nights %d dimmed>0.15: %d (%.0f%%) deepest %.2f'%(y0,y0+365,m.sum(),flag[m].sum(),100*flag[m].mean(),dn[m].max()))
