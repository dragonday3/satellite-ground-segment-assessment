"""Small checks for the controls assessment. Run: py -3.10 build/test_controls.py"""
import copy
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import controls  # noqa: E402
import controls_rating  # noqa: E402
import validate  # noqa: E402
from diagrams import TOKENS  # noqa: E402

A = controls.load()
METHOD = (validate.ROOT / "docs" / "methodology.md").read_text(encoding="utf-8")
ROW = {"id": "PR.DS-1", "shows": ["P-093"], "against": [], "why": "x"}


def errs(rid, **change):
    """Errors after changing one row. None removes a field."""
    a = copy.deepcopy(A)
    r = next(x for x in a.rows if x["id"] == rid)
    r.update(change)
    for k in [k for k, v in change.items() if v is None]:
        del r[k]
    return a.check()


def test_rules_match_the_methodology():
    for n, name in enumerate(controls.LEVELS):
        assert f"| {n} | {name} |" in METHOD
    assert [m.lower() for m in re.findall(r"^\d\. \*\*(\w+)\.\*\* It|^\d\. \*\*Evidence", METHOD, re.M) if m] == controls.CONDITIONS[:3]
    assert "The target is level 3 for every applicable subcategory" in METHOD
    assert "shortfall 1 is **Low**, 2 is **Medium**, 3 is **High**" in METHOD
    scope = {"company": 0, "people": 0, "suppliers": 0, "assets": 0}
    for i in A.csf:
        scope[controls.scope_type(i)] += 1
    # 4 BE, 4 GV, 3 RM, 5 + 2 + 2 + 3 in RS and RC, 1 AM, 5 RA, 2 IP; 5 AT and 1 IP; 5 SC; the rest
    assert scope == {"company": 31, "people": 6, "suppliers": 5, "assets": 66}, scope
    assert all(controls.scope_type(i) == "assets" for i in ("ID.BE-5", "ID.RA-1", "RS.RP-1", "RS.AN-1", "RC.RP-1", "DE.DP-2"))


def test_rating():
    rate = lambda **k: A.rate({**ROW, **k})  # noqa: E731
    fail = {"coverage": "x"}
    assert (rate(shows=[])["level"], rate(shows=[])["severity"]) == (0, "Critical")             # 3 short, one step up
    assert (rate(fails=fail)["level"], rate(fails=fail)["severity"]) == (1, "High")
    assert (rate(unit="cloud", fails=fail)["level"], rate(unit="cloud", fails=fail)["severity"]) == (2, "Medium")
    every = [{"assets": controls.SITES, "facts": ["P-093"]}]
    assert (rate(unit="cloud", covered=every)["level"], rate(unit="cloud", covered=every)["severity"]) == (3, None)
    off = [i for i, x in A.assets.items() if x["command_path"]]
    r = rate(unit="cloud", fails=fail, covered=[{"assets": off, "facts": ["P-093"]}])
    assert r["severity"] == "Low" and not r["step"] and r["affected"]                          # nothing affected on the command path
    assert A.rate({**ROW, "id": "PR.IP-8", "shows": []})["severity"] == "High"                 # company scope never gets the step
    assert not any(x["site"] == "orbit" for x in A.assets.values())


def test_check():
    assert A.check() == [], A.check()
    assert errs("PR.AC-1", level=3)                                              # no typed levels
    assert errs("PR.AC-1", severity="Low")
    assert errs("PR.AC-1", shows=["P-999"])
    assert errs("PR.AC-1", fails=None)                                           # level 3 without full coverage
    assert errs("PR.AC-1", unit="station")                                       # not a whole unit in the facts
    assert errs("PR.AC-5", unit="office")
    assert errs("PR.AC-1", against=[])                                           # a reason uses facts that are not listed
    assert errs("ID.RM-2", shows=["P-042"])                                      # "not done" cannot show a practice
    assert errs("ID.GV-1", unit="Nobody")
    assert errs("PR.DS-1", covered=[{"assets": ["A-06"], "facts": ["P-093"]}])   # the fact is not about that asset
    assert errs("PR.AC-2", unlink={"T-001": "x"})
    a = copy.deepcopy(A)
    a.rows.pop(5)
    assert a.check()                                                             # nothing is dropped quietly
    a = copy.deepcopy(A)
    a.rows[0] = {"id": "ID.AM-1", "not_applicable": "There is no need."}
    assert a.check()                                                             # no fact


def test_links():
    for r in A.rows:
        for t in A.rate(r)["threats"]:
            helps = next(x["helps"] for x in A.threats if x["id"] == t)
            assert set(helps) & set(r["against"])


def test_second_rating():
    data, theirs = controls_rating.load()
    assert controls_rating.check(data, theirs, A) == [], controls_rating.check(data, theirs, A)
    assert controls_rating.check({**data, "settled": data["settled"][1:]}, theirs, A)      # a difference left out
    assert controls_rating.check({**data, "seed": "another"}, theirs, A)                   # a different draw
    assert controls_rating.check({**data, "later": data["later"][1:]}, theirs, A)          # a changed level not listed
    a = copy.deepcopy(A)
    next(r for r in a.rows if r["id"] == "RC.CO-1")["fails"].pop("evidence")
    assert controls_rating.check(data, theirs, a)                                          # controls.yml lost the settled value
    for r in A.rows:                                                                       # both ways to a severity agree
        now = {"id": r["id"], **controls_rating.current(A, r)}
        assert controls_rating.severity(A, now) == A.rate(r)["severity"], r["id"]


def test_readme():
    reached = any(A.rate(r)["level"] >= controls.TARGET for r in A.rows)
    assert ("no row reaches it" in (validate.ROOT / "README.md").read_text(encoding="utf-8")) != reached


def test_chart():
    svg = controls.chart(A)
    ET.fromstring(svg)
    body = svg.split("</desc>")[1]
    squares = re.findall(r'font-weight:600">(\d)</text>', body)
    key = len([n for n in range(6) if n <= 3 or controls.tally(list(map(A.rate, A.rows)))["levels"][n]])
    assert len(squares) == len(A.rows) + key

    def light(h):
        v = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        return sum(w * (x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4) for w, x in zip((0.2126, 0.7152, 0.0722), v))
    ramp = [(light(x["fill"]), light(x["text"])) for x in TOKENS["maturity"]]
    assert all((max(p) + 0.05) / (min(p) + 0.05) >= 4.5 for p in ramp)           # AA contrast
    assert [p[0] for p in ramp] == sorted((p[0] for p in ramp), reverse=True)    # darker with every level


if __name__ == "__main__":
    test_rules_match_the_methodology()
    test_rating()
    test_check()
    test_links()
    test_second_rating()
    test_readme()
    test_chart()
    print("ok")
