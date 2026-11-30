#!/usr/bin/env python3
"""(o) Checks before commitment on the registered RQ3 records (IST revision, exploratory).

Implements experiments/pkg3_precommit/PLAN.md (sha256 in PLAN.sha256), fixed before any computation.
C1: cross-model agreement (M1 record committed only if M2's record of the same document, version and condition is
    accepted with equal statement-field values). C2: cross-decoding agreement (M1 record committed only if M1's record
    under the other decoding condition is accepted with equal statement-field values). C1r, C2r: same on the whole
    record (equal commitments), for the designs that certify every field.
Unit: document, first pass (attempt 0) of run 0. No number is typed here: every value comes from the records.

Usage: python3 -I an_o_precommit.py --runs <dir with the six LLM bundles> --kit <rq3-freeze-approved/kit> --out <dir>
"""
import argparse, csv, hashlib, importlib, json, os, statistics, sys
from decimal import Decimal, ROUND_HALF_UP

ACCEPTED = {"OK_correct", "OK_carrier_error", "E4_statement_wrong"}
CONDS = ("constrained", "unconstrained")
DOMAINS = ("fhir_imm", "ukob_txn", "ob3")
VERSIONS = ("v1", "v2")
M1, M2 = "qwen3.5-9b-q8_0", "gemma-4-26b-a4b-it-ud-q4_k_m"
Z = 1.959964


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def wilson(k, n):
    if n == 0:
        return (None, None)
    p = k / n
    d = 1 + Z * Z / n
    c = (p + Z * Z / (2 * n)) / d
    h = Z * ((p * (1 - p) / n + Z * Z / (4 * n * n)) ** 0.5) / d
    return (max(0.0, c - h), min(1.0, c + h))


