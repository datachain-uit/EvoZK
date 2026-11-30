# Inputs of EvoZK Explorer

These files are outputs of the paper's generators, copied unchanged. `build_app_data.py` reads them and writes
`data.json`. The registered data behind them are in `data/` of this repository.

| File | What it holds | Sub-question |
|---|---|---|
| `fig7_rows.json` | per replayed release, its version step, its changes and whether it regenerates each design | SQ1 |
| `exp6_numbers.tex` | planner results: regenerations per history and break-even volumes | SQ2 |
| `rq1_numbers.tex` | proving campaign: per-proof medians and ratios between designs | SQ2 |
| `fig10_rows.json` | certified-wrong counts per domain, schema version, model, decoding and design | SQ3 |
| `pkg3_precommit.csv` | checks before commitment on the registered records | SQ3 |
| `pkg3_confirm.csv` | pre-specified confirmation of the checks on fresh documents | SQ3 |

SHA-256:

```
4955f19f6c2e97ff4fb85b014ade73782a938d15cbffd0ce6ea8db2c5e15f475  fig7_rows.json
c587d78999b2a84b9e7785b2ff21bc7b4210afb06c939197b272b3a7120ee5cb  exp6_numbers.tex
4bca6ce1346670fb4ae0898cf71419ad32d0791f0db5561503de6137e63b3ea3  rq1_numbers.tex
b9ac3eeefea0487ad64353f1141716d56a66799408021133eb16b5e9707b34d9  fig10_rows.json
382d83598469bdcabe6aef681299a755f7042d8d36cbf9415c44ef3f368ac575  pkg3_precommit.csv
ec92d263f6efc9cff4155937079f0c4e83ac20321320ade733afc77a9af9c841  pkg3_confirm.csv
```
