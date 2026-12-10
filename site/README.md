# The Transit Trials website

A static site, generated from the files already in this repo. No database, no server.

```bash
pip install -r site/requirements.txt
python3 site/build.py            # writes site/_site/
python3 site/build.py --serve    # the same, then serves http://localhost:8000
pytest tests/test_site.py        # build, links, schema go-red checks
```

Publishing: `.github/workflows/site.yml` builds on every push to `main` and deploys to GitHub Pages.
One-time setup: repository **Settings > Pages > Source: GitHub Actions**. (On a private repository,
Pages needs a paid GitHub plan; on a public one it is free.) If the site is served from somewhere
other than `/transit-trials/`, change `base_path` in `site/content/site.yaml` (only the 404 page uses it).

## Data sources page

`site/content/sources.yaml` lists every outside archive, catalogue and tool the project takes data from, and builds
the Data page (`/sources/`). Each entry says who runs it, what we use it for, which tests use it (`tests`, keys from
`tests.yaml`), what it can do to a candidate (`role`), its limits, and where it is used in the code. The build stops if
the toolkit (`tools/`) downloads from a web host no entry claims (`hosts`), if a test names no source, or if a `code`
path does not exist. So when you add a new archive to the pipeline, add it here in the same PR.

## Adding a case

1. Put the case in `cases/TTC-NNNN/`, named after its case number: `python3 site/tools/new_case_ids.py --next-case`
   prints the next free one (AGENTS.md). Its page is `cases/ttc-nnnn/` on the site.
2. Add `cases/TTC-NNNN/case.yaml` (schema below). That alone gives the case a page, a card on the
   home page and the case list, a column in the test matrix, and a place in its search's summary.
   Then add its plain-language entry to `site/content/plain.yaml` (29 Nov 2026 page layout): `glance`
   (2-4 tiles of `["big number", "label", "optional note"]`), `answers` (one plain sentence for each of
   `real`, `here`, `what`, `new` that has tests; `{lead, text}` replaces the automatic Yes/Mostly/No),
   `change_mind` (or `settled` for a ruled-out case) and `next` (one plain line per `follow_up` step, in
   order). The build refuses a case without one. The file's header explains each field.
3. Optional: add a recipe to `site/tools/make_charts.py` and run it to write `charts.json` (the
   interactive charts), and run `site/tools/export_verdicts.py` to write `verdicts.json` (the machine
   test log). Both need the shared cache / verdicts table, so they are run by hand and their output is
   committed. The site build itself needs no network.
4. `pytest tests/test_site.py`. A case folder without a `case.yaml` fails the test, so no case is
   silently missing from the site.

### case.yaml

