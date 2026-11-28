"""Does the fitted orbit reproduce what Gaia saw years before TESS?  Run the model backwards over Gaia's
DR3 observing window and compute (a) the curvature of the photocentre track (Gaia 'Acceleration9' numbers),
(b) the proper-motion change between DR2 and DR3, (c) the bright star's velocity swing (Gaia RVS scatter)
and its velocity on the night of the GALAH spectrum. The orbit's orientation on the sky (a rotation and a
mirror flip) is unknown from eclipses, so only rotation-free quantities are compared."""
import os; WORK=os.environ.get('T3_WORK','work')   # scratch folder for inputs/outputs (see ../README.md)
import sys,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np, photodyn as PD
AUD=1731.45683   # km/s per AU/day
def track(p,times):
    sim,d=PD.build(p); out=[]
    order=np.argsort(-times)   # integrate backwards from TREF
    res=np.zeros((len(times),6))
    for j in order:
        sim.integrate(times[j]); a,b,c=sim.particles[0],sim.particles[1],sim.particles[2]
        mt=a.m+b.m; res[j]=[(a.m*a.x+b.m*b.x)/mt,(a.m*a.y+b.m*b.y)/mt,c.x,c.y,c.vz,(a.m*a.vz+b.m*b.vz)/mt]
    return res,d
def predict(p,plx=4.0735,l3G=None):
    d=dict(zip(PD.NAMES,p)); l3=d['l3'] if l3G is None else l3G
    t3=np.linspace(-136.5,901.5,300)       # DR3 astrometry window, BTJD
    r,_=track(p,t3)
    X=(l3*r[:,2]+(1-l3)*r[:,0])*plx; Y=(l3*r[:,3]+(1-l3)*r[:,1])*plx    # photocentre, mas
    ty=(t3-389.0)/365.25                     # years from J2016.0
    A=np.vstack([np.ones_like(ty),ty,ty**2/2,ty**3/6]).T
    cx,*_=np.linalg.lstsq(A,X,rcond=None); cy,*_=np.linalg.lstsq(A,Y,rcond=None)
    acc=np.hypot(cx[2],cy[2]); jerk=np.hypot(cx[3],cy[3])
    ang=np.degrees(np.arccos((cx[2]*cx[3]+cy[2]*cy[3])/(acc*jerk)))
    # linear proper motions over the DR2 and DR3 windows
    def pm(lo,hi):
        w=(t3>=lo)&(t3<=hi); B=np.vstack([np.ones(w.sum()),ty[w]]).T
        return np.array([np.linalg.lstsq(B,X[w],rcond=None)[0][1],np.linalg.lstsq(B,Y[w],rcond=None)[0][1]])
    dpm=pm(-136.5,901.5)-pm(-136.5,531.5)
    dpm_mag=np.hypot(*dpm); dpm_ang=np.degrees(np.arccos((dpm[0]*cx[2]+dpm[1]*cy[2])/(dpm_mag*acc)))
    resid=np.sqrt(np.mean((X-A[:,:2]@cx[:2]*0-np.polyval(np.polyfit(ty,X,1),ty))**2+(Y-np.polyval(np.polyfit(ty,Y,1),ty))**2))
    # radial velocity of the bright star (positive = receding; observer on +z)
    rv=-r[:,4]*AUD
    tg=np.array([763.0])                    # GALAH spectrum 2017-01-09
    rg,_=track(p,tg); rv_g=-rg[0,4]*AUD
    return dict(acc=acc,jerk=jerk,acc_jerk_angle=ang,dpm=dpm_mag,dpm_vs_acc_angle=dpm_ang,rms_about_line_mas=resid,
                rv_ptp=float(np.ptp(rv)),rv_galah_minus_mean=float(rv_g-rv.mean()),K3=float(np.ptp(-track(p,np.linspace(500,500+d['P2'],200))[0][:,4]*AUD)/2))
OBS=dict(acc=np.hypot(7.268055,-1.546374),jerk=np.hypot(4.939451,3.418263),
         acc_jerk_angle=float(np.degrees(np.arctan2(3.418263,4.939451)-np.arctan2(-1.546374,7.268055))),
         dpm=float(np.hypot(-16.949+20.414,8.459-9.187)),rv_ptp=15.28,rv_galah_minus_mean=29.538-25.763)
if __name__=='__main__':
    p=json.load(open(sys.argv[1] if len(sys.argv)>1 else WORK+'/fit_best.json'))
    r=predict([p[n] for n in PD.NAMES])
    for k,v in r.items(): print(f'{k:22s} model {v:8.3f}   observed {OBS.get(k,float("nan")):8.3f}')
