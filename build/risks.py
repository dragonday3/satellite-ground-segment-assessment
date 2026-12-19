"""Risk register and roadmap: scores, checks, pages and the heat map. Current and residual scores, the order of the work and
the links to control gaps are worked out here from data/risks.yml and data/roadmap.yml, using docs/methodology.md section 7."""
from __future__ import annotations

import copy
import datetime
import re
from xml.sax.saxutils import escape

import controls
import india
import threats
import validate
from diagrams import C, LH, M, SVG, TOKENS, TYPE, W, text
from india import day

GROUPS = {"0-30": (0, 30), "31-90": (31, 90), "91-180": (91, 180), "later": (181, None)}
EFFORT = {"S": "up to 5 working days with nothing to buy", "M": "up to 30 working days or INR 5 lakh", "L": "more than that"}
BUY = {"none": "Nothing to buy", "small": "Up to INR 5 lakh to buy", "large": "More than INR 5 lakh to buy"}
OPTIONS = ["reduce", "avoid", "share", "accept"]
DUTY = {"unclear": 2, "partly evidenced": 2, "not evidenced": 3}     # likelihood of a duty with no matching threat, methodology 7.3
RISK = {"id", "title", "cause", "owner", "options", "threats", "duties"}
ACTION = {"id", "title", "what", "done", "owner", "group", "days", "buy"}
FIELDS = {"states": {"route", "step", "to", "by", "why"}, "impact": {"column", "to", "by", "why"}, "cause": {"by", "why"}}


def scored(likelihood: int, impact: int, source: str) -> dict:
    return {"likelihood": likelihood, "impact": impact, "score": likelihood * impact, "level": threats.level(likelihood * impact), "from": source}


def highest(scores: list) -> dict:
    """Methodology 7.4: the highest score, and on a tie the one with the higher impact. "by" lists all that share it."""
    top = max(scores, key=lambda s: (s["score"], s["impact"]))
    return {**top, "by": [s["from"] for s in scores if (s["score"], s["impact"]) == (top["score"], top["impact"])]}


def effort(a: dict) -> str:
    """An action with many days or a high price is L, even if the other one is small."""
    return "L" if a["days"] > 30 or a["buy"] == "large" else "M" if a["days"] > 5 or a["buy"] == "small" else "S"


