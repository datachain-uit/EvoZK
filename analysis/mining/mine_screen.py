#!/usr/bin/env python3
"""Package 1 screen (PKG1_PROTOCOL.md): circuit commits and keyword candidates per repository."""
import csv, re, subprocess, sys
from pathlib import Path

REPOS = {
    "iden3_circuits": (["circuits/**/*.circom", "circuits/*.circom"], []),
    "anon-aadhaar_anon-aadhaar": (["packages/circuits/src/**/*.circom", "packages/circuits/src/*.circom",
                                   "packages/circuits/circuits/**/*.circom", "packages/circuits/circuits/*.circom"], []),
    "selfxyz_self": (["circuits/circuits/**/*.circom", "circuits/circuits/*.circom"], []),
    "zkpassport_circuits": (["src/noir/**/*.nr"], []),
    "rarimo_passport-zk-circuits": (["circuits/**/*.circom", "circuits/*.circom", "passportVerification/**/*.circom",
                                     "passportVerification/*.circom"], ["circomlib"]),
    "zkemail_zk-email-verify": (["circuits/**/*.circom", "circuits/*.circom", "packages/circuits/**/*.circom",
                                 "packages/circuits/*.circom"], []),
    "google_longfellow-zk": (["lib/circuits/mdoc/**", "lib/circuits/cbor_parser/**"], []),
}
KW = ["format", "layout", "offset", "position", "length", "padding", "encoding", "schema", "spec", "standard", "qr",
      "mrz", "dg1", "dg2", "data group", "lds", "td1", "td3", "id card", "mdoc", "cbor", "mso", "iso", "icao", "uidai",
      "v2", "header", "dkim", "selector", "template", "json-ld", "jsonld", "context", "credential", "merkl", "claim",
      "slot", "attribute", "namespace", "element", "date", "field", "version"]
KWRE = re.compile("|".join(re.escape(k) for k in KW), re.I)


def git(repo, *a):
    return subprocess.run(["git", "-C", repo, *a], capture_output=True, text=True, check=True).stdout


def is_test(p):
    return bool(re.search(r"(^|/)(test|tests|__tests__)(/|$)", p))


def main(root, out):
    rows = []
    for name, (pats, excl) in REPOS.items():
        repo = str(Path(root) / name)
        log = git(repo, "log", "--no-merges", "--format=%x1e%H%x1f%cs%x1f%s%x1f%b%x1f", "--name-only", "--",
                  *[f":(glob){p}" for p in pats])
        for chunk in log.split("\x1e")[1:]:
            parts = chunk.split("\x1f")
            h, date, subj, body = parts[0], parts[1], parts[2], parts[3]
            files = [f for f in parts[4].split("\n") if f.strip()]
            files = [f for f in files if not is_test(f) and not any(e in f for e in excl)]
            if not files:
                continue
            msg = subj + "\n" + body
            kws = sorted({m.group(0).lower() for m in KWRE.finditer(msg)})
            rows.append(dict(repo=name, sha=h, date=date, subject=subj.strip()[:200], n_files=len(files),
                             candidate=int(bool(kws)), keywords=";".join(kws)))
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    from collections import Counter
    c = Counter((r["repo"], r["candidate"]) for r in rows)
    for name in REPOS:
        print(name, "circuit_commits", c[(name, 0)] + c[(name, 1)], "candidates", c[(name, 1)])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
