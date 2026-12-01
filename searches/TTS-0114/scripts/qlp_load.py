"""Load QLP light curves in the shape DIPLO 0.1.0 reads (shared by run_qlp.py and deep_qlp.py)."""
from transit import data


class _Bundle(dict):
    pass


def load_qlp(tic, source='tess-spoc', sectors=None):
    """QLP columns under the names DIPLO reads: raw QLP aperture flux (sap_flux) for PDCSAP, its error,
    background, and QLP's centroid columns. DIPLO's own detrending (periodic.prep) is applied as usual."""
    d = data.lc.lightcurve(int(tic), 'qlp', sectors=sectors)
    if d is None or len(d.get('time', [])) == 0:
        raise data.Unavailable('no QLP light curve in the archive')
    b = _Bundle(time=d['time'], sector=d['sector'], quality=d['quality'], pdcsap_flux=d['sap_flux'],
                pdcsap_flux_err=d['kspsap_flux_err'], sap_bkg=d['sap_bkg'], mom_centr1=d['sap_x'],
                mom_centr2=d['sap_y'])
    b.meta = d.meta
    return data.from_bundle(b)
