# Package 3 (IST revision): checks before commitment on the registered RQ3 records

Status: analysis plan fixed on 2026-11-29 before any computation of the quantities below. Exploratory, not part of the
registered RQ3 protocol. The data were collected on 2026-11-01 to 2026-11-05 under that protocol and are read only.
Nothing in this plan has been computed before this file was hashed (sha256 recorded in PLAN.sha256 beside it).

## Question
Which check before commitment lowers the share of documents whose committed record carries a wrong statement field
(the certified-wrong rate of SQ3), and at what cost in documents routed to review and correct records lost?

## Data
- Registered bundles in ZK-J3 `project/rq3-registered-data-20261106/runs/`: M1 (qwen3.5-9b-q8_0, primary) for ob3,
  fhir_imm, ukob_txn and M2 (gemma-4-26b-a4b-it UD-Q4_K_M, secondary) for the same domains. Files are sha256-checked
  against each bundle's SHA256SUMS before use.
- Unit: a document, first pass (attempt 0) of run 0, as in the registered confirmatory analysis.
- Landing, statement_ok and commitment are taken from each record's registered `result`. Statement-field values are
  obtained by re-running the kit's own `parse_output` and `normalise` (kit `rq3-freeze-approved/kit/j3rq3`, sha256-
  checked against KIT_SHA256SUMS) on the record's `raw` text, then `flatten` and the kit's `statement_paths`. The
  re-run must reproduce the registered commitment of every accepted record, or the analysis stops.

## Checks (declared now, no others are added after seeing results)
- C1, cross-model agreement: an M1 record is committed only if M2's first-pass record of the same document, schema
  version and decoding condition is accepted (landing OK_correct, OK_carrier_error or E4_statement_wrong) and its
  statement-field values equal M1's (same set of statement paths, equal values and types). Paired subset: documents
  that both models extracted (M2 n = 400, 400, 300 per version for fhir_imm, ukob_txn, ob3).
- C2, cross-decoding agreement: an M1 record under one decoding condition is committed only if M1's record of the same
  document and version under the other condition is accepted and has equal statement-field values. All M1 documents.
- C1r and C2r: the same checks on the whole record (equal commitments), for the designs that certify every field.

## Measures, per (domain, version) cell and pooled over the six cells, for each condition and check
- n; certified-wrong before = E4 count / n; after = E4 records that pass the check / n.
- Routed = accepted records that fail the check / n (the review load); correct lost = statement-correct accepted
  records that fail the check / n.
- Whole-record variants: certified-wrong = E4 or OK_carrier_error, check on commitments.
- Relative reduction of the certified-wrong count. Wilson 95 % intervals (z = 1.959964). No hypothesis test and no
  decision rule: every number is exploratory and reported as such.
- Cost of the check: median latency of the extra extraction per document (M2 call for C1, M1 call under the other
  condition for C2), from the records.

## Reporting
All cells are reported, whatever the outcome. Rounding half-up. Outputs: generated/pkg3_precommit.tex (macros),
tab-pkg3-precommit.tex, pkg3_precommit.csv and a provenance file with the sha256 of the script, every input and output.
