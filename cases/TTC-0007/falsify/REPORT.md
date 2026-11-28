# Trying to disprove the TIC 38699429 planet

Written 25 Nov 2026. This was an independent falsification pass that rebuilt the measurements from the raw TESS images rather than reusing the original pipeline. Copied from the project's Claude Doc write-up; only formatting changed.

## Verdict

**The candidate survived.** I built my own measurements from the raw TESS images, independent of the earlier pipeline, and aimed seven new attacks at it. None of them broke it.

The strongest new result is about the shape of the dip. It is flat-bottomed with steep sides, which means whatever crosses the star is small compared with the star. An object the size of a brown dwarf or a small star is ruled out at about 5 to 6 sigma, even if its light is mixed with another star's. Two stars grazing each other are ruled out at more than 6 sigma.

This is still a candidate, not a confirmed planet. All of the evidence comes from one telescope, and a planet claim normally needs an independent observation. The standard false-positive calculator (TRICERATOPS) would not install in my session, but the other thread working on this star got a patched copy running. It gives a false-positive chance of 17 to 19%, mostly from nearby-star scenarios that the pixel tests here and there exclude. With those removed it gives about 7%, nearly all of it "a planet orbiting an unseen companion star", which is the same open question as my flag below.

One honest flag: the star is about 0.3 magnitudes brighter than typical for its colour. That is within the normal spread, but it could also mean a faint unseen companion star. If so, the object would still be planet-sized, though somewhat bigger than 2.8 Earth radii.

## What I tested

All seven attacks failed to break the candidate. Each row is a way the signal could be something other than a planet, and what the data said.

| Attack | What I did | Result |
| --- | --- | --- |
| A faint star 14 arcsec away is the real source | The earlier pixel test left this star out because it is so faint. I fitted both stars at once in 40 sectors. | Dip on target: 2.63 ± 0.18 units. On the neighbour: −0.03 ± 0.16. The neighbour is also too faint: it would need to lose over 60% of its light, more than any normal star pair can. |
| A background star hiding directly behind the target | The star drifts 0.16 arcsec a year. Photographs from 1983 and 1997 show the patch of sky it sits in today, before it got there. | Empty. Nothing brighter than about 3% of the target's light. A star that faint cannot make this dip. |
| A bigger object grazing the star, or a diluted eclipsing pair | Fitted the dip shape with larger objects, any grazing angle, any amount of extra light. Repeated with four limb-darkening choices and with the earlier thread's photometry. | Brown-dwarf-sized object: ruled out at 4.7 to 5.9 sigma. Two grazing stars: 5.4 to 6.7 sigma. The object is under 0.3 of the star's width, so under about 5 Earth radii. |
| Dip length does not fit this star | The dip's length gives the star's density independently. | 35 to 53 g/cm³ from the dip, against 42 expected for this star. Only a small red dwarf fits. |
| Spacecraft glitches line up with the dips | Checked sky background, flagged images, data gaps, and 150 fake schedules run through the same pipeline. | Background unchanged (0.6 sigma). Fake schedules scatter by 0.10%; the real dip is 2.98%, or 29 times that. Dips near flagged images or gaps have the same depth as the rest. |
| A few lucky events carry the signal | Measured 94 individual dips over 7.5 years, 4 detector chips and 3 image cadences. | 93 of 94 show dimming. Dropping the 10 strongest leaves the depth at 2.8%. A blind search of the flipped data peaks at 13 on a scale where the real signal scores 37. |
| Another variable star with the same rhythm is leaking in | Scanned all 133 TESS detection lists and 1,714 Gaia eclipsing binaries within 6 degrees. | No star shares the period and timing. The 19 loose matches sky-wide equal the 19 expected by chance; the closest is 14 degrees away. |

Fake dips I injected at 40 random schedules came back at 2.95 ± 0.10% against 2.98% injected, so the pipeline neither invents nor erases a signal like this.

## What could still be wrong

No test broke the candidate, but four things limit how far the conclusion goes.

- **My odds are reasoned, and the standard tool's number is higher.** Every scenario where the object is not planet-sized is excluded by at least one test at 4.7 sigma or better, so I put that chance well under 1%. The other thread's TRICERATOPS run leaves about 7% for a planet around an unseen companion star, which my tests cannot exclude either.
- **A faint companion star is possible.** The star sits 0.34 magnitudes above the typical line for its colour (7th percentile of 1,700 similar stars). Identical twins would sit 0.75 above, so it is not a twin pair. A fainter companion would make the planet bigger, up to roughly 5 Earth radii, but not a non-planet.
- **The depth is less certain than the draft says.** Three bright stars sit about 2 pixels away and their light contaminates the target. My deblended depth is 3.0%, the draft says 2.4%, and the answer depends on how the star's own brightness is measured. A fair range is 2.2 to 3.0%, or about 2.7 to 3.1 Earth radii.
- **My pixel model is crude.** It treats star images as round blobs. It placed the dip 2 arcsec from the star (2.6 sigma), and a bright star 41 arcsec away picked up a fifth of the dip, both of which look like model leakage. The 14 arcsec neighbour is still excluded by a wide margin.

The shape fit also prefers a central crossing (impact parameter near 0), where the draft quotes 0.6 ± 0.3. Both give a stellar density that matches the star.

## What would settle it

One ground-based observation of a single transit would move this from candidate toward confirmed. A 3% dip lasting 1.4 hours on a star this faint is within reach of a 0.6 to 1 metre telescope with a red filter, and the next transit times are predictable to a few minutes.

- A second colour would test whether the depth is the same in red and infrared light, which a planet requires.
- Sharp imaging (adaptive optics or speckle) would find or rule out the possible faint companion.
- A mass measurement would be hard: the expected wobble is about 8 m/s on a very faint star.

## Files

- `scripts/`: every test.
- `data/`: measurements. `lc_psf_det.npz` (8.8 MB, the PSF-photometry light curve) is not committed; `scripts/getcut.py` downloads the TESScut images, then `scripts/psfphot.py` and `scripts/lc2.py` rebuild it.
- `figures/falsify_summary.png`, `figures/archival.png`.

![Falsification summary](figures/falsify_summary.png)
