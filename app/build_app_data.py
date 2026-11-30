#!/usr/bin/env python3
"""Build data.json for the EvoZK Explorer from the paper's generated outputs. Nothing is typed by hand.

Inputs (one folder): fig7_rows.json (replay rows of the frozen RQ2 generator), fig10_rows.json (certified-wrong cells of
the RQ3 generator), exp6_numbers.tex (frozen planner: break-even volumes, regenerations), rq1_numbers.tex (per-proof
medians and ratios), pkg3_precommit.csv and pkg3_confirm.csv (checks before commitment and their confirmation).
Usage: python3 -I build_app_data.py <input folder> <out data.json>
"""
import csv, json, re, sys
from pathlib import Path

IN, OUT = Path(sys.argv[1]), Path(sys.argv[2])
DES = ["A0_tight", "A0_pad_TR", "A0_pad_SS", "PX", "MR", "A1"]
HIST = {"open_badges": "Open Badges", "fhir": "HL7 FHIR Observation", "ukob": "UK Open Banking transaction",
        "epcis": "GS1 EPCIS ObjectEvent", "xbrl": "xBRL-JSON fact", "datacite": "DataCite Metadata"}
rows = json.load(open(IN / "fig7_rows.json"))
rel = []
for r in sorted(rows, key=lambda r: (list(HIST).index(r["history"]), int(r["k"]))):
    lst = lambda s: [] if s in ("-", "") else s.split(";")
    rel.append(dict(h=r["history"], k=int(r["k"]), frm=r["from"], to=r["to"], step=r["label_step"], role=r["role"],
                    ds=int(r["d_sigma"]), added=int(r["added"]), removed=int(r["removed"]), retyped=int(r["retyped"]),
                    s_from=int(r["sigma_from"]), s_to=int(r["sigma_to"]),
                    st_add=lst(r["stmt_added"]), st_rem=lst(r["stmt_removed"]), st_fmt=lst(r["stmt_format_changed"]),
                    st_code=lst(r["stmt_codelist_extended"]),
                    regen={d: r["regen_" + d] == "1" for d in DES}, px_strict=r["regen_PX_strict"] == "1"))
t6 = (IN / "exp6_numbers.tex").read_text(); t1 = (IN / "rq1_numbers.tex").read_text()
def e6(k):
    m = re.search(r"\\ExpSixDef\{" + re.escape(k) + r"\}\{((?:[^{}]|\{[^{}]*\})*)\}", t6); return m.group(1).replace("{,}", "")
def rq(k):
    return re.search(r"\\RqDef\{" + re.escape(k) + r"\}\{([^}]*)\}", t1).group(1).replace("\\,", "")
plan = {}
for h in ("open_badges", "ukob", "epcis", "fhir", "xbrl"):
    plan[h] = dict(R=int(e6(f"R:TRG:{h}:PX")), v0={b: int(e6(f"vstar:{b}:{h}:PX/MR32")) for b in ("groth16", "rapidsnark")},
                   schema_bound_beats_px=e6(f"vstar:groth16:{h}:A0-tight/PX") != "none")
dc = {b: (float(rq(f"cell:X:{b}:S_MR_h32_range1:median")) - float(rq(f"cell:X:{b}:S_PX_m4_range1:median"))) / 1000 for b in ("groth16", "rapidsnark")}
ratio = {b: float(rq(f"C:MR32/PX1:{b}:ratio")) for b in ("groth16", "rapidsnark", "plonk", "fflonk")}
agree = {b: float(e6(f"reg:{b}:TRG:all:agree")) for b in ("groth16", "rapidsnark", "plonk", "fflonk")}
f10 = json.load(open(IN / "fig10_rows.json"))
cw = [dict(model="primary" if k[0] == f10["m1"] else "secondary", cond=k[1], dom=k[2], ver=k[3], scope=k[4],
           k=v[0], n=v[1], p=v[2], lo=v[3], hi=v[4]) for k, v in f10["rows"]]
def pooled(name, **flt):
    r = [x for x in csv.DictReader(open(IN / name)) if x["domain"] == "pooled" and all(x[a] == b for a, b in flt.items())][0]
    return dict(n=int(r["n"]), before=int(r["cw_before"]), after=int(r["cw_after"]), routed=int(r["routed"]))
check = dict(registered=pooled("pkg3_precommit.csv", check="C1", condition="constrained"), confirmation=pooled("pkg3_confirm.csv"))
data = dict(histories=HIST, designs=DES, releases=rel, planner=dict(per_history=plan, dc_seconds=dc, ratio_mr_px=ratio, agree_pct=agree),
            adapter=dict(cells=cw, domains=f10["dname"], check=check))
OUT.write_text(json.dumps(data, separators=(",", ":")))
print("releases", len(rel), "planner", plan, "dc", dc, "check", check)
