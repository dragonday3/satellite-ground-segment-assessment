"""Small checks for the risk register and the roadmap. Run: py -3.10 build/test_risks.py"""
import copy
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import risks  # noqa: E402
import threats  # noqa: E402
import validate  # noqa: E402

REG = risks.load()
SYSTEM = validate.load("system.yml")
METHOD = (validate.ROOT / "docs" / "methodology.md").read_text(encoding="utf-8")
KNOWN = set(validate.REF.findall(" ".join(p.read_text(encoding="utf-8") for p in (validate.ROOT / "data").glob("*.yml"))))


def errs(change):
    """Errors after one change to a copy of the register."""
    reg = copy.deepcopy(REG)
    change(reg)
    return reg.check(SYSTEM, KNOWN)


def risk(reg, rid):
    return next(r for r in reg.risks if r["id"] == rid)


def action(reg, aid):
    return next(a for a in reg.actions if a["id"] == aid)


def test_rules_match_the_methodology():
    assert 'its likelihood is fixed at 2 for "partly evidenced" and 3 for "not evidenced"' in METHOD
    assert "If two tie, the one with the higher impact is used" in METHOD and "it drops by at most 1" in METHOD
    assert "Actions are grouped into 0–30, 31–90 and 91–180 days, and later" in METHOD
    assert "**S** is up to 5 working days with nothing to buy, **M** is up to 30 working days or INR 5 lakh, and **L** is more than that" in METHOD
    assert all(f"**{o}** (" in METHOD or f"**{o}**." in METHOD for o in risks.OPTIONS)


def test_scores():
    s = risks.scored
    assert risks.highest([s(4, 3, "a"), s(3, 4, "b")])["from"] == "b"               # a tie goes to the higher impact
    assert risks.highest([s(2, 5, "a"), s(4, 3, "b")])["from"] == "b"
    for r in REG.risks:
        now, after = REG.current(r), REG.residual(r)
        assert now["score"] >= max([threats.rate(REG.threats[t])["score"] for t in r["threats"]], default=0)
        assert after["likelihood"] <= now["likelihood"] and after["impact"] <= now["impact"]
    t = REG.threat("T-029", {"cause": {}})
    assert (t["likelihood"], REG.threat("T-029")["likelihood"]) == (2, 3)
    assert threats.rate(REG.threats["T-014"])["score"] == 20                        # working out a residual leaves the threat alone


def test_nothing_is_dropped():
    assert errs(lambda g: None) == [], errs(lambda g: None)
    assert errs(lambda g: risk(g, "R-07")["threats"].pop("T-029"))                  # a threat in no risk
    assert errs(lambda g: risk(g, "R-07")["threats"].update({"T-008": {}}))         # a threat in two risks
    assert errs(lambda g: g.not_carried.clear())
    left = errs(lambda g: (risk(g, "R-06")["threats"].pop("T-010"), g.not_carried.append({"id": "T-010", "why": "x"})))
    assert left == ["risks.yml T-010: only a threat rated Low may be left out, with a reason"], left
    assert errs(lambda g: risk(g, "R-22")["duties"].pop("L-29"))                    # an open duty in no risk
    assert errs(lambda g: action(g, "TR-36").pop("duties"))                         # a later duty not in the roadmap
    assert errs(lambda g: risk(g, "R-22")["duties"].update({"L-31": risk(g, "R-22")["duties"]["L-29"]}))    # not in force yet


def test_drops():
    change = lambda rid, t, **c: lambda g: risk(g, rid)["threats"].update({t: c})  # noqa: E731
    why = {"by": ["TR-14"], "why": "x"}
    assert errs(change("R-08", "T-001", cause=why))                                 # a cause is not for deliberate acts
    assert errs(change("R-07", "T-029", states=[{"route": "x", "step": "x", "to": "Controlled", **why}]))
    assert errs(change("R-07", "T-029", impact=[{"column": "money", "to": 2, **why}]))     # not lower than today
    assert errs(change("R-07", "T-029", impact=[{"column": "money", "to": 1, **why}]))     # another column keeps the score
    assert errs(change("R-07", "T-029", cause={"by": [], "why": "x"}))              # no action named
    assert errs(change("R-07", "T-029", cause={"by": ["TR-99"], "why": "x"}))
    assert errs(lambda g: risk(g, "R-14").pop("unchanged")) and errs(lambda g: risk(g, "R-07").update(unchanged="x"))
    assert errs(lambda g: risk(g, "R-14").pop("gaps")) and errs(lambda g: risk(g, "R-07").update(no_gap="x"))     # R-14 has no other gap
    assert errs(lambda g: risk(g, "R-08").pop("note"))                              # T-001 is High and stays as it is
    assert errs(lambda g: risk(g, "R-21")["duties"]["L-27"].pop("impact"))
    assert errs(lambda g: risk(g, "R-07").update(owner="ROLE-X")) and errs(lambda g: risk(g, "R-07").update(options=["ignore"]))


