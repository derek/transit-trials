"""TTS-0248 step 4: DIPLO's pixel test (pixel.host / pixel.centroid, deep_tests_v14) came back NOT MEASURED for TIC 106734003:
in every sector its star-scene fit slides to the 2-pixel limit, because a G=9.64 star (Gaia 5392709023591835264, ~164 arcsec
away, in the corner of the 15x15 cutout) lies just outside the test's 160 arcsec scene and so is missing from the model.
This HAND VARIANT runs the unchanged DIPLO pixel code with the scene radius widened to 230 arcsec so that star is in the model.
Nothing else is changed (same radius for candidate hosts, same chi2 cutoffs). It is a hand check, NOT the frozen test: it is
recorded as information and cannot pass the star. Also run: the same variant with the dip time shifted (DIPLO's own control)."""
import json, copy, sys, yaml
from transit import data, pixels
from transit.cli import cal_path
res = json.load(open(sys.argv[1])); V = res['signals'][0]['vet']
dcal = yaml.safe_load(open(cal_path('deep_tests_v14.yaml'))); dcal['pixels'] = dict(dcal['pixels'], scene_radius_arcsec=230)
lcal = yaml.safe_load(open(cal_path('pixel_lightcurve_v1.yaml'))); lcal['_file'] = 'pixel_lightcurve_v1.yaml'
tic = 106734003; st = data.star(tic)
host, cen, det = pixels.run(tic, dict(kind='periodic', P=V['P'], t0=V['t0'], dur=V['dur_h']/24), V['depth'], st, dcal)
out = {c.test: dict(outcome=c.outcome, value=c.value, cut=c.cut, reason=c.reason, extra=c.extra) for c in (host, cen)}
json.dump(dict(checks=out, details=det), open(sys.argv[2], 'w'), indent=1, default=str)
for k, v in out.items(): print(k, v['outcome'], v['value'], v['reason'][:300])
print({k: det[k] for k in det if k in ('best_host','sectors_used','sectors_bad_registration')})
