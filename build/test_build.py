"""Small checks for the system model and the diagrams. Run: py -3.10 build/test_build.py"""
import copy
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build  # noqa: E402
import diagrams  # noqa: E402
import validate  # noqa: E402

PROFILE, SYSTEM = validate.load("profile.yml"), validate.load("system.yml")


def serrs(change):
    """Errors after one change to a copy of the real system model."""
    s = copy.deepcopy(SYSTEM)
    change(s)
    return validate.validate_system(PROFILE, s)


# Pinned on purpose: a change to either of these is a change to the model and needs a second look.
COMMAND_PATH = "DF-01 DF-02 DF-03 DF-04 DF-05 DF-06 DF-07 DF-15 DF-16 DF-25 DF-33 DF-39".split()
VIA = {"A-07": "DF-04 DF-05 DF-12 DF-13 DF-14 DF-32 DF-34 DF-37".split(), "A-22": "DF-01 DF-34 DF-35 DF-36 DF-39".split()}


def test_pinned():
    assert [f["id"] for f in SYSTEM["flows"] if f.get("command_path")] == COMMAND_PATH
    via = {}
    for f in SYSTEM["flows"]:
        for x in f.get("via", []):
            via.setdefault(x, []).append(f["id"])
    assert via == VIA, via


def test_system():
    assert serrs(lambda s: None) == [], serrs(lambda s: None)
    assert serrs(lambda s: s["elements"].pop(0))                           # asset without an element
    assert serrs(lambda s: s["elements"][0].update(ref="A-99"))
    assert serrs(lambda s: s["flows"].pop())                               # flow not modelled
    assert serrs(lambda s: s["flows"][24].update(command_path=False))      # A-16 then has no command flow
    assert serrs(lambda s: s["flows"][7].update(via=["A-99"]))
    assert serrs(lambda s: s["flows"][19].update(command_path=True))       # DF-20 does not run between command assets
    assert serrs(lambda s: s["boundaries"][0].update(basis=["P-999"]))
    assert serrs(lambda s: s["boundaries"][1]["inside"].pop())             # asset outside every boundary
    assert serrs(lambda s: s["boundaries"][0]["inside"].append("E-04"))    # overlap without nesting
    assert serrs(lambda s: s["boundaries"][0].update(why="high risk"))     # no ratings in this file
    assert serrs(lambda s: s["elements"][0].update(severity="High"))
    assert serrs(lambda s: s["boundaries"][5].update(run_by="V-05"))       # not the supplier the basis names
    assert serrs(lambda s: s["boundaries"][0].update(basis=["P-087"]))     # a fact about other assets
    assert serrs(lambda s: s["flows"][0].update(command_path="no"))
    assert serrs(lambda s: s["flows"][7].update(short=""))
    c = validate.crossings(PROFILE, SYSTEM)
    assert c["DF-07"] == ["TB-01", "TB-02"] and c["DF-05"] == [] and c["DF-20"] == ["TB-04"], c


def test_diagrams():
    m = diagrams.Model(PROFILE, SYSTEM)
    found = diagrams.coverage(m) + [p for n, d in diagrams.DIAGRAMS.items() for p in diagrams.problems(n, d, m)]
    assert not found, "\n" + "\n".join(found)
    for n in diagrams.DIAGRAMS:
        ET.fromstring(diagrams.render(n, m))                               # well-formed
    # The checks notice a label on a line, a reversed flow and a box across a boundary.
    for change in (lambda d: d["edges"][0].update(at=(d["edges"][0]["points"][0][0], 200)),
                   lambda d: d["edges"][0].update(a=d["edges"][0]["b"], b=d["edges"][0]["a"]),
                   lambda d: d["nodes"]["ant"].update(y=200),
                   lambda d: d["nodes"]["srv"].update(refs=["A-06", "A-25"])):     # partly on the command path
        d = copy.deepcopy(diagrams.DIAGRAMS["dfd-ground"])
        change(d)
        assert diagrams.problems("x", d, m)


def contrast(a, b):
    def lum(c):
        v = [int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        v = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in v]
        return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]
    x, y = sorted((lum(a), lum(b)), reverse=True)
    return (x + 0.05) / (y + 0.05)


def test_tokens():
    c, sev = diagrams.C, diagrams.TOKENS["severity"]
    for bg in ("paper", "surface", "surface-strong", "accent-soft"):
        for fg in ("ink", "muted"):
            assert contrast(c[fg], c[bg]) >= 4.5, (fg, bg)
        for line in ("line", "accent", "muted"):
            assert contrast(c[line], c[bg]) >= 3, (line, bg)
    for name, s in sev.items():
        assert contrast(s["fill"], s["text"]) >= 4.5, name
    steps = [contrast(sev[k]["fill"], "#000000") for k in ("low", "medium", "high", "critical")]
    assert steps == sorted(steps, reverse=True)                            # darker as severity rises


if __name__ == "__main__":
    test_pinned()
    test_system()
    test_tokens()
    test_diagrams()
    assert build.stale() == [], f"run build/build.py: {build.stale()}"
    print("ok")
