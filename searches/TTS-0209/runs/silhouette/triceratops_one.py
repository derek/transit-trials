"""Plan mark 5 of plans/plan_silhouette_given.md, by the label-blind route of GRADING.md ("TRICERATOPS on newly kept
stars, without opening anything"): TRICERATOPS (DIPLO's repeated runs) on one blind id, given mode, with the after
config. Run on EVERY star the grade newly kept, whatever it is; nothing is looked up about the star.
Writes OUTDIR/tri_<id>.json with the tier for the calls file:
  strong_candidate  every deep test that can rule out passes and TRICERATOPS passes its line (mean FPP and NFPP);
  vetted            every deep test passes, TRICERATOPS measured but above its line;
  not_measured      TRICERATOPS failed, timed out, gave a placeholder answer or did not run (never a pass), or the
                    star is no longer kept in this run.
    python triceratops_one.py OUTDIR FB3-NNN
"""
import csv, json, os, sys, time
import yaml
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import run_grade as rg


def main(od, bid):
    from transit import cli, config as C, data, periodic, pipeline, vet
    from tools import tri_shard
    os.makedirs(od, exist_ok=True)
    sh = tri_shard.parts_from_env()               # TRI_SHARD=i/n: this machine does its share of the repeats (7 Dec 2026)
    out = dict(blind_id=bid, config=rg.AFTER, tier='not_measured', shard=sh)
    try:
        s = next(r for r in csv.DictReader(open(rg.SAMPLE)) if r['blind_id'] == bid)
        tic = int(s['tic'])
        cfg = C.load(rg.AFTER)
        dcal = yaml.safe_load(open(cli.cal_path(cfg.deep_cutoffs)))
        tri_shard.apply(dcal)
        L = data.load(tic); st = data.star(tic)
        V = vet.measure(L, st, dict(P=float(s['P']), dur=float(s['dur_h']) / 24, mode='given'),
                        prepped=periodic.prep(L, star=st), mirror=periodic.prep(L, invert=True, star=st))
        t0 = time.time()
        checks, det = pipeline.deep_periodic(tic, V, dcal, run_triceratops=True, L=L, st=st)
        verdict, why = pipeline.overall(checks, dcal)
        tri = next((c for c in checks if c.test == 'fpp.triceratops'), None)
        if verdict == 'pass' and tri is not None and tri.outcome == 'pass':
            out['tier'] = 'strong_candidate'
        elif verdict == 'pass' and tri is not None and tri.outcome != 'unmeasured' and tri.value is not None:
            out['tier'] = 'vetted'
        out.update(overall=[verdict, why], seconds=round(time.time() - t0),
                   triceratops=None if tri is None else dict(outcome=tri.outcome, value=tri.value, reason=tri.reason, extra=tri.extra))
    except Exception as e:                      # a crash or an outage is not measured, never a pass
        out['error'] = f'{type(e).__name__}: {e}'[:300]
    name = f'tri_{bid}.json' if sh is None else f'tri_{bid}_s{sh[0]}.json'      # one file per share when split
    json.dump(out, open(os.path.join(od, name), 'w'), default=str, indent=1)
    print(bid, out['tier'], out.get('error', ''))


if __name__ == '__main__':
    sys.path.insert(0, os.path.abspath(os.path.join(HERE, '..', '..', '..', '..')))
    from tools import ci_progress   # progress lines + a stack dump every 20 min in the CI log (7 Dec 2026)
    ci_progress.install()
    main(sys.argv[1], sys.argv[2])
