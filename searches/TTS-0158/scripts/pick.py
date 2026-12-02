import sys, numpy as np, pandas as pd
sys.path.insert(0,'/mnt/project-files/discovery-gaia-dr4/scripts')
import wobble_gates as W
d=pd.read_csv('scored.csv')
print(len(d), d.solution_type.value_counts().to_dict())
a0,i,w,O=W.campbell(d.a_thiele_innes.values,d.b_thiele_innes.values,d.f_thiele_innes.values,d.g_thiele_innes.values)
d['inc']=np.degrees(i)
d['a_au_phot']=d.a0/d.parallax
# crude M2 with M1=1 (small m2 approx): a_star = a_rel*m2/M1 ; a_rel=(M1 P^2)^(1/3)
P=d.period/365.25
d['m2_mj_M1eq1']=d.a_au_phot/(P**(2/3))*1047.57
s=d[(d.significance>=10)&(d.parallax/d.parallax_error>20)&(d.period>5)&(d.period<1000)&(d.m2_mj_M1eq1<40)]
print('sig>=10, plx snr>20, 5<P<1000, m2<40MJ(M1=1):',len(s))
s=s.assign(dinc=np.abs(s.inc-90))
e=s[(s.dinc<5)]
print('|i-90|<5:',len(e))
pd.set_option('display.width',250)
print(e.sort_values('dinc')[['source_id','solution_type','period','period_error','eccentricity','significance','parallax','a0','inc','m2_mj_M1eq1','t_periastron_error']].head(60).to_string())
e.to_csv('edge_on_short.csv',index=False)
