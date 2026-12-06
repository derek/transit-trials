"""Gaia DR3 stars within 2.5 arcmin of Oasis (TIC 331695337), for the pixel test.
ESA TAP first, Heidelberg TAP as the second copy of the same release (AGENTS.md data-source rule)."""
import io, json, sys
import requests, pandas as pd
RA, DEC = 311.21708, 20.54052
Q = ("SELECT source_id, ra, dec, pmra, pmdec, phot_g_mean_mag, phot_rp_mean_mag, bp_rp, ruwe, parallax, "
     "DISTANCE(POINT('ICRS', ra, dec), POINT('ICRS', %f, %f))*3600 AS sep FROM gaiadr3.gaia_source "
     "WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', %f, %f, %f)) AND phot_g_mean_mag < 19 ORDER BY sep"
     % (RA, DEC, RA, DEC, 150 / 3600))
COPIES = [('ESA Gaia TAP', 'https://gea.esac.esa.int/tap-server/tap/sync'),
          ('Heidelberg GAVO TAP', 'https://dc.zah.uni-heidelberg.de/tap/sync')]
for name, url in COPIES:
    try:
        r = requests.post(url, data=dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY=Q), timeout=90)
        r.raise_for_status()
        df = pd.read_csv(io.StringIO(r.text), dtype={'source_id': str})
        if len(df):
            break
    except Exception as e:
        print(name, 'failed:', repr(e)[:200], file=sys.stderr)
else:
    sys.exit('every Gaia copy failed: unmeasured')
df.to_csv('data/gaia_field.csv', index=False)
json.dump(dict(source=name, url=url, query=Q, n=len(df)), open('data/gaia_field_source.json', 'w'), indent=1)
print(name, len(df)); print(df.head(12).to_string())