class Register:
    def __init__(self, data: dict, roadmap: dict, profile: dict, duties: india.Duties, assessed: controls.Assessment):
        self.risks, self.not_carried = data["risks"], data["not_carried"]
        self.start, self.actions = roadmap["start"], roadmap["actions"]
        self.roles = {r["id"]: r["title"] for r in profile["roles"]}
        self.legal = {r["id"]: r for r in duties.rows}
        self.open = {i: s for i, r in self.legal.items() if (s := duties.status(r)) in DUTY}
        self.later = {i for i, r in self.legal.items() if duties.status(r) == "not yet in force"}
        self.threats = {t["id"]: t for t in assessed.threats if threats.rate(t)}
        self.gaps = {r["id"]: x for r in assessed.rows if (x := assessed.rate(r)) and x["severity"]}

    def changed(self, tid: str, change: dict) -> dict:
        """The threat as it would be if the treatment were complete."""
        if not change:
            return self.threats[tid]
        t = copy.deepcopy(self.threats[tid])
        for s in change.get("states", []):
            next(x for r in t["routes"] if r["name"] == s["route"] for x in r["steps"] if x["step"] == s["step"])["state"] = s["to"]
        for x in change.get("impact", []):
            t["impact"][x["column"]][0] = x["to"]
        return t

    def threat(self, tid: str, change: dict | None = None) -> dict:
        r = threats.rate(self.changed(tid, change or {}))
        return scored(r["likelihood"] - ("cause" in (change or {})), r["impact"], tid)

    def alone(self, lid: str) -> bool:
        """A duty with no matching threat has a score of its own."""
        return not self.legal[lid]["threats"]

    def duty(self, lid: str, row: dict, after: bool = False) -> dict:
        return scored(1 if after and row["after"] == "evidenced" else DUTY[self.open[lid]], row["impact"][0], lid)

    def current(self, r: dict) -> dict:
        return highest([self.threat(t) for t in r["threats"]] + [self.duty(i, x) for i, x in r["duties"].items() if self.alone(i)])

    def residual(self, r: dict) -> dict:
        return highest([self.threat(t, c) for t, c in r["threats"].items()] + [self.duty(i, x, True) for i, x in r["duties"].items() if self.alone(i)])

    def elements(self, r: dict) -> list:
        return sorted({e for t in r["threats"] for e in self.threats[t]["elements"]} | set(r.get("elements", [])))

    def gaps_of(self, r: dict) -> dict:
        """Control gaps that rest on the same facts as a threat, or that the legal page links to a duty. Worst first."""
        hit = {g for g, x in self.gaps.items() if set(x["threats"]) & set(r["threats"])} | {g for i in r["duties"] for g in self.legal[i]["csf"] if g in self.gaps} | set(r.get("gaps", []))
        order = list(self.gaps)
        return {g: self.gaps[g]["severity"] for g in sorted(hit, key=lambda g: (-threats.LEVELS.index(self.gaps[g]["severity"]), order.index(g)))}

    def changes(self, r: dict):
        """Every entry that names a treatment."""
        for t, c in r["threats"].items():
            yield from (("states", t, x) for x in c.get("states", []))
            yield from (("impact", t, x) for x in c.get("impact", []))
            if "cause" in c:
                yield "cause", t, c["cause"]
        yield from (("duty", i, x) for i, x in r["duties"].items())

    def used(self, r: dict) -> set:
        return {a for _, _, x in self.changes(r) for a in x["by"]} | set(r.get("also", []))

    def treated(self, aid: str) -> list:
        """The risks an action treats, highest current score first."""
        return [r for r in self.ranked() if aid in self.used(r)]

    def ranked(self) -> list:
        return sorted(self.risks, key=lambda r: (-(s := self.current(r))["score"], -s["impact"], r["id"]))

    def top(self, a: dict) -> int:
        return max((self.current(r)["score"] for r in self.treated(a["id"])), default=0)

    def ordered(self, group: str | None = None) -> list:
        """Methodology 7: by group, then by current score, then by effort."""
        return sorted((a for a in self.actions if group in (None, a["group"])),
                      key=lambda a: (list(GROUPS).index(a["group"]), -self.top(a), list(EFFORT).index(effort(a)), a["id"]))

    def tally(self, score) -> dict:
        got = [score(r)["level"] for r in self.risks]
        return {k: got.count(k) for k in reversed(threats.LEVELS)}

    def check(self, system: dict, known: set) -> list[str]:
        errors = []
        err = lambda where, msg: errors.append(f"{'roadmap' if str(where).startswith('TR') else 'risks'}.yml {where}: {msg}")  # noqa: E731
        actions, elements = {a.get("id") for a in self.actions}, {e["id"] for e in system["elements"]}
        for rows, prefix in ((self.risks, "R"), (self.actions, "TR")):
            if [x.get("id") for x in rows] != [f"{prefix}-{n:02d}" for n in range(1, len(rows) + 1)]:
                err(prefix, "IDs must run from 01 without gaps")
            for x in rows:
                for ref in sorted(set(validate.REF.findall(" ".join(validate.strings(x)))) - known):
                    err(x.get("id"), f"unknown reference {ref}")
        for a in self.actions:
            if set(a) - {"duties", "size"} != ACTION or a["owner"] not in self.roles or a["group"] not in GROUPS or type(a["days"]) is not int or a["buy"] not in BUY:
                err(a.get("id"), f"needs {', '.join(sorted(ACTION))}, with a known owner and group, whole days and {', '.join(BUY)} to buy")
            elif set(a.get("duties", [])) - self.later:
                err(a["id"], "duties may only list duties that start later")
            else:
                end = GROUPS[a["group"]][1]
                for i in a.get("duties", []):
                    if end is None or self.start + datetime.timedelta(end) >= self.legal[i]["start"]:
                        err(a["id"], f"its group ends after {i} starts")
        for r in self.risks:
            before = len(errors)
            rid = r.get("id")
            if set(r) - {"also", "unchanged", "gaps", "no_gap", "note", "elements"} != RISK or r["owner"] not in self.roles or not r["options"] or set(r["options"]) - set(OPTIONS):
                err(rid, f"needs {', '.join(sorted(RISK))}, with a known owner and treatment options")
                continue
            if set(r["threats"]) - set(self.threats) or set(r["duties"]) - set(self.open) or not (r["threats"] or r["duties"]):
                err(rid, "may only hold threats that apply and open duties, and needs at least one")
                continue
            if set(r.get("gaps", [])) - set(self.gaps):
                err(rid, "gaps may only list known control gaps")
                continue
            if bool(r["threats"]) == ("elements" in r) or set(r.get("elements", [])) - elements or not self.elements(r):
                err(rid, "elements come from the threats, or are listed if there is no threat")
            for t, c in r["threats"].items():
                self.check_change(t, c, lambda msg: err(f"{rid} {t}", msg))
            for i, x in r["duties"].items():
                if set(x) - {"impact"} != {"by", "after", "why"} or x["after"] not in ("evidenced", "partly evidenced"):
                    err(f"{rid} {i}", "needs by, after (evidenced or partly evidenced) and why")
                elif self.alone(i) != ("impact" in x):
                    err(f"{rid} {i}", "needs an impact if it has no matching threat, and only then")
                elif not self.alone(i) and not set(self.legal[i]["threats"]) & set(r["threats"]):
                    err(f"{rid} {i}", "has matching threats, but none of them is in this risk")
                elif "impact" in x and not (type(x["impact"][0]) is int and 1 <= x["impact"][0] <= 5 and x["impact"][1]):
                    err(f"{rid} {i}", "the impact needs a score from 1 to 5 and a reason")
            if len(errors) > before:
                continue
            for _, where, x in self.changes(r):
                if not x["by"]:
                    err(f"{rid} {where}", "each change must name the actions that cause it")
            for a in self.used(r) - actions:
                err(rid, f"unknown action {a}")
            now, after = self.current(r), self.residual(r)
            if after["likelihood"] > now["likelihood"] or after["impact"] > now["impact"]:
                err(rid, "a residual value is higher than the current one")
            if (after["score"] == now["score"]) != ("unchanged" in r):
                err(rid, "unchanged needs a reason if the score stays the same, and only then")
            for t, c in r["threats"].items():
                if not c and self.threat(t)["score"] >= 10 and t not in r.get("unchanged", "") + r.get("note", ""):
                    err(f"{rid} {t}", "is High and stays as it is, so unchanged or note must say why")
            if bool(self.gaps_of(r)) == ("no_gap" in r):
                err(rid, "no_gap needs a reason if no control gap is linked, and only then")
            limit = {"Critical": ["0-30"], "High": ["0-30", "31-90"]}.get(now["level"])
            if limit and not {a["group"] for a in self.actions if a["id"] in self.used(r)} & set(limit):
                err(rid, f"a {now['level']} risk needs an action that starts in {' or '.join(limit)} days")
        # Nothing is dropped: methodology 7.2 and 7.3. One risk for each threat, so that two treatments cannot contradict each other.
        placed = [t for r in self.risks for t in r["threats"]] + [x["id"] for x in self.not_carried]
        for t in sorted(self.threats):
            if placed.count(t) != 1:
                err(t, "must be in exactly one risk or be listed as not carried forward")
        for x in self.not_carried:
            if x["id"] not in self.threats or threats.rate(self.threats[x["id"]])["level"] != "Low" or not x.get("why"):
                err(x["id"], "only a threat rated Low may be left out, with a reason")
        for i in sorted(set(self.open) - {i for r in self.risks for i in r["duties"]}):
            err(i, "is in force and open, but in no risk")
        for i in sorted(self.later - {i for a in self.actions for i in a.get("duties", [])}):
            err(i, "starts later, but is not in the roadmap")
        if not errors:
            for a in self.actions:
                if not self.treated(a["id"]) and not a.get("duties"):
                    err(a["id"], "treats no risk and prepares no duty")
        return errors

    def check_change(self, tid: str, c: dict, err) -> None:
        """Methodology 7.5: what may lower a score."""
        t = self.threats[tid]
        lists = [(k, x) for k in ("states", "impact") for x in c.get(k, [])] + ([("cause", c["cause"])] if "cause" in c else [])
        if set(c) - set(FIELDS) or any(set(x) != FIELDS[k] or not x["why"] for k, x in lists):
            return err("a change needs states, cause or impact, each with by and why")
        if ("states" in c and t["kind"] != "deliberate") or ("cause" in c and t["kind"] == "deliberate"):
            return err("states are for deliberate acts, a cause is for other events")
        for s in c.get("states", []):
            old = [x["state"] for r in t["routes"] if r["name"] == s["route"] for x in r["steps"] if x["step"] == s["step"]]
            if not old or s["to"] not in threats.STATES or threats.STATES.index(s["to"]) <= threats.STATES.index(old[0]):
                return err(f"'{s['step']}' needs a known route and step, and a better state than today")
        for x in c.get("impact", []):
            if x["column"] not in t["impact"] or type(x["to"]) is not int or not 1 <= x["to"] < t["impact"][x["column"]][0]:
                return err(f"{x['column']} must drop to a lower score of at least 1")
        if c and self.threat(tid, c)["score"] >= self.threat(tid)["score"]:
            err("the changes make no difference to the score")


