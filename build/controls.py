"""Controls assessment against NIST IR 8401: maturity, gaps, checks, chart and page. The maturity level, the shortfall,
the severity, the affected assets and the links to threats are worked out here from the judgements in data/controls.yml,
using docs/methodology.md sections 4 and 5. Nobody types them."""
from __future__ import annotations

import re
from xml.sax.saxutils import escape

import threats
import validate
from diagrams import C, M, TOKENS, TYPE, W, text

TARGET = 3
LEVELS = ["Absent", "Ad hoc", "Repeatable", "Defined", "Managed", "Optimised"]
CONDITIONS = ["coverage", "content", "currency", "evidence"]
SEVERITIES = ["Low", "Medium", "High", "Critical"]
SITES = ["station", "cloud", "office", "supplier"]          # satellites are not scored here
FUNCTIONS = {"ID": "Identify", "PR": "Protect", "DE": "Detect", "RS": "Respond", "RC": "Recover"}
CATEGORIES = {
    "ID.AM": "Asset management", "ID.BE": "Business environment", "ID.GV": "Governance", "ID.RA": "Risk assessment",
    "ID.RM": "Risk management strategy", "ID.SC": "Supply chain risk management", "PR.AC": "Access control",
    "PR.AT": "Awareness and training", "PR.DS": "Data security", "PR.IP": "Information protection",
    "PR.MA": "Maintenance", "PR.PT": "Protective technology", "DE.AE": "Anomalies and events",
    "DE.CM": "Continuous monitoring", "DE.DP": "Detection processes", "RS.RP": "Response planning",
    "RS.CO": "Communications", "RS.AN": "Analysis", "RS.MI": "Mitigation", "RS.IM": "Improvements",
    "RC.RP": "Recovery planning", "RC.IM": "Improvements", "RC.CO": "Communications"}
# Methodology 4.1. Everything not named here has asset scope.
COMPANY = {"ID.GV", "ID.RM", "RS.CO", "RS.IM", "RC.IM", "RC.CO"}
COMPANY_ROWS = {"ID.BE-1", "ID.BE-2", "ID.BE-3", "ID.BE-4", "ID.AM-6", "ID.RA-2", "ID.RA-3", "ID.RA-4", "ID.RA-5", "ID.RA-6",
                "PR.IP-7", "PR.IP-8"}
ALLOWED = {"id", "shows", "against", "also", "why", "unit", "fails", "out", "covered", "managed", "improved", "unlink"}
FACT = re.compile(r"\bP-\d{3}\b")


def scope_type(sid: str) -> str:
    cat = sid.split("-")[0]
    if cat in COMPANY or sid in COMPANY_ROWS:
        return "company"
    if cat == "PR.AT" or sid == "PR.IP-11":
        return "people"
    return "suppliers" if cat == "ID.SC" else "assets"


