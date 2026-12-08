"""TTS-0245 step 5: TRICERATOPS (DIPLO 0.14.0, deep_tests_v14, repeated runs) on TIC 106734003's 8.1434 d signal, on the
light curve DIPLO builds from the TESS images. One share of the repeats per machine (tools/tri_shard.py).
    python s05_tri_one.py OUTDIR VARIANT      VARIANT = frozen | hand230   (env TRI_SHARD=i/n)
frozen : every setting exactly as shipped. DIPLO's own pixel test is 'not measured' for this star (a bright star just
         outside its scene), so TRICERATOPS keeps every catalogued neighbour in its model (the all-neighbours answer).
hand230: the same, but the pixel test's scene radius is widened to 230 arcsec (a bright star was missing), so the pixel test
         measures and the neighbours it excludes are left out as deep_tests_v7+ intends. A hand variant, labelled as such."""
import json, os, sys, time, yaml
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.abspath(os.path.join(HERE, '..', '..', '..')))
def main(od, variant):
    from transit import data, pipeline
    from transit.cli import cal_path
    from tools import tri_shard
    os.makedirs(od, exist_ok=True)
    sh = tri_shard.parts_from_env() or (0, 1)
    out = dict(variant=variant, shard=sh[0], parts=sh[1], tier='not_measured')
    try:
        V = json.load(open(os.path.join(HERE, '..', 'data', 'given_signal.json')))['vet']
        dcal = yaml.safe_load(open(cal_path('deep_tests_v14.yaml')))
        if variant == 'hand230':
            dcal['pixels'] = dict(dcal['pixels'], scene_radius_arcsec=230)
        elif variant != 'frozen':
            raise ValueError(variant)
        tri_shard.apply(dcal)
        lcal = yaml.safe_load(open(cal_path('pixel_lightcurve_v1.yaml'))); lcal['_file'] = 'pixel_lightcurve_v1.yaml'
        tic = 106734003; t0 = time.time()
        with data.plan('fallback', lcal):
            L = data.load(tic); st = data.star(tic)
            checks, det = pipeline.deep_periodic(tic, V, dcal, run_triceratops=True, L=L, st=st)
        verdict, why = pipeline.overall(checks, dcal)
        out.update(overall=[verdict, why], seconds=round(time.time() - t0),
                   checks=[dict(test=c.test, outcome=c.outcome, value=c.value, cut=c.cut, reason=c.reason, extra=c.extra) for c in checks])
    except Exception as e:                      # a crash or an outage is not measured, never a pass
        out['error'] = f'{type(e).__name__}: {e}'[:300]
    json.dump(out, open(os.path.join(od, f'tri_{variant}_s{sh[0]}.json'), 'w'), default=str, indent=1)
    print(variant, sh, out.get('overall'), out.get('error', ''))
if __name__ == '__main__':
    from tools import ci_progress
    ci_progress.install()
    main(sys.argv[1], sys.argv[2])
