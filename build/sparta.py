#!/usr/bin/env python3
"""Look up every SPARTA technique ID used in data/threats.yml in the official STIX dataset and write data/sparta.yml.

The dataset (about 4.8 MB) is not committed. Its URL is in data/sparta.yml.

Usage:
    py -3.10 build/sparta.py path/to/sparta_data_v4.0.1.json
"""
import hashlib
import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
VERSION = "v4.0.1"
HEADER = """\
# SPARTA technique IDs, titles and tactics used in data/threats.yml. Written by build/sparta.py from the official
# dataset. Do not edit by hand. Only the entries used here are copied, without their descriptions.
#
# This file is a partial copy of SPARTA and stays under The Aerospace Corporation's licence, not CC BY 4.0.
# The terms ask for Aerospace's copyright designation. Neither the terms page nor the dataset gives a separate
# copyright line, so the attribution and the licence text are reproduced as they stand on the terms page.
"""
LICENCE = ("The Aerospace Corporation hereby grants you a non-exclusive, royalty-free license to use SPARTA for research, "
           "development, and commercial purposes. Any copy you make for such purposes is authorized provided that you "
           "reproduce Aerospace's copyright designation and this license in any such copy.")
ATTRIBUTION = ("The Aerospace Corporation. This work is reproduced and distributed with the permission of "
               "The Aerospace Corporation.")


def main(path: str) -> None:
    raw = Path(path).read_bytes()
    objects = json.loads(raw)["objects"]
    version = next(x["x_sparta_version"] for x in objects if x["type"] == "x-sparta-collection")
    if version != VERSION:
        sys.exit(f"expected {VERSION}, found {version}")
    known = {x["x_mitre_id"]: x for x in objects if x["type"] == "attack-pattern"}
    threats = yaml.safe_load((ROOT / "data" / "threats.yml").read_text(encoding="utf-8"))["threats"]
    used = sorted({i for t in threats for i in t["sparta"]})
    bad = [i for i in used if i not in known or "DEPRECATED" in known[i]["name"]]
    if bad:
        sys.exit(f"not a current technique in {VERSION}: {', '.join(bad)}")
    data = {
        "attribution": ATTRIBUTION, "licence": LICENCE, "terms": "https://sparta.aerospace.org/terms-of-service",
        "version": version, "dataset": f"https://sparta.aerospace.org/download/STIX?f=sparta_data_{version}.json",
        "sha256": hashlib.sha256(raw).hexdigest(),
        "techniques": [{"id": i, "name": known[i]["name"], "tactic": known[i]["kill_chain_phases"][0]["phase_name"],
                        "url": next(r["url"] for r in known[i]["external_references"] if r["source_name"] == "sparta")}
                       for i in used]}
    text = HEADER + yaml.safe_dump(data, sort_keys=False, allow_unicode=True, width=120)
    (ROOT / "data" / "sparta.yml").write_text(text, encoding="utf-8", newline="\n")
    print(f"{len(used)} of {len(used)} technique IDs found in SPARTA {version}")


if __name__ == "__main__":
    main(sys.argv[1])
