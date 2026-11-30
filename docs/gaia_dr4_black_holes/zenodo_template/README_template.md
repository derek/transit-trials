# Gaia DR4 {SOURCE_ID}: a {TIER_LOWER} for a dark companion heavier than {FM_LO:.1f} Suns (Transit Trials case {CASE})

**Data record, version 1.0.** This is a candidate, not a confirmed black hole, and it has not been validated.
No refereed paper, independent team or follow-up spectrum has confirmed it. An unseen companion this heavy is most
likely a black hole, but a hidden pair or group of ordinary stars, or a faulty Gaia orbit, can imitate one; the
tests below rule out the common imitations that public data can test, not all of them.

## What this record is

Gaia Data Release 4 (published {DR4_DATE}) gives an orbit for the star Gaia DR4 {SOURCE_ID}{DR3_NOTE}. The star
moves on a small ellipse every {PERIOD:.1f} days. From the size of that ellipse, the distance and the period, the
unseen partner must weigh at least {FM_LO:.1f} times the Sun (2-sigma lower bound; best value {FM:.1f}), whatever
the visible star weighs. The Transit Trials project ran this orbit through a search plan written and frozen on
28 November 2026, before any DR4 data existed (`plan/prereg_bh_v1.yaml`, hashes in `plan/HASHES.txt`). This
record keeps a dated, citable copy of the inputs, every test result and our own refit, as they stood on {RUN_DATE}.

## Who flagged it first

{WHO_FIRST}

## The tests (frozen 28 Nov 2026)

| Test | What it checks | Result | Value |
|---|---|---|---|
{GATE_TABLE}

The same tests found the three known dormant black holes (Gaia BH1, BH2, BH3) and ruled out all {N_IMPOSTORS}
published impostors and neutron-star companions in the recovery test (`tests/recovery.csv`). Of {N_CONTROL}
ordinary star pairs run through our refit as a control, {CONTROL_PASS} passed (`tests/GB5_CONTROL.md`).

## What would settle it

Spectra over one orbit (a professional telescope): the star's speed should swing by about {K2:.0f} km/s, and no
light from a companion star should show. X-ray and ultraviolet archives are expected to show nothing for a quiet
black hole.

## Files

- `data/orbit_row.csv`: the Gaia DR4 orbit solution as downloaded; `data/side_facts.csv`: brightness, FLAME star
  mass and luminosity, speed summary, neighbours
- `tests/`: gate results, recovery test, control summary, novelty labels; `refit/`: our own fit of the DR4 epoch
  astrometry (GB5) with its 200 time-shuffled copies
- `plan/`: the frozen search plan and its hashes; `provenance.json`: code version, data sources, times

## How this was made

Archival analysis of public Gaia DR4 data by AI agents (Anthropic's Claude) in the Transit Trials project, directed
by {CREATOR_SHORT}. Code: https://github.com/derek/transit-trials (commit {COMMIT}). Gaia data: ESA mission Gaia,
processed by DPAC; see the Gaia DR4 credit and citation instructions.