def load() -> Register:
    return Register(validate.load("risks.yml"), validate.load("roadmap.yml"), validate.load("profile.yml"), india.load(), controls.load())


def anchor(x: dict) -> str:
    return re.sub(r"[^\w\- ]", "", f"{x['id']} {x['title']}".lower()).replace(" ", "-")


def says(s: dict) -> str:
    return f"{s['likelihood']} × {s['impact']} = {s['score']} **{s['level']}**"


def summary(n: dict) -> str:
    return ", ".join(f"{k} {v}" for k, v in n.items())


def decides(reg: Register, r: dict, level: str) -> str:
    """Who may accept what is left, from the table in methodology 7."""
    ceo, cto, owner = reg.roles["ROLE-CEO"], reg.roles["ROLE-CTO"], reg.roles[r["owner"]]
    if level == "Low":
        return owner
    if level == "Medium":
        return f"{owner} and {ceo if owner == cto else cto}"
    return f"{ceo} and {cto}, with a written reason"


def heat_map(reg: Register) -> str:
    """Two grids, today and after treatment. Every cell says its level as a word."""
    panels = []
    for name, score in (("Today", reg.current), ("After the planned treatment", reg.residual)):
        cells = {}
        for r in reg.risks:
            s = score(r)
            cells.setdefault((s["likelihood"], s["impact"]), []).append(r["id"])
        panels.append((name, summary(reg.tally(score)), cells))
    left, top, gap, between, per_row = 92, 126, 2, 20, 2
    cw = (W - M - left - between - 8 * gap) / 10
    at = lambda n, im: left + n * (5 * cw + 4 * gap + between) + (im - 1) * (cw + gap)  # noqa: E731
    sev, body, y = TOKENS["severity"], [], top
    for li in range(5, 0, -1):
        lines = max(-(-len(cells.get((li, im), [])) // per_row) for _, _, cells in panels for im in range(1, 6))
        h = 28 + max(lines, 1) * (LH + 2)
        body.append(text(M, y + 18, [str(li)], "name") + text(M + 14, y + 18, threats.NAMES[li].split(), "muted"))
        for n, (_, _, cells) in enumerate(panels):
            for im in range(1, 6):
                x, ids, lv = at(n, im), cells.get((li, im), []), threats.level(li * im)
                s = sev[lv.lower()]
                fill, ink, stroke = (s["fill"], s["text"], s["fill"]) if ids else (C["surface"], C["muted"], C["hairline"])
                body.append(f'<rect x="{x:g}" y="{y}" width="{cw:g}" height="{h}" rx="{SVG["radius"]}" fill="{fill}" stroke="{stroke}"/>')
                body.append(f'<text x="{x + 5:g}" y="{y + 17}" style="fill:{ink};font-weight:600">{lv} {li * im}</text>')
                for k, i in enumerate(ids):
                    body.append(f'<text x="{x + 5 + k % per_row * 32:g}" y="{y + 35 + k // per_row * (LH + 2)}" style="fill:{ink}">{i}</text>')
        y += h + gap
    head, about = "", []
    for n, (name, count, cells) in enumerate(panels):
        head += text(at(n, 1), 62, [name], "name") + text(at(n, 1), 79, [count], "muted") + text(at(n, 1), 100, ["Impact"], "muted")
        head += "".join(text(at(n, im) + 5, top - 8, [str(im)], "name") for im in range(1, 6))
        about.append(f"{name}: " + "; ".join(f"likelihood {a}, impact {b}, {threats.level(a * b)}: {', '.join(v)}" for (a, b), v in sorted(cells.items(), reverse=True)))
    total = y + 32
    return "\n".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{total}" viewBox="0 0 {W} {total}" role="img" aria-labelledby="hm-t hm-d">',
        '<title id="hm-t">Risks today and after the planned treatment (fictional organisation)</title>',
        f'<desc id="hm-d">{escape(". ".join(about))}.</desc>',
        f"<style>text{{font-family:{TYPE['family']};font-size:{TYPE['label']}px;fill:{C['ink']}}}.title{{font-size:{TYPE['title']}px;font-weight:600}}"
        f".name{{font-size:{TYPE['body']}px;font-weight:600}}.muted{{fill:{C['muted']}}}</style>",
        f'<rect x="0.5" y="0.5" width="{W - 1}" height="{total - 1}" fill="{C["paper"]}" stroke="{C["hairline"]}"/>',
        text(M, 32, ["Risks today and after the planned treatment"], "title"), text(W - M, 32, ["Fictional organisation"], "muted", "end"),
        text(M, top - 8, ["Likelihood"], "muted"), head, *body,
        text(M, y + 16, ["Cells without an ID hold no risk. The right side shows the plan as if it were finished, not a result."], "muted"), "</svg>"]) + "\n"


