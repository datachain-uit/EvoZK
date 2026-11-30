#!/usr/bin/env python3
"""Assemble index.html from page.html, data.json and the four font files (Space Grotesk and Inter, SIL OFL, from Fontsource)."""
import base64, sys
from pathlib import Path
H = Path(__file__).resolve().parent
p = (H / "page.html").read_text(encoding="utf-8")
f = lambda n: base64.b64encode((H / "fonts" / n).read_bytes()).decode()
for key, n in (("__SG500__", "space-grotesk-latin-500-normal.woff2"), ("__SG700__", "space-grotesk-latin-700-normal.woff2"),
               ("__IN400__", "inter-latin-400-normal.woff2"), ("__IN600__", "inter-latin-600-normal.woff2")):
    assert p.count(key) == 1, key; p = p.replace(key, f(n))
assert p.count("__DATA__") == 1
p = p.replace("__DATA__", (H / "data.json").read_text(encoding="utf-8"))
(H / "index.html").write_text(p, encoding="utf-8"); print("index.html", len(p))
