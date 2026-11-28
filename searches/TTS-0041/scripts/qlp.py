"""Thin adapter: feed MIT Quick-Look Pipeline (QLP) light curves to the shared toolkit.

The toolkit's data.load() reads TESS-SPOC columns (pdcsap_flux, mom_centr1/2). QLP bundles have
other names. This module maps them and swaps data.load for the QLP version in this process only.
Nothing in tools/ is changed (search/vetting code is frozen until the regression gate merges).

Flux: KSPSAP_FLUX (QLP's systematics-corrected flux, the counterpart of PDCSAP), QUALITY == 0.
Centroids: SAP_X / SAP_Y. Background: SAP_BKG.
"""
import os, sys
import numpy as np
sys.path.insert(0, os.environ.get('TT_TOOLS', '/home/user/transit-trial/tools'))
from transit import data

FLUX = os.environ.get('QLP_FLUX', 'kspsap_flux')


class _B(dict):
    meta = {}


def to_spoc_names(d):
    b = _B(time=d['time'], sector=d['sector'], pdcsap_flux=d[FLUX], pdcsap_flux_err=d[FLUX + '_err'],
           quality=d['quality'], sap_bkg=d['sap_bkg'], mom_centr1=d['sap_x'], mom_centr2=d['sap_y'])
    b.meta = getattr(d, 'meta', {})
    return b


def load_qlp(tic, source='qlp', sectors=None):
    try:
        d = data.lc.lightcurve(int(tic), 'qlp', sectors=sectors)
    except data.lc.FetchError as e:
        raise data.Unavailable(f'archive error: {e}') from e
    if d is None or len(d.get('time', [])) == 0:
        raise data.Unavailable('no QLP light curve in the archive')
    return data.from_bundle(to_spoc_names(d))


def install():
    data.load = load_qlp
