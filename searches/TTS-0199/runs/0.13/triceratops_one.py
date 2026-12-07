"""Plan 0.13 mark 5 follow-up: TRICERATOPS (DIPLO's repeated runs) on one blind id, in given mode, with the after
config (quick@11 unless GRADE_AFTER says otherwise). Writes OUTDIR/tri_<id>.json. Reads only sample.csv.
    python triceratops_one.py OUTDIR FB2-NNN
"""
import csv, json, os, sys, time
import yaml
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.abspath(os.path.join(HERE, '..', '..', '..', '..')))   # the repo's tools/
import run_grade as rg


def main(od, bid):
    from transit import data, periodic, vet, pipeline, cli
    s = next(r for r in csv.DictReader(open(rg.SAMPLE)) if r['blind_id'] == bid)
    tic = int(s['tic'])
    cfg, p = rg.plan_for(rg.AFTER)
    with p:
        L = data.load(tic); st = data.star(tic)
        V = vet.measure(L, st, dict(P=float(s['P']), dur=float(s['dur_h']) / 24, mode='given'),
                        prepped=periodic.prep(L, star=st), mirror=periodic.prep(L, invert=True, star=st))
        dcal = yaml.safe_load(open(cli.cal_path(cfg.deep_cutoffs)))
        from tools import tri_shard
        part = tri_shard.apply(dcal)          # TRI_SHARD=i/n: this machine does its share of the repeats
        t0 = time.time()
        checks, det = pipeline.deep_periodic(tic, V, dcal, run_triceratops=True, L=L, st=st)
        out = dict(blind_id=bid, shard=list(part) if part else None, config=rg.AFTER, lc_source=rg.lc_source(L), overall=list(pipeline.overall(checks, dcal)),
                   checks=[dict(test=c.test, outcome=c.outcome, value=c.value, reason=c.reason, extra=c.extra) for c in checks],
                   seconds=round(time.time() - t0))
    os.makedirs(od, exist_ok=True)
    json.dump(out, open(os.path.join(od, f'tri_{bid}' + (f'_s{part[0]}' if part else '') + '.json'), 'w'), default=str, indent=1)
    print(json.dumps([c for c in out['checks'] if 'fpp' in c['test']], default=str)[:2000])


if __name__ == '__main__':
    from tools import ci_progress   # progress lines + a stack dump every 20 min in the CI log (7 Dec 2026)
    ci_progress.install()
    main(sys.argv[1], sys.argv[2])
