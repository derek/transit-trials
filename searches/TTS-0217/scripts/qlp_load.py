"""Light-curve loader copied from searches/TTS-0193/scripts/s02_search.py: TESS-SPOC first, else QLP (KSPSAP flux)."""
import numpy as np
from transit import data
def to_spoc(d):
    class B(dict): meta = {}
    nan = np.full(len(d['time']), np.nan)
    ks, kse = d.get('kspsap_flux', nan), d.get('kspsap_flux_err', nan); dt, dte = d.get('det_flux', nan), d.get('det_flux_err', nan)
    use = np.isfinite(ks)
    b = B(time=d['time'], sector=d['sector'], pdcsap_flux=np.where(use, ks, dt), pdcsap_flux_err=np.where(use, kse, dte),
          quality=d['quality'], sap_bkg=d['sap_bkg'], mom_centr1=d['sap_x'], mom_centr2=d['sap_y']); b.meta = getattr(d, 'meta', {}); return b
def load(tic):
    try: return data.load(tic), 'spoc'
    except data.Unavailable: pass
    d = data.lc.lightcurve(int(tic), 'qlp')
    if d is None or len(d.get('time', [])) == 0: raise data.Unavailable('no SPOC or QLP light curve')
    return data.from_bundle(to_spoc(d)), 'qlp'
