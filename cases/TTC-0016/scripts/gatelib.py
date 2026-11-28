# Gate definitions shared by gates.py and test_gates.py. Every gate is fail-closed:
# missing / NaN / empty inputs evaluate to FAIL, never PASS.
import numpy as np
HARM=[1,2,.5,3,1/3]
def _num(x):
    try: x=float(x)
    except Exception: return np.nan
    return x
def evaluate(V,st,tce_periods,known_periods):
    """V: vet dict, st: dict with rad, mass; tce_periods / known_periods: lists for this TIC.
    Returns (first_failed_gate or 'PASS', derived dict)."""
    P=_num(V.get('P')); Rs=_num(st.get('rad')); Ms=_num(st.get('mass'))
    if not Ms==Ms: Ms=Rs
    dep=_num(V.get('depth'))
    oe=abs(_num(V.get('odd'))-_num(V.get('even')))/np.hypot(_num(V.get('odd_e')),_num(V.get('even_e')))
    sec=_num(V.get('sec05'))/_num(V.get('sec05_e'))
    rot=min(abs(_num(V.get('rotP'))/P*m-1) for m in [1,2,.5])<0.01 and _num(V.get('rotPow'))>0.05
    ss=V.get('season_snr') or []
    ss_min=min(ss) if len(ss)>=2 else np.nan       # fewer than 2 seasons = no held-out check = fail
    a_R=4.2*P**(2/3)*Ms**(1/3)/Rs
    dur_ratio=_num(V.get('dur_h'))/(P/np.pi/a_R*24)
    Rp=np.sqrt(dep)*Rs*109.1 if dep>0 else np.nan
    match=lambda L: any(Q==Q and Q>0 and min(abs(P/Q*m-1) for m in HARM)<0.003 for Q in L)
    G=[('G0b not TOI/CTOI/known planet',not match(known_periods)),
       ('G0b not SPOC TCE',not match(tce_periods)),
       ('G1 depth>0',dep>0),('G1 SNR>7',_num(V.get('snr'))>7),('G1 odd-even<3sig',oe<3),('G1 secondary<3sig',sec<3),
       ('G1 OOT chi2<3',_num(V.get('oot_chi2'))<3),('G1 not rotation',not rot),
       ('G1 no single event>30%',_num(V.get('max_ev_frac'))<0.3),
       ('G1 >=2 seasons, each SNR>2',ss_min>2),('G2 >=3 transits',_num(V.get('ntr'))>=3),
       ('G3 Rp<8 Re',Rp<8),('G4 duration ratio 0.25-2',0.25<dur_ratio<2)]
    fail=next((n for n,ok in G if not ok),'PASS')
    return fail,dict(oe_sig=oe,sec_sig=sec,ss_min=ss_min,Rp_re=Rp,dur_ratio=dur_ratio,ngates=len(G))
