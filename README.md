# transit-trial

A plain-language, living record of how a new exoplanet gets found in public data, and how you try to prove yourself wrong before telling anyone.

Each candidate is treated like a defendant: the search is the accusation, and the falsification tests are the trial. Most candidates are "convicted" of being something other than a planet. The ones that survive earn the right to be called a **planet candidate**, which is still not a planet.

Cases so far:

| Case | Search | Verdict |
| --- | --- | --- |
| **[TIC 38699429.01](cases/TIC38699429/)** | Run 1: 4,028 red dwarfs with 20+ TESS sectors (Nov 2026) | Survived: strong planet candidate, a possible sub-Neptune in the habitable zone of a red dwarf 190 light-years away |
| **[TIC 278139343](cases/TIC278139343/)** | Run 2: 3,821 red dwarfs with 10-19 sectors (Nov 2026) | Convicted: a background eclipsing binary 23" away. Run 2 found no surviving candidate (a clean negative) |

No new telescopes were used. Everything here comes from public archives (mainly MAST, Gaia, ExoFOP and NASA ADS), and the analysis was done with an AI assistant (Claude, by Anthropic).

---

## How a transiting planet is found, in five steps

### 1. Search: look for a star that dims on a schedule

When a planet passes in front of its star (a **transit**), it blocks a tiny bit of light. The fraction blocked is roughly (planet size ÷ star size)². Earth in front of the Sun blocks 0.008%. The same Earth in front of a red dwarf a fifth the Sun's size blocks 25 times more, which is why small red dwarfs are good hunting grounds.

NASA's **TESS** satellite photographs most of the sky in 27-day blocks called **sectors**, and keeps coming back to the patches around the poles of its orbit. Each star's brightness over time is a **light curve**.

The search, for each star:

1. Clean the light curve and smooth out slow wiggles (starspots, instrument drift).
2. Try about 100,000 possible orbital periods. For each one, fold the data on top of itself and ask: "does a short box-shaped dip fit better than a flat line?"
3. Keep the periods where the answer is a loud yes.

A **sanity check** comes before trusting any of it: the search must re-find planets that are already known in the same stars. Ours recovered 52 of 58 (90%).

### 2. Vetting: throw out the obvious impostors

Most dips are not planets. Automatic screens remove signals that look like:

- **Starspots:** the star's own rotation at the same period.
- **Eclipsing binaries:** two stars orbiting each other. They give alternating deep/shallow dips (odd ≠ even), a second dip at half-phase, or a V shape instead of a flat bottom.
- **Flukes:** a "signal" carried by one or two bad data points, or missing from whole seasons.

### 3. Falsification: try hard to kill what's left

This is the core of the project. Each test is designed so that a specific non-planet explanation would *fail* it.

| Question | Test | What failure would look like |
| --- | --- | --- |
| Is the dip on the right star? | Model every nearby star in the actual camera pixels (TESS pixels are 21 arcseconds wide, so neighbours blend in) | The dip lines up with a neighbour |
| Is the star the size we think? | The transit's shape gives the star's density; compare with the catalogue | Densities disagree, pointing to a different host |
| Does it predict the future? | Fix the timing on old data, then check newer data the search never saw | Dips missing or late |
| Is it the instrument? | Flip the data upside down and search again. Noise makes bumps as often as dips, so a real dip should have no equally strong "bump" twin | Flipped data gives an equally strong signal |
| Is it already known? | Check ExoFOP, NASA Exoplanet Archive, NASA's own detections (TCEs), the literature (ADS), SIMBAD. Since case 2 the TCE check runs first, and SPOC's own centroid offset is read when a TCE exists | Someone already reported it |
| Hidden companion star? | Gaia's measure of how "wobbly" the star looks (RUWE) | High RUWE or a listed binary |

A candidate that passes all of these is a strong **planet candidate**. It is still not confirmed, because some explanations can only be ruled out with new observations.

### 4. Confirmation (needs telescopes we don't have)