def q(x, nd):
    return str(Decimal(str(x)).quantize(Decimal(1).scaleb(-nd), rounding=ROUND_HALF_UP))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", required=True); ap.add_argument("--kit", required=True); ap.add_argument("--out", required=True)
    a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
    prov = [("script", sha(os.path.abspath(__file__)), os.path.basename(__file__))]

    # kit integrity
    sums = {}
    for ln in open(os.path.join(a.kit, "KIT_SHA256SUMS"), encoding="utf-8"):
        if ln.strip():
            h, p = ln.split(None, 1); sums[p.strip().lstrip("*")] = h
    used = ["j3rq3/__init__.py", "j3rq3/common.py", "j3rq3/pipeline.py", "j3rq3/domains/__init__.py",
            "j3rq3/domains/fhir_imm.py", "j3rq3/domains/ob3.py", "j3rq3/domains/ukob_txn.py"] + \
           [f"j3rq3/schemas/{d}_{v}.json" for d in DOMAINS for v in VERSIONS]
    for p in used:
        got = sha(os.path.join(a.kit, p))
        if sums.get(p) != got:
            sys.exit(f"STOP: kit file {p} does not match KIT_SHA256SUMS")
        prov.append(("kit", got, p))
    sys.path.insert(0, a.kit)
    pl = importlib.import_module("j3rq3.pipeline")
    dm = importlib.import_module("j3rq3.domains")
    cm = importlib.import_module("j3rq3.common")

    # bundles
    recs, lat = {}, {}
    bundles = sorted(d for d in os.listdir(a.runs) if "-reg-m" in d)
    if len(bundles) != 6:
        sys.exit(f"STOP: expected six LLM bundles, found {bundles}")
    http_err = 0
    for b in bundles:
        bd = os.path.join(a.runs, b); cj = os.path.join(bd, "calls.jsonl")
        want = None
        for ln in open(os.path.join(bd, "SHA256SUMS"), encoding="utf-8"):
            h, p = ln.split(None, 1)
            if p.strip().lstrip("*") == "calls.jsonl":
                want = h
        got = sha(cj)
        if want != got:
            sys.exit(f"STOP: {b}/calls.jsonl does not match its SHA256SUMS")
        prov.append(("input", got, f"{b}/calls.jsonl"))
        for ln in open(cj, encoding="utf-8"):
            if not ln.strip():
                continue
            r = json.loads(ln)
            if r["attempt"] != 0 or r["run"] != 0 or r["condition"] not in CONDS:
                continue
            if r.get("http_error"):
                http_err += 1
                continue
            k = (r["model_label"], r["condition"], r["domain"], r["version"], r["doc_id"])
            if k in recs:
                sys.exit(f"STOP: duplicate first-pass record {k}")
            recs[k] = r
            lat.setdefault((r["model_label"], r["condition"]), []).append(r["latency_s"])
    models = sorted({k[0] for k in recs})
    if models != sorted([M1, M2]):
        sys.exit(f"STOP: unexpected model labels {models}")

    # statement-field values and commitments, re-derived with the kit and checked against the registered commitment
    stmt, commit = {}, {}
    for k, r in recs.items():
        res = r["result"]
        if res["landing"] not in ACCEPTED:
            continue
        schema, _ = pl.schema_for(k[2], k[3])
        pi = pl.parse_output(r["raw"])
        rec, _ = pl.normalise(pi["obj"], schema)
        c = cm.sha256_hex(cm.jcs_bytes(rec))
        if c != res["commitment"]:
            sys.exit(f"STOP: re-derived commitment differs for {k}")
        sp = dm.statement_paths(schema)
        flat = pl.flatten(rec, schema)
        stmt[k] = tuple(sorted((p, type(v).__name__, json.dumps(v, sort_keys=True))
                               for p, v in flat.items() if pl.generic_path(p) in sp))
        commit[k] = c

    def evaluate(check, cond):
        rows = []
        for d in DOMAINS:
            for v in VERSIONS:
                docs = sorted({k[4] for k in recs if k[0] == M1 and k[1] == cond and k[2] == d and k[3] == v})
                if check.startswith("C1"):
                    m2docs = {k[4] for k in recs if k[0] == M2 and k[2] == d and k[3] == v}
                    docs = [x for x in docs if x in m2docs]
                n = len(docs)
                cw0 = cw1 = routed = lost = cwr0 = cwr1 = routed_r = lost_r = 0
                for x in docs:
                    k1 = (M1, cond, d, v, x)
                    other = (M2, cond, d, v, x) if check.startswith("C1") else \
                        (M1, CONDS[1 - CONDS.index(cond)], d, v, x)
                    land = recs[k1]["result"]["landing"]
                    if land not in ACCEPTED:
                        continue
                    ok_other = other in recs and recs[other]["result"]["landing"] in ACCEPTED
                    pass_s = ok_other and stmt[other] == stmt[k1]
                    pass_r = ok_other and commit[other] == commit[k1]
                    if land == "E4_statement_wrong":
                        cw0 += 1; cw1 += pass_s
                    if not pass_s:
                        routed += 1; lost += land != "E4_statement_wrong"
                    if land in ("E4_statement_wrong", "OK_carrier_error"):
                        cwr0 += 1; cwr1 += pass_r
                    if not pass_r:
                        routed_r += 1; lost_r += land == "OK_correct"
                rows.append(dict(check=check, condition=cond, domain=d, version=v, n=n, cw_before=cw0, cw_after=cw1,
                                 routed=routed, correct_lost=lost, cwr_before=cwr0, cwr_after=cwr1,
                                 routed_r=routed_r, correct_lost_r=lost_r))
        tot = {kk: sum(r[kk] for r in rows) for kk in rows[0] if kk not in ("check", "condition", "domain", "version")}
        rows.append(dict(check=check, condition=cond, domain="pooled", version="all", **tot))
        return rows

    allrows = []
    for check in ("C1", "C2"):
        for cond in CONDS:
            allrows += evaluate(check, cond)

    # cost: median latency of the extra extraction
    med = {f"{m}|{c}": statistics.median(lat[(m, c)]) for (m, c) in lat}

    # outputs
    csvp = os.path.join(a.out, "pkg3_precommit.csv")
    with open(csvp, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(allrows[0]) + ["cw_before_rate", "cw_after_rate", "cw_after_lo", "cw_after_hi",
                                                             "routed_rate", "correct_lost_rate", "cwr_before_rate",
                                                             "cwr_after_rate", "routed_r_rate"])
        w.writeheader()
        for r in allrows:
            n = r["n"]; lo, hi = wilson(r["cw_after"], n)
            w.writerow({**r, "cw_before_rate": q(r["cw_before"] / n, 4), "cw_after_rate": q(r["cw_after"] / n, 4),
                        "cw_after_lo": q(lo, 4), "cw_after_hi": q(hi, 4), "routed_rate": q(r["routed"] / n, 4),
                        "correct_lost_rate": q(r["correct_lost"] / n, 4), "cwr_before_rate": q(r["cwr_before"] / n, 4),
                        "cwr_after_rate": q(r["cwr_after"] / n, 4), "routed_r_rate": q(r["routed_r"] / n, 4)})

    def pooled(check, cond):
        return next(r for r in allrows if r["check"] == check and r["condition"] == cond and r["domain"] == "pooled")

    mac = ["% generated by an_o_precommit.py (exploratory, IST revision); do not edit"]
    L = {"C1": "XmodelCheck", "C2": "XdecodeCheck"}
    Cc = {"constrained": "Con", "unconstrained": "Unc"}
    for check in ("C1", "C2"):
        for cond in CONDS:
            r = pooled(check, cond); n = r["n"]; tag = L[check] + Cc[cond]
            lo, hi = wilson(r["cw_after"], n)
            vals = {"N": str(n), "CwBefore": q(100 * r["cw_before"] / n, 1), "CwAfter": q(100 * r["cw_after"] / n, 1),
                    "CwAfterLo": q(100 * lo, 1), "CwAfterHi": q(100 * hi, 1),
                    "Routed": q(100 * r["routed"] / n, 1), "Lost": q(100 * r["correct_lost"] / n, 1),
                    "CwRed": q(100 * (1 - r["cw_after"] / r["cw_before"]), 0) if r["cw_before"] else "--",
                    "CwrBefore": q(100 * r["cwr_before"] / n, 1), "CwrAfter": q(100 * r["cwr_after"] / n, 1),
                    "RoutedR": q(100 * r["routed_r"] / n, 1),
                    "CwrRed": q(100 * (1 - r["cwr_after"] / r["cwr_before"]), 0) if r["cwr_before"] else "--"}
            for kk, vv in vals.items():
                mac.append(f"\\newcommand{{\\pkgO{tag}{kk}}}{{{vv}}}")
    mac.append(f"\\newcommand{{\\pkgOLatMTwoCon}}{{{q(med[M2 + '|constrained'], 1)}}}")
    mac.append(f"\\newcommand{{\\pkgOLatMOneCon}}{{{q(med[M1 + '|constrained'], 1)}}}")
    mac.append(f"\\newcommand{{\\pkgOLatMOneUnc}}{{{q(med[M1 + '|unconstrained'], 1)}}}")
    mac.append(f"\\newcommand{{\\pkgOHttpErrors}}{{{http_err}}}")
    texp = os.path.join(a.out, "pkg3_precommit.tex")
    open(texp, "w", encoding="utf-8").write("\n".join(mac) + "\n")

    # table: pooled rows
    tl = ["% generated by an_o_precommit.py; do not edit",
          "\\begin{tabular}{@{}llrrrrrr@{}}", "\\toprule",
          "Check & Decoding & $n$ & Wrong statement, before & after & Routed & Correct routed & Wrong record, after \\\\",
          "\\midrule"]
    for check, lab in (("C1", "Second model agrees"), ("C2", "Other decoding agrees")):
        for cond in CONDS:
            r = pooled(check, cond); n = r["n"]
            tl.append(f"{lab} & {cond} & {n} & {q(100 * r['cw_before'] / n, 1)} & {q(100 * r['cw_after'] / n, 1)} & "
                      f"{q(100 * r['routed'] / n, 1)} & {q(100 * r['correct_lost'] / n, 1)} & "
                      f"{q(100 * r['cwr_after'] / n, 1)} \\\\")
    tl += ["\\bottomrule", "\\end{tabular}"]
    tabp = os.path.join(a.out, "tab-pkg3-precommit.tex")
    open(tabp, "w", encoding="utf-8").write("\n".join(tl) + "\n")

    for p in (csvp, texp, tabp):
        prov.append(("output", sha(p), os.path.basename(p)))
    open(os.path.join(a.out, "pkg3_precommit_provenance.txt"), "w", encoding="utf-8").write(
        "\n".join(f"{h}  {kind}  {p}" for kind, h, p in prov) + "\n")
    print("http_errors_excluded", http_err)
    for r in allrows:
        if r["domain"] == "pooled":
            print(r)


if __name__ == "__main__":
    main()
