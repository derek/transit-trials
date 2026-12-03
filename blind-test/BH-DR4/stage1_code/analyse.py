from fit import *
from scipy.optimize import minimize
TOFF=2739.375   # published t_periastron is relative to J2017.5 (found empirically; README says J2010)
# rough main-sequence relation (mass Msun, M_G, BP-RP), general knowledge, no extinction
MS=np.array([[0.10,14.6,3.8],[0.15,13.0,3.3],[0.20,12.2,3.0],[0.30,11.0,2.7],[0.40,10.1,2.45],[0.50,9.2,2.2],
 [0.60,8.2,1.85],[0.70,7.2,1.45],[0.80,6.3,1.15],[0.90,5.5,0.95],[1.00,4.7,0.82],[1.10,4.2,0.70],[1.20,3.7,0.60],
 [1.40,3.0,0.45],[1.60,2.4,0.35],[2.00,1.5,0.15],[2.5,0.8,0.0],[3.0,0.2,-0.1],[4.0,-0.6,-0.2],[5.0,-1.2,-0.25],[8,-2.5,-0.3],[15,-4.0,-0.35]])
def mass_from_MG(MG): return float(np.interp(-MG,-MS[:,1],MS[:,0]))
def MG_from_mass(m): return np.interp(m,MS[:,0],MS[:,1])
def col_from_MG(MG): return float(np.interp(-MG,-MS[:,1],MS[:,2]))
def Lg(MG): return 10**(-0.4*MG)
def m2_from_f(f,M1):
    lo,hi=1e-4,1e4
    for _ in range(200):
        m=np.sqrt(lo*hi)
        if m**3/(M1+m)**2>f: hi=m
        else: lo=m
    return m
def max_a0_luminous(MGobs,P_yr,triple=False):
    """largest photocentre semimajor axis (AU) a pair of MS stars (or star + MS twin pair) can give,
    with combined light matching MGobs"""
    best=0
    for q in np.linspace(0.02,1.0,99):
        # find m1 so combined light = observed
        def tot(m1):
            m2=q*m1
            L2=2*Lg(MG_from_mass(m2/2)) if triple else Lg(MG_from_mass(m2))
            return -2.5*np.log10(Lg(MG_from_mass(m1))+L2)
        lo,hi=0.1,15
        if not (tot(lo)>=MGobs>=tot(hi)): continue
        for _ in range(60):
            mid=(lo+hi)/2
            if tot(mid)>MGobs: lo=mid
            else: hi=mid
        m1=lo;m2=q*m1
        L1=Lg(MG_from_mass(m1)); L2=2*Lg(MG_from_mass(m2/2)) if triple else Lg(MG_from_mass(m2))
        a=((m1+m2)*P_yr**2)**(1/3); a0=a*abs(m2/(m1+m2)-L2/(L1+L2))
        best=max(best,a0)
    return best
def nll(x,d,y,w):
    P,e,Tp=x
    if not(0<=e<0.98 and P>1): return 1e30
    return solve(design(d,0,P,e,Tp),y,w)[1]
def run(c):
    o,p,d=load(c); y=d['centroid_pos_al_mas']; s=d['centroid_pos_error_al_mas']
    t=d['time_days_since_J2010']; span=t.max()-t.min(); n=len(y)
    w=1/s
    P0,e0,T0=o['period'],o['eccentricity'],o['t_periastron']+TOFF
    chi_pub=solve(design(d,0,P0,e0,T0),y,w)[1]
    r=minimize(nll,[P0,e0,T0],args=(d,y,w),method='Nelder-Mead',options=dict(xatol=1e-4,fatol=1e-3,maxiter=4000))
    P,e,Tp=r.x; chi_orb=r.fun
    chi5=solve(design(d,0),y,w)[1]; chi7=solve(design(d,0,acc=1),y,w)[1]
    # error inflation from best-fit orbit model
    dof=n-12; ufac=np.sqrt(max(chi_orb/dof,1.0))
    # global periodogram (in units of inflated errors)
    best_other=None
    Ps=np.exp(np.linspace(np.log(5),np.log(6000),2500))
    pg=[]
    for Pt in Ps:
        bb=1e30
        for et in (0.0,0.4,0.7,0.9):
            for Tt in np.linspace(0,Pt,8,endpoint=False) if et>0 else [0.0]:
                bb=min(bb,solve(design(d,0,Pt,et,Tt),y,w)[1])
        pg.append(bb)
    pg=np.array(pg)
    # best chi2 outside +-15% of fitted P
    mask=np.abs(np.log(Ps/P))>0.15
    alt_i=np.argmin(np.where(mask,pg,1e30)); P_alt=Ps[alt_i]; chi_alt=pg[alt_i]
    X=design(d,0,P,e,Tp); th,chi,Aw=solve(X,y,w)
    cov=np.linalg.inv(Aw.T@Aw)*ufac**2
    A,B,F,G=th[5:]; plx=th[4]
    a0,inc=ti2campbell(A,B,F,G)
    # MC for a0
    rng=np.random.default_rng(1)
    draws=rng.multivariate_normal(th,cov,4000)
    a0s=np.array([ti2campbell(*dd[5:])[0] for dd in draws]); plxs=draws[:,4]
    a0_pub,_=ti2campbell(o['a_thiele_innes'],o['b_thiele_innes'],o['f_thiele_innes'],o['g_thiele_innes'])
    return dict(code=c,n=n,span=span,P_pub=P0,e_pub=e0,P=P,e=e,a0=a0,a0_err=np.std(a0s),a0_pub=a0_pub,inc=inc,
        plx=plx,plx_err=np.sqrt(cov[4,4]),plx_pub=o['parallax'],plx_pub_err=o['parallax_error'],sig=o['significance'],
        chi_pub=chi_pub,chi_orb=chi_orb,chi5=chi5,chi7=chi7,ufac=ufac,P_alt=P_alt,chi_alt=chi_alt,
        G=p['phot_g_mean_mag'],bprp=p['bp_rp'],gmag_sd=float(np.std(d['g_mag'])),excess=float(d['source_excess_noise_mas'][0]),
        a0_draws=a0s,plx_draws=plxs)
if __name__=='__main__':
    import pickle
    cs=sys.argv[1:]
    out={c:run(c) for c in cs}
    pickle.dump(out,open('res_'+cs[0]+'.pkl','wb'))
    for c in cs:
        R=out[c];print(c,{k:(round(v,3) if isinstance(v,float) else v) for k,v in R.items() if 'draws' not in k})
