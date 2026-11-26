# Gaia DR3 field within 120" of each star; flags which stars could make each dip even if 100% eclipsed
# (faint-neighbour limit dG_max = -2.5 log10(depth)).
import sys,os,json; sys.path.insert(0,'/mnt/project-files/shared-data'); sys.path.insert(0,'.')
import numpy as np, lccache as lc
from cfg import STARS
out={}
for tic in (402710280,4206066):
    g0=lc.gaia_for_tic(tic); cone=lc.gaia_cone(tic,radius_arcsec=120,ra=float(g0['ra']),dec=float(g0['dec'])) if 'ra' in lc.gaia_cone.__code__.co_varnames else lc.gaia_cone(tic,radius_arcsec=120)
    cone=cone.copy(); cone['dG']=cone['phot_g_mean_mag']-float(g0['phot_g_mean_mag'])
    cone.to_csv(os.path.expanduser(f'~/work/out/gaia_120_{tic}.csv'),index=False)
    sig=[s for s in STARS.values() if s['tic']==tic and s['T0'] is not None]
    r={}
    for s in sig:
        lim=-2.5*np.log10(s['depth']); able=cone[(cone['dG']<lim)&(cone['sep_arcsec']>0.5)]
        r[s['name']]=dict(dG_max=float(lim),n_able=int(len(able)),able=[dict(source_id=str(int(x.source_id)),G=float(x.phot_g_mean_mag),dG=float(x.dG),sep=float(x.sep_arcsec),plx=None if not np.isfinite(x.parallax) else float(x.parallax)) for x in able.sort_values('sep_arcsec').itertuples()])
    out[str(tic)]=r
    print(tic,'n in 120"',len(cone)); print(cone.sort_values('sep_arcsec')[['source_id','phot_g_mean_mag','dG','sep_arcsec','parallax','ruwe']].head(8).to_string())
    for k,v in r.items(): print(' ',k,'dG_max %.2f'%v['dG_max'],'able:',[(a['sep'],round(a['dG'],2)) for a in v['able']][:8])
json.dump(out,open(os.path.expanduser('~/work/out/faint_neighbour.json'),'w'),indent=1)
