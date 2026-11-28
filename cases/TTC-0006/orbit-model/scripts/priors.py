"""Main-sequence priors that tie the eclipsing pair's radii and brightness to their masses, and the
pair's share of the total light to the system's measured absolute brightness."""
import os; WORK=os.environ.get('T3_WORK','work')   # scratch folder for inputs/outputs (see ../README.md)
import numpy as np
MT_TOT=3.62      # total absolute TESS magnitude: T=10.776, d=250 pc (plx 4.0 mas), A_T=0.17
def MT(m): return 4.26-11*np.log10(m)          # rough main-sequence absolute T magnitude, 0.5-1.3 Msun
def Rms(m): return 0.97*m**0.95                # rough main-sequence radius (Rsun)
def prior(p,names,sR=0.08,sF=0.28,sL=0.32):
    d=dict(zip(names,p))
    r=[np.log(d['R1']/Rms(d['m1']))/sR, np.log(d['R2']/Rms(d['m2']))/sR]
    r.append((np.log(d['fr'])+0.4*np.log(10)*(MT(d['m2'])-MT(d['m1'])))/sF)
    f1=10**(-0.4*(MT(d['m1'])-MT_TOT)); f2=10**(-0.4*(MT(d['m2'])-MT_TOT))
    r.append(np.log(max(1-d['l3'],1e-6)/(f1+f2))/sL)
    return np.array(r)