class Assessment:
    def __init__(self, profile: dict, data: dict, csf: dict, threat_list: list):
        self.facts = {f["id"]: f for f in profile["facts"]}
        self.assets = {a["id"]: a for a in profile["assets"] if a["site"] in SITES}
        self.units = {"company", *(t["name"] for t in profile["company"]["teams"]), *(s["id"] for s in profile["suppliers"])}
        self.rows, self.excluded, self.summaries = data["rows"], data["exclusions"], data["summaries"]
        self.csf = {s["id"]: s for s in csf["subcategories"]}
        self.threats = [t for t in threat_list if t["kind"] != "not applicable"]

    def expand(self, names) -> list:
        """Asset IDs and site names to asset IDs."""
        return [a for n in names for a in ([n] if n not in SITES else [x for x, v in self.assets.items() if v["site"] == n])]

    def left_out(self, r: dict) -> dict:
        """Asset ID -> reason."""
        return {a: self.excluded[k]["why"] for k in r.get("out", []) for a in self.expand(self.excluded[k]["assets"])}

    def in_scope(self, r: dict) -> list:
        return [a for a in self.assets if a not in self.left_out(r)]

    def covered(self, r: dict) -> dict:
        """Asset ID -> the facts that show all four conditions for it."""
        return {a: c["facts"] for c in r.get("covered", []) for a in self.expand(c["assets"])}

    def about(self, fact: str, asset: str) -> bool:
        return not self.facts[fact]["assets"] or asset in self.facts[fact]["assets"]

    def basis(self, r: dict) -> list:
        return sorted({*r["shows"], *r["against"], *r.get("also", [])})

    def unit_assets(self, r: dict) -> list:
        u = r["unit"]
        return [a for a in self.in_scope(r) if a == u or (u != "supplier" and self.assets[a]["site"] == u)]

    def rate(self, r: dict) -> dict | None:
        """None for a subcategory that does not apply."""
        if "not_applicable" in r:
            return None
        level = 0 if not r["shows"] else 1 if "unit" not in r else 2 if r.get("fails") else 5 if "improved" in r else 4 if "managed" in r else 3
        shortfall, kind = max(TARGET - level, 0), scope_type(r["id"])
        affected = [a for a in self.in_scope(r) if a not in self.covered(r)] if kind == "assets" and shortfall else []
        step = any(self.assets[a]["command_path"] for a in affected)
        severity = SEVERITIES[shortfall - 1 + step] if shortfall else None
        weak = set(r["against"])
        return {"level": level, "shortfall": shortfall, "severity": severity, "step": step, "affected": affected, "scope": kind,
                "threats": [t["id"] for t in self.threats if shortfall and weak & set(t["helps"]) and t["id"] not in r.get("unlink", {})]}

    def check(self) -> list[str]:
        errors = []
        err = lambda where, msg: errors.append(f"controls.yml {where}: {msg}")  # noqa: E731
        if [r.get("id") for r in self.rows] != list(self.csf):
            err("rows", "must list every CSF 1.1 subcategory once, in the order of data/csf.yml")
        if list(self.summaries) != list(FUNCTIONS) or any(re.search(r"\d+ (?:rows|gaps|subcategories)", v) for v in self.summaries.values()):
            err("summaries", "needs one text for each function, without typed counts")
        for k, x in self.excluded.items():
            if set(x) != {"assets", "why"} or set(self.expand(x["assets"])) - set(self.assets):
                err(k, "an exclusion needs known assets and why")
        for r in self.rows:
            rid, kind = r.get("id"), scope_type(str(r.get("id")))
            if "not_applicable" in r:
                if set(r) != {"id", "not_applicable"} or not set(FACT.findall(r["not_applicable"])) & set(self.facts):
                    err(rid, "a subcategory that does not apply needs only a reason that cites a fact")
                continue
            if {"id", "shows", "against", "why"} - set(r) or set(r) - ALLOWED:
                err(rid, f"needs id, shows, against and why, and may have {sorted(ALLOWED - {'id', 'shows', 'against', 'why'})}")
                continue
            basis = set(self.basis(r))
            if not basis or basis - set(self.facts):
                err(rid, f"needs known facts as its basis {sorted(basis - set(self.facts))}")
                continue
            said = " ".join([r["why"], *r.get("fails", {}).values(), r.get("managed", ""), r.get("improved", "")])
            for t in set(r.get("unlink", {})) - {t["id"] for t in self.threats if set(r["against"]) & set(t["helps"])}:
                err(rid, f"unlink names {t}, which is not linked")
            for x in sorted(set(FACT.findall(said)) - basis):
                err(rid, f"{x} is used in a reason but not listed")
            for x in r["shows"]:
                if self.facts[x].get("how_often") == "not done":
                    err(rid, f"{x} says the practice is not done, so it cannot show it")
            if not set(r.get("fails", {})) <= set(CONDITIONS):
                err(rid, f"fails may name only {CONDITIONS}")
            if set(r.get("out", [])) - set(self.excluded) or (kind != "assets" and ("out" in r or "covered" in r)):
                err(rid, "out and covered belong to asset scope and must name known exclusions")
                continue
            lv = self.rate(r)["level"]
            if lv == 0 and (set(r) & {"unit", "fails", "covered"}):
                err(rid, "level 0 means no fact shows it, so there is nothing to cover or fail")
            if lv in (1, 2) and not r.get("fails"):
                err(rid, "must name the conditions that fail")
            if lv >= 2:
                errors += self.check_unit(r, kind)
            if kind != "assets":
                continue
            scope, cov = self.in_scope(r), self.covered(r)
            if set(cov) - set(scope):
                err(rid, f"covers assets outside its scope: {sorted(set(cov) - set(scope))}")
            if lv and (set(cov) == set(scope)) != (not r.get("fails")):
                err(rid, "all assets are covered exactly when no condition fails")
            for a, facts in cov.items():
                for x in facts:
                    if x not in r["shows"] or not self.about(x, a):
                        err(rid, f"{x} does not show the practice for {a}")
        return errors

    def check_unit(self, r: dict, kind: str) -> list[str]:
        """Level 2: assigned, at an interval or event, for at least one whole unit."""
        done = [x for x in r["shows"] if self.facts[x].get("who")]
        if not done:
            return [f"controls.yml {r['id']}: level 2 needs a fact that names who does it"]
        if kind != "assets":
            return [] if r["unit"] in self.units else [f"controls.yml {r['id']}: unknown unit {r['unit']}"]
        unit = self.unit_assets(r)
        missing = [a for a in unit if not any(self.about(x, a) for x in done)]
        return [f"controls.yml {r['id']}: {r['unit']} is not a whole unit, {missing or 'nothing'} in it"] if missing or not unit else []


