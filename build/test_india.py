"""Small checks for the legal duties. Run: py -3.10 build/test_india.py"""
import copy
import datetime
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import india  # noqa: E402
import validate  # noqa: E402

D = india.load()
METHOD = (validate.ROOT / "docs" / "methodology.md").read_text(encoding="utf-8")
PART = {"what": "x", "shown": "yes", "for": ["P-152"], "against": [], "note": "P-152"}


def errs(rid, **change):
    """Errors after changing one row. None removes a field."""
    d = copy.deepcopy(D)
    r = next(x for x in d.rows if x["id"] == rid)
    r.update(change)
    for k in [k for k, v in change.items() if v is None]:
        del r[k]
    return d.check()


def test_rules_match_the_methodology():
    rows = re.findall(r"^\| (\d) \| (Not applicable|Not yet in force|Unclear|Evidenced|Partly evidenced|Not evidenced) \|", METHOD, re.M)
    assert [(int(n), s.lower()) for n, s in rows] == list(enumerate(india.STATUSES, 1))
    assert 'status "partly evidenced" or "not evidenced" (§8) is in at least one risk' in METHOD
    assert 'Duties with status "unclear" are handled as "partly evidenced"' in METHOD


def test_status():
    st = lambda **k: D.status(k)  # noqa: E731
    some, no = {**PART, "shown": "some"}, {**PART, "shown": "no"}
    assert st(parts=[PART, PART]) == "evidenced"
    assert st(parts=[PART, some]) == st(parts=[PART, no]) == st(parts=[some]) == "partly evidenced"
    assert st(parts=[no, no]) == "not evidenced"
    assert st(readings=[]) == "unclear"
    late = D.today + datetime.timedelta(1)
    assert st(start=late, parts=[PART]) == "not yet in force" and st(start=D.today, parts=[PART]) == "evidenced"
    assert st(not_applicable="x", start=late, readings=[]) == "not applicable"      # the order of the methodology


def test_check():
    assert D.check() == [], D.check()
    assert errs("L-04", status="evidenced")                                         # no typed statuses
    assert errs("L-04", sources=["S-19"]) and errs("L-04", sources=["S-99"])        # unverified and unknown source
    assert errs("L-04", where="somewhere") and errs("L-04", law="x")
    assert errs("L-04", checked=datetime.date(2026, 1, 1))
    assert errs("L-04", threats=["T-038"]) and errs("L-04", csf=["PR.XX-1"])        # T-038 does not apply
    assert errs("L-04", notes="See P-999.")
    assert errs("L-04", notes='"' + "word " * 26 + '"')
    assert errs("L-04", parts=[{**PART, "for": []}]) and errs("L-04", parts=[{**PART, "shown": "no"}])
    assert errs("L-04", parts=[{**PART, "against": ["P-134"], "note": "P-152 P-134"}])
    assert errs("L-04", parts=[{**PART, "note": "no fact named"}])
    assert errs("L-04", parts=[{**PART, "for": ["P-134"], "note": "P-134"}])        # a fact that says "not done"
    assert errs("L-07", not_applicable="Because I say so.")
    assert errs("L-31", start=D.today) and errs("L-31", readiness="Nothing.")
    two = lambda *res: [{"says": "x", "source": s, "result": x, "why": "x"} for s, x in zip(("S-10", "S-11"), res)]  # noqa: E731
    row = {"parts": None, "for": [], "against": []}
    assert not errs("L-06", **row, readings=two("evidenced", "partly evidenced"))
    assert errs("L-06", **row, readings=two("evidenced", "evidenced"))              # readings must lead to different results
    assert errs("L-36", sources=["S-20", "S-21"]) and errs("L-04", notes="See S-15.")

    old = copy.deepcopy(D)
    old.laws["spdi"]["until"] = D.today
    assert old.check()                                                              # a law that has ended
    assert india.in_force(D.laws["spdi"], {}) == "until 13 May 2027"


def test_page():
    p = india.page(D)
    assert "not legal advice and not a finding of compliance" in p
    anchors = {re.sub(r"[^\w\- ]", "", h.strip().lower()).replace(" ", "-") for h in re.findall(r"^#+ (.*)$", p, re.M)}
    assert not {a for a in re.findall(r"\]\(#([^)]+)\)", p)} - anchors
    for name in ("controls-assessment.md", "threat-model.md", "methodology.md"):
        there = validate.anchors(validate.ROOT / "docs" / name)
        assert not {a for a in re.findall(rf"\]\({name}#([^)]+)\)", p)} - there, name
    part = p.split("## Duties for the risk register")[1].split("\n## ")[0].split("\nThe ")[0:]
    listed = set(re.findall(r"^\| \[(L-\d\d)\]", "\n".join(part), re.M))
    assert listed == {r["id"] for r in D.rows if D.status(r) in india.REGISTER}
    assert sum(D.tally().values()) == len(D.rows)
    assert all(f"### {r['id']} " in p for r in D.rows)


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
