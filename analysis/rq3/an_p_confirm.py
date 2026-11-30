#!/usr/bin/env python3
"""(p) Pre-specified confirmation of the second-model check before commitment (PKG3_CONFIRM_PROTOCOL.md).

Reads the six bundles of the package-3 confirmation queue (pkg3-m1-*, pkg3-m2-*), checks every file of each bundle
against its SHA256SUMS, re-derives statement-field values with the frozen RQ3 kit, and evaluates H-P1 and H-P2.
No number is typed here: every value comes from the records. Runs once, on the returned archive.

Usage: python3 -I an_p_confirm.py --runs <dir with the six bundles> --kit <package kit dir> --protocol <protocol> --out <dir>
"""
import argparse, csv, hashlib, importlib, json, os, statistics, sys
from decimal import Decimal, ROUND_HALF_UP

ACCEPTED = {"OK_correct", "OK_carrier_error", "E4_statement_wrong"}
DOMAINS = ("fhir_imm", "ukob_txn", "ob3")
VERSIONS = ("v1", "v2")
M1, M2 = "qwen3.5-9b-q8_0", "gemma-4-26b-a4b-it-ud-q4_k_m"
COND = "constrained"
N_EXPECTED = 900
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
    p = k / n; d = 1 + Z * Z / n; c = (p + Z * Z / (2 * n)) / d
    h = Z * ((p * (1 - p) / n + Z * Z / (4 * n * n)) ** 0.5) / d
    return (max(0.0, c - h), min(1.0, c + h))


def q(x, nd):
    return str(Decimal(str(x)).quantize(Decimal(1).scaleb(-nd), rounding=ROUND_HALF_UP))


