# Package 1: second coder on a random sample (PKG1_PROTOCOL.md, Reporting)

Fixed on 2026-11-30 before the sample was drawn.
- Population: the 433 candidates of generated/screen.csv (candidate = 1), sorted by (repo, sha).
- Sample: 20 % rounded up, n = 87, simple random sampling without replacement, Python random.Random(20261130).sample.
- Blind: the file for the second coder (the OWNER) shows repository, commit, date, subject and URL only, not the first
  coder's code, keywords or notes. The OWNER codes from the commit message and, where needed, the diff, with the codebook of
  PKG1_PROTOCOL.md, and records the fixed part for FMT.
- Measures: Cohen's kappa over the four codes; percentage agreement; agreement on FMT versus not FMT with its kappa; for the
  items both coders code FMT, agreement on the fixed part. Disagreements are listed, not resolved into the first coding:
  the reported counts stay those of the first coder, with the kappa reported beside them.