def load() -> Assessment:
    return Assessment(validate.load("profile.yml"), validate.load("controls.yml"), validate.load("csf.yml"), validate.load("threats.yml")["threats"])


def tally(rated: list) -> dict:
    """Rows per maturity level, and gaps per severity with the worst first."""
    return {"levels": [sum(r["level"] == n for r in rated) for n in range(len(LEVELS))],
            "gaps": {k: sum(r["severity"] == k for r in rated) for k in reversed(SEVERITIES)}}


def chart(a: Assessment) -> str:
    """One square per subcategory, one line per category. The level is a number in every square."""
    rated = {r["id"]: a.rate(r) for r in a.rows}
    cols = max(int(i.split("-")[1]) for i in rated)
    left, top, size, gap, head = 268, 92, 24, 4, 30
    cw = (W - M - left - (cols - 1) * gap) / cols
    ramp, body, y, func = TOKENS["maturity"], [], top, None
    square = lambda x, y, w, n: (  # noqa: E731
        f'<rect x="{x:g}" y="{y}" width="{w:g}" height="{size}" rx="3" fill="{ramp[n]["fill"]}" stroke="{C["line"]}"/>'
        f'<text x="{x + w / 2:g}" y="{y + 17}" text-anchor="middle" style="fill:{ramp[n]["text"]};font-weight:600">{n}</text>')
    for cat, name in CATEGORIES.items():
        if cat[:2] != func:
            func = cat[:2]
            y += 0 if y == top else 8
            body.append(text(M, y + 17, [FUNCTIONS[func]], "name"))
            y += head - 4
        body.append(text(M + 12, y + 17, [cat], "label") + text(M + 66, y + 17, [name], "muted"))
        for i, r in rated.items():
            if i.startswith(cat + "-"):
                x = left + (int(i.split("-")[1]) - 1) * (cw + gap)
                body.append(square(x, y, cw, r["level"]) if r else text(x + cw / 2, y + 17, ["n/a"], "muted", "middle"))
        y += size + gap
    n = tally([r for r in rated.values() if r])["levels"]
    y += 16
    key = [k for k in range(len(LEVELS)) if k <= TARGET or n[k]]
    step = (W - 2 * M) / len(key)
    for j, k in enumerate(key):
        body.append(square(M + j * step, y, 28, k) + text(M + j * step + 36, y + 17, [f"{LEVELS[k]}: {n[k]}" + (" (target)" if k == TARGET else "")], "label"))
    total = y + size + 24
    about = "; ".join(f"{i} level {r['level']}" if r else f"{i} not applicable" for i, r in rated.items())
    numbers = "".join(text(left + (k - 1) * (cw + gap) + cw / 2, top - 8, [str(k)], "muted", "middle") for k in range(1, cols + 1))
    return "\n".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{total}" viewBox="0 0 {W} {total}" role="img" aria-labelledby="mc-t mc-d">',
        '<title id="mc-t">Maturity level of each NIST IR 8401 subcategory (fictional organisation)</title>',
        f'<desc id="mc-d">{escape(about)}.</desc>',
        f"<style>text{{font-family:{TYPE['family']};font-size:{TYPE['label']}px;fill:{C['ink']}}}.title{{font-size:{TYPE['title']}px;font-weight:600}}"
        f".name{{font-size:{TYPE['body']}px;font-weight:600}}.muted{{fill:{C['muted']}}}</style>",
        f'<rect x="0.5" y="0.5" width="{W - 1}" height="{total - 1}" fill="{C["paper"]}" stroke="{C["hairline"]}"/>',
        text(M, 32, ["Maturity of each subcategory"], "title"), text(W - M, 32, ["Fictional organisation"], "muted", "end"),
        text(left - 12, top - 8, ["Subcategory number"], "muted", "end"), numbers, *body, "</svg>"]) + "\n"