HEAD = ("> **Fictional organisation. Portfolio exercise. Not a certification or compliance audit.**\n"
        "> Acme Orbital does not exist. The company, its systems and its gaps were written for this exercise.")


def linker(reg: Register, page: str):
    """Two functions for one of the two pages: an ID as a link, and a text with its IDs as links."""
    own = {r["id"]: (r, "risk-register.md") for r in reg.risks} | {a["id"]: (a, "roadmap.md") for a in reg.actions}
    there = {i: f"{'' if file == page else file}#{anchor(x)}" for i, (x, file) in own.items()}
    there |= {i: f"threat-model.md#{threats.anchor(i, t['title'])}" for i, t in reg.threats.items()}
    there |= {i: f"india-legal-duties.md#{india.anchor(r)}" for i, r in reg.legal.items()}
    ref = lambda i: f"[{i}]({there[i]})" if i in there else i  # noqa: E731
    return ref, lambda s: re.sub(r"\b(?:T?R|L)-\d{2}\b|\bT-\d{3}\b", lambda m: ref(m[0]), " ".join(s.split()))


def drops(reg: Register, r: dict) -> list:
    """What lowers the score of a risk: (threats, change, actions, reason). Threats with the same change share an entry."""
    out = {}
    for kind, i, x in reg.changes(r):
        if kind == "duty":
            continue
        t = reg.threats[i]
        if kind == "states":
            old = next(y["state"] for z in t["routes"] if z["name"] == x["route"] for y in z["steps"] if y["step"] == x["step"])
            what = f"{x['route']}, \"{x['step']}\": {old} → {x['to']}"
        elif kind == "impact":
            what = f"{threats.COLUMNS[x['column']]}: {t['impact'][x['column']][0]} → {x['to']}"
        else:
            what = f"Cause removed, likelihood: {reg.threat(i)['likelihood']} → {reg.threat(i)['likelihood'] - 1}"
        out.setdefault((what, tuple(x["by"]), x["why"]), []).append(i)
    return [(ids, *k) for k, ids in out.items()]


