# Package 1 (IST revision): do data-format changes break deployed zero-knowledge verifiers, as EvoZK predicts?

Status: fixed on 2026-11-29 before any commit message or diff of the repositories below was read. Exploratory,
observational. The sha256 of this file is recorded in PKG1_PROTOCOL.sha256 beside it.

## Question
In open-source zero-knowledge verifiers deployed on records of externally defined formats, (a) do changes of the
record format force changes of the circuit, and (b) does EvoZK's rule, a release regenerates a design when it changes
what the circuit fixes or what a statement field means, predict which format changes do so?

## Systems screened (all candidates the analyst knew of on 2026-11-29; none is dropped after reading data)
| Repository (GitHub) | Record format | Circuit paths (fixed now) |
|---|---|---|
| iden3/circuits | W3C Verifiable Credentials, JSON-LD merklization (Privado ID) | circuits/**/*.circom |
| iden3/claim-schema-vocab | credential schemas used with iden3 | schemas/** (schema history only, no circuits) |
| anon-aadhaar/anon-aadhaar | UIDAI Aadhaar secure QR | packages/circuits/src/**/*.circom, packages/circuits/circuits/**/*.circom |
| selfxyz/self | ICAO 9303 machine-readable travel documents | circuits/circuits/**/*.circom |
| zkpassport/circuits | ICAO 9303 | src/noir/**/*.nr |
| rarimo/passport-zk-circuits | ICAO 9303 | circuits/**/*.circom and passportVerification/**/*.circom, excluding vendored circomlib |
| zkemail/zk-email-verify | RFC 5322 email with DKIM (RFC 6376) | circuits/**/*.circom, packages/circuits/**/*.circom |
| google/longfellow-zk | ISO/IEC 18013-5 mdoc | lib/circuits/mdoc/**, lib/circuits/cbor_parser/** |
Test directories are excluded everywhere. Inclusion: public history of the circuits and statements over fields of a
record whose format is defined outside the project.

## Data and screen
- Full history of the default branch, cloned on 2026-11-29; the HEAD of each clone is recorded.
- Circuit commits: non-merge commits that change at least one file under the circuit paths.
- Screen: a circuit commit is a candidate if its subject or body matches, case-insensitively, any of: format, layout,
  offset, position, length, padding, encoding, schema, spec, standard, qr, mrz, dg1, dg2, data group, lds, td1, td3,
  id card, mdoc, cbor, mso, iso, icao, uidai, v2, header, dkim, selector, template, json-ld, jsonld, context,
  credential, merkl, claim, slot, attribute, namespace, element, date, field, version.
- Every candidate is coded by reading its message and diff. Circuit commits that are not candidates are counted, not
  coded.

## Codebook (one primary code per candidate)
- FMT: the circuit changes because the input record's format differs: a new version or variant of the format (a new
  QR version, a new document type, a new element encoding), or a change of field positions, lengths, delimiters or
  encodings in records as issued.
- CRY: a new or changed cryptographic envelope of the issuer (signature or hash algorithm, key size, certificate chain).
  Outside EvoZK's record model; reported separately.
- STM: a change of what is proved about the record: a new predicate, disclosed attribute or query operator.
- OTH: anything else (refactoring, optimisation, a fix not tied to a format, tooling, tests, documentation).
For every FMT event the coder records, from the circuit code before the change: what the circuit fixed
(layout: positions or lengths of the whole record or a section; fields: named fields located by tag or delimiter;
keypath: a Merkle path to a key), whether the format change touched that fixed part, and so EvoZK's prediction
(regenerate or not). All FMT events changed the circuit by construction of the sample, so agreement means that the
change touched what the circuit fixed.

## Counterpart for the merklized design
For iden3, the number of credential schemas added or changed in iden3/claim-schema-vocab is compared with the FMT
events of iden3/circuits over the same period. EvoZK predicts that schema changes leave a key-path circuit unchanged.

## Reporting
Per repository: circuit commits, candidates, codes; for FMT events, the class of what the circuit fixed and the
agreement of EvoZK's prediction. Every coded commit is listed with its hash and URL so that a reader can audit the
coding. Single coder (the analyst); the OWNER may recode a random sample of 20 %, reported if done. Limitations:
commit messages and diffs as evidence, keyword screen may miss events, open-source systems only.