def test_roadmap():
    order = [(list(risks.GROUPS).index(a["group"]), -REG.top(a), "SML".index(risks.effort(a))) for a in REG.ordered()]
    assert order == sorted(order) and len(order) == len(REG.actions)
    late = lambda rid, group: lambda g: [a.update(group=group) for a in g.actions if a["id"] in g.used(risk(g, rid))]  # noqa: E731
    assert any("Critical risk" in e for e in errs(late("R-01", "31-90")))           # Critical starts in the first group
    assert any("High risk" in e for e in errs(late("R-20", "91-180")))              # High no later than the second
    size = lambda days, buy: risks.effort({"days": days, "buy": buy})  # noqa: E731
    assert [size(5, "none"), size(6, "none"), size(1, "small"), size(30, "small"), size(31, "none"), size(1, "large")] == list("SMMMLL")
    assert {r["id"] for r in REG.risks if REG.residual(r)["score"] >= 10} == {r["id"] for r in REG.treated("TR-46")}     # someone decides about what stays High
    assert errs(lambda g: action(g, "TR-39").update(group="91-180"))                # would end after the duties start
    assert errs(lambda g: action(g, "TR-39").update(buy="much")) and errs(lambda g: action(g, "TR-39").pop("done"))

    days = sum(a["days"] for a in REG.actions if a["owner"] == "ROLE-SEC" and a["group"] in ("0-30", "31-90"))
    assert days <= 65 / 2                                                           # the page says it fits into the half that TR-45 frees
    assert sum(len(r.get("gaps", [])) for r in REG.risks) == 1                      # the page says one gap is named by hand


def test_pages():
    pages = {"risk-register.md": risks.register_page(REG, SYSTEM), "roadmap.md": risks.roadmap_page(REG)}
    own = {n: {re.sub(r"[^\w\- ]", "", h.strip().lower()).replace(" ", "-") for h in re.findall(r"^#+ (.*)$", p, re.M)} for n, p in pages.items()}
    for name, p in pages.items():
        for file, a in set(re.findall(r"\]\(([\w-]*(?:\.md)?)#([^)]+)\)", p)):
            assert a in (own.get(file or name) or validate.anchors(validate.ROOT / "docs" / file)), (name, file, a)
    p = pages["risk-register.md"]
    assert all(f"### {r['id']} " in p for r in REG.risks) and all(f"### {a['id']} " in pages["roadmap.md"] for a in REG.actions)
    went = p.split("## Where each threat went")[1].split("\n## ")[0]
    assert set(re.findall(r"^\| \[(T-\d{3})\]", went, re.M)) == set(REG.threats)


def test_heat_map():
    svg = risks.heat_map(REG)
    root = ET.fromstring(svg)
    ns = "{http://www.w3.org/2000/svg}"
    shown = [t.text for t in root.iter(f"{ns}text") if re.fullmatch(r"R-\d{2}", t.text or "")]
    assert sorted(shown) == sorted(2 * [r["id"] for r in REG.risks])                # each risk once in each grid
    cells = [t.text for t in root.iter(f"{ns}text") if re.fullmatch(r"(Low|Medium|High|Critical) \d+", t.text or "")]
    assert len(cells) == 50                                                         # the level is a word in every cell
    for s in risks.TOKENS["severity"].values():
        lum = [sum(w * ((c / 12.92) if c <= .03928 else ((c + .055) / 1.055) ** 2.4) for w, c in zip((.2126, .7152, .0722), (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))))
               for h in (s["fill"], s["text"])]
        assert (max(lum) + .05) / (min(lum) + .05) >= 4.5                           # WCAG AA


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