```yaml
schema: 1
id: TIC 12345678            # the star's catalogue name (the folder is named after the case number)
name: TIC 12345678.01       # display name; ".01" for a candidate, never a "b"
aka: HD 12345               # optional
number: TTC-0007            # case number (Transit Trials Case), 4 digits, never reused; must match the folder name
code_name: Ember            # one capitalised word, unique across cases; shown next to the catalogue id
code_name_why: A small, cool red dwarf that glows faintly, like an ember.   # one plain sentence, shown under the name
history:                    # verdict history, oldest first; the last entry must be the current verdict
  - {date: 2026-11-25, verdict: survives, why: "One plain sentence on what moved it."}
versions:                   # case versions, oldest first (docs/VERSIONING.md); the build checks every rule
  - {version: "1.0", date: 2026-11-28, verdict: survives, pipeline: v1.0, why: "First version of the case."}
                            # "2.0" when the verdict changes, "1.1" when a headline number changes; pipeline = a version in CHANGELOG.md
                            # optional doi: when that exact version was archived (Zenodo)
follow_up:                  # required unless ruled out: the specific next step(s); shown on the case page
  - {who: professional, what: "Sharp imaging to look for a companion within 2 arcseconds."}
scores_updated: 2026-11-27  # required when the case has TRICERATOPS scores: date of the newest run shown
origin: own                 # optional: own (default) | toi (a NASA candidate) | catalogue (flagged in a survey catalogue such as Gaia DR3) | external (someone else's claim)
sources:                    # required unless origin is own: where the claim comes from
  - {label: "Author 2026, preprint", url: "https://...", fetched: 2026-12-01, claim: "What the source itself says, in one sentence."}
literature:                 # required (Derek, 28 Nov 2026), with literature/literature_lookup.json from tools/literature.py: earlier work that mentions this star or its signal, shown as "Earlier work on this star"
  checked: 2026-11-28       # date of the search
  searched: "ADS full text on the TIC number and aliases, SIMBAD"   # where we looked
  items:                    # may be empty (we looked and found nothing); every item needs a resolvable id
    - {label: "Author et al. 2020, AJ 160, 1", url: "https://ui.adsabs.harvard.edu/abs/2020AJ....160....1A", id: 2020AJ....160....1A, says: "What the source itself says about this star, in one sentence."}
publication: {state: none}  # optional: none (default) | drafted | archived | submitted | published
                            # drafted: add href (path to the draft) and a note
                            # submitted: needs where, date and go_ahead (the date Derek approved sending it)
                            # archived (an open data record with a DOI, e.g. Zenodo; not a paper): needs where, date, go_ahead and url
                            # published: also needs url
why_it_matters: "One plain sentence on why this find matters."   # optional; required with highlight. Shown on the case page and its Highlights card
highlight: {rank: 10}       # optional: lists the case on the Highlights page, lower rank first. Only when verdict is strong or survives.
                            # It holds only the rank: the card shows the case's own why_it_matters, facts, pictures and score
kind: planet-candidate      # planet-candidate | single-transit | impostor | eclipsing-binary | triple-star
verdict: survives           # the tier ladder, top to bottom (docs/PROCESS_GUIDE.md):
                            # strong (Strong candidate: needs TRICERATOPS FPP under 1.5%) | survives (Vetted)
                            # | weak (Weak candidate: needs a failed or caveat test) | lead (Unconfirmed signal) | convicted (Ruled out)
order: 10                   # optional sort position
found: {date: 2026-12-01, run: planet-run-4}   # run = an id in site/content/runs.yaml
# The page header shows that run's search number (TTS-NNNN) and links its page: "Found by" for our own finds,
# "Tested by" when someone else reported the signal first. Any other searches/TTS-NNNN path in this file
# (links, facts, tests) is listed as "also tested in"; a path to a search number with no run stops the build.
headline: One plain sentence.
summary: |
  A paragraph or two in plain language (Markdown allowed).
status_line: Candidate. Not confirmed, not submitted anywhere.
facts:                      # every fact names the file its number comes from
  - {label: Period, value: "11.7 days", note: "optional", source: paper/data/tfit.json}
tests:                      # test = a key in site/content/tests.yaml
  - {test: pixels, outcome: pass, result: "One sentence saying what was measured."}
  - {test: physics, label: "Any other orbit?", outcome: pass, result: "..."}   # label: a few words, needed when a test appears more than once
  # outcome: pass | fail | caveat | unmeasured | info
star:                       # optional: a profile of the host star, shown as "The star"
  intro: "One plain sentence."   # optional
  rows:                     # every row names its source, like facts
    - {label: Spin, value: "None found from 0.5 to 13 days", note: "optional", kind: not_found, source: star/data/rot.json}
    # kind: measured (default) | estimate (an inference, labelled on the page) | not_found (looked, nothing there)
caveats: ["..."]            # optional
next_steps: ["..."]         # optional
lesson: "..."               # optional: what this case taught the process
related:                    # optional: other signals from the same search
  - {name: TIC 1, verdict: convicted, text: "..."}
figures:                    # optional: existing PNGs, paths relative to the case folder
  - {src: figures/x.png, alt: "What the picture shows.", caption: "..."}
links:                      # optional: paths relative to the case folder, or URLs
  - {label: Full report, href: REPORT.md}
predictions:                # optional: dated forecasts, append-only (Predictions page)
  - {id: P1, made: 2026-11-28, check_by: 2026-12-02, when: "Gaia DR4", claim: "...", who: data, how: "...", basis: "...", blind: full}
```

