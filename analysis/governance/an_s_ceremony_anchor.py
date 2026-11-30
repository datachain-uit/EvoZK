#!/usr/bin/env python3
"""EXPLORATORY analysis (s), 2026-11-30, not pre-specified: a published scale for the governance cost G of a regeneration.

Source of the scale: Table 4 of Wang, Cohney and Bonneau, "SoK: Trusted Setups for Powers-of-Tau Strings" (LNCS, 2026,
doi 10.1007/978-3-032-07024-1_12), which lists, per ceremony, the time each contributor spent and the number of
contributors. data/sok_table4_lines.txt holds the table's lines as `pdftotext -layout` prints them from the PDF in
raw_materials/papers/wang2025sok_trusted_setups.pdf; this script parses them, nothing is typed by hand.

Selection: circuit-specific ceremonies, that is rows with the Groth16 system and type MMORPG-2 (phase 2 only), the
ceremony that a new Groth16 circuit needs. Contributor time of a ceremony = time per contributor x contributors.

Break-even with one ceremony (model of an_g_breakeven_g.py, R_MR = 0): V*(G) = V*(0) + R_C * G / (c_MR - c_PX), where
R_C counts the regenerations of the statement-field design that change its circuit (a ceremony is needed only for a
new circuit; meaning-only regenerations keep the keys). R_C is read from the replay rows (a regeneration whose number
of statement fields changes) and checked against XplTrgPXC of rq2_trigger_split.tex. V*(0) and c_MR - c_PX are read
as in an_g_breakeven_g.py. G counts one contributor-hour as one hour of proving, so it prices contributor computing
alone and every V* is a lower bound. Rounding half-up: hours to integers, volumes to two significant figures.

Usage: python3 -I an_s_ceremony_anchor.py <ZK-J3 manuscript-ist/generated> <fig7_rows.json> <sok_table4_lines.txt> <sok pdf> <out dir>
"""
import hashlib, json, os, re, statistics, sys
from decimal import Decimal, ROUND_HALF_UP

GEN, ROWS, SOK, PDF, OUT = sys.argv[1:6]
UNIT = {"min": 60, "s": 1, "h": 3600, "horus": 3600}   # "horus" is a typo for hours in the source table (Hermez row)


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def sig2(x):
    x = Decimal(x)
    q = Decimal(1).scaleb(x.adjusted() - 1)
    return int((x / q).quantize(Decimal(1), rounding=ROUND_HALF_UP) * q)


def grp(n):
    return f"{n:,}".replace(",", "{,}")


def ceremonies():
    pat = re.compile(r"^(?P<proj>.+?\[\d+\])\s+(?P<ppot>\S+(?: POT)?)\s+(?P<upd>[✓✗])\s+(?P<sys>.+?\[\d+\])\s+"
                     r"(?P<data>\S+(?: ?[MG]B)?)\s+(?P<time>[\d.]+ ?(?:min|s|h|horus|days\*))\s+(?P<n>\d+)\s+"
                     r"(?P<curve>\S+)\s+(?P<type>\S+(?: \S+)?)\s+(?P<av>[✓✗]\*?)$")
    cont = re.compile(r"^\s+(?P<ppot>\S+)\s+(?P<upd>[✓✗])\s+(?P<data>\S+(?: ?[MG]B)?)\s+(?P<time>[\d.]+ ?(?:min|s|h))\s+"
                      r"(?P<n>\d+)\s+(?P<type>MMORPG-\d)\s+(?P<av>[✓✗]\*?)$")
    rows, prev = [], None
    for line in open(SOK, encoding="utf-8").read().splitlines():
        m = pat.match(line.strip())
        if m:
            prev = m.groupdict(); rows.append(prev); continue
        c = cont.match(line)
        if c and prev:
            d = c.groupdict(); d.update(proj=prev["proj"] + " phase 2", sys=prev["sys"], curve=prev["curve"]); rows.append(d)
    out = []
    for r in rows:
        if r["sys"].startswith("Groth16") and r["type"] == "MMORPG-2":
            v, u = re.match(r"([\d.]+) ?(\w+)", r["time"]).groups()
            sec = Decimal(v) * UNIT[u]
            out.append((r["proj"], sec, int(r["n"]), sec * int(r["n"])))
    return rows, out


