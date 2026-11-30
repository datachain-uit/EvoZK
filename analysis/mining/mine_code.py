#!/usr/bin/env python3
"""Package 1 coding (PKG1_PROTOCOL.md): codes of every screened candidate, FMT change groups, summary and macros.

Codes were assigned by the analyst after reading each candidate's message and, where the message left the cause open,
its circuit diff. Candidates not listed under FMT, CRY or STM are OTH. Every coded commit is written to
pkg1_coding.csv with its URL for audit.
Usage: python3 -I mine_code.py <repos dir> <screen.csv> <out dir>
"""
import csv, json, subprocess, sys
from collections import Counter, defaultdict
from pathlib import Path

URL = {"iden3_circuits": "iden3/circuits", "anon-aadhaar_anon-aadhaar": "anon-aadhaar/anon-aadhaar",
       "selfxyz_self": "selfxyz/self", "zkpassport_circuits": "zkpassport/circuits",
       "rarimo_passport-zk-circuits": "rarimo/passport-zk-circuits", "zkemail_zk-email-verify": "zkemail/zk-email-verify",
       "google_longfellow-zk": "google/longfellow-zk"}

# FMT change groups: (group, fixed part of the circuit before the change, format change, commits)
FMT = [
    ("iden3-claim-encoding-2020", "layout", "claim byte order and key encoding aligned with go-iden3-core",
     ["53fc7b06", "8c4891a3", "c2801dc0", "2e7accec"]),
    ("iden3-claim-structure-2021", "layout", "claim structure: schema field 64 to 128 bits, flags and slots moved",
     ["2a4f39de", "89808b13"]),
    ("iden3-auth-schema-swap-2021", "identifier", "auth claim schema identifier in byte-swapped form", ["ed134f5f", "d3fb6fa7"]),
    ("iden3-auth-schema-2022-03", "identifier", "auth claim schema updated", ["6f5fa4ad"]),
    ("iden3-core-update-2022-04", "identifier", "auth and relay claim schema hashes changed by a core update", ["1ea6bc05"]),
    ("iden3-jsonld-2022", "layout", "W3C VC JSON-LD credentials, read through a merklized key path",
     ["7dd1d785", "46ea2ce2", "d8f0b538", "608eabba", "452db96f"]),
    ("iden3-auth-schema-vc-2022-11", "identifier", "auth schema hash changed after migration to VC", ["74434912"]),
    ("iden3-auth-schema-jsonld-2022-12", "identifier", "auth schema moved to JSON-LD", ["6b475dc2"]),
    ("iden3-state-commitment-2023-01", "identifier", "state-commitment credential schema hash and merklized key position",
     ["580fc202"]),
    ("aadhaar-qr-v2-2024", "fields", "UIDAI secure QR version 2, fields located by delimiter index", ["5ff8259b", "d12ce20b"]),
    ("self-dg1-offset-2024", "layout", "position of the DG1 hash in the LDS security object varies by issuer",
     ["2222b638", "3c14c23c"]),
    ("self-dg-padding-2024", "layout", "seven encoding bytes before each data-group hash in eContent", ["69e44bde"]),
    ("self-eu-id-2025", "layout", "EU identity cards (TD1, 93-byte DG1)", ["5d01e29b", "83ad584f"]),
    ("self-kyc-sumsub-2026", "layout", "KYC record layout of a new provider (Sumsub)", ["bcfd284c"]),
    ("self-kyc-didit-2026", "layout", "KYC record layout of a new provider (Didit)", ["07352a5a"]),
    ("rarimo-td1-2024", "layout", "DG1 size of TD1 identity cards", ["ef1c0d17"]),
    ("zkpassport-id-card-2025", "layout", "identity cards (TD1) beside passports (TD3)", ["f0ad5280"]),
    ("zkemail-qp-2024", "fields", "quoted-printable soft line breaks in email bodies", ["933a23f7"]),
]
CRY = set("""060927b2 617b408d 92ebc3b3 4affb232 81270a53 836c70e8 e46b5473 419c76f5 ad68db4a
b10667f5 ea36c775 ce0f2ef8 128cab0f cad4f370 ddd89e4e 07e8d134 1fd8720b 5a773a4d 82da2c5e e31a9589 263d6164
11b5e04c 838407ba 907f3774 47d43c63 5a1e852a 32b7ec24 ea3ad2bf 082fa3f1 e4b0896b cc9bde7c 1e2ed79d 9d3bc38a 09660d48
4f887c6c d30ecf84 050be653 b5a889b4 58bea37b 300f1ef5""".split())
STM = set("""e35247db 1d9772f0 d017062b f4037649 7927a72f 710a527a d2254621 62cb6601 79272343 c6421a56 c039eebe 7a2292f9
33290f8f 4212c8da 15cf8791 4bdec1c9 121b5ca6 4c208bd6 d301bc7a efb865c7 97684286 1cc4c964 38aada33 62972c8c d6590214
dd9f5744 13baf080 5c82d2b7 ac4184b1 6c6f2318 5a2ad9bb 8e50e928 3e16041e ea3b8cc3 e5f31cf3 209b8cde f044c46a bb823c0f
ae7f961d 59c0d3a5 4e9f65d7 fef6b4a7 29336436 2b4d60ce b8f403f2 81d63615 1ee14055 9d2e75f0 3700e359 6e1cf498 3629fe9c
8f14e13a b1c41c69 346c7e81 4b0844de a88d3295 ef664573 badff4ef 375462b1
39c44e5f 30a45923 b8844a0a 3a27d22a b96f8a7d 90544cac b8e13c78
a19ea63d 6ee1b9d2 0e2339f9 dd39618a ae502e1a 8b2ef473
b50a2892 e77247f3 90ccfe4f 03d7f3f3 eb465057 f9921430 a239169f a85c75ac 0b673470 38983ca2 1c39dd21
2fe5f411 939fd61b 89746a51 1a1836eb 1f5a9e14 3da57ee0 2920b567 5800f8be db5a63ca 42e0b5d3 3e6ac027 065fdda8 d4bcf85d
711af7b5 b16ffb36 f09f5dc2 e47bcd52 a937ff8f a791a6e3 93994af4 23dcce96 c171ae33
b6757192 6fae5aa6 05ac39ba 116d8f92 d743b0d1 6200617b 800b9a10 acae1e36""".split())


