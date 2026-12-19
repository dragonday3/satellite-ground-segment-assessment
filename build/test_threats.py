"""Small checks for the threat ratings. Run: py -3.10 build/test_threats.py"""
import copy
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import second_rating  # noqa: E402
import threats  # noqa: E402
import validate  # noqa: E402

PROFILE, SYSTEM, DATA, SPARTA = (validate.load(f"{n}.yml") for n in ("profile", "system", "threats", "sparta"))
METHOD = (validate.ROOT / "docs" / "methodology.md").read_text(encoding="utf-8")


def errs(change):
    d = copy.deepcopy(DATA)
    change(d["threats"])
    return threats.check(PROFILE, SYSTEM, d, SPARTA)


def test_tables_match_the_methodology():
    for cls, row in threats.LIKELIHOOD.items():
        cells = " | ".join(f"{n} {threats.NAMES[n]}" for n in row)
        assert f"| Class {cls} | {cells} |" in METHOD, cls
    assert "I use 3 for equipment, software or supplier failures and for mistakes, and 2 for natural events" in METHOD
    for low, high, name in re.findall(r"^\| (\d+)–(\d+) \| (\w+) \|$", METHOD, re.M):
        assert threats.level(int(low)) == threats.level(int(high)) == name
    assert len(re.findall(r"^\| \d+–\d+ \| \w+ \|$", METHOD, re.M)) == 4


def test_rating():
    step = lambda c, s: {"step": "x", "class": c, "state": s, "why": "P-001"}  # noqa: E731
    r = threats.route({"steps": [step("A", "Controlled"), step("C", "Open")]})
    assert (r["class"], r["state"], r["likelihood"]) == ("C", "Controlled", 1)      # hardest step, best-controlled step
    t = {"kind": "deliberate", "impact": {"satellites": [2, "x"], "data": [4, "x"]},
         "routes": [{"steps": [step("B", "Partial")]}, {"steps": [step("A", "Partial")]}]}
    assert threats.rate(t)["score"] == 16 and threats.rate(t)["level"] == "High"    # likeliest route, highest column
    assert threats.rate({"kind": "natural", "impact": {"money": [5, "x"]}})["score"] == 10
    assert threats.rate({"kind": "not applicable"}) is None


def test_check():
    assert errs(lambda t: None) == [], errs(lambda t: None)
    assert errs(lambda t: t[0].update(likelihood=2))                  # no typed ratings
    assert errs(lambda t: t[0].update(level="Low"))
    assert errs(lambda t: t[0].update(sparta=["IA-9999"]))
    assert errs(lambda t: t[0]["helps"].append("P-999"))
    assert errs(lambda t: t[0].update(limits=[]))                     # facts on both sides
    assert errs(lambda t: t[0]["limits"].remove("P-118"))             # cited in a step but not listed
    assert errs(lambda t: t[0]["routes"][0]["steps"][0].update(state="Closed"))
    assert errs(lambda t: t[0]["impact"].update(satellites=[6, "x"]))
    assert errs(lambda t: t[0]["impact"].update(satellites=[5]))      # no reason
    assert errs(lambda t: t[-1].update(reason="It cannot happen."))   # no fact
    assert errs(lambda t: t.pop(3))                                   # nothing is dropped quietly


def test_second_rating():
    data, theirs = second_rating.load()
    check = lambda d, t=DATA["threats"]: second_rating.check(d, theirs, t)  # noqa: E731
    assert check(data) == [], check(data)
    assert check({**data, "settled": data["settled"][1:]})            # a difference left out
    assert check({**data, "seed": "another"})                         # a different draw
    t = copy.deepcopy(DATA["threats"])
    t[2]["impact"]["money"][0] = 2
    assert check(data, t)                                             # threats.yml no longer holds the settled value


def test_matrix():
    svg = threats.matrix(DATA["threats"])
    ET.fromstring(svg)
    body = svg.split("</desc>")[1]
    for t in DATA["threats"]:
        assert body.count(t["id"]) == (threats.rate(t) is not None), t["id"]
    assert all(len(re.findall(rf">{lv} \d+<", body)) for lv in threats.LEVELS)      # the level is a word in every cell


if __name__ == "__main__":
    test_tables_match_the_methodology()
    test_rating()
    test_check()
    test_second_rating()
    test_matrix()
    print("ok")