def names(ids: list) -> str:
    return ", ".join(ids)


def page(a: Assessment) -> str:
    from build import table
    rated = {r["id"]: a.rate(r) for r in a.rows}
    live = [r for r in a.rows if rated[r["id"]]]
    n = tally([rated[r["id"]] for r in live])
    gaps = sorted((r for r in live if rated[r["id"]]["severity"]), key=lambda r: -SEVERITIES.index(rated[r["id"]]["severity"]))
    link = lambda i: f"[{i}](#{i.lower().replace('.', '')})"  # noqa: E731
    title = {t["id"]: t["title"] for t in a.threats}
    tlink = lambda t: f"[{t}](threat-model.md#{threats.anchor(t, title[t])})"  # noqa: E731
    part = [r for r in live if rated[r["id"]]["level"] == 1 and a.covered(r)]
    steps = sum(rated[r["id"]]["step"] for r in gaps)
    summary = []
    for f, name in FUNCTIONS.items():
        mine = [rated[r["id"]] for r in live if r["id"].startswith(f)]
        t = tally(mine)
        summary.append([name, len(mine), *t["levels"][:TARGET + 1], *t["gaps"].values()])
    out = [
        "<!-- Generated by build/build.py from data/controls.yml, data/csf.yml, data/threats.yml and data/profile.yml. Do not edit by hand. -->",
        "# Controls assessment",
        "> **Fictional organisation. Portfolio exercise. Not a certification or compliance audit.**\n"
        "> Acme Orbital does not exist. The company, its systems and its control gaps were written for this exercise.",
        f"This page compares the controls in the [profile](../data/profile.yml) with NIST IR 8401, which applies the NIST Cybersecurity Framework "
        f"(CSF) to the ground segment of a satellite system. It has a row for each of the {len(a.rows)} subcategories. {len(live)} are scored and "
        f"{len(a.rows) - len(live)} are marked not applicable. A row may be marked that way only if the company has nothing it could apply to, never because a control is missing. The target is level {TARGET} for every row, so a row below that is a gap.",
        "The [risk register](risk-register.md), the [roadmap](roadmap.md) and the [Indian legal duties](india-legal-duties.md) have their own pages.",
        "## Result",
        "![Maturity level of each subcategory, one line per category. The tables below have the same content.](img/maturity.svg)",
        "**Rows by maturity level:** " + ", ".join(f"{LEVELS[k]} (level {k}) {v}" for k, v in enumerate(n["levels"])) + ".",
        "**Gaps by severity:** " + ", ".join(f"{k} {v}" for k, v in n["gaps"].items()) + ".",
        "## Summary by function",
        table(["Function", "Rows", *(f"Level {k}" for k in range(TARGET + 1)), *(f"{k} gaps" for k in n["gaps"])], summary),
        "\n".join(f"- **{FUNCTIONS[f]}.** {a.summaries[f]}" for f in FUNCTIONS),
        "## How to read the scores",
        "The rules are in the [methodology](methodology.md), sections 4 and 5, which I fixed before I scored anything. In short:",
        "- Level 1 means something is done. Level 2 means somebody is responsible, it happens regularly, and it covers at least one whole unit, such as the station, the cloud or one supplier.\n"
        "- Level 3 needs four conditions: coverage of everything in scope, all of the content, within its own interval, and evidence. Each row names the conditions that fail.\n"
        "- If the profile says nothing, I count it as not done. When two levels seem possible, I take the lower one.\n"
        f"- Severity comes from the distance to the target. It goes up one step when a system on the command path is affected, which happened in {steps} of the {len(gaps)} gaps.",
        "**My own readings.** The methodology leaves these open, so I state them here:",
        "- What a subcategory asks for is its own CSF text. I use the IR 8401 text to see what that means for a ground segment, not as extra requirements.\n"
        "- A content gap can apply to only some systems. The others can still meet all four conditions. If it concerns the whole company, no system meets them.\n"
        "- The profile describes some data flows as encrypted. A flow is not a fact with its own ID, so it does not count as evidence.\n"
        "- A fact that says a system \"has\" something counts as evidence only if it mentions a record or the system enforces it.\n"
        "- A gap is linked to a threat when a fact that shows the gap is also one of the threat's \"facts for\". The build makes these links. A gap "
        "without a link can still matter: the threat model does not use its facts. I dropped a link by hand only where the row says so.",
        "**Limits.**",
        f"- The rules are strict. One condition that fails keeps a row below level 3, however good the rest is. {n['levels'][2]} rows are at level 2 and {sum(n['levels'][TARGET:])} reach the target. "
        f"{len(part)} rows are at level 1 although some systems meet all four conditions, because no site is complete: {', '.join(link(r['id']) for r in part)}.\n"
        "- Severity measures distance from my target, not danger. A Critical gap here, such as the one on mobile code, can matter less than a Medium one that opens a route to the station. "
        "The [risk register](risk-register.md) sets the order of work.\n"
        "- A [second rating](controls-second-rating.md) of 15 rows by an AI reviewer gave the same levels as my first scores, but it does not make them independent. That page also lists the levels I changed later.\n"
        "- The levels are my judgement. IR 8401 is voluntary, gives no rating scale and does not ask for level 3.\n"
        "- The satellites are not scored, because IR 8401 is about the ground segment.",
        "## Gaps by severity",
        "Sorted by severity, then in the order of the framework. Select an ID for the reasons and the facts.",
        table(["Severity", "ID", "Subcategory", "Level", "Command path", "Threats affected"],
              [[f"**{(x := rated[r['id']])['severity']}**", link(r["id"]), a.csf[r["id"]]["text"].strip().rstrip("."), f"{x['level']} {LEVELS[x['level']]}",
                "yes" if x["step"] else "", ", ".join(map(tlink, x["threats"])) or "none linked"] for r in gaps]),
        "## All rows",
        "\"Affected\" lists every system in scope that is not shown to meet all four conditions. Company, people and supplier rows have no such list. "
        "The CSF 2.0 line gives every place where NIST says the content of the subcategory went.",
        "Systems: " + "; ".join(f"{i} {v['name']}" for i, v in a.assets.items()) + ".",
    ]
    func = None
    for r in a.rows:
        i, x, c = r["id"], rated[r["id"]], a.csf[r["id"]]
        if i[:2] != func:
            func = i[:2]
            out.append(f"## {FUNCTIONS[func]}")
        out += [f"### {i}", c["text"].strip()]
        csf2 = f"**CSF 2.0:** {names(c['csf2'])}"
        if not x:
            out += [f"**Not applicable.** {r['not_applicable']}", csf2]
            continue
        out.append(f"**Level {x['level']}, {LEVELS[x['level']]}.** " + (f"Gap: **{x['severity']}**" + (", one step up for the command path" if x["step"] else "") + "."
                   if x["severity"] else "No gap."))
        out.append(r["why"])
        if r.get("fails"):
            out.append("\n".join(f"- {k.capitalize()} fails. {v}" for k, v in r["fails"].items()))
        lines = []
        if x["scope"] == "assets":
            lines += [f"**Meets all four conditions:** {names(sorted(a.covered(r))) or 'none'}"]
            if x["affected"]:
                lines += [f"**Affected:** {names(x['affected'])}"]
            lines += [f"**Left out:** {names(a.expand(a.excluded[k]['assets']))}. {a.excluded[k]['why']}" for k in r.get("out", [])]
        lines += [f"**Facts that show it:** {names(sorted(r['shows'])) or 'none'}"]
        lines += [f"**Facts against:** {names(sorted(r['against']))}"] if r["against"] else []
        lines += [f"**Other facts used:** {names(sorted(r['also']))}"] if r.get("also") else []
        if x["severity"]:
            lines += [f"**Threats affected:** {', '.join(map(tlink, x['threats'])) or 'none linked'}"]
        lines += [f"**Link dropped by hand:** {t}. {why}" for t, why in r.get("unlink", {}).items()]
        out.append("  \n".join([*lines, csf2]))
    out += [
        "## Sources",
        "- **NIST IR 8401**, *Satellite Ground Segment: Applying the Cybersecurity Framework to Satellite Command and Control*, December 2022 (S-03). It uses CSF 1.1.\n"
        "- **NIST CSF 1.1** (S-05). It has been replaced by CSF 2.0 (S-06).\n"
        "- **CSF 1.1 to CSF 2.0 Core Transition Changes**, a NIST workbook (S-08). The subcategory texts and the CSF 2.0 column come from it. `build/csf.py` reads it.\n"
        "- **NIST IR 8270**, *Introduction to Cybersecurity for Commercial Satellite Operations*, July 2023 (S-04), is background reading. I do not score against it.",
        "NIST has not reviewed this assessment."]
    return "\n\n".join(out) + "\n"