def register_page(reg: Register, system: dict) -> str:
    from build import table
    ref, prose = linker(reg, "risk-register.md")
    many = lambda ids: ", ".join(map(ref, ids)) or "none"  # noqa: E731
    label = {e["id"]: e["label"] for e in system["elements"]}
    gap = lambda g: f"[{g}](controls-assessment.md#{g.lower().replace('.', '')})"  # noqa: E731
    now, after, ranked = reg.tally(reg.current), reg.tally(reg.residual), reg.ranked()
    high = [r["id"] for r in ranked if reg.residual(r)["level"] in ("High", "Critical")]
    home = {t: r["id"] for r in reg.risks for t in r["threats"]}
    spare = [g for g in reg.gaps if not any(g in reg.gaps_of(r) for r in reg.risks)]
    first, ceo, cto = ranked[0], reg.roles["ROLE-CEO"], reg.roles["ROLE-CTO"]

    parts = [
        "<!-- Generated by build/build.py from data/risks.yml, data/roadmap.yml, data/threats.yml, data/controls.yml, data/india.yml and data/profile.yml. Do not edit by hand. -->",
        "# Risk register", HEAD,
        f"This page turns {len(home)} threats and {len(reg.open)} open legal duties into {len(reg.risks)} risks. Each risk has an owner, a treatment, a score today and a score "
        "as if the treatment were finished. The [roadmap](roadmap.md) says what to do first.",
        "## Result",
        "![Two grids of likelihood and impact with the risk IDs in each cell, today on the left and after the planned treatment on the right. The table below has the same content.](img/risk-heat-map.svg)",
        table(["", *now], [["Today", *now.values()], ["After the planned treatment", *after.values()]]),
        f"- **Highest today:** {ref(first['id'])} {first['title']}, {reg.current(first)['level']} with a score of {reg.current(first)['score']}.\n"
        f"- **Still High after the treatment:** {many(high)}. I did not lower a score to make the plan look better. Either the plan grows, or the {ceo} and the {cto} accept these risks in writing.\n"
        f"- **No change in score:** {many(r['id'] for r in ranked if 'unchanged' in r)}. Each of them says why.\n"
        "- The second row is a forecast. Nothing in this plan has been done.",
        table(["Risk", "Title", "Owner", "Today", "After treatment", "Treatment"],
              [[ref(r["id"]), r["title"], reg.roles[r["owner"]], says(reg.current(r)), says(reg.residual(r)), ", ".join(r["options"])] for r in ranked]),
        "## How the scores work",
        "The rules are in the [methodology](methodology.md#7-risk-register), section 7, which I fixed before I assessed anything. In short:",
        "- **Today** is not judged again. It is the likelihood and impact of the threat or duty with the highest score in the risk.\n"
        "- A duty without a matching threat has a likelihood of 2 if it is partly evidenced and 3 if it is not evidenced. Its impact is my judgement, from the regulation column.\n"
        "- **After treatment** uses the same tables. For a deliberate act, the likelihood drops only if a step on the route gets a better control. For any other event it drops by one, and only if a cause is removed. "
        "The impact drops only if one event can do less damage. A duty with its own score drops when an action closes its gap. Each drop names the actions that cause it.\n"
        "- Actions that only help to notice or investigate something do not lower a score.\n"
        "- The build works out every score, level and gap on this page. The judgements and the reasons are typed.",
        "**Limits.** The treatments are planned, not tested, so the second score is my estimate. The order follows risk, not the severity of a control gap, because that severity measures distance from a target and not danger. "
        + prose("T-024 gets the same likelihood as a far more ordinary attack, which I think is too high. Its note in the threat model says why, and it does not set the score of R-19 alone."),
        "## Who may accept what is left",
        "Acme Orbital has no rules of its own for accepting risk (P-042), so this follows the rules I propose in the methodology.",
        table(["Risk", "After treatment", "Who may accept it"], [[ref(r["id"]), f"{(s := reg.residual(r))['level']} {s['score']}", decides(reg, r, s["level"])] for r in ranked]),
        "## Threats not carried forward",
        "The methodology lets me leave out a threat only if it is rated Low, with a reason.",
        table(["Threat", "Title", "Score", "Why"], [[ref(x["id"]), reg.threats[x["id"]]["title"], says(reg.threat(x["id"])), prose(x["why"])] for x in reg.not_carried]),
        "## The risks in detail",
    ]
    for r in ranked:
        s, e, gaps = reg.current(r), reg.residual(r), reg.gaps_of(r)
        parts += [f"### {r['id']} {r['title']}",
                  f"**Today:** {says(s)}, set by {many(s['by'])}. **After treatment:** {says(e)}, set by {many(e['by'])}.",
                  f"**Cause.** {prose(r['cause'])}",
                  f"**Owner:** {reg.roles[r['owner']]}. **Treatment:** {', '.join(r['options'])}.  \n"
                  f"**Elements:** {', '.join(f'{i} {label[i]}' for i in reg.elements(r))}."]
        rows = [[ref(t), reg.threats[t]["title"], says(reg.threat(t)), says(reg.threat(t, c))] for t, c in r["threats"].items()]
        rows += [[ref(i), reg.legal[i]["title"], says(reg.duty(i, x)), says(reg.duty(i, x, True))] for i, x in r["duties"].items() if reg.alone(i)]
        parts.append(table(["Threat or duty", "Title", "Today", "After treatment"], rows))
        if lower := drops(reg, r):
            parts += ["**What lowers the score:**", table(["Threat", "Change", "Action", "Why"], [[many(ids), what, many(by), prose(why)] for ids, what, by, why in lower])]
        if r["duties"]:
            parts += ["**Legal duties:**", table(["Duty", "Title", "Status today", "With these actions", "Action", "Why"], [
                [ref(i), reg.legal[i]["title"], reg.open[i], x["after"], many(x["by"]),
                 prose(x["why"]) + (f" Impact {x['impact'][0]}: {prose(x['impact'][1])}" if "impact" in x else "")] for i, x in r["duties"].items()])]
        if r.get("also"):
            parts.append(f"**Also helps, without changing the score:** {many(r['also'])}.")
        if "unchanged" in r:
            parts.append(f"**Why the score stays the same.** {prose(r['unchanged'])}")
        if "note" in r:
            parts.append(f"**Note.** {prose(r['note'])}")
        if gaps:
            by = {k: [g for g, v in gaps.items() if v == k] for k in reversed(threats.LEVELS)}
            parts.append(f"**Control gaps behind it ({len(gaps)}):** " + "; ".join(f"{k}: {', '.join(map(gap, v))}" for k, v in by.items() if v) + ".")
        else:
            parts.append(f"**No control gap behind it.** {prose(r['no_gap'])}")
    parts += [
        "## Where each threat went",
        "Every threat that applies is in exactly one risk or in the list of threats not carried forward.",
        table(["Threat", "Title", "Level", "Risk"], [[ref(t), x["title"], reg.threat(t)["level"], ref(home[t]) if t in home else "not carried forward"] for t, x in reg.threats.items()]),
        "## Where each legal duty went",
        f"All {len(reg.open)} duties that are in force and open are in at least one risk. The {len(reg.later)} that start later are in the [roadmap](roadmap.md#duties-that-start-later).",
        table(["Duty", "Title", "Status", "Risk"], [[ref(i), reg.legal[i]["title"], s, many(r["id"] for r in reg.risks if i in r["duties"])] for i, s in reg.open.items()]),
        "## Control gaps behind no risk",
        "A risk links to a gap if a threat in it rests on the same facts, or if the legal page links one of its duties to the same control. I named one more by hand. "
        f"{len(spare)} of the {len(reg.gaps)} gaps have no such link. They weaken how the company is run, but no threat or open duty here rests on them:",
        ", ".join(f"{gap(g)} {reg.gaps[g]['severity']}" for g in spare) + "." if spare else "None.",
    ]
    return "\n\n".join(parts) + "\n"


