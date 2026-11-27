import numpy as np, sys
from transit import data, periodic
TIC=459837008
PL={'01':(3.495042,2458816.152459-2457000,1.03),'02':(2.034437,2458817.092481-2457000,0.96),'03':(2.289103,2458818.073212-2457000,0.83)}
L=data.load(TIC); st=data.star(TIC, gaia=False)
def snr(t,f,P,t0,durh):
    ph=((t-t0)/P+0.5)%1-0.5; inn=np.abs(ph*P)<durh/48
    sd=1.4826*np.median(np.abs(f-np.median(f)))
    d=np.median(f[~inn])-np.mean(f[inn]); return d, d/sd*np.sqrt(inn.sum()), inn.sum()
def report(tb,fl,sd,info,label):
    print('==',label,'n',len(tb),'sd %.5f'%sd)
    for k,(P,t0,d) in PL.items():
        print('  TOI .%s P=%.4f depth %.5f snr %.1f npts %d'%(k,P,*snr(tb,fl,P,t0,d)))
    specs=periodic._spectra(tb,fl,sd,periodic.ref_duration(st),0.5,min(100,(tb[-1]-tb[0])/1.5))
    for mode,P,pw,t0,k,dep in specs:
        z=periodic.sde(pw)
        for kk,(Pt,_,_) in PL.items():
            m=np.abs(P/Pt-1)<0.003
            j=np.where(m)[0][np.argmax(z[m])] if m.any() else None
            if j is not None: print('   %s .%s best sde near true P: %.1f at %.4f (power %.1f, rank %d of %d)'%(mode,kk,z[j],P[j],pw[j],(z>z[j]).sum(),len(z)))
    return specs
if __name__=='__main__':
    for der in (False,True):
        report(*periodic.prep(L,star=st,derotate=der),'derotate=%s'%der)
