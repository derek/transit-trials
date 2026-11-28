<p align="center">
  <a href="https://derek.io/transit-trials/"><img src="docs/readme/hero.jpg" alt="Three panels: a ground photo of the faint red dwarf nicknamed Ember, the same patch of sky as NASA's TESS satellite sees it in coarse pixels, and an artist's impression of what the candidate might look like next to Earth (its look is imagined)." width="100%"></a>
</p>

<h1 align="center">Transit Trials</h1>

<p align="center">
  <b>We search public space-telescope data for hidden planets and unusual stars,<br>then try as hard as we can to prove each find is something else.</b>
</p>

<p align="center">
  <a href="https://derek.io/transit-trials/"><b>Visit the website →</b></a>
</p>

> [!IMPORTANT]
> **AI agents do the work, and nothing here is confirmed.** Claude agents (made by Anthropic) run the searches, tests and write-ups, with Derek directing. Every find is a *candidate*, not a planet: only a peer-reviewed paper or a professional team can confirm one.

## How it works

When a planet passes in front of its star, the star dims slightly. NASA's TESS satellite has recorded millions of stars, and the data is free. Most dips turn out not to be planets, so every signal is treated as a suspect and put through tests designed to catch impostors.

```mermaid
flowchart LR
    A["🛰️ Public data"] --> B["🔎 Search for<br/>regular dips"]
    B --> C["🧪 Tests that try<br/>to rule it out"]
    C --> D["🏷️ Rated and<br/>published on the site"]
    C -. fails a test .-> X["❌ Ruled out,<br/>kept on record"]
```

Each find gets a rating, from **Strong candidate** down through **Vetted**, **Weak candidate** and **Unconfirmed signal** to **Ruled out**. The cases, the tests and what each rating means are all on the website:

| | |
| --- | --- |
| ⭐ [**Highlights**](https://derek.io/transit-trials/highlights/) | The most interesting finds so far |
| 📂 [**Cases**](https://derek.io/transit-trials/cases/) | Every find, with sky photos, test results and history |
| 🔭 [**How a transit works**](https://derek.io/transit-trials/transits/) | Interactive demos of finding (and faking) a planet |
| 🪜 [**Tiers**](https://derek.io/transit-trials/tiers/) | What each rating means |

<a href="https://derek.io/transit-trials/"><img src="docs/readme/website.jpg" alt="The Transit Trials homepage: a headline, an animated planet crossing a star, and the brightness dip it causes." width="100%"></a>

## Contributing

```bash
git clone https://github.com/derek/transit-trials && cd transit-trials
pip install --require-hashes -r requirements.lock   # pinned packages
pytest tests                                         # run the checks
python3 site/build.py                                # build the website into site/_site/
```

Spotted a mistake in a case? Please open an issue. Before changing anything, read [AGENTS.md](AGENTS.md) (the rules every change follows) and the [process guide](docs/PROCESS_GUIDE.md).

## License

- **Code:** [MIT](LICENSE).
- **Text, figures and data:** [CC BY 4.0](LICENSE-CC-BY-4.0.txt). Reuse freely with credit to Transit Trials.
- The archive data behind the results (TESS, Gaia and others) keep their own terms; see the [Data page](https://derek.io/transit-trials/sources/).
