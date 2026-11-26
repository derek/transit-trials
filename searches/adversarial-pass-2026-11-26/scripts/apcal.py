"""Null-phase calibration of the aperture-size test (apdepth.py).
White-noise error bars are too small for pixel tests (see toi-revet-batch PROCESS_NOTES), so the scatter is
measured: the same measurement at transit-free phases (periodic) or shifted times (single event), with and
without a fake dip planted on the target, 1 px and 2 px away."""
import sys, os, json, numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,'/mnt/project-files/shared-data')
import lccache as lc, apdepth as A

def targets(which):
    if which=='7552':
        tic=235057120; eph=dict(kind='periodic',P=13.174281238060736,t0=3699.28528,dur=3.066/24)
        nb=A.gaia_nb(tic,[(4768586125849189760,'G15.9@60'),(4768586160208927872,'G12.9@44'),(4768586155913611008,'G18.9@43')])
    elif which=='7766':
        tic=384482338; eph=dict(kind='periodic',P=3.672716136771796,t0=3772.107988,dur=5.40/24); nb=[]
    elif which=='4027':
        tic=402710280; eph=dict(kind='periodic',P=36.33986,t0=3838.2008,dur=5.27/24); nb=[]
    elif which=='1939':
        tic=193980106; eph=dict(kind='single',tc=3575.8466,dur=8.8/24); nb=[]
    elif which=='3869':
        tic=38699429; eph=dict(kind='periodic',P=11.718161,t0=1329.5278,dur=1.43/24)
        c=lc.gaia_cone(tic,radius_arcsec=60); c=c[(c.sep_arcsec>10)&(c.phot_g_mean_mag<18.5)].sort_values('sep_arcsec').head(6)
        nb=[dict(name='G%.1f@%.0f'%(r.phot_g_mean_mag,r.sep_arcsec),ra=float(r.ra),dec=float(r.dec),pmra=r.pmra,pmdec=r.pmdec) for r in c.itertuples()]
        g=lc.gaia_cone(tic,radius_arcsec=60); r=g[(g.sep_arcsec>10)&(g.sep_arcsec<20)].sort_values('phot_g_mean_mag').head(1)
        nb+= [dict(name='G%.1f@%.0f'%(x.phot_g_mean_mag,x.sep_arcsec),ra=float(x.ra),dec=float(x.dec),pmra=x.pmra,pmdec=x.pmdec) for x in r.itertuples() if not any(abs(x.sep_arcsec-float(n['name'].split('@')[1]))<1 for n in nb)]
    return tic,eph,nb

def shifted(eph,k):
    e=dict(eph)
    if eph['kind']=='single': e['tc']=eph['tc']+k          # k in days
    else: e['t0']=eph['t0']+k*eph['P']                     # k in phase
    return e

class Shift:
    """apdepth.run measures 'control' at +0.5 P (or +2 d). To measure at an arbitrary null phase, pass an
    ephemeris moved by (k - 0.5 P) so that its control window lands on phase k."""
def run_at(tic,eph,nb,k,inject=None):
    e=shifted(eph,k-(0.5 if eph['kind']!='single' else 2.0))
    o=A.run(tic,e,nb,inject=inject); return o['combined']['control'],o['combined']['nbr_control']

if __name__=='__main__':
    which=sys.argv[1]; tic,eph,nb=targets(which)
    A.BIN_S=600.0 if eph['dur']<2.5/24 else 1800.0
    real=A.run(tic,eph,nb)
    tot=real['combined']['target']['2.5'][0]/0.93
    ks=[0.1,0.2,0.3,0.4,0.5,0.6,0.7,0.8,0.9] if eph['kind']!='single' else [-8,-6,-4,-2,2,4,6,8]
    out=dict(tic=tic,eph=eph,total_dip_e_s=tot,real=real['combined'],blank_sectors=real.get('empty_sectors') or [],sectors=sorted(real['sectors']),null=[],planted={})
    for k in ks:
        c0,n0=run_at(tic,eph,nb,k)
        if c0['1.0'] is None: continue
        rec=dict(k=k,ap={r:c0[r][0] for r in c0 if c0[r]},nbr={n:v[0] for n,v in n0.items() if v})
        for off in (0,1,2):
            c,n=run_at(tic,eph,nb,k,inject=(tot,off))
            d1=c['1.0'][0]-c0['1.0'][0]; d25=c['2.5'][0]-c0['2.5'][0]
            rec['plant%d'%off]=dict(conc_diff=d1/d25, conc_raw=c['1.0'][0]/c['2.5'][0], nbr={m:v[0] for m,v in n.items() if v})
        out['null'].append(rec); print(which,'k',k,{r:round(v,2) for r,v in rec['ap'].items()},'raw conc on/1px/2px: %.2f %.2f %.2f'%tuple(rec['plant%d'%o]['conc_raw'] for o in (0,1,2)),flush=True)
    N=out['null']
    S=lambda v:(float(np.mean(v)),float(np.std(v)),len(v))
    out['summary']=dict(
        real_conc=real['combined']['target']['1.0'][0]/real['combined']['target']['2.5'][0],
        null_ap_std={r:float(np.std([x['ap'][r] for x in N])) for r in N[0]['ap']},
        null_ap_mean={r:float(np.mean([x['ap'][r] for x in N])) for r in N[0]['ap']},
        planted_conc_raw={('off%d'%o):S([x['plant%d'%o]['conc_raw'] for x in N]) for o in (0,1,2)},
        null_nbr_std={n:float(np.std([x['nbr'][n] for x in N if n in x['nbr']])) for n in (N[0]['nbr'] if N else {})},
        nbr_if_on_target={n:S([x['plant0']['nbr'][n]-x['nbr'][n] for x in N if n in x['nbr']]) for n in (N[0]['nbr'] if N else {})},
        real_nbr={n:v[:2] for n,v in real['combined']['nbr'].items() if v})
    json.dump(out,open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','data','apcal_%d.json'%tic),'w'),indent=1,default=float)
    print(which,'SUMMARY',json.dumps(out['summary'],default=float))
    print(which,'real apertures',{r:'%.2f'%v[0] for r,v in real['combined']['target'].items() if v})
