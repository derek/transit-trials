# Fresh-star scorecard, set FS-01: rules written before the draw

Written 2026-11-29 (Derek asked for it on 29 Nov 2026, after asking whether the system can overfit). This file is
fingerprinted (SHA-256) and committed before any star is drawn. The draw's random seed is the first 16 hex digits
of that fingerprint, so changing any word here changes every star drawn.

## The question

The "never get worse" scorecard (`tools/scorecard.py`) scores every change on the same fixed stars. Does the method
do as well on stars that no cutoff, scorecard, case, blind test or earlier check has ever touched? If it does clearly
worse on the fresh stars, it has partly learnt the fixed stars rather than the job (overfitting).

## The method under test

Whatever is on `main` when the set is scored, run exactly as the deep scorecard runs it: the real search, the vetting
measurements and the current quality gates on real TESS-SPOC light curves (`scorecard._deep_search_triage`). No gate,
cutoff or setting is changed for this set. The commit and calibration version are recorded with each scoring.

## Who is eligible

Four kinds of star, all with at least two sectors of TESS-SPOC full-frame light curves (the light curves the toolkit
reads), counted from every published TESS-SPOC target list on draw day:

1. **Settled planets (40):** NASA TOIs that follow-up teams have settled as a confirmed or known planet (CP, KP).
2. **Settled false positives (40):** TOIs settled as a false positive (FP).
3. **Upside-down stars (100):** stars whose light curve is searched upside down, so any "find" is noise let through.
4. **Fake-planet hosts (40):** stars that each get one realistic fake planet planted in their real light curve.

TOIs (1-2) come from two pools: the held-out half of the settled-TOI answer key (`searches/TTS-0011`), and TOIs settled
after that key was built (in the live TOI list, not in the key). Each must have the same disposition in the live list
on draw day, be the only TOI on its star, have a listed period of 0.5 to 30 days, an epoch and a duration, and a listed
size under 8 Earth radii (the quality gates reject bigger bodies by design, and the fixed small-TOI answer key uses the
same limits).

Stars 3-4 are main-sequence stars like those our searches cover: TESS magnitude 9 to 13.5, temperature 3,000 to 7,000 K,
surface gravity log g of at least 4.0, radius and mass listed in the TIC, and no TOI or community TOI on the star.

**Excluded, all kinds:** every star the project has used. That is any TIC named anywhere in the repository (cases,
searches, scorecard inputs, tests, calibration files, docs), any star in the shared verdicts table, the blind test's
40 stars (`searches/TTS-0057/data/sample.csv`; its sealed labels are not read), and every earlier fresh set. Two uses
are allowed, as in the blind test: the vetting-test study that measured the whole answer key (`searches/TTS-0011` and
its verdict runs), and that study's Gaia-only check of the held-out half. Neither chose or tuned a periodic gate.
Two files in the repository are copies of outside catalogues rather than uses, and are not read as exclusions:
`searches/TTS-0005/data/toi_used.csv` (a copy of NASA's TOI list, used to mark already-known signals) and
`searches/TTS-0039/data/nss_period_match.csv` (that study's Gaia orbit look-up of every answer-key TOI).

## The draw

```yaml
set: FS-01
counts: {planets: 40, false_positives: 40, upside_down: 100, fakes: 40}
toi_pool:
  planet: [CP, KP]
  false_positive: [FP]
  period_days: [0.5, 30]
  radius_earth_max: 8
star_pool:
  spoc_ffi_sectors_min: 2
  null_tmag: [9, 13.5]
  null_teff: [3000, 7000]
  null_logg_min: 4.0
  null_needs_radius_and_mass: true
  null_not_toi_or_ctoi_host: true
```

`python3 tools/fresh_scorecard.py draw searches/TTS-0069` does the following, in this order, with one
`numpy.random.default_rng(seed)`:

1. Eligible planets, sorted by TIC: draw 40 without replacement (`rng.choice`), keep them in TIC order.
2. Eligible false positives, sorted by TIC: the same, 40.
3. Eligible upside-down / host stars, sorted by TIC: walk them in one seeded random order (`rng.permutation`), keep
   each star that passes the TIC rules above, stop at 140. The first 100 kept are upside-down stars, the next 40 hosts.

The fakes are made at the first scoring and saved (`data/fakes.json`), so every later scoring of this set uses the
same ones: for each host, `scorecard.physical_injections([host], 1, seed=(seed + TIC) mod 2^32)`, the same realistic
generator as the fixed baseline's `deep_phys_inject` line (1-4 Earth radii, 1-50 days, any crossing angle, limb
darkened, at least 3 crossings in the data). A host where no fake fits 3 crossings gets none and is reported as such.

The draw writes `data/fresh_sample.csv` (stars, roles and NASA periods: these are public facts, not results) and
`data/draw.json` (the eligibility funnel and fingerprints).

## What is counted

The same rules as the deep scorecard. A TOI or fake is **found** when a signal is within 0.3% of its period; it
**passes** when such a signal passes every quality gate ("already known" checks are ignored, as in the deep tier).
An upside-down **false alarm** is a signal passing every gate that is not a copy of a stronger one (`dup_of`).
A star whose light curve could not be loaded or searched is **unmeasured**: never a find and never a pass. An archive
outage is re-run (up to three tries on different days); stars still unmeasured after that are reported as unmeasured
and left out of that line's count of trials, and the report says how many.

Lines: planets found, planets passing, false positives found, false positives passing (let through), upside-down
false alarms, fakes found, fakes passing.

## The comparisons (decided now)

Each fresh line is compared with the fixed baseline line most like it, as a rate with its 95% range (Wilson):

| Fresh line | Fixed line (`tests/scorecard_baseline.json`) |
| --- | --- |
| planets passing | `deep_toi_pass` (of 24) |
| upside-down false alarms | `deep_null_false_alarms` (per 100 stars) |
| fakes found | `deep_phys_inject_found` (of 40) |
| fakes passing | `deep_phys_inject_pass` (of 40) |

An **overfitting warning** is raised for a line when the fresh rate is worse than the fixed rate and the two 95%
ranges do not overlap. A warning is reported to Derek; it changes no gate by itself. A difference inside the ranges is
reported as "within chance", never as a gain or a loss. False positives let through have no matching fixed line
measured the same way; that line is reported and tracked from scoring to scoring only.

## How the set is used

- Scored once at the start (on `main` soon after the draw) and once at the end of its month, just before the next
  set is drawn. Between the two, stars that passed at the start and fail at the end (and the other way round) are
  counted per line.
- While the set is active, only totals go into the repository. Per-star results stay in the project folder
  (`fresh-scorecard/FS-01/`), and nobody designing or choosing a gate looks at them or at these stars. If that
  happens, the set is retired early and the report says so.
- No pull request is scored on the set, and it never enters the ratchet baseline.
- After its end scoring the set is retired: its stars count as used from then on and may be studied freely.

Before this file was fingerprinted, a dry run printed how many stars are eligible under these rules (counts only;
no star was drawn or looked at): 85 planets, 119 false positives, and about 2.76 million candidate upside-down and
host stars before the TIC rules. TOIs settled after the answer key added none yet.

Any change to these rules after the draw is listed in `prereg/DEVIATIONS.md` and reported both ways.
