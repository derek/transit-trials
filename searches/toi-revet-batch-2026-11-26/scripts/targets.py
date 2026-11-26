import pandas as pd
TOIS=[7555.01,7761.01,7766.01,7879.01,7900.01,7552.01,7737.01,7673.01]
def load():
    df=pd.read_pickle('/root/work/toi.pkl')
    out={}
    for toi in TOIS:
        r=df[df.TOI==toi].iloc[0]
        out[toi]=dict(toi=toi,tic=int(r['TIC ID']),P=float(r['Period (days)']),T0=float(r['Epoch (BJD)'])-2457000,
            dur_h=float(r['Duration (hours)']),depth_ppm=float(r['Depth (ppm)']),tmag=float(r['TESS Mag']),
            ra=float(r['RA']) if not isinstance(r['RA'],str) else r['RA'],dec=r['Dec'],source=str(r['Source']),
            sectors=str(r['Sectors']),teff=float(r['Stellar Eff Temp (K)']),rad=float(r['Stellar Radius (R_Sun)']),
            snr=float(r['Planet SNR']),rp=float(r['Planet Radius (R_Earth)']))
    return out
