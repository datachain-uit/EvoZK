# EvoZK

EvoZK is a change impact analysis for zero-knowledge (ZK) verifiers on blockchain, whose circuit, keys and verifier
contract cannot be patched once deployed. Its impact analyser derives, from two versions of a data standard, which
verifier designs a release breaks and what each must regenerate. Its design planner prices that choice over a
standard's history and recommends a design for an expected proof volume.

This repository holds the code of EvoZK and the data behind the results of the paper:

> K. T. Vo and T.-A. Nguyen-Hoang. *EvoZK: Design-Aware Change Impact Analysis for Unpatchable Zero-Knowledge
> Verifiers under Evolving Data Standards.* Manuscript under review, 2026.

The paper answers three sub-questions. SQ1 asks whether version labels tell when a release breaks a verifier,
SQ2 which design keeps a verifier through releases at the lowest cost, and SQ3 what cost is left to the adapter that
turns documents into records. The data folders keep the names of the experiments that produced them.

## Contents

| Folder | What it holds | Paper |
|---|---|---|
| `circuits/` | Circom circuits of the five designs (A0-tight, A0-pad, PX, MR, A1) as measured | Section 3.2, SQ2 |
| `evozk/analyser/` | Impact analyser (Algorithm 1) | Section 3.3, SQ1 |
| `evozk/planner/` | Design planner and lifecycle model (Algorithm 2) | Section 3.4, SQ2 |
| `data/rq2_evolution/` | Path inventories of every standard version, statement policies, replay results | SQ1, Section 5.1 |
| `data/analyser_tests/` | Synthetic test suite of the analyser and its agreement on real releases | SQ1, Section 5.1 |
| `data/mining/` | Mining of seven deployed verifier projects: protocol, screened and coded commits, blind second coding | SQ1, Section 5.1 |
| `data/rq1_proving/` | Per-cell proving and setup times, contrasts and claim outcomes, circuit sizes | SQ2, Section 5.2 |
| `data/gas/` | Deployment and verification gas per design and backend | SQ2 |
| `data/governance/` | Contributor time of published circuit-specific setup ceremonies, the scale of a regeneration's cost | SQ2, Section 5.2 |
| `data/rq3_llm/` | Extraction outcomes of the deterministic and LLM adapters, checks before commitment and their pre-specified confirmation | SQ3, Section 5.3 |
| `analysis/` | Analysis code of the mining study, the checks before commitment and the ceremony scale, as run | Sections 4 and 5 |
| `app/` | EvoZK Explorer, a one-page application of the results, with its builders and inputs | SQ1 to SQ3 |

`circuits/README.md`, `data/README.md` and `analysis/README.md` describe the files in detail. The protocols of the mining study, the checks before
commitment and their confirmation are published with the SHA-256 hashes recorded before their data were collected.

## EvoZK Explorer

`app/index.html` is a one-page application of the results for the maintainer of a verifier. It runs in any browser,
offline, and reads every value from the paper's generated results (see `app/README.md`).

![The verifier's design, not the version label, decides what a release breaks](docs/screenshots/explorer-header.png)

**Release map (SQ1).** Every release of a standard is a station on the line of each design. A filled station means
that the release forces a new circuit, new keys and a new verifier for that design. A release whose version label
misjudges a design is marked, and selecting it shows what changed.

![Release map](docs/screenshots/explorer-releases.png)

**Design planner (SQ2).** Choose a standard, a prover, the proof volume and the governance cost of each regeneration,
such as the contributor time of a setup ceremony. The planner says which of the statement-field and merklized designs
is cheaper, where the break-even lies and how much proving time the choice saves.

![Design planner](docs/screenshots/explorer-planner.png)

**Adapter risk (SQ3).** How often an accepted proof would certify a wrong value when a language model turns documents
into records, and how many of these errors a second model's agreement removes before commitment.

![Adapter risk](docs/screenshots/explorer-adapter.png)

## Requirements

The circuits use [circomlib](https://github.com/iden3/circomlib) and were compiled with circom 2 at `--O2`.
The analyser and the planner are Python 3 packages; the lifecycle model also uses NumPy.

## License

Code (`circuits/`, `evozk/`, `analysis/`, `app/`): MIT, see `LICENSE`. The fonts in `app/fonts/` are under the SIL Open
Font License 1.1.
Data (`data/`): CC BY 4.0, see `LICENSE-DATA.md`.
