"""Known-asteroid check at each in-transit Gaia epoch (gate GA3b), learned from the TESS
single-transit run (asteroids made most fake dips there). SkyBoT cone search with observer
= Gaia (IAU code 258). Gaia epoch times are BJD(TCB) - 2455197.5; converting by +2455197.5
ignores the barycentric/TCB offset (<~8 min), so the search radius is generous (30") and a hit
is any asteroid V <= 20.5 within 15". Any service error -> UNMEASURED (gate cannot pass)."""
import urllib.request, urllib.parse
URL = 'https://ssp.imcce.fr/webservices/skybot/api/conesearch.php'
def near(ra, dec, gaia_time, rad_arcsec=30, timeout=90):
    """VOTable reply: an empty result still carries QUERY_STATUS=OK, so 'no asteroid' is
    distinguishable from an outage (the text format returns an empty body in both cases)."""
    import io, re
    from astropy.io.votable import parse_single_table
    q = {'-ep': f'{gaia_time + 2455197.5:.6f}', '-ra': ra, '-dec': dec, '-rd': rad_arcsec / 3600,
         '-mime': 'votable', '-output': 'basic', '-loc': '258', '-filter': '0'}
    txt = urllib.request.urlopen(URL + '?' + urllib.parse.urlencode(q), timeout=timeout).read()
    m = re.search(rb'name="QUERY_STATUS" value="(\w+)"', txt)
    if not m or m.group(1) != b'OK': raise RuntimeError('SkyBoT status not OK')
    if b'<vot:TR>' not in txt and b'<TR>' not in txt: return []
    t = parse_single_table(io.BytesIO(txt)).to_table()
    return [dict(name=str(r['name']), V=float(r['magV']), d_arcsec=float(r['angdist'])) for r in t]

def check(ra, dec, times, vmax=20.5, dmax=15.0):
    """Returns dict(asteroid_checked, asteroid_hit, hits). Fails closed on any error."""
    hits = []
    if times is None or len(times) == 0:
        return dict(asteroid_checked=False, asteroid_hit=None, error='no in-transit epochs')
    try:
        for t in times:
            hits += [dict(t=t, **a) for a in near(ra, dec, t, rad_arcsec=max(30, 2 * dmax)) if a['V'] <= vmax and a['d_arcsec'] <= dmax]
    except Exception as e:
        return dict(asteroid_checked=False, asteroid_hit=None, error=str(e))
    return dict(asteroid_checked=True, asteroid_hit=len(hits) > 0, hits=hits)
