"""Kepler long-cadence light curves of the known Kepler circumbinary planet hosts (public, MAST)."""
import sys, os, io, pickle, numpy as np, requests
from astropy.io import fits
Q = ['2009131105131','2009166043257','2009259160929','2009350155506','2010078095331','2010174085026','2010265121752',
     '2010355172524','2011073133259','2011177032512','2011271113734','2012004120508','2012088054726','2012179063303',
     '2012277125453','2013011073258','2013098041711','2013131215648']
BULK = os.environ.get('CBP_BULK', os.path.expanduser('~/.cache/cbp-kepler'))


def fetch(kic, out):
    k = f'{kic:09d}'; rows = []
    for qi, ts in enumerate(Q):
        uri = f'mast:KEPLER/url/missions/kepler/lightcurves/{k[:4]}/{k}/kplr{k}-{ts}_llc.fits'
        r = None
        for attempt in range(3):
            try:
                r = requests.get('https://mast.stsci.edu/api/v0.1/Download/file', params=dict(uri=uri), timeout=120); break
            except Exception as e: err = e
        if r is None or r.status_code != 200 or r.content[:6] != b'SIMPLE':
            print(kic, 'Q', qi, 'missing', None if r is None else r.status_code); continue
        d = fits.open(io.BytesIO(r.content))[1].data
        rows.append((np.array(d['TIME'], float), np.array(d['PDCSAP_FLUX'], float), np.array(d['SAP_QUALITY']), np.full(len(d), qi)))
    t, f, q, s = (np.concatenate(x) for x in zip(*rows))
    pickle.dump(dict(t=t, f=f, q=q, s=s), open(out, 'wb'))
    return len(rows)
if __name__ == '__main__':
    for kic in [int(x) for x in sys.argv[1:]]:
        os.makedirs(BULK, exist_ok=True); out = os.path.join(BULK, f'{kic}.pkl')
        if not os.path.exists(out): print(kic, fetch(kic, out), 'quarters')
