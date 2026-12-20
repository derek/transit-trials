# TTC-0044 (TIC 331695337, Gaia-TROI-00902)

**Result: Unconfirmed signal.** TIC 331695337 dims by about 1% every 1.786 days, and the dimming comes from TIC 331695337 itself, not
from its brighter neighbours. But 1% on a star 1.66 times the Sun's size means a body 18 to 22 times Earth's width.
That is the size of a puffed-up hot Jupiter or of a small red-dwarf star, and the data we have cannot tell which. Gaia's
fourth data release listed this dip first; our part is checking it with TESS.

## What happened
1. **Gaia's list.** Gaia DR4 lists about a thousand stars it thinks dim like a planet crossing them. Our hourly hunt
   (search [TTS-0207](../../searches/TTS-0207/README.md)) took the ones on no NASA list and looked at them with TESS.
   TIC 331695337 showed a clean dip at Gaia's period: 0.16% deep in a small box of TESS pixels, which looked like a planet
   about 7 times Earth's width. That first look is the public "TIC 331695337" page.
2. **Which star?** TESS pixels are 21 arcseconds wide, and two stars brighter than TIC 331695337 sit 23 and 32 arcseconds
   away. So we looked at where light goes missing during the dips (search
   [TTS-0210](../../searches/TTS-0210/README.md)). In all five TESS sectors the missing light sits on TIC 331695337, within 1 to
   10 arcseconds; a dip on either bright neighbour, or on any fainter star nearby, fits clearly worse.
3. **How deep, really?** In that small box TIC 331695337 gives only about one sixth of the light. Removing the neighbours'
   share, DIPLO measures a 0.98% dip; the pixel fits give 1.1-1.3%; Gaia, which sees TIC 331695337 on its own, lists 1.46%. So
   the first look's 0.16% was watered down about six times.
4. **DIPLO's tests on the real depth.** At 18 Earth radii DIPLO sends a signal to its giant-planet gates, and all of
   them pass: the dip repeats in every season, odd and even dips match, nothing like it appears in the upside-down
   copy of the data. The dip's length fits the star's density, and LEO-Vetter raises no flag. Two tests could not be
   measured: the shape test (is it a large body?) and DIPLO's own pixel test (it could not line up the TESS images).
   Halfway round the orbit there is a faint hint (2.4 sigma) of a second, shallow dip, the kind a small star would make.
5. **TRICERATOPS** (the false-positive probability): not measured. Four tries in GitHub Actions gave no score (one setup error, two lost their machine, one ran out of time after almost 6 hours in this crowded field); details in [TTS-0210](../../searches/TTS-0210/README.md#triceratops).

## Planet or small star?
A giant planet this close to a hot star would be heated to about 2,200 K and can swell to nearly twice Jupiter's width,
so 18-22 Earth radii is possible for a planet, but only just. A red dwarf of about a sixth of the Sun's mass is the
same size and is common. The light curve cannot separate them. The star's to-and-fro speed (radial velocity) can: a
small star would swing TIC 331695337 by about 25 km/s every 1.8 days, a giant planet by well under 1 km/s. Two spectra
taken half an orbit apart would settle it.

## Should I publish a research paper?
**Not now.** Three reasons, most important first:
1. **The detection is not new.** Gaia DR4 already lists this star as a transit candidate at the same period. A paper
   would be reporting that TESS agrees with Gaia, and that the dip is giant-sized, which is useful but small.
2. **The open question needs a telescope, not more archive work.** What would make TIC 331695337 worth a paper is knowing what
   it is: a radial-velocity measurement (planet or star) or a sharp ground-based light curve. Neither exists yet.
3. **Project rule.** Transit Trials does not write papers on its own initiative (27 Nov 2026); the project lead decides
   whether a paper is ever drafted.

If a radial-velocity measurement showed a planet, the right order would be: talk to a professional astronomer who
works on hot Jupiters first, then a short refereed note together with them. If it shows a small star, it is an ordinary
eclipsing pair and needs no paper.

**ExoFOP:** a Strong candidate's usual route is a community TOI on ExoFOP, but TIC 331695337 is not a Strong candidate, and
ExoFOP's guidelines (as of 25 Nov 2026) take a community TOI only with a refereed publication and approved upload
access ([docs/SHARING.md](../../docs/SHARING.md)). The practical route, if the project lead wants one, is to ask the
ExoFOP/TESS follow-up team or a professional collaborator whether they want it. That is the project lead's call.

## What would change the tier
- **Up:** radial velocities showing a swing under about 1 km/s (a planet), plus a measured shape test, DIPLO's pixel
  test, and a TRICERATOPS score under 1.5%.
- **Down to Ruled out:** a radial-velocity swing of tens of km/s, a clear second dip halfway round the orbit, or odd and
  even dips of different depths in better data.

Files: search [TTS-0210](../../searches/TTS-0210/README.md) (scripts, numbers, pictures), first look
[TTS-0207](../../searches/TTS-0207/README.md).
