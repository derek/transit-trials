import sys, json, numpy as np; sys.path.insert(0,'/mnt/project-files/shared-data'); sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import lccache as lc, apdepth as A, skymap as SM
tic=235057120; eph=dict(kind='periodic',P=13.174281238060736,t0=3699.28528,dur=3.066/24)
g=lc.gaia_for_tic(tic); cuts=lc.tesscut(tic); c=lc.gaia_cone(tic,radius_arcsec=120)
print('ALL Gaia sources east of target (dx>10", |dy|<45", sep<90"):')
for r in c.itertuples():
    ddx=(r.ra-g['ra'])*np.cos(np.radians(g['dec']))*3600; ddy=(r.dec-g['dec'])*3600
    if ddx>10 and abs(ddy)<45 and r.sep_arcsec<90: print('  G%.2f dx %+.0f dy %+.0f'%(r.phot_g_mean_mag,ddx,ddy))
rows=[]
for s,p in sorted(cuts.items()):
    r=SM.pixmaps(p,eph,g,0.75)
    if r is None: continue
    D,E,dx,dy=r
    east=(dx>31)&(dx<75)&(np.abs(dy)<32); west=(dx<-31)&(dx>-75)&(np.abs(dy)<32); north=(dy>31)&(dy<75)&(np.abs(dx)<32); south=(dy<-31)&(dy>-75)&(np.abs(dx)<32); core=np.hypot(dx,dy)<32
    f=lambda m:(np.nansum(D[m]),np.sqrt(np.nansum(E[m]**2)))
    rows.append((s,)+f(core)+f(east)+f(west)+f(north)+f(south))
R=np.array(rows)
print('sector  core  | east | west | north | south   (missing light e/s, +-)')
for r in R: print(int(r[0]),' '.join('%6.2f+-%.2f'%(r[i],r[i+1]) for i in range(1,11,2)))
for name,i in (('core',1),('east',3),('west',5),('north',7),('south',9)):
    v,e=R[:,i],R[:,i+1]; w=1/e**2
    print(name,'weighted mean %.2f +- %.2f | median %.2f | robust scatter-based error %.2f | n>0: %d/%d'%((v*w).sum()/w.sum(),1/np.sqrt(w.sum()),np.median(v),1.4826*np.median(np.abs(v-np.median(v)))/np.sqrt(len(v))*1.25,(v>0).sum(),len(v)))
