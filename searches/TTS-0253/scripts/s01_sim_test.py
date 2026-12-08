import sys, numpy as np, glob
sys.path.insert(0,'/home/user/transit-trials/searches/TTS-0253/scripts'); import pair_lib as L
d = L.load(glob.glob('/home/user/transit-trials/searches/TTS-0253/data/eps/5870569352746779008.parquet')[0])   # Gaia-BH2 sampling
print(len(d['t']), np.ptp(d['t']), np.median(d['sig']))
t=d['t']-d['t'].min()
tr,ain,aout=L.triple_star_track(t,1.0,5.0,5.0,1277,200)
print(ain,aout, np.abs(tr).max())
