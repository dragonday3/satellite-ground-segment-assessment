"""Indian legal duties: checks and page. The status of a duty, the summary, the deadlines and the list for the risk register
are worked out here from the judgements in data/india.yml, using docs/methodology.md sections 7.3 and 8."""
from __future__ import annotations

import datetime
import re

import controls
import threats
import validate

STATUSES = ["not applicable", "not yet in force", "unclear", "evidenced", "partly evidenced", "not evidenced"]   # methodology 8, in order
REGISTER = ["unclear", "partly evidenced", "not evidenced"]                                                       # methodology 7.3
SHOWN = {"yes": "shown", "some": "partly shown", "no": "not shown"}
NEEDED = {"id", "law", "title", "duty", "where", "sources", "checked", "csf", "threats"}
KINDS = {"not applicable": {"not_applicable"}, "not yet in force": {"start", "for", "against", "readiness"},
         "unclear": {"readings", "for", "against"}, "parts": {"parts"}}
EXTRA = {"clocks", "keep", "notes", "open"}
FACT = re.compile(r"\bP-\d{3}\b")
QUOTE = re.compile(r'"([^"]*)"|“([^”]*)”')


def day(d) -> str:
    return f"{d.day} {d:%B %Y}"


def texts(x) -> list[str]:
    """Every string inside a row."""
    if isinstance(x, str):
        return [x]
    return [s for v in (x.values() if isinstance(x, dict) else x if isinstance(x, list) else []) for s in texts(v)]


class Duties:
    def __init__(self, data: dict, profile: dict, sources: list, rated: controls.Assessment):
        self.data, self.rows, self.laws = data, data["duties"], {x["id"]: x for x in data["laws"]}
        self.today = data["meta"]["date"]
        self.facts = {f["id"]: f for f in profile["facts"]}
        self.sources = {s["id"]: s for s in sources}
        self.levels = {r["id"]: (rated.rate(r) or {}).get("level") for r in rated.rows}
        self.threats = {t["id"]: t for t in rated.threats}

    def status(self, r: dict) -> str:
        if "not_applicable" in r:
            return "not applicable"
        if r.get("start", self.today) > self.today:
            return "not yet in force"
        if "readings" in r:
            return "unclear"
        shown = {p["shown"] for p in r["parts"]}
        return "evidenced" if shown == {"yes"} else "not evidenced" if shown == {"no"} else "partly evidenced"

    def tally(self, law: str | None = None) -> dict:
        got = [self.status(r) for r in self.rows if law in (None, r["law"])]
        return {s: got.count(s) for s in STATUSES}

    def check(self) -> list[str]:
        errors = []
        err = lambda where, msg: errors.append(f"india.yml {where}: {msg}")  # noqa: E731
        if [r.get("id") for r in self.rows] != [f"L-{n:02d}" for n in range(1, len(self.rows) + 1)]:
            err("duties", "IDs must be L-01, L-02 and so on without gaps")
        for n, r in enumerate(self.rows):
            rid = r.get("id", f"#{n + 1}")
            kind = next((k for k, f in KINDS.items() if f <= set(r)), None)
            if NEEDED - set(r) or kind is None or set(r) - NEEDED - KINDS[kind] - EXTRA:
                err(rid, "needs " + ", ".join(sorted(NEEDED)) + " and the fields of exactly one kind")
                continue
            for s in r["sources"]:
                src = self.sources.get(s)
                if not src or src["status"] != "verified":
                    err(rid, f"{s} is not a verified source")
                elif r["checked"] < src["retrieved_on"]:
                    err(rid, f"was checked before {s} was retrieved")
            if r["law"] not in self.laws or not r["sources"] or not re.search(r"\d", r["where"]):
                err(rid, "needs a known law, a source and an exact place in it")
            for x in set(r["csf"]) - set(self.levels) | set(r["threats"]) - set(self.threats) | set(FACT.findall(" ".join(texts(r)))) - set(self.facts):
                err(rid, f"unknown or not applicable ID {x}")
            cited = " ".join(texts({k: v for k, v in r.items() if k != "open"}))
            if set(re.findall(r"\bS-\d{2}\b", cited)) - set(r["sources"]) or (r["law"] == "dpdp" and re.search(r"\bRules? \d", cited) and "S-22" not in r["sources"]):
                err(rid, "mentions a source or a DPDP Rule that is not in its sources")
            for q in (a or b for s in texts(r) for a, b in QUOTE.findall(s)):
                if len(q.split()) > 25:
                    err(rid, "has a quote of more than 25 words")
            if kind == "not applicable" and not FACT.search(r["not_applicable"]):
                err(rid, "not applicable needs a fact")
            if kind == "not yet in force":
                if r["start"] <= self.today:
                    err(rid, "has started, so it needs parts instead of a readiness note")
                if set(r["for"] + r["against"]) - set(FACT.findall(r["readiness"])):
                    err(rid, "the readiness note must mention the facts it lists")
            if kind == "unclear" and (len(r["readings"]) < 2 or len({x["result"] for x in r["readings"]}) < 2
                                      or {x["result"] for x in r["readings"]} - set(STATUSES[3:]) or {x["source"] for x in r["readings"]} - set(r["sources"])):
                err(rid, "unclear needs two readings from its sources with different results")
            for p in r.get("parts", []):
                if set(p) != {"what", "shown", "for", "against", "note"} or p["shown"] not in SHOWN:
                    err(rid, "a part needs what, shown (yes, some or no), for, against and note")
                elif (p["shown"] == "no") == bool(p["for"]) or (p["shown"] == "yes" and p["against"]):
                    err(rid, f"'{p['what']}' is {SHOWN[p['shown']]}, which does not fit its facts")
                elif set(p["for"] + p["against"]) - set(FACT.findall(p["note"])):
                    err(rid, f"'{p['what']}' must mention the facts it lists")
            for x in [x for p in r.get("parts", [r]) for x in p.get("for", [])]:
                if self.facts.get(x, {}).get("how_often") == "not done":
                    err(rid, f"{x} says something is not done, so it cannot speak for the duty")
        ids = {r.get("id") for r in self.rows}
        for x in self.data["not_confirmed"]:
            if set(x["rows"]) - ids:
                err("not_confirmed", f"unknown rows {sorted(set(x['rows']) - ids)}")
        for x in self.laws.values():
            if x["id"] not in {r.get("law") for r in self.rows} or ({y["source"] for y in x["dates"]} | set(x["sources"])) - set(self.sources):
                err(x["id"], "needs duties and known sources")
            if x.get("until", datetime.date.max) <= self.today:
                err(x["id"], "has ended, so its duties can no longer count as in force")
        return errors


