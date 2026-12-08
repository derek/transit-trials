import numpy as np, pandas as pd, sys
K=4.74047; R0=8.122; Z0=0.0208; VS=np.array([12.9,245.6,7.78])
AG=np.array([[-0.0548755604,-0.8734370902,-0.4838350155],[0.4941094279,-0.4448296300,0.7469822445],[-0.8676661490,-0.1980763734,0.4559837762]])
def mc(d, n=500, seed=1, plx_sys=0.01, rv_override=None):
    rng=np.random.default_rng(seed); N=len(d)
    a=np.radians(d.ra.values)[:,None]; de=np.radians(d.dec.values)[:,None]
    z=lambda: rng.standard_normal((N,n))
    plx=d.parallax.values[:,None]+z()*np.hypot(d.parallax_error.values,plx_sys)[:,None]
    z1,z2=z(),z()
    c=d.pmra_pmdec_corr.fillna(0).values[:,None]
    pmra=d.pmra.values[:,None]+d.pmra_error.values[:,None]*z1
    pmde=d.pmdec.values[:,None]+d.pmdec_error.values[:,None]*(c*z1+np.sqrt(1-c**2)*z2)
    rvv=(d.radial_velocity.values if rv_override is None else rv_override)
    rv=rvv[:,None]+d.radial_velocity_error.values[:,None]*z()
    ok=plx>0.0
    plx=np.where(ok,plx,np.nan)
    r=np.stack([np.cos(de)*np.cos(a)*np.ones_like(plx),np.cos(de)*np.sin(a)*np.ones_like(plx),np.sin(de)*np.ones_like(plx)])
    ah=np.stack([-np.sin(a)*np.ones_like(plx),np.cos(a)*np.ones_like(plx),np.zeros_like(plx)])
    dh=np.stack([-np.sin(de)*np.cos(a)*np.ones_like(plx),-np.sin(de)*np.sin(a)*np.ones_like(plx),np.cos(de)*np.ones_like(plx)])
    v=rv*r+K*(pmra*ah+pmde*dh)/plx
    vg=np.einsum('ij,jkn->ikn',AG,v)+VS[:,None,None]
    dist=1/plx
    pg=np.einsum('ij,jkn->ikn',AG,r*dist)
    x=pg[0]-R0; y=pg[1]; zz=pg[2]+Z0
    rg=np.sqrt(x*x+y*y+zz*zz)
    vtot=np.sqrt((vg**2).sum(0))
    vr=(vg[0]*x+vg[1]*y+vg[2]*zz)/rg
    return vtot, rg, vr, dist
def summarize(d, vesc=550., **kw):
    vt,rg,vr,_=mc(d,**kw)
    out=d[["source_id"]].copy()
    out["v_med"]=np.nanmedian(vt,1); out["v_lo"]=np.nanpercentile(vt,2.5,1); out["v_hi"]=np.nanpercentile(vt,97.5,1)
    out["r_kpc"]=np.nanmedian(rg,1); out["p_gt_vesc"]=np.nanmean(vt>vesc,1)
    out["p_gt_600"]=np.nanmean(vt>600,1)
    out["vr_med"]=np.nanmedian(vr,1)
    return out
if __name__=="__main__":
    d=pd.read_csv("strict400_all.csv")
    outs=[summarize(d.iloc[i:i+5000]) for i in range(0,len(d),5000)]
    o=pd.concat(outs); o.to_csv("speeds_real.csv",index=False)
    print(len(o),(o.p_gt_vesc>0.5).sum(),(o.p_gt_vesc>0.95).sum(),(o.v_lo>550).sum(),(o.v_lo>600).sum())
