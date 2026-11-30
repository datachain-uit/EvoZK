# Deviations of the package-3 confirmation run (PKG3_CONFIRM_PROTOCOL.md, section 4)

## PKG3-D1, 2026-11-29 (OWNER decision, same as RQ3-D1 of the registered RQ3 run)
- First start (2026-11-29T14:23:48Z) STOPPED at the kit self-test check only: "expected 'Ran 35 tests' and OK".
- Cause: all 35 tests pass (the OWNER re-ran them by hand on Host A: "Ran 35 tests ... OK"), but with stdout block-buffered
  in the pipe, the tests' own "OK: N files in ..." lines are written after the unittest summary, so `tail -4` misses it.
  The registered RQ3 run met the same stop on 2026-11-01 (ops/NOTES.txt of rq3-registered-data-20261106: DEVIATION RQ3-D1)
  and restarted with PYTHONUNBUFFERED=1.
- No model was loaded and no document of seed 20261129 was touched. Nothing in the package changes.
- Decision: restart with `PYTHONUNBUFFERED=1 bash owner-tools/rq3_reg_auto.sh` (normal start; no queue state was written).

## Note N1, 2026-11-30 (no deviation)
- The return archive rq3-pkg3-return-20261129T220652Z.tgz holds ops/RQ3_REG_RESULT.txt in its RUNNING state, because the queue
  writes the archive before it rewrites the RESULT as DONE (same order as the registered RQ3 queue). The archived
  ops/queue_state.tsv shows all six entries DONE with POST OK in ops/rq3_reg_auto.log, both smokes PASS with 16/16 calls
  identical to the pilot, and the OWNER's console ended with "queue DONE; return archive ...".
- The analysis an_p_confirm.py (sha256 aab2dfa1…, in CONFIRM_SHA256SUMS) ran once on the archive on 2026-11-30.