**Typed schema.** Every field above, its type and its allowed values are written down in
[`case.schema.json`](case.schema.json) (JSON Schema). The build checks each case against it first, so a
misspelt or unknown field (`follow_ups:`), a wrong type (`order: ten`, a number where text is expected),
a date not written `YYYY-MM-DD` or a value outside its list (`outcome: probably`) stops the build with
one line per problem, naming the field (`tests[2].outcome`). The build's lists of kinds, tiers,
outcomes, origins, publication states and follow-up roles are read from that file, so the two cannot
disagree. A new field is added to the schema in the same PR as the code that reads it. Rules that link
two fields (history order, case versions, what each tier needs) stay in `build.py`.
Editors that read JSON Schema can check a case as you type: put
`# yaml-language-server: $schema=../../site/case.schema.json` on the first line of the file.

The build stops with a clear message if a required field is missing, a test or run id is unknown,
a fact has no source, a figure has no alt text, a ruled-out case shows no failed test, or a
candidate is given a "b" name. `tests/test_site.py` makes each of those checks fail once on purpose.

### Predictions (optional)

Dated, checkable forecasts: what the follow-up checks should show if our reading of the case is right. They appear
in the case page's follow-up box as "What we expect to see". Every range comes from the fit's own error bars, never a
number picked by hand; say in `how` what result would count against it. Put the block at the end of `case.yaml`:

```yaml
predictions:
  - id: P1                  # P1, P2, ... within the case; never reused. Shown as TTC-0006-P1
    made: 2026-11-28        # the date it was written down
    first_stated: {date: 2026-11-27, source: cases/TTC-0006/REPORT.md}   # optional: an earlier file that already said it
    check_by: 2026-12-02    # when the data to settle it should be in hand; after that, an open one shows as "due"
    when: "2 Dec 2026 (Gaia DR4)"   # the same, in words
    claim: "One sentence that can turn out wrong, with its numbers and what counts as a match."
    who: data               # amateur | professional | data | project (as in follow_up)
    how: "What data settles it and what result would count against it."
    basis: "where the numbers come from (a file path)"
    blind: full             # full: nobody has seen the deciding data | partial: needs blind_note
    blind_note: "..."       # what was already looked at (optional with full)
    status: pending         # pending | confirmed | missed | unmeasured (data missing or can't decide) | withdrawn
    # when settled, add: checked (date), outcome (one sentence), outcome_source (file); withdrawn needs only checked and outcome
```

### The artist's impression (automatic)

Every case page gets a picture, drawn by `site/art.py` at build time and saved as `art.svg` beside the
page. There is nothing to add: a new `case.yaml` gets one automatically. It is drawn from the case's
numbers, and its caption says which parts are measured and which are imagined:

- the star's colour comes from its temperature, read from `data/star.json` in the case folder if it is
  there, otherwise from the facts ("5,950 K", "K dwarf");
- a candidate's dark dot is its size against its star, to scale, and its warm or temperate look comes
  from the temperature its orbit implies;
- a candidate's picture has three panels: against its star (the dark dot is to scale), against Earth
  (same scale, same drawing style), and its orbit beside the inner Solar System on one scale (from the
  orbit's length and the star's mass);
- a **lead** is labelled "if it is there"; a **ruled-out** case shows what the signal turned out to be
  (a faint star nearby on the sky, or a pair of stars), never the planet it is not. The build refuses
  to draw a ruled-out case as a planet.

To give it better numbers, add an optional `art:` block to `case.yaml`:

```yaml
art:
  scene: triple             # planet | pair | triple | quad | background | dust (default: from kind; dust = a dimming-star case)
  stars: [{teff: 6700}, {mass: 0.55}, {teff: 5924, radius: 1.1, unseen: true}]
                            # pair and triple: the two eclipsing stars first, then the third.
                            # teff in kelvin, radius and mass in Suns; what is missing is estimated
                            # and the caption says so. unseen: true draws a dashed outline.
  source: REPORT.md         # required with stars: the file the numbers come from
```

