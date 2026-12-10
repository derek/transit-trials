import numpy as np
from scipy.optimize import brentq
P=1610.84/365.25; plx=16.3837; a0=0.59375; a0_err=a0/12.22  # significance 12.2 -> 1-sigma
G=11.890237; MG1=G+5*np.log10(plx/1000)+5-0  # plx mas
MG1=G+5*np.log10(plx/100)
print('host M_G',MG1)
m=np.array([0.08,0.10,0.15,0.20,0.30,0.40,0.47,0.55,0.62,0.70,0.80]); mg=np.array([15.8,14.5,13.0,12.1,10.9,9.9,9.1,8.4,7.7,6.7,6.0])
M1=np.interp(MG1,mg[::-1],m[::-1]); print('host mass(approx)',M1)
def a0_of(M2,M1):
    a=((M1+M2)*P**2)**(1/3)*plx   # mas
    B=M2/(M1+M2)
    MG2=np.interp(M2,m,mg) if M2>=0.08 else 17
    f=10**(-0.4*(MG2-MG1)); beta=f/(1+f)
    return a*(B-beta), MG2-MG1
for M1_ in (M1,0.45,0.75):
  print('host',round(M1_,2))
  dark=brentq(lambda x:a0_of(x,M1_)[0]-a0,1e-4,0.5); print(' dark companion mass Msun',dark,'MJ',dark*1047.6)
  for t,lab in ((a0,'central'),(a0-2*a0_err,'low'),(a0+2*a0_err,'high')):
    try:
      x=brentq(lambda x:a0_of(x,M1_)[0]-t,0.0801,0.6); print(' lit companion',lab,round(x,3),'dMG',round(a0_of(x,M1_)[1],2))
    except Exception as e: print(' lit',lab,'no solution in 0.08-0.6',[round(a0_of(x,M1_)[0],3) for x in (0.08,0.2,0.4,0.6)])
