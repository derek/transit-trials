"""Which Gaia DR4 mirrors are live? Run first on release day (2 Dec 2026), before any DR4 query.

Plain words: Gaia DR4 is served by ESA and by partner data centres. On release day some of them
will be slow, empty or still showing a placeholder. This script asks each one, in the order we
want to use them, whether it already serves DR4, and writes the answer to
discovery-gaia-dr4/mirror_status.json (with the time it checked). A mirror that times out or
answers with an HTML page is "not live", never "live".

Order (docs/gaia_dr4_release_day.md in the repo explains why):
  source tables (gaia_source, dr3_neighbourhood, vari_*, nss_*):
      1 ARI Heidelberg TAP  2 ESA Gaia Archive TAP  3 AIP Potsdam TAP  4 VizieR (Harvard copy, then CDS)
  epoch light curves (epoch_photometry, epoch_photometry_ccd):
      1 ESA DataLink  2 ESA bulk files on cdn.gea.esac.esa.int  3 AIP TAP (if it adds gaiadr4.epoch_photometry)

Usage: python3 mirror_probe.py [--out PATH]   (exit code 0 if at least one source-table mirror
and one light-curve route are live, else 1)
"""
import json, re, sys, time, datetime, urllib.request, urllib.parse, ssl, os

OUT = '/mnt/project-files/discovery-gaia-dr4/mirror_status.json'
UA = {'User-Agent': 'transit-trials-mirror-probe/1.0'}
CTX = ssl.create_default_context(cafile=os.environ.get('SSL_CERT_FILE') or os.environ.get('REQUESTS_CA_BUNDLE') or None)


def get(url, data=None, timeout=60):
    """(status, body bytes, seconds); status None on a network error or timeout."""
    t0 = time.time()
    try:
        req = urllib.request.Request(url, data=urllib.parse.urlencode(data).encode() if data else None, headers=UA)
        with urllib.request.urlopen(req, timeout=timeout, context=CTX) as r:
            return r.status, r.read(), time.time() - t0
    except urllib.error.HTTPError as e:
        return e.code, b'', time.time() - t0
    except Exception as e:                       # outage / timeout: not live, never live
        return None, str(e).encode(), time.time() - t0


def tap_tables(base):
    """Names of gaiadr4.* tables a TAP service lists (empty = not live)."""
    st, b, dt = get(base.rstrip('/') + '/tables', timeout=90)
    if st != 200 or b.lstrip()[:1] != b'<' or b'tableset' not in b[:2000]:
        return dict(status=st, live=False, seconds=round(dt, 1), note='no VOSI table list (placeholder page or outage)')
    names = sorted(set(re.findall(rb'<name>\s*"?(gaiadr4\.[A-Za-z0-9_]+)', b)))
    names = [n.decode() for n in names]
    want = ['gaiadr4.gaia_source', 'gaiadr4.dr3_neighbourhood']
    return dict(status=st, live=all(w in names for w in want), seconds=round(dt, 1), n_dr4_tables=len(names),
                has={w: (w in names) for w in want + ['gaiadr4.vari_planetary_transit', 'gaiadr4.vari_eclipsing_binary',
                                                     'gaiadr4.nss_two_body_orbit', 'gaiadr4.epoch_photometry',
                                                     'gaiadr4.all_source_astrometry', 'gaiadr4.tmass_psc_xsc_best_neighbour']})


def tap_query_ok(sync_url):
    """A 1-row query on gaiadr4.gaia_source returns CSV (not HTML)."""
    st, b, dt = get(sync_url, data=dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', RESPONSEFORMAT='csv',
                                        QUERY='SELECT TOP 1 source_id, ref_epoch FROM gaiadr4.gaia_source'), timeout=90)
    ok = st == 200 and ((b.lstrip(b'\xef\xbb\xbf"')[:9] == b'source_id' and len(b.splitlines()) >= 2)
                         or (b'QUERY_STATUS" value="OK"' in b and b'<TR>' in b))   # AIP answers VOTable only
    return dict(query_status=st, query_ok=ok, query_seconds=round(dt, 1), query_head=b[:120].decode('utf8', 'replace'))


