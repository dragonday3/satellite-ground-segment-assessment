#!/usr/bin/env python3
"""Validate the assessment data. Grows phase by phase; today it checks data/sources.yml,
data/profile.yml, data/system.yml, data/threats.yml, data/controls.yml, data/india.yml, the IDs mentioned in README.md and docs/, and that generated files are current.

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


# The profile states facts only. Ratings, threat language and framework control IDs belong in later files.
# A word list, not a parser. It catches slips; review still has to read the facts.
BANNED = {
    "framework ID": re.compile(
        r"\b(?:(?:REC|RD|IA|EX|PER|DE|LM|EXF|IMP)-\d{4}|(?:ST|CM|T)\d{4}|CVE-\d{4}-\d+|(?:GV|ID|PR|DE|RS|RC)\.[A-Z]{2}|"
        r"(?:AC|AT|AU|CA|CM|CP|IA|IR|MA|MP|PE|PL|PM|PS|PT|RA|SA|SC|SI|SR)-\d{1,2}|"
        r"SPARTA|CCSDS|NIST|CSF|IR 8\d{3}|ISO 27\d{3})\b", re.I),
    "judgement word": re.compile(
        r"\b(?:scor(?:e|es|ed|ing)|rat(?:ed|ing|ings)|severity|maturity|immature|likelihood|level \d|\d ?/ ?[5-9]|"
        r"threat\w*|gaps?|weak\w*|poor\w*|inadequate\w*|insufficient\w*|deficien\w+|vulnerable|non-?complian\w+|"
        r"attack\w*|adversar\w+|hack\w*|malicious\w*|exploit\w*|hijack\w*|eavesdrop\w*|tamper\w*|spoof\w*|jam(?:s|med|ming)?|"
        r"risky|risk(?:: ?\w+| is)|priority \d|(?:low|medium|high|critical)[ -](?:risk|impact|priority))\b", re.I),
    "email address": re.compile(r"[\w.+-]+@[\w-]+\.\w+"),
    "exact frequency": re.compile(r"\b\d+(?:\.\d+)?\s?[kMG]Hz\b", re.I),
}
REF = re.compile(r"\b(?:P-\d{3}|S-\d{2}|DF-\d{2}|A-\d{2}|V-\d{2}|EXT-\d{2}|E-\d{2}|TB-\d{2}|T-\d{3}|L-\d{2}|T?R-\d{2}|CASE-\d{2}|ROLE-[A-Z]+)\b")
SITES = {"orbit", "station", "cloud", "office", "supplier"}
PROFILE_IDS = {"segments": r"[a-z]+", "roles": r"ROLE-[A-Z]+", "suppliers": r"V-\d{2}", "external": r"EXT-\d{2}",
               "assets": r"A-\d{2}", "data_flows": r"DF-\d{2}", "facts": r"P-\d{3}"}


META = {"version", "date", "label", "fiction"}
COMPANY = {"name", "base", "founded", "staff", "teams"}
AREAS = set("company space link ground cloud user governance assets people access keys network data change patching "
            "monitoring continuity incident suppliers physical regulatory privacy".split())
FIELDS = {"segments": {"id", "name"}, "roles": {"id", "title"}, "suppliers": {"id", "name", "service", "location"},
          "external": {"id", "name"}, "assets": {"id", "name", "segment", "site", "owner", "command_path"},
          "data_flows": {"id", "from", "to", "data", "channel"}}


def strings(x):
    """Every string inside nested lists and dicts, keys included."""
    if isinstance(x, dict):
        for k, v in x.items():
            yield str(k)
            yield from strings(v)
    elif isinstance(x, list):
        for v in x:
            yield from strings(v)
    elif isinstance(x, str):
        yield x


def validate_profile(p: dict) -> list[str]:
    errors, ids = [], {}
    err = lambda where, msg: errors.append(f"profile.yml {where}: {msg}")  # noqa: E731
    for k in sorted(set(p) - set(PROFILE_IDS) - {"meta", "company"}):
        err(k, "unexpected section")
    for key, fields in (("meta", META), ("company", COMPANY)):
        if set(p.get(key) or {}) != fields:
            err(key, f"fields must be exactly {sorted(fields)}")
    for t in (p.get("company") or {}).get("teams") or []:
        if set(t) != {"name", "staff"}:
            err("company", "each team needs exactly a name and staff")
    for key, fields in FIELDS.items():
        for x in p.get(key) or []:
            if set(x) != fields:
                err(x.get("id"), f"fields must be exactly {sorted(fields)}")
    for key, pattern in PROFILE_IDS.items():
        found = [str(x.get("id")) for x in p.get(key) or []]
        if not found:
            err(key, "is empty")
        for x in found:
            if not re.fullmatch(pattern, x):
                err(x, f"bad id in {key}")
        for x in {x for x in found if found.count(x) > 1}:
            err(x, "duplicate id")
        ids[key] = set(found)

    meta, company = p.get("meta") or {}, p.get("company") or {}
    for k in ("version", "date", "label", "fiction"):
        if blank(meta.get(k)):
            err("meta", f"missing {k}")
    if "fictional" not in str(meta.get("label")).lower():
        err("meta", "label must say the organisation is fictional")
    if sum(t.get("staff", 0) for t in company.get("teams") or []) != company.get("staff"):
        err("company", "team sizes do not add up to staff")

    for a in p.get("assets") or []:
        if a.get("segment") not in ids["segments"]:
            err(a.get("id"), f"unknown segment {a.get('segment')}")
        if a.get("owner") not in ids["roles"]:
            err(a.get("id"), f"unknown owner {a.get('owner')}")
        if a.get("site") not in SITES:
            err(a.get("id"), f"site must be one of {sorted(SITES)}")
        if not isinstance(a.get("command_path"), bool):
            err(a.get("id"), "command_path must be true or false")
    nodes = ids["assets"] | ids["suppliers"] | ids["external"]
    used = set()
    for d in p.get("data_flows") or []:
        for k in ("from", "to"):
            if blank(d.get(k)):
                err(d.get("id"), f"missing {k}")
            for x in d.get(k) or []:
                used.add(x)
                if x not in nodes:
                    err(d.get("id"), f"unknown {k} {x}")
        for k in ("data", "channel"):
            if blank(d.get(k)):
                err(d.get("id"), f"missing {k}")

    for f in p.get("facts") or []:
        fid, kind = f.get("id"), f.get("kind")
        need = {"context": {"text"}, "control": {"what", "who", "how_often"}}.get(kind)
        if need is None:
            err(fid, "kind must be context or control")
            continue
        extra = set(f) - need - {"id", "area", "kind", "assets"}
        if extra:
            err(fid, f"unexpected fields {sorted(extra)}")
        for k in (need | {"area"}) - {"who"}:
            if blank(f.get(k)):
                err(fid, f"missing {k}")
        if f.get("area") not in AREAS:
            err(fid, f"unknown area {f.get('area')}")
        if not isinstance(f.get("assets"), list):
            err(fid, "assets must be a list")
        for a in f.get("assets") or []:
            used.add(a)
            if a not in ids["assets"]:
                err(fid, f"unknown asset {a}")
        if kind == "control":
            who = f.get("who")
            if not isinstance(who, list):
                err(fid, "who must be a list")
            for w in who or []:
                if w not in ids["roles"] | ids["suppliers"]:
                    err(fid, f"unknown who {w}")
            if (not who) != (f.get("how_often") == "not done"):
                err(fid, 'an empty who goes with how_often "not done", and only with it')
    for a in sorted(ids["assets"] - used):
        err(a, "asset is never used in a data flow or fact")
    known = set().union(*ids.values())
    for key in ["company", *PROFILE_IDS]:
        rows = p.get(key) or []
        for x in rows if isinstance(rows, list) else [rows]:
            for msg in impure(x, known):
                err(x.get("id", key), msg)
    return errors


def impure(row: dict, known: set):
    """Ratings, threat words, framework IDs and unknown references in any string of a row."""
    for text in strings(row):
        for what, pattern in BANNED.items():
            m = pattern.search(text)
            if m:
                yield f"{what} not allowed here: {m.group()}"
        for ref in sorted(set(REF.findall(text)) - known):
            yield f"unknown reference {ref}"


def crossings(profile: dict, system: dict) -> dict:
    """Flow ID -> the boundaries it crosses: one end inside, the other not."""
    eid = {e["ref"]: e["id"] for e in system["elements"] if "ref" in e}
    return {f["id"]: [b["id"] for b in system["boundaries"]
                      if any((eid[x] in b["inside"]) != (eid[y] in b["inside"]) for x in f["from"] for y in f["to"])]
            for f in profile["data_flows"]}


def validate_system(p: dict, s: dict) -> list[str]:
    errors = []
    err = lambda where, msg: errors.append(f"system.yml {where}: {msg}")  # noqa: E731
    if set(s) != {"elements", "boundaries", "flows"}:
        err("file", "needs exactly elements, boundaries and flows")
        return errors
    ids = {k: {x["id"] for x in p[k]} for k in PROFILE_IDS}
    assets = {a["id"]: a for a in p["assets"]}
    flows = {f["id"]: f for f in p["data_flows"]}
    elements = {e.get("id") for e in s["elements"]}
    known = set().union(*ids.values()) | elements | {b.get("id") for b in s["boundaries"]}
    for key, pattern in (("elements", r"E-\d{2}"), ("boundaries", r"TB-\d{2}"), ("flows", r"DF-\d{2}")):
        found = [str(x.get("id")) for x in s[key]]
        for x in sorted(set(found)):
            if not re.fullmatch(pattern, x):
                err(x, f"bad id in {key}")
            if found.count(x) > 1:
                err(x, "duplicate id")
        for row in s[key]:
            for msg in impure(row, known):
                err(row.get("id"), msg)

    for e in s["elements"]:
        if set(e) not in ({"id", "ref", "label"}, {"id", "flows", "label"}):
            err(e.get("id"), "needs id, label and either ref or flows")
    refs = [e["ref"] for e in s["elements"] if "ref" in e]
    ends = {x for f in flows.values() for x in f["from"] + f["to"]}
    if len(refs) != len(set(refs)):
        err("elements", "two elements share a ref")
    for x in sorted((ids["assets"] | ends) - set(refs)):
        err(x, "has no element")
    for x in sorted(set(refs) - ids["assets"] - ends):
        err(x, "element for something that is not an asset or the end of a flow")
    if errors:
        return errors       # the checks below need every element to resolve

    for b in s["boundaries"]:
        if set(b) - {"hosted_by"} != {"id", "name", "inside", "run_by", "basis", "why"}:
            err(b["id"], "needs id, name, inside, run_by, basis and why, and may have hosted_by")
            continue
        if set(b["inside"]) - elements:
            err(b["id"], f"unknown elements {sorted(set(b['inside']) - elements)}")
        facts = [f for f in p["facts"] if f["id"] in b["basis"]]
        said = " ".join([*b["basis"], *(str(f.get("text") or f.get("what")) for f in facts)])
        for k in ("run_by", "hosted_by"):
            if b.get(k, "Acme Orbital") != "Acme Orbital" and (b[k] not in ids["suppliers"] or b[k] not in said):
                err(b["id"], f"{k} {b[k]} is not a supplier named in the basis")
        mine = {e["ref"] for e in s["elements"] if e["id"] in b["inside"] and "ref" in e}
        for f in facts:
            if f["assets"] and not mine & set(f["assets"]):
                err(b["id"], f"basis {f['id']} is about none of the assets inside")
        if not b["basis"] or set(b["basis"]) - ids["facts"] - ids["suppliers"]:
            err(b["id"], "basis must list profile facts or suppliers")
        for other in s["boundaries"]:
            one, two = set(b["inside"]), set(other["inside"])
            if one & two and not (one <= two or two <= one):
                err(b["id"], f"overlaps {other['id']} without being nested")
    inside = {x for b in s["boundaries"] for x in b["inside"]}
    for e in s["elements"]:
        if (e.get("ref") in assets) != (e["id"] in inside):
            err(e["id"], "assets belong inside a boundary, and nothing else does")

    if {f["id"] for f in s["flows"]} != set(flows):
        err("flows", f"must list every profile flow once: {sorted({f['id'] for f in s['flows']} ^ set(flows))}")
        return errors
    reached = set()
    for f in s["flows"]:
        if set(f) - {"via", "command_path"} != {"id", "short"}:
            err(f["id"], "needs id and short, and may have via and command_path")
        if blank(f.get("short")) or not isinstance(f.get("command_path", False), bool):
            err(f["id"], "short must not be blank, and command_path must be true or false")
        for x in f.get("via") or []:
            if x not in assets:
                err(f["id"], f"unknown via {x}")
        if f.get("command_path"):
            a, b = ([x for x in flows[f["id"]][k] if assets.get(x, {}).get("command_path")] for k in ("from", "to"))
            if not a or not b:
                err(f["id"], "command-path flow must run between command-path assets")
            reached |= {*a, *b, *(f.get("via") or [])}
    flagged = {x for x, a in assets.items() if a["command_path"]}
    for x in sorted(flagged ^ reached):
        err(x, "command_path in the profile and the command-path flows here disagree")
    return errors


def validate_refs(text: str, where: str, known: set) -> list[str]:
    """Every source, fact, asset, flow, supplier or role ID mentioned in a document must exist."""
    return [f"{where}: unknown reference {r}"
            for r in sorted(set(REF.findall(text)) - known)]


def load(name: str):
    with open(ROOT / "data" / name, encoding="utf-8") as fh:
        return yaml.load(fh, getattr(yaml, "CSafeLoader", yaml.SafeLoader))      # the same safe rules, read faster


def validate(generated: bool = True) -> list[str]:
    sources, profile = (load("sources.yml") or {}).get("sources"), load("profile.yml") or {}
    errors = validate_sources(sources) + validate_profile(profile)
    if not errors:
        errors += validate_system(profile, load("system.yml") or {})
    known = {x.get("id") for x in sources or []} | {x.get("id") for k in PROFILE_IDS for x in profile.get(k) or []}
    known |= {x.get("id") for k in ("elements", "boundaries") for x in (load("system.yml") or {}).get(k) or []}
    if not errors:
        import controls        # imported here because these import this module
        import controls_rating
        import india
        import risks
        import second_rating
        import threats
        data = load("threats.yml")
        errors += threats.check(profile, load("system.yml"), data, load("sparta.yml"))
        errors += [] if errors else second_rating.check(*second_rating.load(), data["threats"])
        errors += [] if errors else controls.load().check()
        errors += [] if errors else controls_rating.check(*controls_rating.load(), controls.load())
        errors += [] if errors else india.load().check()
        known |= {x["id"] for k in ("threats", "cases") for x in data[k]} | {x["id"] for x in load("india.yml")["duties"]}
        if not errors:
            reg = risks.load()
            known |= {x["id"] for x in [*reg.risks, *reg.actions]}
            errors += reg.check(load("system.yml"), known)
    for md in [ROOT / "README.md", *sorted((ROOT / "docs").glob("*.md"))]:
        errors += validate_refs(md.read_text(encoding="utf-8"), md.name, known)
    if generated and not errors:
        import build     # imported here because build.py imports this module
        errors += [f"{p}: out of date, run build/build.py" for p in build.stale()]
    return errors


def counts() -> str:
    s, p, m = load("sources.yml")["sources"], load("profile.yml"), load("system.yml")
    import controls
    import india
    import risks
    import threats
    reg = risks.load()
    t = load("threats.yml")["threats"]
    a = controls.load()
    rows = [r for r in map(a.rate, a.rows) if r]
    c = controls.tally(rows)
    d = india.load()
    live = [x for x in t if threats.rate(x)]
    kinds = [f["kind"] for f in p["facts"]]
    return (f"{len(s)} sources, {len(p['facts'])} profile facts ({kinds.count('context')} context, "
            f"{kinds.count('control')} control), {len(p['assets'])} assets, {len(p['data_flows'])} data flows, "
            f"{len(p['suppliers'])} suppliers, {len(p['roles'])} roles\n"
            f"{len(m['elements'])} system elements, {len(m['boundaries'])} trust boundaries, "
            f"{sum(map(bool, crossings(p, m).values()))} flows cross a boundary, "
            f"{sum(bool(f.get('command_path')) for f in m['flows'])} flows on the command path\n"
            f"{len(t)} threats: {len(live)} rated ({', '.join(f'{k} {v}' for k, v in threats.tally(t).items())}), "
            f"{len(t) - len(live)} not applicable; {len(load('sparta.yml')['techniques'])} SPARTA techniques used\n"
            f"{len(a.rows)} subcategories: {len(rows)} scored (level {', level '.join(f'{k}: {v}' for k, v in enumerate(c['levels']))}), "
            f"{len(a.rows) - len(rows)} not applicable; {sum(c['gaps'].values())} gaps ({', '.join(f'{k} {v}' for k, v in c['gaps'].items())})\n"
            f"{len(d.rows)} legal duties: {', '.join(f'{k} {v}' for k, v in d.tally().items())}\n"
            f"{len(reg.risks)} risks: today {risks.summary(reg.tally(reg.current))}; after treatment {risks.summary(reg.tally(reg.residual))}; "
            f"{len(reg.not_carried)} threat not carried forward; {len(reg.actions)} actions")


if __name__ == "__main__":
    errs = validate()
    for x in errs:
        print("ERROR", x)
    if not errs:
        print(counts())
    print(f"{len(errs)} error(s)")
    sys.exit(1 if errs else 0)
