# Project status page

The "Project status" claude.ai artifact (Derek's Custom view): https://claude.ai/artifact/Kzc4cigHNNAefo8YdP75ej

- `collect.py` reads public GitHub data (`gh api`) plus clones of this repository and derek/diplo and writes
  `status.json`. It reads and writes no secrets. Anything it cannot read is written as `not_measured`, never as a pass.
- `index.html` is the page. It reads `status.json` stored beside it in the artifact (a page cannot fetch other hosts).
- A scheduled task ("Refresh Project status page", every 3 hours, listed in [docs/SCHEDULE.md](../../docs/SCHEDULE.md))
  runs `python3 tools/status_page/collect.py --tt . --diplo <diplo clone> --out status.json` and republishes only
  `status.json`. To change the page, edit `index.html` and republish both files.
- API spend is not readable from GitHub, so the page shows it as not measured.
