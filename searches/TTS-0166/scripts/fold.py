import numpy as np
from transit import data
L=data.load(287846583); t=np.asarray(L['t']);f=np.asarray(L['f']);s=np.asarray(L['s'])
print('sectors',np.unique(s), 'span',t.min(),t.max(), 'flux med',np.nanmedian(f))
P=1.76253;t0=1469.46949
ph=((t-t0+P/2)%P)-P/2
f=f/np.nanmedian(f)
inn=np.abs(ph)<0.03
print('primary depth',1-np.nanmedian(f[inn]),'n',inn.sum(),'oot rms',np.nanstd(f[np.abs(ph)>0.2]))
ep=np.round((t-t0)/P).astype(int)
for par in (0,1):
    m=inn&(ep%2==par); print('parity',par,1-np.nanmedian(f[m]),m.sum())
sec=np.abs(np.abs(ph)-P/2)<0.03; print('secondary',1-np.nanmedian(f[sec]),sec.sum())
