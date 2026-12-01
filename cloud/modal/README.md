# DIPLO on Modal

DIPLO runs on [Modal](https://modal.com) from here; Modal is not part of DIPLO (Derek, 1 Dec 2026). The runner
installs every package at the exact version in [requirements.lock](../../requirements.lock), so the cloud
gives the same results as a local run of the pinned DIPLO, and it can use the project's configs in
[rules/](../../rules/) by name (`tt-full.yaml`, `tt-quick.yaml`).

- **Deploying is automatic.** [.github/workflows/modal-deploy.yml](../../.github/workflows/modal-deploy.yml)
  redeploys when `requirements.lock`, `rules/` or this folder change on main (and can be started by hand).
  Moving the DIPLO pin therefore updates the cloud too. It needs the repository secrets `MODAL_TOKEN_ID` and
  `MODAL_TOKEN_SECRET`.
- **Web address:** `https://derek-91852--diplo-api.us-east.modal.run`, protected by a Modal proxy auth token
  (headers `Modal-Key` / `Modal-Secret`; Claude sessions read `MODAL_PROXY_KEY` / `MODAL_PROXY_SECRET`).
  `POST /jobs` `{"stars": [{"tic": "TIC259377017"}], "config": "tt-full.yaml"}` returns a job id;
  `GET /jobs/<id>` shows progress; `GET /jobs/<id>/<TIC>` downloads that star's folder (.tar.gz). Up to 200
  stars per job, 8 machines at once.
- **Claude sessions can't use Modal's command-line tool** (it speaks gRPC, which their network proxy does not
  carry); they use the web address. From a normal computer, `modal run cloud/modal/modal_app.py --tics TIC...`
  also works.
- **Budget: Modal's free monthly credit only** (Derek, 1 Dec 2026). Check usage at modal.com before big jobs.
- Each star's `provenance.json` records the DIPLO version as usual; the job record also gives the machine and
  how long the star took. An archive outage stays *not measured*; a lost machine is reported as failed to run.