- **High-resolution imaging** to rule out a companion star too close for Gaia to separate.
- **Ground-based transits** in different colours. A planet blocks the same fraction at every wavelength; a blended binary usually doesn't.
- **Radial velocity:** measure the star wobbling as the planet tugs it. This gives the planet's mass and is what turns a candidate into a planet.

### 5. Submission: the rules for reporting a candidate

This turned out to be the least obvious part.

- **ExoFOP CTOI list.** ExoFOP is the community board that follow-up observers use to choose targets. A non-NASA candidate is a **CTOI** (Community TESS Object of Interest). As of 25 Nov 2026, ExoFOP's guidelines (exofop.ipac.caltech.edu/tess/candidate_help.php) say a CTOI must already be **published in a refereed journal**, the paper URL is a required field, and upload access needs a separate approval.
- **AAS Research Notes (RNAAS)** won't do it for this kind of work: RNAAS no longer accepts notes that use open data and standard tools to find TESS or Kepler transit candidates.
- **TFOP (the TESS Follow-up Observing Program)** coordinates the professional follow-up. Its working groups pick up TOIs and CTOIs; they don't take candidates by email from the public as a matter of routine, and their data have their own sharing rules.
- **Naming.** A candidate is called `.01` (TIC 38699429.01). The letter "b" is only used once a planet is confirmed in a refereed paper.

So the realistic routes for an amateur-found candidate are: (1) contact the ExoFOP/TESS team and ask, (2) bring in a professional collaborator, or (3) write a refereed paper, disclosing the AI use.

---

## Repository layout

```
README.md                  this file
cases/
  TIC38699429/             first case
    REPORT.md              the full write-up, in plain language
    CTOI_TIC38699429_draft.md   values ready for the ExoFOP form, once allowed
    scripts/               the Python used for search, vetting and fitting
    data/                  small result files (see data/README.md)
    figures/               light-curve plots for each candidate examined
    falsify/               independent falsification pass: REPORT.md, scripts, data, figures
  TIC278139343/            second case (search run 2, a clean negative)
    REPORT.md              the full write-up, in plain language
    PROCESS_NOTES.md       every gate, threshold and process change since case 1
    scripts/ data/ figures/
```

New cases go in `cases/<TIC id>/` with the same shape. A case is never deleted when it fails: the killed ones are the best teaching material.

## Status of TIC 38699429.01

| Step | Status |
| --- | --- |
| Search | Done (4,028 red dwarfs, Nov 2026) |
| Vetting | Passed |
| Falsification, round 1 | Passed every test we could run, plus TRICERATOPS, archival photos and a second-planet search |
| Falsification, round 2 (independent) | Passed all seven attacks, see [`falsify/REPORT.md`](cases/TIC38699429/falsify/REPORT.md) |
| Gaia DR4 check | Scheduled for 2 Dec 2026, the day Gaia's next data release comes out |
| Confirmation | Needs new telescope time |
| Submission | Blocked: ExoFOP requires a refereed paper first |

## How likely is it to be a false alarm?

Two numbers appear in this case, and they answer different questions, so they don't conflict.

- **Under 1%:** the chance that the object is *not planet-sized at all* (an eclipsing pair of stars, a brown dwarf, a grazing star). Every one of those scenarios fails at least one test at 4.7 sigma or better. This is reasoned from the tests in [`falsify/REPORT.md`](cases/TIC38699429/falsify/REPORT.md), not from a formal tool.
- **About 7%:** what the standard false-positive calculator, TRICERATOPS, leaves after removing the nearby-star scenarios our pixel tests rule out. Nearly all of that 7% is *"a planet orbiting an unseen companion star"*. That would still be a planet, just around a different star in the pair, and somewhat bigger (up to about 5 Earth radii). TRICERATOPS's raw output, before that removal, is 17 to 19%.

So the honest summary is: very unlikely to be a non-planet, with a few-percent chance that it orbits a hidden companion rather than the red dwarf itself. Only sharp imaging from a big telescope can settle that.

## Notes

- No credentials are stored here. Scripts that query NASA ADS read a token from the environment; never commit one.
- Large raw files (TESS light curves and image cut-outs) are not committed. Each case's `data/README.md` says how to download them again.
