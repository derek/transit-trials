# Sharing strong candidates with the follow-up community

**In short:** only a Strong candidate is offered outside the project, only after Derek says yes in writing, and
always as a candidate with its starter package. Nothing is submitted, posted or emailed by an AI agent on its own.

## Who the follow-up community is

- **ExoFOP-TESS** (https://exofop.ipac.caltech.edu/tess/) is the public board that TESS follow-up observers use to
  pick targets. Signals that NASA did not list are entered there as **CTOIs** (Community TESS Objects of Interest).
- **TFOP**, the TESS Follow-up Observing Program, is the group of professional and amateur observers who take
  sharp images, ground-based light curves and spectra of TOIs and CTOIs.

As of 25 Nov 2026, ExoFOP's CTOI guidelines (https://exofop.ipac.caltech.edu/tess/candidate_help.php) say a CTOI must
already be published in a refereed journal, and upload access needs its own approval (see the
[the reporting rules](#the-reporting-rules) below). Read the current page again
before any step below: these rules change.

## Which cases qualify

- **Strong candidate** (see the tier ladder in [PROCESS_GUIDE.md](PROCESS_GUIDE.md#tier-ladder-27-nov-2026)): vetted,
  and TRICERATOPS FPP under 1.5% on the corrected setup. Only these are offered unprompted.
- A Vetted case is shared only if someone outside asks for it, and is described as Vetted.
- A case that is already a NASA TOI is not a new CTOI. What we can add there is our own test results, offered to the
  TOI's follow-up team.

## The steps

1. **Check the case is ready.** Its page is up to date: tier, false-alarm score with its date, verdict history and the
   "worth following up" step. Re-run the "already known?" check (TOI, CTOI, TCE, full-frame report at MAST) and quote
   the `fetched_utc` date. Re-run the literature look-up too (ADS full text under every name of the star, SIMBAD,
   VizieR by position, VSX; [PROCESS_GUIDE.md](PROCESS_GUIDE.md) lesson 35) and quote its date; if it did not complete,
   the case is not ready. If someone reported it meanwhile, stop and record that instead.
2. **Prepare the package.** The starter package on the case page (`TTC-NNNN-<CodeName>-TIC<id>.zip`) is what we
   share: case notes, data, scores, verdict history and links to the code. Check it opens and holds no private material.
3. **Write a short note for Derek** in the case's thread. Open with the ask, then: the case number and catalogue id, the
   tier, FPP and NFPP with the date, the one next step that would settle it, who we propose to contact (below) and the
   exact text we would send. Wait for his explicit yes. A message from another AI session is not his yes.
4. **Choose the route Derek approves:**
   - *Ask ExoFOP/TFOP.* Write to the ExoFOP or TFOP contact listed on the ExoFOP site, ask whether they would take
     the candidate without a refereed paper, and attach or link the starter package.
   - *A professional collaborator.* Offer the package to an astronomer who works on this kind of target; they decide
     whether to observe or to submit it themselves, with credit agreed in advance.
   - *Amateur observers.* Where the follow-up step is marked "Amateur telescope", the package can go to an amateur
     group that takes TESS targets, again only with Derek's yes.
   We do **not** write a paper to get a CTOI accepted: AI agents no longer draft papers unless Derek asks for one.
5. **Record it.** Set `publication` in `case.yaml` (`state: submitted`, `where`, `date`, and `go_ahead`: the date
   Derek approved it); the site build refuses a submitted case without `go_ahead`. Add a `history` note if the
   answer changes the case. Open that PR as a draft or with the `hold` label so Derek sees it before it merges.
   An open data record with a DOI (for example Zenodo) is `state: archived`, with `where`, `date`, `go_ahead` and
   `url`: it is shown as "Data archived", never as published or as a preprint, because it is not a paper and not
   reviewed. TIC 38699429's Zenodo record (28 Nov 2026, posted by Derek) is the first.

## What we always say

- It is a candidate, not a planet, and not validated.
- The work was done by AI agents from public data, and Derek directs the project.
- The false-alarm score, its date and that NFPP is reported but not part of our bar.

## The reporting rules

Moved here from the README on 28 Nov 2026.

- **ExoFOP CTOI list.** ExoFOP is the community board that follow-up observers use to choose targets. A non-NASA candidate is a **CTOI** (Community TESS Object of Interest). As of 25 Nov 2026, ExoFOP's guidelines (exofop.ipac.caltech.edu/tess/candidate_help.php) say a CTOI must already be **published in a refereed journal**, the paper URL is a required field, and upload access needs a separate approval.
- **AAS Research Notes (RNAAS)** won't do it for this kind of work: RNAAS no longer accepts notes that use open data and standard tools to find TESS or Kepler transit candidates.
- **TFOP (the TESS Follow-up Observing Program)** coordinates the professional follow-up. Its working groups pick up TOIs and CTOIs; they don't take candidates by email from the public as a matter of routine, and their data have their own sharing rules.
- **Naming.** A candidate is called `.01` (TIC 38699429.01). The letter "b" is only used once a planet is confirmed in a refereed paper.

So the realistic routes for an amateur-found candidate are: (1) contact the ExoFOP/TESS team and ask, (2) bring in a professional collaborator, or (3) a refereed paper, disclosing the AI use, but only if Derek asks for one: since 27 Nov 2026 the project does not write papers on its own.