def load() -> Duties:
    return Duties(validate.load("india.yml"), validate.load("profile.yml"), validate.load("sources.yml")["sources"], controls.load())


def in_force(law: dict, r: dict) -> str:
    return f"from {day(r['start'])}" if "start" in r else f"until {day(law['until'])}" if "until" in law else "yes"


def anchor(r: dict) -> str:
    return re.sub(r"[^\w\- ]", "", f"{r['id']} {r['title']}".lower()).replace(" ", "-")


def page(d: Duties) -> str:
    from build import table
    link = lambda r: f"[{r['id']}](#{anchor(r)})"  # noqa: E731
    by_id = {r["id"]: r for r in d.rows}
    L = re.compile(r"\bL-\d{2}\b")
    refs = lambda s: L.sub(lambda m: link(by_id[m[0]]), " ".join(s.split()))  # noqa: E731
    src = lambda ids: ", ".join(f"[{s}]({d.sources[s]['url']})" for s in ids)  # noqa: E731
    csf = lambda i: f"[{i}](controls-assessment.md#{i.lower().replace('.', '')}) (level {d.levels[i]})"  # noqa: E731
    threat = lambda t: f"[{t}](threat-model.md#{threats.anchor(t, d.threats[t]['title'])})"  # noqa: E731
    total = d.tally()
    of = {s: [r for r in d.rows if d.status(r) == s] for s in STATUSES}
    register = [r for s in reversed(REGISTER) for r in of[s]]
    dates = sorted(({**x, "law": law["short"]} for law in d.laws.values() for x in law["dates"]), key=lambda x: x["date"])
    clocks = sorted(((r, c) for r in d.rows for c in r.get("clocks", [])), key=lambda x: x[1]["hours"])
    later = {r["start"] for r in of["not yet in force"]}

    now = [r for r in d.rows if r["law"] == "spdi"]

    def missing(r):
        return "; ".join(p["what"] + (" (partly shown)" if p["shown"] == "some" else "") for p in r["parts"] if p["shown"] != "yes") if "parts" in r else "Depends on the reading, see the row"

    parts = [
        "<!-- Generated by build/build.py from data/india.yml, data/profile.yml, data/sources.yml, data/controls.yml and data/threats.yml. Do not edit by hand. -->",
        "# Indian legal duties",
        "> **Fictional organisation. Portfolio exercise. This is not legal advice and not a finding of compliance or non-compliance.**\n"
        "> Acme Orbital does not exist. The company and its gaps were written for this exercise. I am not a lawyer. For a real company, ask one.",
        f"This page compares the [profile](../data/profile.yml) with {len(d.rows)} duties from Indian rules on space, cyber incidents, geospatial data and personal data. "
        "Each row gives the exact place in the official text, the facts for and against, and a status. The wording of the duties is not official, so read the official text before you rely on one. "
        "Open duties go on to the [risk register](risk-register.md), and duties that start later to the [roadmap](roadmap.md#duties-that-start-later).",
        "## Personal data: what applies now and what starts later",
        table(["", "Until " + day(d.laws["spdi"]["until"]), "From " + day(min(later))],
              [["Law", "Section 43A of the Information Technology Act and the rules of 2011. That the rules end with the section is my reading", "Digital Personal Data Protection Act and Rules"],
               ["What it covers here", "Passwords, which Rule 3 counts as sensitive personal data. Several rules cover all personal data", "All personal data in digital form"],
               ["Duties on this page", f"{len(now)}: {', '.join(map(link, now))}", f"{len(of['not yet in force'])}: {', '.join(map(link, of['not yet in force']))}"],
               ["How they are treated", "Compared with the profile. Open ones go to the risk register", "Start date and a readiness note, no score. They go to the roadmap"]]),
        "CERT-In's duties on incidents and logs apply now, with or without personal data.",
        "## Result",
        table(["Rules", *(s.capitalize() for s in STATUSES), "All"],
              [[law["name"], *d.tally(i).values(), sum(d.tally(i).values())] for i, law in d.laws.items()] + [["**All**", *(f"**{v}**" for v in total.values()), f"**{len(d.rows)}**"]]),
        f"- **In force and open:** {len(register)} duties ({', '.join(f'{total[s]} {s}' for s in REGISTER if total[s])}). They [go to the risk register](#duties-for-the-risk-register).\n"
        f"- **Starting later:** {total['not yet in force']} duties on personal data start on {' and '.join(map(day, sorted(later)))}. They have a readiness note and no score.\n"
        "- **The pattern:** the company holds the main authorisations and has a working contact and form for CERT-In. What is missing is the routine after that: reports to IN-SPACe, logs from the ground station, and somebody who notices when a rule applies. "
        "The profile says that no list of such rules exists (P-044).\n"
        "- **The clearest gap:** " + refs("the company sells images while its registration as a data disseminator is undecided (L-27)."),
        "## How to read a status",
        "The [methodology](methodology.md#8-indian-legal-duties) fixed six statuses before I assessed anything. They are tested in this order, and the first that fits is used:",
        table(["Order", "Status", "Meaning"], [
            [1, "Not applicable", "A fact shows that the duty does not reach the company."],
            [2, "Not yet in force", "The duty starts later. Readiness is described in words, not scored."],
            [3, "Unclear", "Official texts differ, and the readings lead to different results here. Both are given."],
            [4, "Evidenced", "Facts show every part that was checked."],
            [5, "Partly evidenced", "Facts show some parts. The missing ones are named."],
            [6, "Not evidenced", "No fact supports it, or a fact says it is not done."]]),
        "**My own readings.** The methodology leaves these open:\n\n"
        "- If the profile says nothing about a part, I count the part as not shown. That does not mean a real company would fail it.\n"
        "- Some duties start only when something happens, such as an order or a demand. The check is whether the company could do it. The profile need not mention such an event.\n"
        "- Where official texts differ but the result is the same, I keep the status and say so in the row. " + refs("The main case is where logs may be kept (L-06).") + "\n"
        "- The links to controls and threats are my choice. They show where the same weakness appears, and they change no level or rating there.",
        "## What applies when",
        "### Start dates",
        table(["Date", "Rules", "What happens", "Source"],
              [[day(x["date"]) + (" (still to come)" if x["date"] > d.today else ""), x["law"], x["what"], src([x["source"]])] for x in dates]),
        "### Deadlines after an event",
        "Several deadlines can run at the same time for one incident.",
        table(["Event", "Deadline", "Who must be told", "Duty", "In force"],
              [[c["event"], c["limit"], c["tell"], link(r), in_force(d.laws[r["law"]], r)] for r, c in clocks]),
        "### How long to keep things",
        table(["Duty", "What", "How long", "In force"],
              [[link(r), r["title"], r["keep"], in_force(d.laws[r["law"]], r)] for r in d.rows if "keep" in r]),
        "## Duties for the risk register",
        f"The methodology (section 7.3) sends every duty in force that is partly evidenced, not evidenced or unclear to the [risk register](risk-register.md#where-each-legal-duty-went). These are the {len(register)}. An unclear duty is handled like a partly evidenced one.",
        table(["Duty", "Title", "Rules", "Status", "Not fully shown"],
              [[link(r), r["title"], d.laws[r["law"]]["short"], d.status(r), missing(r)] for r in register]),
        f"The {total['not yet in force']} duties that start later go to the [roadmap](roadmap.md#duties-that-start-later) with their start date, not to the register: {', '.join(map(link, of['not yet in force']))}.",
    ]
    for i, law in d.laws.items():
        parts += [f"## {law['name']}", refs(law["about"]), f"Sources: {src(law['sources'])}. In force: {law['force'].replace('in force', 'yes')}."]
        for r in (x for x in d.rows if x["law"] == i):
            s = d.status(r)
            parts += [f"### {r['id']} {r['title']}",
                      f"**Status: {s}**" + (f", starts on {day(r['start'])}" if "start" in r else ""),
                      f"**Duty.** {refs(r['duty'])}\n\n**Where.** {r['where']}. Source {src(r['sources'])}, checked on {day(r['checked'])}."]
            if "parts" in r:
                parts.append(table(["Part", "Result", "What the profile shows", "Facts for", "Facts against"],
                                   [[p["what"], SHOWN[p["shown"]], refs(p["note"]), ", ".join(p["for"]) or "none", ", ".join(p["against"]) or "none"] for p in r["parts"]]))
            elif "readings" in r:
                parts.append(table(["Reading", "Source", "Result here", "Why"], [[refs(x["says"]), src([x["source"]]), x["result"], refs(x["why"])] for x in r["readings"]]))
            elif "readiness" in r:
                parts.append(f"**Readiness.** {refs(r['readiness'])}")
            else:
                parts.append(f"**Why it does not apply.** {refs(r['not_applicable'])}")
            if "for" in r:
                parts.append(f"**Facts for:** {', '.join(r['for']) or 'none'}. **Facts against:** {', '.join(r['against']) or 'none'}.")
            if "notes" in r:
                parts.append(f"**Note.** {refs(r['notes'])}")
            if "open" in r:
                parts.append(f"**Unverified.** {refs(r['open'])}")
            if s != "not applicable":
                parts.append(f"**Controls:** {', '.join(map(csf, r['csf'])) or 'none'}. **Threats:** {', '.join(map(threat, r['threats'])) or 'none'}.")
    unverified = [(s["id"], f) for s in d.sources.values() if "india-layer" in s["used_for"]
                  for f in ([{"claim": s["title"], "unverified_reason": s["unverified_reason"]}] if s["status"] == "unverified" else
                            [f for f in s.get("facts") or [] if f["status"] == "unverified"])]
    parts += [
        "## Duties I left out",
        "I left these out on purpose:",
        table(["What", "Where", "Why"], [[refs(x["what"]), x["where"], refs(x["why"])] for x in d.data["left_out"]]),
        "## What could not be confirmed",
        "Every duty above was read in the official text itself. These points around them stay open. They are marked unverified instead of being filled from other websites:",
        table(["Point", "Rows", "Why it is open"],
              [[x["what"], ", ".join(link(by_id[i]) for i in x["rows"]), refs(x["why"])] for x in d.data["not_confirmed"]]
              + [["See the row", link(r), refs(r["open"])] for r in d.rows if "open" in r]),
        "Facts about the sources that are still unverified:",
        table(["Source", "Point", "Why"], [[src([i]), f["claim"], f["unverified_reason"]] for i, f in unverified]),
        "## Limits",
        "- This is a comparison of texts with a fictional profile. Nobody interviewed anyone or looked at a document of a real company.\n"
        "- Only the parts of each duty that the profile can speak to were checked. A real review would look at more.\n"
        "- Other Indian laws can apply to such a company, for example the rest of the Information Technology Act and laws on telecommunications, employment, exports and tax. They are outside this page.\n"
        f"- The texts are as they stood on {day(d.today)}. Rules change, so check the dates before you use this.",
    ]
    return "\n\n".join(parts) + "\n"
