# Package 3 confirmation: a second-model check before commitment, on fresh documents

Status: pre-specified on 2026-11-29 for the IST revision of J3 (EvoZK), before any model has seen the documents of
this protocol. Not part of the registered RQ3 protocol, which it does not change. Its sha256 is written into every
manifest of this package and into CONFIRM_SHA256SUMS. Approval to run: the OWNER (Khoa Tan Vo).

## 1. Origin and question

An exploratory analysis of the registered RQ3 records (`experiments/pkg3_precommit/PLAN.md`, fixed before computing,
script `an_o_precommit.py`) found that committing an M1 record only when M2 extracts the same statement-field values
from the same document removed almost every certified-wrong statement field: under constrained decoding, 110 of 2,200
paired extractions before the check and 1 after it, with 5.5 % of extractions routed to review. Because the check was
chosen and evaluated on the same records, this protocol tests it prospectively on documents that no model has seen.

Question: on fresh documents, does the second-model check keep the share of committed records with a wrong statement
field below one in a hundred, at a review load below one in ten?

## 2. Design (everything not listed here is as in the registered RQ3 protocol)

| Element | Value |
|---|---|
| Documents | generator of the frozen RQ3 kit (unchanged), new seed **20261129**, 150 documents per domain (ob3, fhir_imm, ukob_txn), difficulties 0/1/2 round-robin |
| Schema versions | v1 and v2; the same document is extracted under both |
| Models | M1 Qwen3.5-9B Q8_0 and M2 Gemma-4-26B-A4B-it UD-Q4_K_M, weights, engine build, server flags, prompt, scoring as registered |
| Condition | schema-constrained decoding only, no repair, one run (temperature 0, seed 1234) |
| Host | Host A, under the registered queue (host checks, host-stack check, 16-call smoke identical to the pilot, watch and post checks) |
| Extractions | 900 first-pass extractions per model (150 x 3 domains x 2 versions) |
| Compute | median latency x 1.2: M1 about 4.1 h, M2 about 4.8 h, about 9 h in all with server loads and smokes |

## 3. Unit, check and endpoints

- Unit: one first-pass extraction (document x schema version).
- Check C1: an M1 record is committed only if M2's record of the same document and version is accepted (landing
  OK_correct, OK_carrier_error or E4_statement_wrong) and has the same statement-field values (same statement paths,
  equal values and types), as derived by the kit's `parse_output`, `normalise`, `flatten` and `statement_paths`. The
  re-derived commitment must equal the recorded one for every accepted record, or the analysis stops.
- **Primary endpoint, hypothesis H-P1.** Residual certified-wrong rate r = (M1 extractions landing E4_statement_wrong
  that pass C1) / 900. H-P1 is supported if the upper limit of the two-sided 95 % Wilson interval of r is below 0.01
  (z = 1.959964). With n = 900 this holds for at most 3 such extractions (upper limits 0.425 %, 0.627 %, 0.807 %,
  0.975 % for 0 to 3). Planning: if the true rate were the exploratory 1/2200, P(at most 3) = 0.999; if it were
  0.5 %, 0.342; if 1 %, 0.021.
- **Secondary endpoint, hypothesis H-P2.** Review load q = (accepted M1 extractions that fail C1) / 900. H-P2 is
  supported if the upper limit of the two-sided 95 % Wilson interval of q is below 0.10.
- Descriptive, with Wilson intervals: the certified-wrong rate without the check (a replication of the SQ3 rate on
  fresh documents); correct records routed; the same measures per domain; the whole-record variant C1r (equal
  commitments) with its certified-wrong rate (E4 or OK_carrier_error); the share of documents with a residual
  certified-wrong extraction under either version; the median latency of the second extraction.
- No other endpoint, check or subgroup is added after the data. Exploratory additions, if any, are labelled as such.

## 4. Running, missing data and deviations

- The OWNER runs the queue (`OWNER_RUN_PKG3.md`) and returns the archive. Claude does not see any record before the
  archive is complete. The analysis (`analysis/an_p_confirm.py`, sha256 in CONFIRM_SHA256SUMS) runs once on it.
- HTTP or engine errors are never recorded and stop the queue, resumable (kit r2). A bundle that cannot be completed
  is reported as is: the endpoints are then computed on the extractions present for both models and flagged.
- Any deviation (host stack, smoke identity, a STOP that needs a decision) is written to `DEVIATIONS.md` with the
  OWNER's decision before the analysis runs.
- Rounding half-up. Both hypotheses are reported whatever the outcome.