def span(reg: Register, group: str) -> str:
    a, b = GROUPS[group]
    at = lambda n: day(reg.start + datetime.timedelta(n))  # noqa: E731
    return f"{at(a)} to {at(b)}" if b else f"from {at(a)}"


def name(group: str) -> str:
    return "Later" if group == "later" else f"Days {group.replace('-', ' to ')}"


def workload(reg: Register):
    """Working days of an owner's actions in a group, and the owners with the most work first."""
    work = lambda i, g: sum(a["days"] for a in reg.actions if a["owner"] == i and a["group"] == g)  # noqa: E731
    return work, sorted((i for i in reg.roles if any(a["owner"] == i for a in reg.actions)), key=lambda i: -sum(work(i, g) for g in GROUPS))


def capacity(reg: Register) -> str:
    work, order = workload(reg)
    weekdays, second = (sum((reg.start + datetime.timedelta(n)).weekday() < 5 for n in r) for r in (range(91), range(31, 91)))
    return (
        f"Two owners have a heavy load and no team. The IT and Security Lead has no deputy today (P-038), and about half of the role goes to IT support (P-037). The other half is routine security work that goes on. "
        f"The plan adds {work('ROLE-SEC', '0-30') + work('ROLE-SEC', '31-90')} working days in the first 90 days, which have {weekdays} weekdays. "
        "That fits only if TR-45 takes over IT support from day 1, although its score puts it lower in the list. "
        f"The {reg.roles['ROLE-CTO']} has no team either, and gets {work('ROLE-CTO', '31-90')} days of work in the second group, which has {second} weekdays. If one of the two falls behind, the work for May 2027 can be late. "
        f"The {reg.roles[order[0]]} has the most work, {sum(work(order[0], g) for g in GROUPS)} days, and needs the team for it.")


