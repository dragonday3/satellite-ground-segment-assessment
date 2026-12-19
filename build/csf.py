#!/usr/bin/env python3
"""Write data/csf.yml from NIST's "CSF 1.1 to CSF 2.0 Core Transition Changes" workbook (S-08): the 108
CSF 1.1 subcategories in order, with their text and every CSF 2.0 subcategory that NIST maps them to.
Download the workbook from data_url of S-08 in data/sources.yml. It is not kept in this repository.

Usage:
    py -3.10 build/csf.py <workbook.xlsx>
"""
from __future__ import annotations

import hashlib
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
SUBCATEGORY = re.compile(r"^[A-Z]{2}\.[A-Z]{2}-\d+$")


def rows(path: Path, sheet: str) -> list[dict]:
    """The sheet's rows as dicts keyed by the header row."""
    with zipfile.ZipFile(path) as z:
        text = lambda el: "".join(t.text or "" for t in el.iter(NS + "t"))
        strings = [text(si) for si in ET.fromstring(z.read("xl/sharedStrings.xml")).iter(NS + "si")]
        out = []
        for row in ET.fromstring(z.read(sheet)).iter(NS + "row"):
            cells = {}
            for c in row.iter(NS + "c"):
                v = c.find(NS + "v")
                if v is not None:
                    cells[re.sub(r"\d", "", c.get("r"))] = strings[int(v.text)] if c.get("t") == "s" else v.text
            out.append(cells)
    head = out[0]
    return [{head[k]: " ".join(v.split()) for k, v in r.items() if k in head} for r in out[1:]]


def main() -> int:
    path = Path(sys.argv[1])
    subs: dict[str, dict] = {}
    for r in rows(path, "xl/worksheets/sheet2.xml"):
        sid = r.get("CSF 1.1 Identifier", "")
        if not SUBCATEGORY.match(sid):
            continue
        s = subs.setdefault(sid, {"id": sid, "sort": r["CSF 1.1 SORT-ID"], "text": r["CSF 1.1 Description"], "csf2": []})
        if r["CSF 2.0 Identifier"] not in s["csf2"]:
            s["csf2"].append(r["CSF 2.0 Identifier"])
    order = sorted(subs.values(), key=lambda s: s.pop("sort"))
    head = ("# Written by build/csf.py from the NIST workbook of S-08. Do not edit by hand.\n"
            "# The text is CSF 1.1 (S-05) as printed in that workbook. csf2 lists every CSF 2.0 element NIST maps it to.\n")
    data = {"source": "S-08", "sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "subcategories": order}
    (ROOT / "data" / "csf.yml").write_text(
        head + yaml.safe_dump(data, sort_keys=False, allow_unicode=True, width=1000), encoding="utf-8", newline="\n")
    print(f"{len(order)} subcategories written to data/csf.yml")
    return 0


if __name__ == "__main__":
    sys.exit(main())
