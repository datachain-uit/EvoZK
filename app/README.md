# EvoZK Explorer

EvoZK Explorer shows what the results of the paper mean for the maintainer of a zero-knowledge verifier. It is one
self-contained page. Open `index.html` in any browser. It needs no server, no installation and no network.

![EvoZK Explorer](../docs/screenshots/explorer-header.png)

## What it does

- **Release map** (SQ1). For each replayed standard, every release is a station on the line of each verifier design.
  A filled station means that the release forces a new circuit, new keys and a new verifier contract for that design.
  A release whose version label misjudges at least one design is marked, and selecting a release shows its changes in
  encoded slots, leaf paths and statement fields.
- **Design planner** (SQ2). For a chosen standard, prover, proof volume and governance cost per regeneration, the
  planner says whether the statement-field or the merklized design is cheaper over the standard's history, where the
  break-even lies and how much proving time the choice saves.
- **Adapter risk** (SQ3). For each domain and schema version, the share of synthetic documents whose accepted proof
  would certify a wrong value when a language model is the adapter, by model and decoding, and how many of these
  errors a second model's agreement removes before commitment.

## Where the numbers come from

No number in the page is typed by hand. `build_app_data.py` reads the outputs of the paper's generators in `inputs/`
and writes `data.json`. `build_page.py` then assembles `index.html` from `page.html`, `data.json` and the fonts.

```bash
python3 -I build_app_data.py inputs data.json
python3 -I build_page.py
```

The planner applies the exploratory model of the paper's decision map, V*(G) = V*(0) + R G / Δc. It prices the
computing of one party only, so its break-even volumes are lower bounds. Regenerations are counted as the impact
analyser counts them.

## Fonts

Space Grotesk (Copyright 2020 The Space Grotesk Project Authors) and Inter (Copyright 2020 The Inter Project Authors),
both under the SIL Open Font License 1.1, see `fonts/`. They are embedded in `index.html` so that the page works offline.