def main():
    rows, cer = ceremonies()
    assert len(rows) >= 30 and len(cer) >= 20, (len(rows), len(cer))
    tot_h = {p: t / 3600 for p, _, _, t in cer}
    med_s = Decimal(statistics.median([t for *_, t in cer]))
    aa = [t for p, _, _, t in cer if p.startswith("Anon Aadhaar V2")]
    assert len(aa) == 1
    e6 = open(os.path.join(GEN, "exp6_numbers.tex"), encoding="utf-8").read()
    r1 = open(os.path.join(GEN, "rq1_numbers.tex"), encoding="utf-8").read()
    trg = open(os.path.join(GEN, "rq2_trigger_split.tex"), encoding="utf-8").read()
    V = {m.group(1): m.group(2) for m in re.finditer(r"\\ExpSixDef\{(vstar:[a-z0-9]+:[a-z_]+:PX/MR32)\}\{([^}]*)\}", e6)}
    C = {m.group(1): Decimal(m.group(2).replace("{,}", "").replace("\\,", "").replace(",", "")) for m in
         re.finditer(r"\\RqDef\{(cell:X:[a-z0-9]+:S_(?:MR_h32|PX_m4)_range1:median)\}\{([^}]*)\}", r1)}
    pxc_total = int(re.search(r"\\newcommand\{\\XplTrgPXC\}\{(\d+)\}", trg).group(1))
    R = json.load(open(ROWS, encoding="utf-8"))
    def nfields(s):
        return 0 if s in ("-", "") else len(s.split(";"))
    newc = {}
    for r in R:
        if r["role"] == "primary" and r["regen_PX"] == "1" and nfields(r["stmt_added"]) != nfields(r["stmt_removed"]):
            newc[r["history"]] = newc.get(r["history"], 0) + 1
    assert sum(newc.values()) == pxc_total, (newc, pxc_total)
    assert list(newc) == ["open_badges"] and newc["open_badges"] == 1, newc
    mac = [("XplCerN", str(len(cer))), ("XplCerMedianHours", str(int((med_s / 3600).quantize(Decimal(1), rounding=ROUND_HALF_UP)))),
           ("XplCerAnonAadhaarHours", str(int((aa[0] / 3600).quantize(Decimal(1), rounding=ROUND_HALF_UP))))]
    for be, key in (("groth16", "Groth"), ("rapidsnark", "Rapid")):
        dc = (C[f"cell:X:{be}:S_MR_h32_range1:median"] - C[f"cell:X:{be}:S_PX_m4_range1:median"]) / 1000
        v0 = Decimal(V[f"vstar:{be}:open_badges:PX/MR32"])
        for g, gk in ((med_s, "Median"), (aa[0], "AnonAadhaar")):
            mac.append((f"XplCer{key}{gk}", grp(sig2(v0 + newc["open_badges"] * g / dc))))
    os.makedirs(OUT, exist_ok=True)
    tex = os.path.join(OUT, "xpl_ceremony.tex")
    with open(tex, "w", newline="\n") as f:
        f.write("% generated by an_s_ceremony_anchor.py -- EXPLORATORY analysis (s), 2026-11-30, not pre-specified -- do not edit\n")
        for n, v in mac:
            f.write(f"\\newcommand{{\\{n}}}{{{v}}}\n")
    csvp = os.path.join(OUT, "xpl_ceremony_rows.csv")
    with open(csvp, "w", newline="\n") as f:
        f.write("ceremony,seconds_per_contributor,contributors,contributor_hours\n")
        for p, s, n, t in cer:
            f.write(f"{p.replace(',', ' ')},{s},{n},{(t / 3600).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)}\n")
    with open(os.path.join(OUT, "xpl_ceremony_provenance.txt"), "w", newline="\n") as f:
        f.write(f"{sha(os.path.abspath(__file__))}  script  an_s_ceremony_anchor.py\n")
        for role, p in (("input", PDF), ("input", SOK), ("input", ROWS), ("input", os.path.join(GEN, "exp6_numbers.tex")),
                        ("input", os.path.join(GEN, "rq1_numbers.tex")), ("input", os.path.join(GEN, "rq2_trigger_split.tex")),
                        ("output", tex), ("output", csvp)):
            f.write(f"{sha(p)}  {role}  {os.path.basename(p)}\n")
    print(open(tex).read())


if __name__ == "__main__":
    main()
