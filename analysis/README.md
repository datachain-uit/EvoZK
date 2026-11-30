# Analysis code

The scripts as they were run for the paper. They read the raw run records and cloned repositories, which are not in
this repository; the raw run records are available from the corresponding author on reasonable request. Their outputs
are the files in `data/`.

| Script | Input | Output in `data/` |
|---|---|---|
| `mining/mine_screen.py` | Clones of the seven repositories at the commits in `heads.txt` | `mining/screen.csv` |
| `mining/mine_code.py` | Clones and `screen.csv` | `mining/coding.csv`, `mining/summary.json` |
| `mining/an_r_second_coder.py` | `second_coding.xlsx`, `sample.json`, `coding.csv` | `mining/second_coding/agreement.json`, `disagreements.csv` |
| `rq3/an_o_precommit.py` | Registered extraction records of the LLM experiment | `rq3_llm/precommit/precommit.csv` |
| `rq3/an_p_confirm.py` | Run records of the confirmation | `rq3_llm/confirmation/confirmation.csv`, `RESULT.txt` |
| `governance/an_s_ceremony_anchor.py` | Table 4 of the SoK on trusted setups, the planner's outputs | `governance/ceremony_contributor_time.csv` |
