"""Triage gates for run 3. Every gate returns (ok, reason). Empty/missing input -> FAIL."""
import numpy as np
MULTS=sorted(set([n/m for n in range(1,11) for m in range(1,11)]))  # all ratios n/m with n,m<=10
def g0_search(p, sde_thr):
    ss=np.array([s[0] for s in p.get('seasons',[])])
    if len(ss)==0 or ss.sum()<=0: return False,'no season data'
    if not p['sde']>sde_thr: return False,f"SDE {p['sde']:.1f} <= {sde_thr:.1f}"
    if (ss>0.15*ss.sum()).sum()<2: return False,'<2 seasons contribute >15%'
    if ss.max()/ss.sum()>=0.8: return False,'one season >=80% of signal'
    if not p.get('contrast',0)>1.5: return False,f"contrast {p.get('contrast',0):.2f}<=1.5"
    return True,''
def g0b_known(tic,P,known):
    L=known.get(int(tic))
    if L is None: return True,''
    for Pk,src in L:
        if Pk==Pk and Pk>0 and min(abs(P/Pk*m-1) for m in MULTS)<0.003: return False,f'known: {src} P={Pk:.4f}'
    return True,''
def g1_lc(v):
    req=['odd','even','odd_e','even_e','sec05','sec05_e','oot_chi2','max_ev_frac','season_snr','snr','depth','rotP','rotPow']
    if any(k not in v or v[k] is None for k in req) or len(v['season_snr'])==0: return False,'missing vetting data'
    # odd/even uses errors from the scatter of individual transit depths (robust to red noise) when available
    oe=v['oe_robust'] if v.get('oe_robust') is not None else abs(v['odd']-v['even'])/np.hypot(v['odd_e'],v['even_e'])
    if not oe<3: return False,f'odd/even {oe:.1f} sigma'
    sec=v['sec05']/v['sec05_e']
    if not sec<3: return False,f'secondary {sec:.1f} sigma'
    if not v['oot_chi2']<3: return False,f"out-of-transit chi2 {v['oot_chi2']:.1f}"
    if v['rotPow']>0.05 and min(abs(v['rotP']/v['P']*m-1) for m in [1,2,.5])<0.01: return False,'period = rotation alias'
    if not v['max_ev_frac']<0.3: return False,f"single event {v['max_ev_frac']:.2f} of SNR^2"
    if not min(v['season_snr'])>2: return False,f"weakest season SNR {min(v['season_snr'])}"
    if not v['snr']>7: return False,f"SNR {v['snr']:.1f}"
    if not v['depth']>0: return False,'depth<=0'
    return True,''
def g1b_consistency(ev):
    """ev = individual transit depths. A real transit gives similar dips each time, so the median event
    depth is close to the mean; a few big glitches folded together give median << mean."""
    ev=np.asarray(ev,float)
    if len(ev)<3: return False,f'{len(ev)} measurable events'
    m=ev.mean()
    if not m>0: return False,'mean event depth <= 0'
    r=np.median(ev)/m
    if not r>0.5: return False,f'median/mean event depth {r:.2f}'
    return True,''
def g2_ntr(v):
    if not v.get('ntr',0)>=3: return False,f"{v.get('ntr',0)} transits"
    return True,''
def g3_size(v,Rs):
    if not (Rs==Rs and Rs>0): return False,'no stellar radius'
    rp=109.1*Rs*np.sqrt(max(v['depth'],0))
    if not rp<8: return False,f'Rp {rp:.1f} Re >= 8'
    return True,''
def g4_dur(v,Rs,Ms):
    if not (Rs==Rs and Ms==Ms and Rs>0 and Ms>0): return False,'no stellar R/M'
    a=(6.674e-11*Ms*1.989e30*(v['P']*86400)**2/(4*np.pi**2))**(1/3)
    Dexp=v['P']*24/np.pi*np.arcsin(Rs*6.957e8/a)
    r=v['dur_h']/Dexp
    if not 0.25<=r<=2.0: return False,f'duration ratio {r:.2f}'
    return True,''
def g5_centroid(v):
    cs=v.get('cen_shift')
    if not cs: return False,'no centroid data'
    sig=max(abs(a)/e for a,e in cs if e>0) if any(e>0 for a,e in cs) else np.inf
    if not sig<3: return False,f'centroid shift {sig:.1f} sigma'
    return True,''

def selftest():
    """Make every gate go red once on purpose, and check empty input fails."""
    good=dict(sde=20,seasons=[[10,0,0,0],[10,0,0,0]],contrast=3)
    assert g0_search(good,9)[0]
    assert not g0_search(dict(good,sde=5),9)[0]
    assert not g0_search(dict(good,seasons=[[100,0,0,0],[1,0,0,0]]),9)[0]
    assert not g0_search(dict(good,seasons=[]),9)[0]
    assert not g0_search(dict(good,contrast=1.1),9)[0]
    assert not g0b_known(5,8.4990,{5:[(1.6998,'TOI x')]})[0]  # 5x alias (TOI 409 case)
    assert not g0b_known(5,10.0,{5:[(20.0,'TOI x')]})[0] and g0b_known(5,10.0,{5:[(13.17,'TOI x')]})[0]
    v=dict(odd=1e-3,even=1e-3,odd_e=1e-4,even_e=1e-4,sec05=0,sec05_e=1e-4,oot_chi2=1,max_ev_frac=.1,season_snr=[5,5],snr=10,depth=1e-3,rotP=3.3,rotPow=.01,P=10,ntr=5,dur_h=3,cen_shift=[(0,1),(0,1)])
    assert g1_lc(v)[0]
    for k,bad in [('even',2e-3),('sec05',1e-3),('oot_chi2',5),('max_ev_frac',.5),('season_snr',[5,1]),('snr',5),('depth',-1e-4),('season_snr',[])]:
        assert not g1_lc(dict(v,**{k:bad}))[0],k
    assert not g1_lc(dict(v,rotP=10.0,rotPow=.2))[0]
    assert not g1_lc({})[0]
    assert g1b_consistency([1,1.1,.9,1,1.2])[0] and not g1b_consistency([5,0.1,0,0.2,0.1])[0] and not g1b_consistency([])[0] and not g1b_consistency([-1,-1,-1])[0]
    assert not g1_lc(dict(v,oe_robust=4.0))[0] and g1_lc(dict(v,even=2e-3,oe_robust=1.0))[0]
    assert g2_ntr(v)[0] and not g2_ntr(dict(v,ntr=2))[0] and not g2_ntr({})[0]
    assert g3_size(v,0.7)[0] and not g3_size(dict(v,depth=0.02),0.7)[0] and not g3_size(v,np.nan)[0]
    assert g4_dur(v,0.7,0.7)[0] and not g4_dur(dict(v,dur_h=12),0.7,0.7)[0] and not g4_dur(dict(v,dur_h=0.3),0.7,0.7)[0] and not g4_dur(v,np.nan,.7)[0]
    assert g5_centroid(v)[0] and not g5_centroid(dict(v,cen_shift=[(0.5,0.1),(0,1)]))[0] and not g5_centroid(dict(v,cen_shift=[]))[0]
    print('SELFTEST: every gate passed a good input, failed each bad input, and failed empty input')
if __name__=='__main__': selftest()
