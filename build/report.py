"""The report: one HTML file made from the same data as the pages in docs/, and its PDF, printed by headless Chrome or Edge.
The wording is in templates/report.html.j2. Every number in it comes from here, and nothing here judges anything."""
from __future__ import annotations

import base64
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, StrictUndefined
from markupsafe import Markup, escape

import controls
import controls_rating
import india
import risks
import second_rating
import threats
import validate
from diagrams import TOKENS

HTML, PDF = validate.ROOT / "out" / "report.html", validate.ROOT / "out" / "report.pdf"
REPO = "https://github.com/dragonday3/satellite-ground-segment-assessment"
BROWSERS = [os.environ.get("CHROME"), *(f"{root}/{app}" for root in ("C:/Program Files", "C:/Program Files (x86)")
                                        for app in ("Google/Chrome/Application/chrome.exe", "Microsoft/Edge/Application/msedge.exe")),
            shutil.which("google-chrome"), shutil.which("chromium")]
ID = re.compile(r"\b(?:T?R|[LSV])-\d{2}\b|\b[TP]-\d{3}\b|\bAO-\d\b|\bIN-SPACe\b|\bCERT-In\b")      # the last ones only so that no line breaks inside them


def bands() -> dict:
    """The scores that belong to each level, as "low–high"."""
    scores = sorted({a * b for a in range(1, 6) for b in range(1, 6)})
    return {k: f"{(x := [s for s in scores if threats.level(s) == k])[0]}–{x[-1]}" for k in threats.LEVELS}


def numbers(reg: risks.Register, duties: india.Duties, a: controls.Assessment) -> dict:
    """The key numbers. The report and the README both use these."""
    rated = [x for x in map(a.rate, a.rows) if x]
    return {
        "threats": threats.tally(a.threats), "rated": sum(threats.tally(a.threats).values()), "not_rated": len(validate.load("threats.yml")["threats"]) - len(reg.threats),
        "rows": len(a.rows), "scored": len(rated), **controls.tally(rated), "gap_count": sum(controls.tally(rated)["gaps"].values()),
        "duties": duties.tally(), "duty_count": len(duties.rows), "open": len(reg.open), "later": len(reg.later),
        "risks": len(reg.risks), "today": reg.tally(reg.current), "after": reg.tally(reg.residual),
        "actions": len(reg.actions), "first": len(reg.ordered("0-30")), "left_out": len(reg.not_carried),
        "sources": len(duties.sources), "satellites": sum(x["site"] == "orbit" for x in validate.load("profile.yml")["assets"])}


def html() -> str:
    profile, system, data, sparta = (validate.load(f"{x}.yml") for x in ("profile", "system", "threats", "sparta"))
    reg, duties, a = risks.load(), india.load(), controls.load()
    tech = {x["id"]: x for x in sparta["techniques"]}
    known = {x["id"] for x in [*reg.risks, *reg.actions, *duties.rows, *data["threats"]]} | set(duties.sources)
    ref = lambda i: Markup('<a href="#{}">{}</a>').format(i.lower(), i) if i in known else Markup("<span class=id>{}</span>").format(i)  # noqa: E731
    img = lambda n: "data:image/svg+xml;base64," + base64.b64encode((validate.ROOT / "docs" / "img" / f"{n}.svg").read_bytes()).decode()  # noqa: E731

    def lower(r) -> list:
        """What lowers the score of a risk, with the duties that have a score of their own."""
        return risks.drops(reg, r) + [([i], f"Status: {reg.open[i]} → {x['after']}", x["by"], x["why"])
                                      for i, x in r["duties"].items() if reg.alone(i) and x["after"] == "evidenced"]

    def prose(s) -> Markup:
        """Plain text from the data, with its IDs as links and no line break before an arrow's target."""
        return Markup(ID.sub(lambda m: str(ref(m[0])), str(escape(" ".join(str(s).split()).replace(" → ", "\u00a0→\u00a0")))))

    first_days = {}
    for x in reg.ordered("0-30"):
        first_days.setdefault(x["owner"], []).append(x)
    by_function = [(f, name, controls.tally([a.rate(r) for r in a.rows if r["id"].startswith(f) and a.rate(r)])) for f, name in controls.FUNCTIONS.items()]
    ratings, answers = controls_rating.load()
    second = {"threats": second_rating.compare(*second_rating.load(), data["threats"])["rows"],
              "rows": len(ratings["mine"]), "same": sum(m["level"] == answers[m["id"]]["level"] for m in ratings["mine"]), "lowered": len(ratings["later"])}
    work, owners = risks.workload(reg)
    goes = lambda i: [x["id"] for x in reg.risks if i in x["duties"]] + [x["id"] for x in reg.ordered() if i in x.get("duties", [])]  # noqa: E731
    home = {t: r["id"] for r in reg.risks for t in r["threats"]}
    env = Environment(loader=FileSystemLoader(Path(__file__).parent / "templates"), autoescape=True, undefined=StrictUndefined, trim_blocks=True, lstrip_blocks=True)
    return env.get_template("report.html.j2").render(
        c=TOKENS["colors"], sev=TOKENS["severity"], family=TOKENS["type"]["family"], repo=REPO, doc=f"{REPO}/blob/main/docs", img=img,
        n=numbers(reg, duties, a), profile=profile, system=system, reg=reg, duties=duties, a=a, tech=tech, sparta=sparta, data=data,
        ref=ref, refs=lambda ids: Markup(", ").join(map(ref, ids)), prose=prose, day=india.day, bands=bands(), second=second,
        crossed=sum(map(bool, validate.crossings(profile, system).values())), command=sum(bool(f.get("command_path")) for f in system["flows"]),
        first_days=first_days, by_function=by_function, work=work, owners=owners, capacity=risks.capacity(reg), home=home,
        rate=threats.rate, kinds=threats.KINDS, count_kind=lambda k: sum(t["kind"] == k for t in data["threats"]),
        effort=risks.effort, span=risks.span, group_name=risks.name, groups=risks.GROUPS, efforts=risks.EFFORT,
        count_effort=lambda g, k: sum(risks.effort(x) == k for x in reg.ordered(g)), work_all=lambda i: sum(work(i, g) for g in risks.GROUPS), goes=goes,
        lower=lower, maturity=controls.LEVELS, target=controls.TARGET, levels=list(reversed(threats.LEVELS)), statuses=india.STATUSES,
        in_force=india.in_force, ranked_threats=sorted(reg.threats.values(), key=lambda t: (-(r := threats.rate(t))["score"], -r["impact"], t["id"])),
        clocks=sorted(((r, x) for r in duties.rows for x in r.get("clocks", [])), key=lambda x: x[1]["hours"])) + "\n"


def print_pdf() -> None:
    browser = next((x for x in BROWSERS if x and Path(x).exists()), None)
    if not browser:
        raise SystemExit("No Chrome or Edge found. Set CHROME to the program file.")
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        PDF.unlink(missing_ok=True)
        subprocess.run([browser, "--headless=new", "--disable-gpu", f"--user-data-dir={tmp}", "--no-pdf-header-footer", "--generate-pdf-document-outline",
                        f"--print-to-pdf={PDF}", HTML.as_uri()], check=True, capture_output=True, timeout=180)
    if not PDF.exists():
        raise SystemExit("The browser did not write the PDF.")