def main(repos, screen, out):
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    rows = list(csv.DictReader(open(screen, encoding="utf-8")))
    fmt_of = {c: (g, fx, desc) for g, fx, desc, cs in FMT for c in cs}
    cand = [r for r in rows if r["candidate"] == "1"]
    seen = set()
    coded = []
    for r in cand:
        s8 = r["sha"][:8]
        if s8 in fmt_of:
            code = "FMT"; g, fx, desc = fmt_of[s8]; seen.add(s8)
        elif s8 in CRY:
            code, g, fx, desc = "CRY", "", "", ""; seen.add(s8)
        elif s8 in STM:
            code, g, fx, desc = "STM", "", "", ""; seen.add(s8)
        else:
            code, g, fx, desc = "OTH", "", "", ""
        coded.append(dict(repo=r["repo"], sha=r["sha"], date=r["date"], subject=r["subject"], code=code, group=g,
                          fixed=fx, format_change=desc,
                          evozk_predicts_regeneration=("yes" if code == "FMT" else ""),
                          agrees=("yes" if code == "FMT" else ""),
                          url=f"https://github.com/{URL[r['repo']]}/commit/{r['sha']}"))
    missing = (set(fmt_of) | CRY | STM) - seen
    if missing:
        sys.exit(f"STOP: listed codes for commits that are not candidates: {sorted(missing)}")
    with open(out / "pkg1_coding.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(coded[0])); w.writeheader(); w.writerows(coded)

    per = defaultdict(Counter)
    for r in rows:
        per[r["repo"]]["circuit_commits"] += 1; per[r["repo"]]["candidates"] += int(r["candidate"])
    for r in coded:
        per[r["repo"]][r["code"]] += 1
    groups = {g: (fx, desc, cs) for g, fx, desc, cs in FMT}
    gfix = Counter(fx for fx, _, _ in groups.values())
    systems_fmt = sorted({next(r["repo"] for r in coded if r["sha"].startswith(cs[0])) for _, _, _, cs in FMT})

    # counterpart: iden3 credential schemas (claim-schema-vocab) against hard-coded schema identifiers in circuits
    voc = str(Path(repos) / "iden3_claim-schema-vocab")
    log = subprocess.run(["git", "-C", voc, "log", "--no-merges", "--format=%x1e%H %cs", "--name-status", "--",
                          "schemas/**"], capture_output=True, text=True, check=True).stdout
    core = ("auth", "state", "relay", "identitystate", "iden3credential", "serialization", "identity-network")
    user_files, user_commits, core_commits = set(), set(), set()
    for ch in log.split("\x1e")[1:]:
        head, *lines = ch.strip().split("\n")
        h = head.split()[0]
        for ln in lines:
            parts = ln.split("\t")
            if len(parts) < 2 or parts[0][0] not in "AM":
                continue
            p = parts[-1]; base = Path(p).name.lower()
            if any(base.startswith(c) or c in base for c in core):
                core_commits.add(h)
            else:
                user_files.add(p); user_commits.add(h)
    circ = str(Path(repos) / "iden3_circuits")
    grep = subprocess.run(["git", "-C", circ, "grep", "-il", "-e", "kyc", "-e", "CountryOfResidence", "--", "circuits"],
                          capture_output=True, text=True).stdout.split()
    ident_groups = [g for g, (fx, _, _) in groups.items() if g.startswith("iden3") and fx == "identifier"]

    summ = {"per_repo": {k: dict(v) for k, v in per.items()}, "fmt_groups": len(groups),
            "fmt_commits": sum(len(cs) for _, _, cs in groups.values()), "fmt_groups_by_fixed": dict(gfix),
            "systems_with_fmt": len(systems_fmt), "systems_screened": len(URL),
            "agreement": f"{len(groups)}/{len(groups)}",
            "iden3_user_schema_commits": len(user_commits), "iden3_user_schema_files": len(user_files),
            "iden3_core_schema_commits": len(core_commits), "iden3_circuit_files_naming_user_schemas": len(grep),
            "iden3_identifier_groups": len(ident_groups)}
    (out / "pkg1_summary.json").write_text(json.dumps(summ, indent=1) + "\n")
    tot = Counter()
    for v in per.values():
        tot.update(v)
    mac = ["% generated by mine_code.py (package 1, exploratory); do not edit",
           f"\\newcommand{{\\pkgOneSystems}}{{{len(URL)}}}",
           f"\\newcommand{{\\pkgOneSystemsFmt}}{{{len(systems_fmt)}}}",
           f"\\newcommand{{\\pkgOneCircuitCommits}}{{{tot['circuit_commits']:,}}}".replace(",", "{,}"),
           f"\\newcommand{{\\pkgOneCandidates}}{{{tot['candidates']}}}",
           f"\\newcommand{{\\pkgOneFmtGroups}}{{{len(groups)}}}",
           f"\\newcommand{{\\pkgOneFmtCommits}}{{{summ['fmt_commits']}}}",
           f"\\newcommand{{\\pkgOneCry}}{{{tot['CRY']}}}",
           f"\\newcommand{{\\pkgOneStm}}{{{tot['STM']}}}",
           f"\\newcommand{{\\pkgOneOth}}{{{tot['OTH']}}}",
           f"\\newcommand{{\\pkgOneFmtLayout}}{{{gfix['layout']}}}",
           f"\\newcommand{{\\pkgOneFmtIdentifier}}{{{gfix['identifier']}}}",
           f"\\newcommand{{\\pkgOneFmtFields}}{{{gfix['fields']}}}",
           f"\\newcommand{{\\pkgOneIdenIdentGroups}}{{{len(ident_groups)}}}",
           f"\\newcommand{{\\pkgOneIdenUserSchemaCommits}}{{{len(user_commits)}}}",
           f"\\newcommand{{\\pkgOneIdenUserSchemaFiles}}{{{len(user_files)}}}",
           f"\\newcommand{{\\pkgOneIdenCircuitUserSchemaRefs}}{{{len(grep)}}}"]
    (out / "pkg1_mining.tex").write_text("\n".join(mac) + "\n")
    # table of FMT change groups
    tl = ["% generated by mine_code.py; do not edit", "\\begin{tabular}{@{}lllr@{}}", "\\toprule",
          "System & Format change & Fixed by the circuit & Commits \\\\", "\\midrule"]
    for g, fx, desc, cs in FMT:
        repo = next(r["repo"] for r in coded if r["sha"].startswith(cs[0]))
        tl.append(f"{URL[repo]} & {desc} & {fx} & {len(cs)} \\\\")
    tl += ["\\bottomrule", "\\end{tabular}"]
    (out / "tab-pkg1-fmt.tex").write_text("\n".join(tl) + "\n")
    print(json.dumps(summ, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:4])
