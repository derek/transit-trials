import requests, pandas as pd, io
S4=pd.read_csv('/home/user/transit-trials/searches/TTS-0172/data/sample.csv').set_index('tic'); S=pd.read_csv('sample.csv').set_index('tic')
def q(tic,cat,r=3):
    row=(S if tic in S.index else S4).loc[tic]
    # TIC J2000 position is not stored; use DR4 position with proper motion back to J2000
    import numpy as np
    dec=row.dec+row.pmdec*(-17.5)/3.6e6; ra=row.ra+row.pmra*(-17.5)/3.6e6/np.cos(np.radians(row.dec))
    try:
        t=requests.get('https://vizier.cfa.harvard.edu/viz-bin/asu-tsv',params={'-source':cat,'-c':f'{ra:.6f} {dec:.6f}','-c.rs':r,'-out.all':1,'-out.max':3},timeout=90).text
        lines=[l for l in t.splitlines() if l and not l.startswith('#')]
        print('==',tic,cat); print('\n'.join(lines[:1]+lines[2:5])[:2500])
    except Exception as e: print(tic,cat,'FAIL',e)
for a in ((407586428,'J/MNRAS/488/4905/table2'),(233095433,'I/357/tbosb1'),(247402658,'I/358/vclassre'),(247402658,'B/vsx/vsx')): q(*a)