def main():
    ap = argparse.ArgumentParser()
    for k in ("runs", "kit", "protocol", "out"):
        ap.add_argument("--" + k, required=True)
    a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
    prov = [("script", sha(os.path.abspath(__file__)), os.path.basename(__file__)),
            ("protocol", sha(a.protocol), os.path.basename(a.protocol))]
    # kit integrity (whole KIT_SHA256SUMS)
    for ln in open(os.path.join(a.kit, "KIT_SHA256SUMS"), encoding="utf-8"):
        if not ln.strip():
            continue
        h, p = ln.split(None, 1); p = p.strip().lstrip("*")
        if sha(os.path.join(a.kit, p)) != h:
            sys.exit(f"STOP: kit file {p} differs from KIT_SHA256SUMS")
    prov.append(("kit", sha(os.path.join(a.kit, "KIT_SHA256SUMS")), "KIT_SHA256SUMS"))
    sys.path.insert(0, a.kit)
    pl = importlib.import_module("j3rq3.pipeline"); dm = importlib.import_module("j3rq3.domains")
    cm = importlib.import_module("j3rq3.common")

    bundles = sorted(d for d in os.listdir(a.runs) if "-pkg3-m" in d and os.path.isdir(os.path.join(a.runs, d)))
    if len(bundles) != 6:
        print(f"WARNING: expected six bundles, found {len(bundles)}: {bundles}")
    recs, lat, http_err = {}, {}, 0
    for b in bundles:
        bd = os.path.join(a.runs, b)
        for ln in open(os.path.join(bd, "SHA256SUMS"), encoding="utf-8"):
            if not ln.strip():
                continue
            h, p = ln.split(None, 1); p = p.strip().lstrip("*")
            if sha(os.path.join(bd, p)) != h:
                sys.exit(f"STOP: {b}/{p} differs from the bundle SHA256SUMS")
        prov.append(("input", sha(os.path.join(bd, "calls.jsonl")), f"{b}/calls.jsonl"))
        for ln in open(os.path.join(bd, "calls.jsonl"), encoding="utf-8"):
            if not ln.strip():
                continue
            r = json.loads(ln)
            if r["attempt"] != 0 or r["run"] != 0 or r["condition"] != COND:
                continue
            if r.get("http_error"):
                http_err += 1; continue
            k = (r["model_label"], r["domain"], r["version"], r["doc_id"])
            if k in recs:
                sys.exit(f"STOP: duplicate first-pass record {k}")
            recs[k] = r; lat.setdefault(r["model_label"], []).append(r["latency_s"])

    stmt, commit = {}, {}
    for k, r in recs.items():
        res = r["result"]
        if res["landing"] not in ACCEPTED:
            continue
        schema, _ = pl.schema_for(k[1], k[2])
        rec, _ = pl.normalise(pl.parse_output(r["raw"])["obj"], schema)
        c = cm.sha256_hex(cm.jcs_bytes(rec))
        if c != res["commitment"]:
            sys.exit(f"STOP: re-derived commitment differs for {k}")
        sp = dm.statement_paths(schema)
        stmt[k] = tuple(sorted((p, type(v).__name__, json.dumps(v, sort_keys=True))
                               for p, v in pl.flatten(rec, schema).items() if pl.generic_path(p) in sp))
        commit[k] = c

    rows, docs_resid = [], set()
    for d in DOMAINS:
        for v in VERSIONS:
            keys = sorted(k for k in recs if k[0] == M1 and k[1] == d and k[2] == v and (M2, d, v, k[3]) in recs)
            n = len(keys); cw0 = cw1 = routed = lost = cwr0 = cwr1 = routed_r = 0
            for k1 in keys:
                k2 = (M2,) + k1[1:]
                land = recs[k1]["result"]["landing"]
                if land not in ACCEPTED:
                    continue
                ok2 = recs[k2]["result"]["landing"] in ACCEPTED
                ps = ok2 and stmt[k2] == stmt[k1]; pr = ok2 and commit[k2] == commit[k1]
                if land == "E4_statement_wrong":
                    cw0 += 1
                    if ps:
                        cw1 += 1; docs_resid.add((d, k1[3]))
                if not ps:
                    routed += 1; lost += land != "E4_statement_wrong"
                if land in ("E4_statement_wrong", "OK_carrier_error"):
                    cwr0 += 1; cwr1 += pr
                if not pr:
                    routed_r += 1
            rows.append(dict(domain=d, version=v, n=n, cw_before=cw0, cw_after=cw1, routed=routed, correct_lost=lost,
                             cwr_before=cwr0, cwr_after=cwr1, routed_r=routed_r))
    tot = {kk: sum(r[kk] for r in rows) for kk in rows[0] if kk not in ("domain", "version")}
    rows.append(dict(domain="pooled", version="all", **tot))
    P = rows[-1]; n = P["n"]
    lo1, hi1 = wilson(P["cw_after"], n); lo2, hi2 = wilson(P["routed"], n); lo0, hi0 = wilson(P["cw_before"], n)
    hp1 = hi1 is not None and hi1 < 0.01; hp2 = hi2 is not None and hi2 < 0.10
    ndocs = len({(k[1], k[3]) for k in recs if k[0] == M1})

    with open(os.path.join(a.out, "pkg3_confirm.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); [w.writerow(r) for r in rows]
    mac = ["% generated by an_p_confirm.py (pre-specified confirmation, PKG3_CONFIRM_PROTOCOL.md); do not edit"]
    vals = {"N": n, "NExpected": N_EXPECTED, "CwBefore": q(100 * P["cw_before"] / n, 1), "CwBeforeLo": q(100 * lo0, 1),
            "CwBeforeHi": q(100 * hi0, 1), "CwAfterCount": P["cw_after"], "CwAfter": q(100 * P["cw_after"] / n, 2),
            "CwAfterHi": q(100 * hi1, 2), "Routed": q(100 * P["routed"] / n, 1), "RoutedHi": q(100 * hi2, 1),
            "Lost": q(100 * P["correct_lost"] / n, 1), "CwrBefore": q(100 * P["cwr_before"] / n, 1),
            "CwrAfter": q(100 * P["cwr_after"] / n, 1), "RoutedR": q(100 * P["routed_r"] / n, 1),
            "HPOne": "supported" if hp1 else "not supported", "HPTwo": "supported" if hp2 else "not supported",
            "DocsResidual": len(docs_resid), "Docs": ndocs, "HttpErrors": http_err,
            "LatMTwo": q(statistics.median(lat[M2]), 1) if M2 in lat else "--"}
    for kk, vv in vals.items():
        mac.append(f"\\newcommand{{\\pkgP{kk}}}{{{vv}}}")
    open(os.path.join(a.out, "pkg3_confirm.tex"), "w", encoding="utf-8").write("\n".join(mac) + "\n")
    res = [f"H-P1 (residual certified-wrong upper 95 % Wilson < 1 %): {vals['HPOne']} "
           f"({P['cw_after']}/{n}, upper {q(100 * hi1, 3)} %)",
           f"H-P2 (review load upper 95 % Wilson < 10 %): {vals['HPTwo']} ({P['routed']}/{n}, upper {q(100 * hi2, 2)} %)",
           f"extractions {n} of {N_EXPECTED} expected; http errors excluded {http_err}"]
    open(os.path.join(a.out, "PKG3_CONFIRM_RESULT.txt"), "w", encoding="utf-8").write("\n".join(res) + "\n")
    for p in ("pkg3_confirm.csv", "pkg3_confirm.tex", "PKG3_CONFIRM_RESULT.txt"):
        prov.append(("output", sha(os.path.join(a.out, p)), p))
    open(os.path.join(a.out, "pkg3_confirm_provenance.txt"), "w", encoding="utf-8").write(
        "\n".join(f"{h}  {kind}  {p}" for kind, h, p in prov) + "\n")
    print("\n".join(res))


if __name__ == "__main__":
    main()
