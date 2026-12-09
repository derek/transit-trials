"""Run the Q-0128 self-check on one field and write results.json (used by .github/workflows/distant-selfcheck.yml).

    python -m tools.distant.selfcheck_run --field hits15 --nulls 20 --fakes 3 --out out/

Steps: download one-off dots (cached), real run (links), scrambled-night runs (chance links),
planted fakes (linking recovery). Nothing here claims a find: it measures the method.
"""
from __future__ import annotations
import argparse, json, time
import numpy as np
from . import nsc, linker as lk, selfcheck as sc

FIELDS = {  # name: (ra, dec, radius deg, mjd0, mjd1)
    "hits15": (145.0, -6.0, 2.0, 57060, 57100),        # HiTS 2015 test field (2015 DA249, DB249, DZ248, DC249 in it)
    "cena18": (201.0, -43.5, 2.0, 58215, 58250),       # Centaurus A fields, spring 2018 (DISC1's discovery arc)
}


def load(field):
    ra, dec, rad, a, b = FIELDS[field]
    ex = nsc.exposures(ra, dec, rad, a, b)
    rows, names, expt, used, failed = [], [], {}, [], []
    for e in ex:
        try:
            r = nsc.orphans(e["exposure"])
        except nsc.NotMeasured as err:
            failed.append(e["exposure"]); continue
        rows += r; names += [e["exposure"]] * len(r); expt[e["exposure"]] = e["exptime"]; used.append(e)
    return lk.to_arrays(rows, expt, names), used, failed


def run_links(d, cuts):
    c, counts = lk.clean(d, cuts)
    full = c
    c, tk = lk.tracklets(c, cuts)
    links, st = lk.link(c, cuts, full=full)
    return full, links, dict(counts=counts, tracklets=tk, **{k: v for k, v in st.items() if not k.startswith("_")})


def brief(L, d):
    i = L["idx"][0]
    return dict(n_dets=L["n_dets"], n_nights=L["n_nights"], arc_days=round(L["arc_days"], 1), rms=round(L["rms"], 3),
                r=round(L["r"], 2), a=round(L["a"], 1), e=round(L["e"], 2), inc=round(L["inc"], 2), mag=round(L["mag"], 1),
                ra=round(float(d["ra"][i]), 4), dec=round(float(d["dec"][i]), 4))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--field", required=True, choices=sorted(FIELDS))
    ap.add_argument("--nulls", type=int, default=0)
    ap.add_argument("--fakes", type=int, default=0, help="number of fake runs (60 fakes each)")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    cuts = lk.Cuts()
    t0 = time.time()
    d, used, failed = load(a.field)
    res = dict(field=a.field, cuts=lk.cuts_dict(cuts), exposures=len(used), not_measured=failed, dots=int(len(d["ra"])))
    print("loaded", res["exposures"], "exposures", len(failed), "not measured", flush=True)
    full, links, st = run_links(d, cuts)
    res["real"] = dict(stats=st, links=[brief(L, full) for L in links])
    print("real links", len(links), flush=True)
    res["null"] = []
    for s in range(1, a.nulls + 1):
        jd = sc.jumble(d, s)
        f2, l2, st2 = run_links(jd, cuts)
        res["null"].append(dict(seed=s, links=[brief(L, f2) for L in l2]))
        print("null", s, len(l2), flush=True)
    res["fakes"] = []
    for s in range(1, a.fakes + 1):
        p, truth = sc.plant(d, used, 60, 1000 + s)
        f3, l3, st3 = run_links(p, cuts)
        r = sc.score_fakes(f3, l3, truth)
        res["fakes"].append(dict(seed=1000 + s, planted=r["planted"], findable=r["findable"], recovered=r["recovered"],
                                 mixed_links=r["mixed_links"], missed=[tr for tr in r["findable_truth"] if tr["k"] not in set(r["recovered_ids"])]))
        print("fakes", s, r["recovered"], "of", r["findable"], flush=True)
    res["seconds"] = round(time.time() - t0)
    import os
    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, f"results_{a.field}.json"), "w") as f:
        json.dump(res, f, indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o))


if __name__ == "__main__":
    main()