def roadmap_page(reg: Register) -> str:
    from build import table
    ref, prose = linker(reg, "roadmap.md")
    many = lambda ids: ", ".join(map(ref, ids)) or "none"  # noqa: E731
    work, order = workload(reg)
    parts = [
        "<!-- Generated by build/build.py from data/roadmap.yml, data/risks.yml, data/threats.yml, data/india.yml and data/profile.yml. Do not edit by hand. -->",
        "# Roadmap", HEAD,
        f"This page puts the {len(reg.actions)} actions behind the [risk register](risk-register.md) in order. Day 0 is {day(reg.start)}. Nothing here has been done.",
        "## How the order works",
        "The rules are in the [methodology](methodology.md#7-risk-register), section 7:",
        "- The group says when the work **starts**, not when it ends. Work on a Critical risk starts in the first group, and on a High risk no later than the second.\n"
        "- Within a group, the action that treats the risk with the highest score today comes first. If two are equal, the smaller effort comes first.\n"
        f"- Effort: {'. '.join(f'**{k}** is {v}' for k, v in EFFORT.items())}. If the days and the price point to different sizes, the larger one counts.\n"
        "- The severity of a control gap plays no part in the order. It measures distance from a target, not danger.",
        "**Limits.** The efforts are my estimates, and no supplier has given a price.",
        table(["Start", "Dates", "Actions", *EFFORT], [[name(g), span(reg, g), len(x := reg.ordered(g)), *(sum(effort(a) == k for a in x) for k in EFFORT)] for g in GROUPS]),
        "## Is there enough time?",
        "Working days of each owner's actions, by the group in which they start:",
        table(["Owner", *map(name, GROUPS), "All"], [[reg.roles[i], *(work(i, g) or "" for g in GROUPS), sum(work(i, g) for g in GROUPS)] for i in order]),
        prose(capacity(reg)),
    ]
    for g in GROUPS:
        parts += [f"## {name(g)}", f"Dates: {span(reg, g)}.",
                  table(["Order", "Action", "Title", "Owner", "Effort", "Highest score today", "Treats", "Prepares"],
                        [[n, ref(a["id"]), a["title"], reg.roles[a["owner"]], effort(a), f"{reg.top(a)} {threats.level(reg.top(a))}" if reg.top(a) else "no score, later duties only",
                          many(r["id"] for r in reg.treated(a["id"])), many(a.get("duties", []))] for n, a in enumerate(reg.ordered(g), 1)])]
    by_duty = {i: [a for a in reg.ordered() if i in a.get("duties", [])] for i in sorted(reg.later)}
    parts += [
        "## Duties that start later",
        "These duties of the DPDP Act and Rules are not in force yet, so they have no score. They need to be ready on the start date. The build fails if the group of an action ends after that date.",
        table(["Duty", "Title", "Starts on", "Action", "Work starts"],
              [[ref(i), reg.legal[i]["title"], day(reg.legal[i]["start"]), many(a["id"] for a in x), ", ".join(dict.fromkeys(name(a["group"]) for a in x))] for i, x in by_duty.items()]),
        "## The actions in detail",
    ]
    for a in reg.ordered():
        parts += [f"### {a['id']} {a['title']}", prose(a["what"]),
                  f"**Done when:** {prose(a['done'])}  \n**Owner:** {reg.roles[a['owner']]}. **Start:** {name(a['group'])}. **Effort:** {effort(a)}, about {a['days']} working day{'s' * (a['days'] > 1)}. {BUY[a['buy']]}.{' ' + prose(a['size']) if 'size' in a else ''}  \n"
                  f"**Treats:** {many(r['id'] for r in reg.treated(a['id']))}." + (f" **Prepares:** {many(a['duties'])}." if a.get("duties") else "")]
    return "\n\n".join(parts) + "\n"