The same block can live in `site/content/art.yaml`, keyed by case id, which keeps a picture-only change a
website-only PR (fast checks). A block in `case.yaml` wins if both exist.

Preview one picture with `python3 site/art.py <TIC number> > /tmp/art.svg`.

### orbit-sim.json (optional, three-star cases)
If a case folder holds `orbit-sim.json`, its page gets an orbit player ("Watch the orbits", drawn by
`site/static/orbit.js`). The file lists the fitted orbits every half year: `masses`, `radii`, `light`
(three shares adding up to 1), `limb`, `names`, `measured_years`, `start_year`, `years`, `columns` and
`rows`, plus `source` (the fit it came from) and `made_by` (the script that wrote it). Optional: `sizes` (drawn disc sizes in the top view, pair star 1, pair star 2, third star; default `[6, 4.5, 9]`, for a bright third star) and `caveat` (one plain-language line shown under the player). The build
refuses a file with missing keys, uneven years or impossible orbits. For TIC 300560295 it is written
by `cases/TTC-0006/orbit-model/scripts/make_sim.py`, for TIC 167208380 by `cases/TTC-0004/orbit-model/scripts/make_sim.py`. The player only draws the fit; years outside
`measured_years` are labelled as the model's forecast.

The same player is also built on its own at `cases/<slug>/embed/` (a bare page with no site header, `noindex`, no view counter), so another page can show it in a frame; it posts its height to the parent (`ttEmbedHeight`). The Astrobot feed uses it. The markup lives in `templates/orbit_player.html`, shared by the case page and the embed page.

### quad-sim.json (two eclipsing pairs, `kind: quadruple-star`)
A case with two eclipsing pairs that orbit each other gets the two-pair player (`site/static/quad.js`) from
`quad-sim.json` instead of `orbit-sim.json`: `quad: true`, four `masses`, `radii`, `light` (adding up to 1) and
`names`, `limb`, `periods` (pair A, pair B, outer), `orbits` (`A`, `B` and `AB`, each with `a`, `e`, `i`, `O`, `w`,
`dw` (turning rate, radians a day), `P`, `t0`, `M0`), `years`, `measured_years`, `start_year`, `caveat`, `source` and
`made_by`. The build checks it (`check_quad_sim`). First used for TIC 454140642, written by
`cases/TTC-0035/scripts/make_quad_sim.py`.

