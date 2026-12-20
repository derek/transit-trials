# TOI-2670.01 (TIC 190721237, case TTC-0037, "TOI-2670.01"): an Unconfirmed signal

**Result:** the 12.93-day dip is real and is not a star orbiting the bright star, but it could belong to a near-twin
star only 0.19 arcseconds away, and three of our standard tests could not run because the TESS catalogue gives the
star no mass. It stays an **Unconfirmed signal**: something real is there, but we can't yet say what. Gaia DR4's
dated speed measurements (2 Dec 2026) could settle which star it is on.

This is a NASA candidate (TOI-2670.01, listed 6 May 2021), not our find. Nothing has been sent anywhere.

## What it is

A star a little hotter and bigger than the Sun, about 540 light-years away, dims by about 0.37% for 3.5 hours every
12.93 days. If that is a planet crossing the star, it is about 9 to 11 Earth radii across: the size of Saturn or a
small Jupiter. NASA's TESS team flagged it in 2021, and observers have since taken 9 ground-based light curves, 13
sharp images and 2 spectra of it (ExoFOP), but it is still listed as a planet candidate.

Gaia DR3 says the star wobbles in the sky far more than a single star should (RUWE 15; about 1 is normal). That is
why it was picked for a check before Gaia DR4.

## What we found

1. **The dip holds up.** Our toolkit (DIPLO 0.2.0) finds it again clearly (search score 21.8 against this star's
   upside-down cutoff of 14.9). Odd and even dips match, nothing dims halfway round the orbit, the dip has a flat
   bottom rather than the V of a glancing eclipse, and the TESS pixels put it on this star rather than any of the 5
   catalogued neighbours bright enough to fake it.
2. **The timing is steady.** NASA's note wondered about timing changes. We timed six dips in TESS images from 2019,
   2021, 2023 and 2025: all land within about 20 minutes of one steady schedule. The 2026 images are swamped by
   scattered sunlight, so those dips could not be timed.
3. **There is a second star right next to it.** Sharp images from 2021 to 2026 show a companion 0.19 arcseconds away,
   about 1.2 magnitudes fainter (roughly a third as bright), barely moving in five years: most likely a star circling
   this one about once a century or more. That companion is almost certainly what makes Gaia's wobble number so big,
   and TESS (pixels 21 arcseconds wide) can't tell the two apart.
4. **It is not a star orbiting the bright star.** Eight archival HARPS speed measurements from 2021 vary by only 61
   m/s. A small star on this orbit would swing the bright star by 5,700 m/s or more; a brown dwarf by about 900 m/s.
   If the dip is on the bright star, our fit of those speeds allows at most about 0.3 Jupiter masses (archival
   analysis, 3 sigma): planet-like.
5. **But something may be moving in the companion's light.** Gaia DR3's own 14 speed measurements vary by about
   10 km/s, more than chance allows, while HARPS shows the bright star steady. One explanation is a pair of stars
   inside the companion, eclipsing every 12.93 days; another is the two stars' light mixing differently from visit
   to visit in Gaia's coarser spectra. We can't tell yet.
6. **Three tests could not run.** The star-density check, LEO-Vetter and TRICERATOPS all need the star's mass, and
   the TESS catalogue leaves it blank. TRICERATOPS returned FPP 0.80 in all 20 runs with every scenario weighted
   exactly 1 in 15: that is the tool's answer with no real input, so we count it as not measured, not as a score.
   With a mass taken from the star's spectrum the density check passes, but that is not our standard method and
   does not count. NASA's ExoMiner++ catalogue labels the signal a likely false positive (score 0.19); we did not run
   it ourselves.

## What Gaia DR4 would need to show

- **Speeds, visit by visit (the deciding one).** If Gaia DR4's dated speeds repeat every 12.93 days (or 25.85 days)
  with a swing of 1 km/s or more, a pair of stars makes the dip, most likely in the companion's light, and the case
  is ruled out. If they vary on some other timescale, or not at all, the planet reading survives (but is not proven).
- **No orbit at the dip's period.** A star of 0.08 solar masses on the 12.93-day orbit would move the bright star by
  41-47 micro-arcseconds; a planet by at most 8. Any orbit or acceleration DR4 reports should take years or more
  (the companion), not 12.93 days.
- **Brightness snapshots won't help.** Each Gaia snapshot is good to only about 4% for this blended pair, against a
  0.4% dip.

Both are written down as dated predictions on the case page (P1, P2), with the numbers in
[predictions/gaia_dr4.json](predictions/gaia_dr4.json).

## Numbers and where they come from

| Number | Value | Source |
| --- | --- | --- |
| Period | 12.92671 days (NASA 12.92812) | searches/TTS-0136/data/deep.json |
| Depth | about 3,700 ppm fit; 4,020 ± 76 simple fold | searches/TTS-0136/data/deep.json, diplo/results.json |
| Radius ratio, impact parameter | 0.061 ± 0.002, 0.4 ± 0.3 | searches/TTS-0136/data/deep.json |
| Size if on the bright star | 9.2 Earth radii as measured, about 10.6 with the companion's light | from the radius ratio and TIC radius 1.39 |
| Dip timing, 2019-2025 | 6 dips within −7 to +20 min | searches/TTS-0136/data/timing/ffi_timing.json |
| HARPS speeds | 8 in 2021, 61 m/s peak to peak; ≤ about 0.3 Jupiter masses if on the bright star | searches/TTS-0136/data/harps/harps_rv_fit.json |
| Companion | 0.19", Δmag 1.2-1.4, 2021-2026 | searches/TTS-0136/data/exofop_190721237.json |
| Gaia DR3 | RUWE 15.0, 14 speeds varying by 9.9 km/s | searches/TTS-0136/data/gaia_dr3_row.json |

Full run notes: [searches/TTS-0136/README.md](../../searches/TTS-0136/README.md).

Made with the help of an AI assistant (Claude), checked against the raw output files listed above.
