"""Threat ratings, checks and pages. Likelihood, impact, score and level are worked out here from the judgements in
data/threats.yml, using the tables in docs/methodology.md section 6. Nobody types them."""
from __future__ import annotations

import re
from xml.sax.saxutils import escape

import diagrams
import validate
from diagrams import C, LH, M, SVG, TOKENS, TYPE, W, text

CLASSES, STATES = ["A", "B", "C"], ["Open", "Partial", "Controlled"]       # easiest first
LIKELIHOOD = {"A": (5, 4, 2), "B": (4, 3, 2), "C": (3, 2, 1)}              # in the order of STATES
NAMES = {5: "Almost certain", 4: "Likely", 3: "Possible", 2: "Unlikely", 1: "Rare"}
FREQUENCY = {"failure": 3, "mistake": 3, "natural": 2}                     # no history in the profile for any of them
KINDS = {"deliberate": "Deliberate", "failure": "Failure", "mistake": "Mistake", "natural": "Natural event"}
COLUMNS = {"satellites": "Satellites", "delivery": "Delivery", "money": "Money", "data": "Data", "regulation": "Regulation"}
LEVELS = ["Low", "Medium", "High", "Critical"]
CCSDS = {"3.4.2": "Data modification", "3.4.3": "Ground system loss", "3.4.4": "Interception of data", "3.4.5": "Jamming",
         "3.4.6": "Denial-of-service", "3.4.7": "Masquerade", "3.4.8": "Replay", "3.4.9": "Software threats",
         "3.4.10": "Unauthorized access", "3.4.11": "Tainted hardware components", "3.4.12": "Supply chain threats",
         "Figure 3-2": "Threats to space missions, by element"}
FACT = re.compile(r"\bP-\d{3}\b")


def level(score: int) -> str:
    return LEVELS[(score >= 5) + (score >= 10) + (score >= 20)]


def route(r: dict) -> dict:
    """Class of the hardest step, state of the best-controlled step."""
    cls = max((s["class"] for s in r["steps"]), key=CLASSES.index)
    state = max((s["state"] for s in r["steps"]), key=STATES.index)
    return {"class": cls, "state": state, "likelihood": LIKELIHOOD[cls][STATES.index(state)]}


def rate(t: dict) -> dict | None:
    """None for a threat that does not apply."""
    if t["kind"] == "not applicable":
        return None
    if t["kind"] == "deliberate":
        best = max(map(route, t["routes"]), key=lambda r: r["likelihood"])
    else:
        best = {"class": None, "state": None, "likelihood": FREQUENCY[t["kind"]]}
    impact = max(v[0] for v in t["impact"].values())
    score = best["likelihood"] * impact
    return {**best, "impact": impact, "score": score, "level": level(score)}


def anchor(tid: str, title: str) -> str:
    """GitHub's anchor for the threat's heading."""
    return re.sub(r"[^\w\- ]", "", f"{tid} {title}".lower()).replace(" ", "-")


def uncovered(system: dict, threats: list) -> set:
    return {e["id"] for e in system["elements"]} - {e for t in threats for e in t.get("elements", [])}


