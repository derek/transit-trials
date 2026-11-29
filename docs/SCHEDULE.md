# Scheduled jobs

In plain words: the project runs some work on a timer (an hourly search, a nightly backup, one-off jobs
on set dates such as Gaia DR4 release day). The timers live in Claude's scheduled tasks, outside this
repo. This page lists every one of them, with what it does, so they can be recreated by hand if they are
ever lost. Times are Pacific (Derek's time zone; PST is UTC-8). Listed 28 Nov 2026 from the scheduled-task
list; update this page whenever a task is added, changed or finishes.

To recreate one: make a scheduled task with the same timing, and paste the "what it does" text as its
instructions, adding "Follow AGENTS.md in derek/transit-trials" for a fresh session.

## Recurring

| Name | When (PT) | What it does |
| --- | --- | --- |
| Discovery search every 3 hours (was "Hourly discovery search") | every 3 hours at 47 past (UTC 00:47, 03:47, ...; PT 1:47, 4:47, 7:47, 10:47 AM/PM), a fresh session each time. On since 26 Nov (hourly); paused 27 Nov; back on 28 Nov 6:32 AM; slowed to every 3 hours 28 Nov 9:47 PM PT (29 Nov 05:47 UTC): the hourly task was switched off, not deleted, and a new task replaced it | Follows [ops/hourly/RUNBOOK.md](../ops/hourly/RUNBOOK.md): skip quietly if the previous run still holds the lock file, otherwise take it, claim the next idea in the ledger, run one cheap search on a fresh target, open a results PR, record the result in the ledger. Messages Derek only for a surviving candidate or a decision. |
| Nightly search-ledger review | daily 9:41 PM, fresh session (from 28 Nov) | Rebalances the hourly search ledger (`LEDGER.md`): moves blocked ideas to "Waiting" and back when unblocked, alternates themes so no one kind of star dominates, moves down themes that keep coming back negative, merges duplicates, and logs what changed in the ledger's "Ledger review log". Waits for a running hourly search to finish first; edits only the ledger; starts no searches. Messages Derek only for a decision. Runs before the 10:57 PM backup so the backup carries the result. |
| Nightly backup of project files | daily 10:57 PM, fresh session (from 28 Nov) | Runs `python3 tools/backup_state.py` and opens a PR touching only `ops/` if anything changed (ledger, Gaia DR4 plan and scripts, verdicts table). See [ops/README.md](../ops/README.md). |
| Monthly fresh-star scorecard | 1st of each month, first hour from 8 PM, fresh session (from 1 Jan 2027; FS-01 drawn 29 Nov 2026) | Follows [FRESH_SCORECARD.md](FRESH_SCORECARD.md#cadence-monthly): end-score the active fresh set on main, retire it, write and push the next set's rules (new search folder, fingerprint), draw it, start-score it, open a results PR with the totals. Totals only; never tunes a gate. Messages Derek only for an overfitting warning or a decision. |
| Nightly full test suite on main | daily 2:41 AM (10:41 UTC), GitHub Actions (`.github/workflows/ci.yml`, `schedule`) | Runs every test on main, to catch anything the CI shortcuts skipped. Lives in the repo, so it needs no recreating. |

## One-off (in date order)

| When (PT) | Name | What it does | State on 28 Nov |
| --- | --- | --- | --- |
| Sat 28 Nov 7:00 AM | Start remaining Gaia DR4 prep jobs | Start a thread for each Gaia "before 2 Dec" job in the ledger not already done or claimed: which Gaia snapshots should have caught each candidate mid-dip (test N6 windows); release-day setup (verdict test names GA0-GA8 and N6, DR4-to-DR3 id mapping, archive mirrors, prebuilt target list, realistic Gaia look times for the injection test). Mark them claimed in the ledger. Must finish before 2 Dec 4 AM. Job 1 (25 predictions on 17 cases) was done by an hourly run, PR #157. | due |
| Sat 28 Nov noon | Start Metronome and Jitter models | Two modelling threads: Metronome (HD 34001) full three-star model of its 623-day outer orbit, allowing for the bright star's likely pulsation; Jitter (EBLM J0629-67) first fit of the third star's orbit from its eclipse timing shifts. Each gets a dated Gaia DR4 forecast in "What we expect to see". Flag to Derek if Zenodo-worthy. | Metronome done 28 Nov (model and forecasts in its case folder); Jitter: its own thread |
| Sat 28 Nov 8:07 PM | Audit fixes: tonight's long runs | Method-audit long runs: re-vet the 330 over-strict rejections (`searches/TTS-0056/scripts/revet_overstrict.py`, needs archive.stsci.edu, which was refusing connections on 28 Nov), false-alarm rate of the star-timing search on the 280 binaries (audit finding 11), second null for one-off dips (finding 5). | done 28 Nov: results in [searches/TTS-0056](../searches/TTS-0056/README.md) |
| Sat 28 Nov 8:37 PM | Start the third-star sweep | Eclipse-timing search for hidden third stars in every known TESS eclipsing pair with a multi-year baseline, outside the 643 already timed (ledger "Thread work", top line). Cheap checks first, orbit fits on survivors, pixel test, literature check; orbit fits written down before Gaia DR4 (2 Dec) count as blind tests. Runs in the thread "Rebalance the search ledger priorities". | waiting |
| Sat 28 Nov 8:23 PM | Start the blind test run (TTS-0057) | Check the sealed answer key's SHA-256 against [searches/TTS-0057/prereg/HASHES.txt](../searches/TTS-0057/prereg/HASHES.txt) without reading it, then `TT_MODEL=<model id> bash searches/TTS-0057/scripts/run_tonight.sh` (about 1-1.5 days). Report progress as a count only. At 40/40: `run_blind.py record`, `score.py`, report plainly, results PR. | waiting |
| Sat 28 Nov 8:41 PM | Deep scorecard for the Gaia DR4 look-up | In the thread "Get release-day plumbing ready for Gaia DR4" (its own cloud machine, after the 8:07 and 8:23 PM jobs start): on branch `claude/project-thread-unzyrd`, run `pytest tests` and `python3 tools/scorecard.py --deep --markdown` (about 3 hours) for `lc.gaia_dr4_for_tic`, paste the table in the draft PR and mark it ready if nothing is worse. Must merge before Wed 2 Dec 4 AM. | done 29 Nov: all 23 scorecard numbers unchanged; merged as PR #164 |
| Sun 29 Nov 8:05 PM | Audit fixes: last two items | Method-audit testing-flow work Derek approved on 28 Nov: build a second noise test for one-off dips that keeps dips as dips (audit finding 5: other stars on the same camera at the same times, and the target's own background), and score the record-only held-out check `holdout.split_half` on known planets and false positives so Derek can decide whether it may hold back or rule out a signal. Both need the deep scorecard (`python3 tools/scorecard.py --deep --markdown`) before a PR. Thread "method audit". | waiting |
| ~~Tue 1 Dec 9:00 AM~~ on hold | Start Kepler/K2 data integration | Make Kepler and K2 light curves a real source in the shared cache and toolkit (replacing `searches/TTS-0028/scripts/kepler_fetch.py`), building on the single repo copy of the cache made for DIPLO, move the Data page entry from "Coming" to in use, then remove the WAITING tag from the exomoon line in the ledger and tell Derek the exomoon hunt can start. | cancelled 28 Nov (Derek: hold off until the DIPLO stand-alone toolkit is finished); restart by hand then |
| Tue 1 Dec 11:47 PM | Thread reminder (Goliath follow-up) | Remind Derek about the Goliath follow-up discussion (radial-velocity outreach on hold until its Zenodo record). | waiting |
| Wed 2 Dec 4:00 AM | Start Gaia DR4 searches | Gaia DR4 release day. Check DR4 is live (ESA archive TAP and the cdn.gea.esac.esa.int listing); if so run the three searches in [ops/gaia-dr4/PLAN.md](../ops/gaia-dr4/PLAN.md) and PROCESS_NOTES.md: dips in Gaia light curves with the TESS period check, wobble planets and brown dwarfs from the DR4 orbit tables, and the hidden-companion predictions in companion_predictions.md. If not live, retry every 6 hours up to 3 times, then tell Derek. | waiting |
| Wed 2 Dec 6:00 AM | Gaia DR4 check of Ember (TIC 38699429) | Pull Ember's DR4 brightness snapshots, carry the TESS timing back (P = 11.718181 ± 0.000018 d, T0 = BJD 2458329.5262 ± 0.0022, 1.40 h long) and test whether snapshots within ±0.6 h of mid-transit are about 2.4% low; check DR4 astrometry (RUWE, orbit solutions) for a companion. Report plainly; if DR4 isn't out, check again a few days later. | waiting |
| Tue 15 Dec 9:17 AM | Check MAST for Duet's 2-minute data | Look for the Sector 110 2-minute light curve of TIC 4206066 (Duet, TOI-7930). If present, rerun the pixel test and the fixed-period noise test and report; if not, check again weekly, at most about 4 times, then tell Derek what it is waiting on. | waiting |

## Dates to remember that have no timer

- **Before 2 Dec:** Derek uploads Carousel's Zenodo record (so its Gaia DR4 forecast is on record before the data
  are out). Bundle: [RECOVERY.md](RECOVERY.md#zenodo-bundles).
- **2-9 Dec:** hourly runs work through the "right after release" Gaia lines of the ledger.
- **19 Feb 2027:** next TESS transit of Outpost (TIC 402710280), Sector 114.
- **26 Dec 2026:** ask Derek again where long runs should go ([DECISIONS.md](DECISIONS.md#how-runs-are-done)).
