import json,glob,sys,numpy as np
IN='/mnt/project-files/blind-test/BH-DR4/input'
def load(c):
    o=json.load(open(f'{IN}/{c}/orbit.json'));p=json.load(open(f'{IN}/{c}/photometry.json'))
    d=np.genfromtxt(f'{IN}/{c}/epoch_astrometry.csv',delimiter=',',names=True)
    return o,p,d
def kepler(M,e):
    E=M+e*np.sin(M)
    for _ in range(50): E=E-(E-e*np.sin(E)-M)/(1-e*np.cos(E))
    return E
def XY(t,P,e,Tp):
    M=2*np.pi*(t-Tp)/P; E=kepler(np.mod(M,2*np.pi),e)
    return np.cos(E)-e, np.sqrt(1-e*e)*np.sin(E)
def design(d,conv,P=None,e=None,Tp=None,acc=0):
    t=d['time_days_since_J2010']; tm=t.mean(); ty=(t-tm)/365.25
    psi=np.radians(d['scan_angle_deg'])
    sa,ca=(np.sin(psi),np.cos(psi)) if conv==0 else (np.cos(psi),np.sin(psi))
    cols=[sa,ca,sa*ty,ca*ty,d['parallax_factor_al']]
    if acc: cols+= [sa*ty**2,ca*ty**2]
    if P is not None:
        X,Y=XY(t,P,e,Tp)
        # dRA*=B X+G Y ; dDec=A X+F Y  -> params A,B,F,G
        cols+=[ca*X, sa*X, ca*Y, sa*Y]
    return np.array(cols).T
def solve(Xm,y,w):
    A=Xm*w[:,None]; b=y*w
    th,*_=np.linalg.lstsq(A,b,rcond=None)
    r=b-A@th; return th,(r@r),A
def ti2campbell(A,B,F,G):
    u=(A*A+B*B+F*F+G*G)/2; v=A*G-B*F
    a=np.sqrt(u+np.sqrt(max(u*u-v*v,0))); cosi=v/a**2
    return a,np.degrees(np.arccos(np.clip(cosi,-1,1)))