### TESS image movie (optional)
`site/content/case-images/<folder>/movie.json` puts a short movie of real TESS images through one eclipse
or dip under the pictures in "What we see". `python3 site/tools/make_case_movie.py <folder> --sector N --near BTJD
--period P [--t0 T0] [--own-depth "<the star's own depth in words>"] [--neighbour TIC] [--label-brightest]`
writes `movie.mp4`, `movie-poster.png` and `movie.json` (sector, ephemeris, frames used, the fade and the
frame-to-frame noise in the target's pixel, the exact command); the page caption takes its numbers from
`movie.json`. Without `--t0`, `--near` is taken as the middle of the event and refined to the faintest
point. "Normal brightness" for each pixel is a gentle curve through the frames well outside the event, so slow
drifts and scattered light don't show as change. Eclipsing pairs and triples say "eclipse"; other kinds say
"dip". The tool refuses an event whose fade in the target pixel is under 2% or under 5 times the frame
noise, so only events you can see by eye get a movie. Run by hand (it needs MAST through the shared cache);
the output is committed. The build refuses a `movie.json` whose files are missing.

Planet-type cases (dip too small to see in one image) use `python3 site/tools/make_planet_movie.py <folder>` instead: it stacks every clean transit of one camera orientation and plays the stack with the brightness chart (`movie.json` has `stacked: true`, `detected`, `transits_stacked`, the pixel fade and its error). `--faint` ships the movie even when the stack misses its limits (the caption then says no dip is detectable, unless the stack still shows a fade of 5 sigma or more centred on the star, as for Outsize TTC-0036 with only 3 transits: then it says the dip shows but is not counted as a detection); `--scan-t0` finds a transit time from the images when none is on file. Rules: docs/PROCESS_GUIDE.md, "Case media".

Movies so far (28 Nov 2026; Derek asked for one wherever possible): Graze, Metronome, Stowaway, Jitter,
Trinity, Carousel, Waltz, Anchor, Beacon. The commands are in each `movie.json`. Every other case's dip is
too shallow in a single TESS pixel (Ember's 2.9% transit fades its pixel by about 1%, under the frame noise;
Mask's eclipse by 1.4%).

### charts.json

A list of charts; two reusable types are drawn by `site/charts.py`:

- `xy`: dots with error bars. `series: [{name, x, y, e}]`, `xlabel`, `ylabel`, `zero: true` for a
  zero line, `facets: true` for one stacked panel per series, `marks: [{x, label}]` for a vertical marker.
- `sky`: the stars around the target on the TESS pixel grid. `stars: [{dx, dy, g, role}]` (arcseconds
  east and north of the target; role `target`, `culprit` or `neighbour`), `points` for per-sector
  difference-image positions.

Every chart gets a hover/tap tooltip and a "show the data as a table" fallback automatically.

## Adding a search

1. `python3 tools/tts_reserve.py reserve --session <id>` reserves the next search number (do not guess it); put the code and
   data in `searches/TTS-NNNN/`, with a `provenance.json` from `tools/provenance.py`.
2. Append one entry to `site/content/runs.yaml` (`tools/transit` `report.run_entry(...)` builds one) and
   a row to the table in `searches/README.md`. That gives the search its page, `searches/tts-nnnn/`.
3. Give the entry its `intro:` (`what`, `why`, `how`): the plain-language topic intro the hunt posted in its
   thread when it started (`ops/hourly/RUNBOOK.md` section 1b), edited for the page (drop "I'll write again"
   lines, say "we" rather than "I"). It is shown near the top of the search's page under "About this
   search", and the build stops on a search without one (since 30 Nov 2026). `report.run_entry` does not
   write it; add it by hand.

### Searches (runs.yaml)

```yaml
- id: planet-run-4          # lower-case key; cases point at it with found.run
  number: TTS-0055          # search number; the folder searches/TTS-0055/ and the page are named after it
  name: Planet run 4        # plain-language title
  date: 2026-12-01          # YYYY-MM-DD, the day it ran
  finished_utc: 2026-12-01T14:30:00Z   # optional; else the utc in the folder's provenance.json
  kind: planets             # planets | stars (eclipsing binaries, third stars, other star systems)
  intro:                    # required: the plain-language topic intro the hunt posted at its start (RUNBOOK 1b);
    what: Small planets around red dwarfs, the most common stars in the galaxy.   # what it looks for
    why: Red dwarfs are small, so a small planet makes a deeper, easier-to-see dip.   # why it matters
    how: We search each light curve for repeating dips, then cheap vetting tests, then an upside-down copy sets the cutoff.
  status: done              # optional: done (default) | prepared (a star list or groundwork; never counted as stars searched)
  sample: 3,000 red dwarfs with 10 or more TESS sectors
  result: Clean negative. No new signal passed the gates
  funnel:                   # counts at each stage, in order; start with "Stars searched" for a fresh light-curve search
    - {label: Stars searched, n: 3000}
    - {label: "Passed the gates, after vetting", n: 0, note: "quote any text with a comma or colon"}
  completeness: Recovered 40 of 45 known planets in the same stars (89%).
  source: searches/TTS-0055/    # the main file or folder, a path in this repo
  folders: [searches/TTS-0055/second-pass/]   # optional: more folders this search claims
```

**Typed schema.** Every field above, its type and its allowed values are in
[`search.schema.json`](search.schema.json) (JSON Schema). The build checks every search against it, then
checks that each `source` and `folders` path exists, that the search's own folder `searches/TTS-NNNN/` is
its source or in its folders list, that ids and numbers are unique, and that every folder in `searches/`
is claimed by some search. Funnel counts are whole numbers; a funnel `label:` or `note:` holding a comma or
a colon must be quoted, or YAML splits it (this once turned a label into an unknown field).
The search's kinds are read from the schema (`build.RUN_KINDS`).

**Stars searched on the homepage.** The headline count and the stars-a-day figure add up the first funnel
step of the same searches (`build.searched_runs`): runs whose first step is "Stars searched", "Eclipsing
binaries searched" or "... timed", and whose `status` is not `prepared`. Re-checks of known signals,
upside-down copies and prepared star lists (start their funnel with "Stars listed" and set
`status: prepared`) are listed on the Searches page but not counted. A star searched by two searches
counts twice.

**Provenance.** Each `provenance.json` under `searches/` is checked against
[`provenance.schema.json`](provenance.schema.json): the fields `tools/provenance.py` writes (`utc`,
`git_sha`, `git_dirty`, `command`, `model`, `python`, `packages`, `inputs`, `calibration`) are required
and typed, and a run may add its own extra fields. `model` must be the exact model id from
`docs/MODELS.md` (or `human`); five older records that describe the model in words are kept as written
and listed in `build.MODEL_ID_EXCEPTIONS`. Every search folder needs a top-level `provenance.json`,
except the seven early ones in `build.NO_PROVENANCE` (24-26 Nov, before it was the rule).
`tests/test_site.py` makes each of these checks fail once on purpose.

## Other content

| File | What it feeds |
| --- | --- |
| `site/content/tests.yaml` | the catalogue of falsification tests (name, question, what it guards against) |
| `site/content/runs.yaml` | one entry per search: sample, funnel counts, result, completeness. Every folder in `searches/` must be claimed by a run (`source`, or the optional `folders` list) or the build fails. The Searches page lists runs newest first by finish time: the `utc` in the search folder's `provenance.json`, or an optional `finished_utc: 2026-12-01T14:30:00Z` on the run; without either, only the date is shown |
| `site/content/site.yaml` | labels, safeguards, limits |
| `site/content/glossary.yaml` | the glossary |
| `docs/PROCESS_GUIDE.md` | rendered as the full process guide page |
| `calibration/*_vN.yaml` | newest version of each gate file, listed on the process page |

Templates are in `site/templates/` (Jinja2), styles and scripts in `site/static/` (no external
libraries or fonts, so the site works offline and sends nothing to third parties).

## TRICERATOPS panel: many runs and replaced runs

A case's `triceratops:` block in `case.yaml` can point the panel at one file holding many runs
(`runs: ["paper/data/x.json"]`, a JSON with `runs: [[FPP, NFPP], ...]`). With five or more runs the
headline is the mean and the range is printed under it. `adjusted: false` stops the build from layering a
hand-adjusted file (`data/fpp_adjusted.json`) on top. `superseded: [globs]` lists earlier run files that a
later run replaced: they appear in the "Show every run" table and in one sentence, labelled as replaced,
and are never the headline or a dot on the chart. `superseded_note` (required) says why they were replaced.

## Trained-model opinion (ExoMiner++), beside TRICERATOPS

`tools/ml_opinion.py` writes a case's `ml_opinion:` block and one `ml_opinion` test line (outcome `info`, placed
right after the `fpp` line) in `case.yaml`, with the raw result in `data/ml_opinion.json`. The test report shows
it directly under the TRICERATOPS bar, as its peer: `match: same` draws the 0-1 score with its 10-model spread;
`nasa_version` says NASA's pipeline saw the signal differently, so the score does not judge ours; `none` says
no score is available; `unmeasured` says the run failed. It is information only and never changes a verdict.
Re-run it with the `ExoMiner second opinion` workflow (Actions tab), which returns the updated files as an artifact.

## Share cards

Links to the site preview with a picture (Open Graph and Twitter cards, 1200 x 630). `site/social.py` draws them at build time with Pillow from the same data as the pages: one default card, one per case (code name, catalogue id, tier, headline) and one per search, written to `social/` in the built site. A new case or search gets its card with no extra step. The meta tags are in `templates/base.html`; the site address they use is `url` in `content/site.yaml`. Fonts are Inter (SIL Open Font License) in `site/social/fonts/`.
