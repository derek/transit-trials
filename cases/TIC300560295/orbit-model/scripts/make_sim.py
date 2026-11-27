"""Export the best-fit orbits for the website's orbit player (cases/TIC300560295/orbit-sim.json).
Every half year from 1990 to 2060: the osculating elements of the eclipsing pair's relative orbit and of the
outer orbit (pair's centre of mass to the bright star), from the same N-body integration as the fit."""
import os, sys, json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np, photodyn as PD
HERE=os.path.dirname(os.path.abspath(__file__))
best=json.load(open(os.path.join(HERE,'..','data','best_fit.json'))); p=[best[n] for n in PD.NAMES]; d=dict(zip(PD.NAMES,p))
yrs=np.arange(1990,2060.01,0.5); T=(yrs-2000.0)*365.25+2451544.5-2457000.0
rows={}
for direction in (1,-1):
    sim,_=PD.build(p)
    for y,t in (zip(yrs[T>=PD.TREF],T[T>=PD.TREF]) if direction>0 else zip(yrs[T<PD.TREF][::-1],T[T<PD.TREF][::-1])):
        sim.integrate(t); a,b,c=sim.particles
        o1=b.orbit(primary=a)
        # outer orbit: bright star relative to the pair's centre of mass
        import rebound
        com=rebound.Particle(m=a.m+b.m,x=(a.m*a.x+b.m*b.x)/(a.m+b.m),y=(a.m*a.y+b.m*b.y)/(a.m+b.m),z=(a.m*a.z+b.m*b.z)/(a.m+b.m),
                             vx=(a.m*a.vx+b.m*b.vx)/(a.m+b.m),vy=(a.m*a.vy+b.m*b.vy)/(a.m+b.m),vz=(a.m*a.vz+b.m*b.vz)/(a.m+b.m))
        o2=c.orbit(primary=com,G=PD.G)
        rows[float(y)]=[round(float(v),6) for v in (t,o1.a/PD.RSUN,o1.e,o1.inc,o1.Omega,o1.omega,o1.M,o1.P,o2.a,o2.e,o2.inc,o2.Omega,o2.omega,o2.M,o2.P)]
ys=sorted(rows)
out=dict(tic=300560295,made_by='cases/TIC300560295/orbit-model/scripts/make_sim.py',source='cases/TIC300560295/orbit-model/data/best_fit.json',
         note='Angles in radians; observer on +z; sky orientation (rotation about the line of sight) is not known from eclipses. Inner sizes in solar radii, outer in AU, times in days (BJD-2457000).',
         masses=[round(d['m1'],4),round(d['m2'],4),round(d['m3'],4)],radii=[round(d['R1'],4),round(d['R2'],4)],
         light=[round((1-d['l3'])/(1+d['fr']),5),round((1-d['l3'])*d['fr']/(1+d['fr']),5),round(d['l3'],5)],limb=[0.47,0.19],
         names=['larger star of the pair','smaller star of the pair','bright third star'],measured_years=[2018,2026],start_year=2000,
         columns=['t','a1','e1','i1','O1','w1','M1','P1','a2','e2','i2','O2','w2','M2','P2'],years=ys,rows=[rows[y] for y in ys])
dst=os.path.join(HERE,'..','..','orbit-sim.json'); json.dump(out,open(dst,'w'),separators=(',',':'))
print(os.path.getsize(dst),'bytes',len(ys),'epochs'); print(rows[2026.0])
