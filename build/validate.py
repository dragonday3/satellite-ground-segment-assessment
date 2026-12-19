#!/usr/bin/env python3
"""Validate the assessment data. Grows phase by phase; today it checks data/sources.yml.

Usage:
    py -3.10 build/validate.py
"""
from __future__ import annotations

import datetime
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

import yaml

ROOT = Path(__file__).resolve().parent.parent

# Official publishers only. A URL on any other host fails validation.
OFFICIAL_HOSTS = {
    "aerospace.org",          # SPARTA (The Aerospace Corporation)
    "ccsds.org",              # CCSDS
    "nist.gov",               # NIST (csrc, nvlpubs, www)
    "cert-in.org.in",         # CERT-In
    "meity.gov.in",           # Ministry of Electronics and IT
    "egazette.gov.in",        # Gazette of India
    "indiacode.nic.in",       # India Code (old host)
    "indiacode.gov.in",       # India Code (indiacode.nic.in 301-redirects here)
    "pib.gov.in",             # Press Information Bureau
    "inspace.gov.in",         # IN-SPACe
    "isro.gov.in",            # ISRO / Department of Space
    "dst.gov.in",             # Department of Science and Technology
}
SOURCE_ID = re.compile(r"^S-\d{2}$")
PUBLISHED = re.compile(r"^(\d{4}(-\d{2}(-\d{2})?)?|undated)$")   # YYYY, YYYY-MM, YYYY-MM-DD or "undated"
STATUSES = {"verified", "unverified"}
REQUIRED = ["id", "title", "publisher", "identifier", "version", "published", "doc_status", "url",
            "retrieved_on", "terms", "used_for", "notes", "status"]


def official(url) -> bool:
    if not isinstance(url, str) or not url.startswith("https://"):
        return False
    host = (urlparse(url).hostname or "").lower()
    return any(host == h or host.endswith("." + h) for h in OFFICIAL_HOSTS)


def is_date(v) -> bool:
    if isinstance(v, datetime.date):
        return True
    try:
        datetime.date.fromisoformat(str(v))
        return True
    except ValueError:
        return False


def anchors(md: Path) -> set[str]:
    """GitHub-style heading anchors: lowercase, punctuation dropped, spaces to hyphens."""
    out = set()
    for line in md.read_text(encoding="utf-8").splitlines():
        if line.startswith("#"):
            text = line.lstrip("#").strip().lower()
            out.add(re.sub(r"[^\w\- ]", "", text).replace(" ", "-"))
    return out


def blank(v) -> bool:
    return v is None or (isinstance(v, (str, list, dict)) and not v)


def validate_sources(sources: list) -> list[str]:
    errors, seen = [], set()
    for i, s in enumerate(sources or []):
        sid = s.get("id", f"#{i}")
        e = lambda msg: errors.append(f"sources.yml {sid}: {msg}")  # noqa: E731
        if not SOURCE_ID.match(str(sid)):
            e("id must look like S-NN")
        if sid in seen:
            e("duplicate id")
        seen.add(sid)
        unverified = s.get("status") == "unverified"
        for f in REQUIRED:
            # an unverified source may lack version/published, but must say why
            if blank(s.get(f)) and not (unverified and f in ("version", "published")):
                e(f"missing {f}")
        if s.get("status") not in STATUSES:
            e(f"status must be one of {sorted(STATUSES)}")
        if unverified and blank(s.get("unverified_reason")):
            e("unverified source needs unverified_reason")
        for f in ("url", "pdf_url", "data_url"):
            if s.get(f) is not None and not official(s[f]):
                e(f"{f} is not https on an official host: {s[f]}")
        pub = s.get("published")
        if pub is not None and not (PUBLISHED.match(str(pub)) and (len(str(pub)) != 10 or is_date(pub))):
            e(f"published must be YYYY, YYYY-MM, YYYY-MM-DD or undated: {pub}")
        if not is_date(s.get("retrieved_on")):
            e("retrieved_on must be YYYY-MM-DD")
        notes = s.get("notes")
        if isinstance(notes, str):
            path, _, anchor = notes.partition("#")
            if not (ROOT / path).is_file():
                e(f"notes file not found: {notes}")
            elif anchor and anchor not in anchors(ROOT / path):
                e(f"notes anchor not found: {notes}")
        for j, f in enumerate(s.get("facts") or []):
            for k in ("claim", "locator", "status"):
                if blank(f.get(k)):
                    e(f"fact {j + 1} missing {k}")
            if f.get("status") not in STATUSES:
                e(f"fact {j + 1} status must be one of {sorted(STATUSES)}")
            if f.get("status") == "unverified" and blank(f.get("unverified_reason")):
                e(f"fact {j + 1} is unverified but has no unverified_reason")
            if unverified and f.get("status") == "verified":
                e(f"fact {j + 1} cannot be verified when the source itself is unverified")
    return errors


def load(name: str):
    with open(ROOT / "data" / name, encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def validate() -> list[str]:
    return validate_sources((load("sources.yml") or {}).get("sources"))


if __name__ == "__main__":
    errs = validate()
    for x in errs:
        print("ERROR", x)
    print(f"{len(errs)} error(s)")
    sys.exit(1 if errs else 0)