def cdn_listing():
    """Number of keys under Gaia/gdr4/ on the ESA CDN (S3-style listing)."""
    url = 'https://cdn.gea.esac.esa.int/?prefix=Gaia/gdr4/&max-keys=1000'
    st, b, dt = get(url, timeout=60)
    keys = re.findall(rb'<Key>([^<]+)</Key>', b)
    ep = [k.decode() for k in keys if b'poch' in k]
    return dict(status=st, live=len(keys) > 0, seconds=round(dt, 1), n_keys_first_page=len(keys),
                epoch_photometry_folders=sorted({k.split('/')[2] for k in ep if k.count('/') >= 2})[:20],
                sample=[k.decode() for k in keys[:5]])


def esa_datalink():
    """ESA DataLink answers for a DR4 id. Pre-release it serves the HTML placeholder."""
    url = ('https://gea.esac.esa.int/data-server/data?RETRIEVAL_TYPE=EPOCH_PHOTOMETRY&RELEASE=Gaia+DR4'
           '&ID=Gaia+DR4+4295806720&FORMAT=csv&VALID_DATA=false')
    st, b, dt = get(url, timeout=90)
    html = b.lstrip()[:15].lower().startswith(b'<!doctype') or b.lstrip()[:5].lower() == b'<html'
    return dict(status=st, live=(st == 200 and not html and len(b) > 0), seconds=round(dt, 1),
                note='HTML placeholder' if html else '', head=b[:80].decode('utf8', 'replace'))


def vizier():
    """Does VizieR list a Gaia DR4 catalogue yet? Number not known in advance (DR3 was I/355)."""
    res = {}
    for name, base in (('harvard', 'https://vizier.cfa.harvard.edu'), ('cds', 'https://vizier.cds.unistra.fr')):
        st, b, dt = get(base + '/viz-bin/VizieR?-words=Gaia+DR4&-meta', timeout=60)
        hits = sorted(set(m.decode() for m in re.findall(rb'(I/3[6-9]\d[A-Za-z0-9/]*)', b)))
        res[name] = dict(status=st, seconds=round(dt, 1), live=bool(hits), catalogues=hits[:10])
    return res


def main(out=OUT):
    now = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    r = dict(checked_utc=now, source_tables={}, light_curves={})
    for name, base, sync in (('ari_heidelberg', 'https://gaia.ari.uni-heidelberg.de/tap', 'https://gaia.ari.uni-heidelberg.de/tap/sync'),
                             ('esa_archive', 'https://gea.esac.esa.int/tap-server/tap', 'https://gea.esac.esa.int/tap-server/tap/sync'),
                             ('aip_potsdam', 'https://gaia.aip.de/tap', 'https://gaia.aip.de/tap/sync')):
        t = tap_tables(base)
        if t['live']:
            t.update(tap_query_ok(sync)); t['live'] = t['query_ok']
        r['source_tables'][name] = t
    r['source_tables']['vizier'] = vizier()
    r['light_curves']['esa_datalink'] = esa_datalink()
    r['light_curves']['esa_cdn_bulk'] = cdn_listing()
    aip = r['source_tables']['aip_potsdam']
    r['light_curves']['aip_tap_epoch_photometry'] = dict(live=bool(aip.get('live') and aip.get('has', {}).get('gaiadr4.epoch_photometry')))
    order_t = [k for k in ('ari_heidelberg', 'esa_archive', 'aip_potsdam') if r['source_tables'][k]['live']]
    if any(v['live'] for v in r['source_tables']['vizier'].values()):
        order_t.append('vizier (cone look-ups only)')
    order_l = [k for k in ('esa_datalink', 'esa_cdn_bulk', 'aip_tap_epoch_photometry') if r['light_curves'][k]['live']]
    r['use_for_source_tables'] = order_t
    r['use_for_light_curves'] = order_l
    r['ready'] = bool(order_t and order_l)
    tmp = out + '.tmp'
    with open(tmp, 'w') as fh:
        json.dump(r, fh, indent=1)
    os.replace(tmp, out)
    print(json.dumps(dict(checked_utc=now, use_for_source_tables=order_t, use_for_light_curves=order_l, ready=r['ready'])))
    return 0 if r['ready'] else 1


if __name__ == '__main__':
    o = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else OUT
    sys.exit(main(o))