def check(profile: dict, system: dict, data: dict, sparta: dict) -> list[str]:
    errors = []
    err = lambda where, msg: errors.append(f"threats.yml {where}: {msg}")  # noqa: E731
    if set(data) != {"cases", "threats", "uncovered"}:
        return ["threats.yml: needs exactly cases, threats and uncovered"]
    facts, elements = {f["id"] for f in profile["facts"]}, {e["id"] for e in system["elements"]}
    cases, techniques = {c["id"] for c in data["cases"]}, {x["id"] for x in sparta["techniques"]}
    known = facts | elements | cases | {x["id"] for k in ("suppliers", "assets", "data_flows", "roles") for x in profile[k]} | {"S-02", "S-10"}
    ids = [t.get("id") for t in data["threats"]]
    known |= set(ids)
    if ids != [f"T-{n:03d}" for n in range(1, len(ids) + 1)]:
        err("ids", "must run from T-001 without gaps")
    base = {"id", "title", "kind", "sparta", "ccsds"}
    for t in data["threats"]:
        tid, kind = t.get("id"), t.get("kind")
        for x in sorted(set(validate.REF.findall(" ".join(validate.strings(t)))) - known):
            err(tid, f"unknown reference {x}")
        for x in set(t.get("sparta") or []) - techniques:
            err(tid, f"{x} is not in data/sparta.yml, run build/sparta.py")
        if not t.get("ccsds") or set(t["ccsds"]) - set(CCSDS):
            err(tid, "needs at least one known CCSDS section")
        if kind == "not applicable":
            if set(t) != base | {"reason"} or not FACT.search(str(t.get("reason"))):
                err(tid, "a threat that does not apply needs a reason that cites a fact, and no rating")
            continue
        if kind not in KINDS:
            err(tid, f"unknown kind {kind}")
            continue
        need = base | {"what", "elements", "helps", "limits", "impact"} | ({"routes"} if kind == "deliberate" else set())
        if set(t) - {"note", "also"} != need:
            err(tid, f"fields must be {sorted(need)}, with an optional note and also")
            continue
        if not t["elements"] or set(t["elements"]) - elements:
            err(tid, "needs known elements")
        if not t["helps"] or not t["limits"]:
            err(tid, "needs facts for and against")
        listed = {*t["helps"], *t["limits"], *t.get("also", [])}
        said = [s["why"] for r in t.get("routes", []) for s in r["steps"]] + [v[1] for v in t["impact"].values() if v[1:]]
        for x in sorted(set(FACT.findall(" ".join([*said, t.get("note", "")]))) - listed):
            err(tid, f"{x} is used in a reason but not listed")
        for r in t.get("routes", []):
            for s in r["steps"]:
                if set(s) != {"step", "class", "state", "why"} or s["class"] not in CLASSES or s["state"] not in STATES:
                    err(tid, "each step needs step, class A to C, a known state and why")
                elif not FACT.search(s["why"]):
                    err(tid, f"no fact behind the step: {s['step']}")
        if list(t["impact"]) != list(COLUMNS):
            err(tid, f"impact needs {', '.join(COLUMNS)}, in that order")
        for k, v in t["impact"].items():
            if not isinstance(v, list) or type(v[0]) is not int or not 1 <= v[0] <= 5 or (v[0] > 1 and len(v) != 2):
                err(tid, f"impact {k} must be a score from 1 to 5, with a reason above 1")
    if errors:
        return errors
    for x in sorted(techniques - {i for t in data["threats"] for i in t["sparta"]}):
        err(x, "is in data/sparta.yml but no threat uses it")
    for c in data["cases"]:
        for x in sorted(set(validate.REF.findall(c["text"])) - known):
            err(c["id"], f"unknown reference {x}")
    if {u["id"] for u in data["uncovered"]} != uncovered(system, data["threats"]):
        err("uncovered", f"must list exactly {sorted(uncovered(system, data['threats']))}")
    return errors


def tally(threats: list) -> dict:
    rated = [r for r in map(rate, threats) if r]
    return {k: sum(r["level"] == k for r in rated) for k in reversed(LEVELS)}


def matrix(threats: list) -> str:
    """Likelihood by impact, with the threat IDs in the cells. The level is a word in every cell."""
    cells = {}
    for t in threats:
        r = rate(t)
        if r:
            cells.setdefault((r["likelihood"], r["impact"]), []).append(t["id"])
    left, top, gap, per_row = 132, 92, 4, 3
    cw = (W - M - left - 4 * gap) / 5
    col = (cw - 16) / per_row
    sev, label = TOKENS["severity"], TYPE["label"]
    body, y = [], top
    for li in range(5, 0, -1):
        lines = max(-(-len(cells.get((li, im), [])) // per_row) for im in range(1, 6))
        h = 34 + max(lines, 1) * (LH + 2)
        body.append(text(M, y + 20, [str(li)], "name") + text(M + 16, y + 20, [NAMES[li]], "muted"))
        for im in range(1, 6):
            ids, x = cells.get((li, im), []), left + (im - 1) * (cw + gap)
            lv = level(li * im)
            s = sev[lv.lower()]
            fill, ink, stroke = (s["fill"], s["text"], s["fill"]) if ids else (C["surface"], C["muted"], C["hairline"])
            body.append(f'<rect x="{x:g}" y="{y}" width="{cw:g}" height="{h}" rx="{SVG["radius"]}" fill="{fill}" stroke="{stroke}"/>')
            body.append(f'<text x="{x + 8:g}" y="{y + 18}" style="fill:{ink};font-weight:600">{lv} {li * im}</text>')
            for n, i in enumerate(ids):
                body.append(f'<text x="{x + 8 + n % per_row * col:g}" y="{y + 38 + n // per_row * (LH + 2)}" style="fill:{ink}">{i}</text>')
        y += h + gap
    n = tally(threats)
    total = y + 44
    about = "; ".join(f"{level(a * b)}, likelihood {a}, impact {b}: {', '.join(v)}" for (a, b), v in sorted(cells.items(), reverse=True))
    head = "".join(text(left + (im - 1) * (cw + gap) + 8, top - 10, [str(im)], "name") for im in range(1, 6))
    foot = ", ".join(f"{k} {v}" for k, v in n.items())
    return "\n".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{total}" viewBox="0 0 {W} {total}" role="img" aria-labelledby="tm-t tm-d">',
        '<title id="tm-t">Threats by likelihood and impact (fictional organisation)</title>',
        f'<desc id="tm-d">{escape(about)}.</desc>',
        f"<style>text{{font-family:{TYPE['family']};font-size:{label}px;fill:{C['ink']}}}.title{{font-size:{TYPE['title']}px;font-weight:600}}"
        f".name{{font-size:{TYPE['body']}px;font-weight:600}}.muted{{fill:{C['muted']}}}</style>",
        f'<rect x="0.5" y="0.5" width="{W - 1}" height="{total - 1}" fill="{C["paper"]}" stroke="{C["hairline"]}"/>',
        text(M, 32, ["Threats by likelihood and impact"], "title"), text(W - M, 32, ["Fictional organisation"], "muted", "end"),
        text(M, top - 10, ["Likelihood"], "muted"), text(left + 8, top - 28, ["Impact"], "muted"), head, *body,
        text(M, y + 18, [f"Number of threats: {foot}. Cells without an ID hold no threat."], "muted"), "</svg>"]) + "\n"


