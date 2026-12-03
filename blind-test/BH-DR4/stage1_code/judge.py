import pickle,glob,numpy as np,json
from analyse import *
R={}
for f in glob.glob('res_*.pkl'): R.update(pickle.load(open(f,'rb')))
cols_ms=MS[:,2]; MG_ms=MS[:,1]
def MG_at_colour(c): return float(np.interp(-c,-cols_ms,MG_ms))
rows=[]
for c in sorted(R):
    r=R[c]; plx=r['plx_pub']; plxe=r['plx_pub_err']
    MG=r['G']+5*np.log10(plx/100)
    evol=MG < MG_at_colour(r['bprp'])-1.5
    Pyr=r['P']/365.25
    a0AU=r['a0_draws']/np.maximum(r['plx_draws'],1e-3)
    a0AU_n=r['a0']/plx
    if evol: M1s=[0.8,1.5,3.0]
    else:
        m=mass_from_MG(MG); M1s=[m*0.85,m,m*1.15]
    f=a0AU**3/Pyr**2; fq=np.percentile(f,[16,50,84])
    M2lo=m2_from_f(fq[0],M1s[0]); M2n=m2_from_f(fq[1],M1s[1]); M2hi=m2_from_f(fq[2],M1s[2])
    if evol:
        maxb=maxt=np.nan
        dark = M2lo>M1s[2]       # companion more massive than any plausible giant -> cannot be a normal star
        dark_note='giant: MS companion heavier than giant impossible' if dark else 'giant dominates light; companion could be faint MS star'
    else:
        maxb=max_a0_luminous(MG,Pyr); maxt=max_a0_luminous(MG,Pyr,True)
        lo=np.percentile(a0AU,2.5)
        dark = lo>maxt
        dark_note='photocentre orbit too big for any luminous MS companion or MS pair' if dark else ('too big for single MS companion, a close MS pair could do it' if lo>maxb else 'luminous MS companion can explain it')
    dchi_acc=(r['chi7']-r['chi_orb'])/r['ufac']**2
    dchi_alt=(r['chi_alt']-r['chi_orb'])/r['ufac']**2
    snr=r['a0']/r['a0_err']
    flags=[]
    if r['sig']<5: flags.append(f"published significance {r['sig']:.1f}<5")
    if snr<5: flags.append(f"a0 only {snr:.1f} sigma in refit")
    if dchi_acc<50: flags.append(f"orbit barely beats an acceleration model (dchi2={dchi_acc:.0f})")
    if dchi_alt<25: flags.append(f"another period {r['P_alt']:.0f} d fits nearly as well (dchi2={dchi_alt:.0f})")
    if r['P']>r['span']: flags.append(f"period {r['P']:.0f} d longer than {r['span']:.0f}-d span")
    if r['ufac']>3: flags.append(f"poor fit (errors x{r['ufac']:.1f})")
    if abs(r['P']-r['P_pub'])/r['P_pub']>0.05: flags.append(f"refit period {r['P']:.0f} d != published {r['P_pub']:.0f} d")
    if plx/plxe<5: flags.append('parallax under 5 sigma')
    if abs(r['plx']-plx)>5*np.hypot(r['plx_err'],plxe): flags.append(f"refit parallax {r['plx']:.3f} vs {plx:.3f}")
    rows.append(dict(code=c,MG=MG,evol=bool(evol),bprp=r['bprp'],M1=M1s,P=r['P'],P_pub=r['P_pub'],e=r['e'],a0=r['a0'],snr=snr,a0AU=a0AU_n,
      f=fq.tolist(),M2=[M2lo,M2n,M2hi],dark=bool(dark),dark_note=dark_note,maxb=maxb,maxt=maxt,flags=flags,sig=r['sig'],
      dchi_acc=dchi_acc,dchi_alt=dchi_alt,ufac=r['ufac'],span=r['span'],n=r['n'],plx=plx,plxe=plxe,excess=r['excess'],P_alt=r['P_alt'],inc=r['inc']))
json.dump(rows,open('rows.json','w'),indent=1,default=float)
for x in rows:
    print(f"{x['code']} MG={x['MG']:5.2f} {'GIANT' if x['evol'] else 'MS   '} bprp={x['bprp']:.2f} M1={x['M1'][1]:.2f} P={x['P']:7.1f} e={x['e']:.2f} a0={x['a0']:.3f}({x['snr']:.0f}s) a0AU={x['a0AU']:.3f} f={x['f'][1]:.3f} M2={x['M2'][0]:.2f}/{x['M2'][1]:.2f}/{x['M2'][2]:.2f} maxMS={x['maxb']:.3f}/{x['maxt']:.3f} dark={x['dark']} | {'; '.join(x['flags'])}")
