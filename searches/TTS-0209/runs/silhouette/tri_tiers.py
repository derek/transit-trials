"""Put one star's TRICERATOPS shares back together and give its tier (same rule as triceratops_one.py, 7 Dec 2026).
    python tri_tiers.py OUTDIR PARTS FB3-NNN PART.json [PART.json ...]    -> OUTDIR/tri_<id>.json
Tier: strong_candidate = every share's deep tests pass and the combined mean FPP and NFPP pass the line;
vetted = every share's deep tests pass and TRICERATOPS measured, above the line; not_measured otherwise,
including when a machine was lost (fewer shares than PARTS): never a pass."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, '..', '..', '..', '..')))
from tools import tri_shard


def tier_of(parts, expect):
    """parts: the shares' result dicts. Returns (tier, combined)."""
    outs = [dict(checks=[dict(test='fpp.triceratops', **p['triceratops'])]) for p in parts if p.get('triceratops')]
    comb = tri_shard.combine(outs, expect=expect)
    ok = (len(parts) >= expect and len(outs) == len(parts) and comb.get('measured') and comb.get('complete')
          and all((p.get('overall') or [None])[0] == 'pass' for p in parts))
    if not ok:
        return 'not_measured', comb
    return ('strong_candidate' if comb['reaches_strong_candidate_bar'] else 'vetted'), comb


def main(od, parts, bid, files):
    os.makedirs(od, exist_ok=True)
    parts_out = [json.load(open(f)) for f in files]
    tier, comb = tier_of(parts_out, int(parts))
    json.dump(dict(blind_id=bid, tier=tier, parts=len(parts_out), expected=int(parts), combined=comb,
                   errors=[p.get('error') for p in parts_out if p.get('error')]),
              open(os.path.join(od, f'tri_{bid}.json'), 'w'), default=str, indent=1)
    print(bid, tier)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:])