def page(profile: dict, system: dict, data: dict, sparta: dict) -> str:
    from build import table
    threats, label = data["threats"], {e["id"]: e["label"] for e in system["elements"]}
    rated = {t["id"]: rate(t) for t in threats}
    live = [t for t in threats if rated[t["id"]]]
    tech = {x["id"]: x for x in sparta["techniques"]}
    order = sorted(live, key=lambda t: (-rated[t["id"]]["score"], -rated[t["id"]]["impact"], t["id"]))
    n, kinds = tally(threats), {k: sum(t["kind"] == k for t in live) for k in KINDS}
    link = lambda t: f"[{t['id']}](#{anchor(t['id'], t['title'])})"  # noqa: E731
    sp = lambda t: ", ".join(f"[{i}]({tech[i]['url']}) {tech[i]['name']}" for i in t["sparta"]) or "no matching technique"  # noqa: E731
    cc = lambda t: ", ".join(f"{i} {CCSDS[i]}" for i in t["ccsds"])  # noqa: E731

    tactics = list(dict.fromkeys(x["tactic"] for x in sorted(
        (tech[i] for t in live for i in t["sparta"]), key=lambda x: ["Reconnaissance", "Resource Development", "Initial Access", "Execution",
        "Persistence", "Defense Evasion", "Lateral Movement", "Exfiltration", "Impact"].index(x["tactic"]))))
    grid = []
    for e in system["elements"]:
        row = [f"{e['id']} {e['label']}"]
        mine = [t for t in live if e["id"] in t["elements"]]
        for col in [*tactics, "none", "accident"]:
            hit = [t for t in mine if (any(tech[i]["tactic"] == col for i in t["sparta"]) if col in tactics else
                                       t["kind"] == "deliberate" and not t["sparta"] if col == "none" else t["kind"] != "deliberate")]
            row.append("<br>".join(f"{t['id']} {rated[t['id']]['level']}" for t in hit))
        grid.append(row)

    parts = [
        "<!-- Generated by build/build.py from data/threats.yml, data/sparta.yml, data/system.yml and data/profile.yml. Do not edit by hand. -->",
        "# Threat model",
        "> **Fictional organisation. Portfolio exercise. Not a certification or compliance audit.**\n"
        "> Acme Orbital does not exist. The company and its systems were written for this exercise.",
        f"This page lists what could go wrong at Acme Orbital and how serious each case is today, with the controls the "
        f"[profile](../data/profile.yml) describes. It has {len(threats)} threats. {len(live)} apply and are rated: "
        f"{kinds['deliberate']} deliberate, {kinds['failure']} failures, {kinds['mistake']} mistakes and {kinds['natural']} natural events. "
        f"The other {len(threats) - len(live)} do not apply and stay in the list with the reason.",
        "It is a chosen list, not a copy of SPARTA. It leaves out techniques that the profile says nothing about. "
        "It does not rate controls or propose fixes.",
        "## Result",
        "![Matrix of likelihood and impact with the threat IDs in each cell. The table below has the same content.](img/threat-matrix.svg)",
        ", ".join(f"**{k}: {v}**" for k, v in n.items()) + ".",
        table(["ID", "Threat", "Kind", "Likelihood", "Impact", "Score", "Level"],
              [[link(t), t["title"], KINDS[t["kind"]], (r := rated[t["id"]])["likelihood"], r["impact"], r["score"], f"**{r['level']}**"] for t in order]),
        "## How the ratings work",
        "The rules are in the [methodology](methodology.md), sections 3 and 6, which I fixed before this list existed. In short:",
        "- For a deliberate act I record what the attacker needs (class A, B or C) and whether a control stands in the way (Open, Partial or "
        "Controlled). A table turns the two into a likelihood.\n"
        "- A route is only as easy as its hardest step and its best-controlled step. If there are several routes, the most likely one counts.\n"
        "- A control that lets a person in because they are entitled to enter is not in their way. For insiders I count only what limits them after "
        "that. If nothing does, the state is Open. If something does but a fact shows a way around it, the state is Partial.\n"
        "- The profile records no history for any failure, mistake or natural event here, so the fixed values apply: 3 for failures and mistakes, 2 for natural events.\n"
        "- Impact is the highest of five columns, for a realistic bad case.\n"
        "- The build multiplies the two and looks up the level. None of the four values is typed.",
        "**Limits.** The ratings are my judgement and compare the threats with each other. They do not predict how often anything happens. "
        "With only five steps for likelihood and impact, many threats share a score. The table also has no class for means that only a state "
        "has, which makes T-024 look more likely than I think it is. T-003 and T-011 are High, but one different judgement in each would make them Critical. Their notes say what it is and why I did not make it.",
        "A [second rating](second-rating.md) by a separate AI reviewer shows how far another reader of the same rules agrees.",
        "## Estimates used more than once",
        "These are my own estimates for the size of an event. They use profile facts where there are any and say so where there are none.",
        table(["ID", "Event", "Estimate"], [[c["id"], c["name"], c["text"]] for c in data["cases"]]),
        "## Threats by element and SPARTA tactic",
        "A threat appears in every row and column it touches. SPARTA describes attacks on spacecraft and on the systems that command them, "
        "so accidents and many office or customer threats have no technique.",
        table(["Element", *tactics, "Deliberate, no technique", "Not deliberate"], grid),
        "Elements without a threat:",
        "\n".join(f"- **{u['id']} {label[u['id']]}**: {u['why']}" for u in data["uncovered"]),
        "## The threats in detail",
        "\"Facts for\" make a threat possible or worse. \"Facts against\" hold it back or limit the damage. Some facts do both.",
    ]
    for t in live:
        r = rated[t["id"]]
        parts += [f"### {t['id']} {t['title']}",
                  f"**{r['level']}**: likelihood {r['likelihood']} ({NAMES[r['likelihood']]}) × impact {r['impact']} = {r['score']}. "
                  f"{KINDS[t['kind']]}{', class ' + r['class'] + ', ' + r['state'] if r['class'] else ''}.", t["what"],
                  f"**Elements:** {', '.join(f'{e} {label[e]}' for e in t['elements'])}"]
        if t["kind"] == "deliberate":
            lines = []
            for x in t["routes"]:
                v = route(x)
                lines.append(f"- {x['name']}: class {v['class']}, {v['state']}, likelihood {v['likelihood']}")
                lines += [f"  - {s['step']} ({s['class']}, {s['state']}). {s['why']}" for s in x["steps"]]
            parts += ["**Routes:**", "\n".join(lines)]
        parts += ["**Impact:**", "\n".join(f"- {COLUMNS[k]} {v[0]}{': ' + v[1] if v[1:] else ''}" for k, v in t["impact"].items())]
        parts += [f"**Facts for:** {', '.join(sorted(t['helps']))}  \n**Facts against:** {', '.join(sorted(t['limits']))}"
                  + (f"  \n**Other facts used:** {', '.join(t['also'])}" if t.get("also") else "")]
        if t.get("note"):
            parts.append(f"**Note:** {t['note']}")
        parts.append(f"**SPARTA:** {sp(t)}  \n**CCSDS 350.1-G-3:** {cc(t)}")
    parts += ["## Threats that do not apply",
              table(["ID", "Threat", "Why not", "SPARTA", "CCSDS 350.1-G-3"],
                    [[t["id"], t["title"], t["reason"], sp(t), cc(t)] for t in threats if t["kind"] == "not applicable"]),
              "## Sources",
              f"**SPARTA** {sparta['version']} (S-01). {sparta['attribution']}",
              f"> {sparta['licence']}",
              f"That is the licence text from the [terms of service]({sparta['terms']}). It covers the technique IDs, titles and tactics on this page, "
              f"which are not under this repository's CC BY licence. All {len(tech)} technique IDs used here were checked against the official dataset.",
              "**CCSDS 350.1-G-3**, *Security Threats against Space Missions*, Issue 3, February 2022 (S-02). I cite section numbers and headings only."]
    return "\n\n".join(parts) + "\n"
