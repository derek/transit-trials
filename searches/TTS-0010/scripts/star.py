# Our own stellar parameters (process guide step 7).
#  K dwarf TIC 4206066 (MKs 4.9): Mann et al. 2015 R(MKs) (+[Fe/H] free version, 2.89% scatter) and Mann et al. 2019 M(MKs) (n=5).
#  TIC 402710280 (Teff ~5180 K, R ~0.8, outside Mann's range): Gaia G + parallax + bolometric correction
#  (Andrae+2018 polynomial) -> L; Teff (TIC 5182+-121 and Gaia GSP-Phot) -> R; mass from Mann 2019 is invalid here,
#  so M from the Pecaut & Mamajek main-sequence table interpolated in Teff (+-8%).  Monte Carlo.
import sys,json,os; sys.path.insert(0,'/mnt/project-files/shared-data')
import numpy as np, lccache as lc
rng=np.random.default_rng(0); N=200000
def q(a): return [float(np.percentile(a,16)),float(np.median(a)),float(np.percentile(a,84))]
out={}
for tic in (402710280,4206066):
    g=lc.gaia_for_tic(tic); tm=lc.twomass([tic]).iloc[0]; ti=lc.tic_info(tic)
    plx=rng.normal(float(g['parallax'])+0.02,np.hypot(float(g['parallax_error']),0.01),N)   # Lindegren zero point ~-0.02 mas
    Ks=rng.normal(float(tm['Kmag']),float(tm['e_Kmag']) if 'e_Kmag' in tm else 0.02,N)
    MKs=Ks+5*np.log10(plx/1000)+5
    r=dict(gaia_dr3=str(g['source_id']),gaia_match=str(g.get('_match','')),G=float(g['phot_g_mean_mag']),plx=float(g['parallax']),
           ruwe=float(g['ruwe']),teff_gspphot=(None if g['teff_gspphot'] is None or str(g['teff_gspphot']) in ('','nan','None','--') else float(g['teff_gspphot'])),
           Ks=float(tm['Kmag']),MKs=q(MKs),tic=dict(R=float(ti['rad']),M=float(ti['mass']),rho_sun=float(ti['rho']),Teff=float(ti['Teff'])))
    if tic==4206066:
        R=1.9515-0.3520*MKs+0.01680*MKs**2; R*=rng.normal(1,0.0289,N)
        z=MKs-7.5; M=10**(-0.642-0.208*z-8.43e-4*z**2+7.87e-3*z**3+1.42e-4*z**4-2.13e-4*z**5)*rng.normal(1,0.02,N)
        r['method']='Mann2015 R(MKs) + Mann2019 M(MKs)'
    else:
        G=rng.normal(float(g['phot_g_mean_mag']),0.003,N); AG=np.abs(rng.normal(0.0,0.03,N))   # 67 pc: little dust
        Teff=rng.normal(5150,120,N); MG=G+5*np.log10(plx/1000)+5-AG
        dT=Teff-5772; BC=6.0e-02+6.731e-05*dT-6.647e-08*dT**2+2.859e-11*dT**3-7.197e-15*dT**4
        L=10**((4.74-(MG+BC))/2.5); R=np.sqrt(L)/(Teff/5772)**2
        tT=np.array([4600,4760,4900,5040,5170,5280,5340,5490,5560,5660]); tM=np.array([0.73,0.75,0.78,0.81,0.85,0.88,0.90,0.93,0.95,0.98])
        M=np.interp(Teff,tT,tM)*rng.normal(1,0.08,N); r['L_sun']=q(L); r['Teff_used']='5150+-120'
        r['method']='Gaia G + BC -> L; Teff -> R; Pecaut&Mamajek M(Teff) +-8%'
    rho=M/R**3
    r.update(R_sun=q(R),M_sun=q(M),rho_sun=q(rho),rho_cgs=q(rho*1.41))
    out[str(tic)]=r; print(tic,json.dumps(r,indent=0))
json.dump(out,open(os.path.expanduser('~/work/out/star.json'),'w'),indent=1)
