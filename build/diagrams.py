"""Data-flow diagrams as SVG. IDs, flow directions, the command path and the names of single elements come from
the YAML data, colours and main sizes from the token block in DESIGN.md. Positions, and the names of boxes and
arrows that stand for several elements or flows, are written here.

problems() checks each drawing against the data and for text that touches something.
"""
from __future__ import annotations

import math
import re
from pathlib import Path
from xml.sax.saxutils import escape

import yaml

ROOT = Path(__file__).resolve().parent.parent
TOKENS = yaml.safe_load((ROOT / "DESIGN.md").read_text(encoding="utf-8").split("---")[1])
C, TYPE, SVG = TOKENS["colors"], TOKENS["type"], TOKENS["svg"]
LH = TYPE["line-height"]
W, M = SVG["width"], SVG["margin"]


def node(refs, x, y, w, h, label=None):
    return {"refs": refs.split(), "x": x, "y": y, "w": w, "h": h, "label": label}


def edge(a, b, flows, points, at, wrap=14, anchor="start", text=None):
    """at: position of the first text line. text: replaces the data label (overview only, where flows are merged)."""
    return {"a": a, "b": b, "flows": flows.split(), "points": points, "at": at, "wrap": wrap, "anchor": anchor,
            "text": text}


# boundaries: x, y, width, height and, where the full label would touch a line, a shorter label and its x position.
SAT = "A-01 A-02 A-03"

DIAGRAMS = {
    "dfd-overview": {
        "title": "Acme Orbital: system overview",
        "height": 912,
        "overview": True,
        "nodes": {
            "sat": node(SAT, 306, 92, 494, 42, "Satellites AO-1, AO-2, AO-3"),
            "stn": node("A-04 A-05 A-06 A-07", 306, 262, 238, 88, "Antennas, modems, control server, network"),
            "bak": node("A-21", 616, 262, 184, 88),
            "v07": node("V-07", 24, 244, 160, 58),
            "ofc": node("A-11 A-17 A-22", 36, 462, 136, 72, "Workstations, laptops, office network"),
            "cod": node("A-16", 36, 600, 136, 80),
            "mis": node("A-08 A-09 A-10", 306, 462, 204, 178, "Mission control, planning, key store"),
            "img": node("A-12 A-13", 612, 462, 176, 52, "Image pipeline, imagery archive"),
            "log": node("A-19 A-20", 334, 682, 148, 52, "Logs and backups"),
            "por": node("A-14", 612, 594, 176, 78),
            "v03": node("V-03", 24, 822, 160, 66),
            "idp": node("A-15 A-23", 302, 822, 128, 66, "Sign-in, email, documents"),
            "sur": node("EXT-02", 452, 822, 112, 66),
            "cus": node("EXT-01", 580, 822, 108, 66),
            "bil": node("A-24", 708, 822, 96, 66, "Customer records"),
        },
        "boundaries": {
            "TB-01": (290, 66, 526, 80), "TB-02": (290, 236, 270, 126, "Own station", 411), "TB-06": (600, 236, 216, 126, ""),
            "TB-03": (290, 434, 526, 314), "TB-04": (598, 566, 204, 118), "TB-05": (24, 434, 160, 112, "Office"),
            "TB-08": (24, 572, 160, 120, ""), "TB-07": (290, 796, 152, 102, "Identity", 328), "TB-09": (698, 796, 118, 102, ""),
        },
        "bands": [(24, 152, 792, 78, "Link segment", "radio only", 36, 184)],
        "edges": [
            edge("stn", "sat", "DF-07", [(322, 262), (322, 134)], (332, 186), text="commands"),
            edge("sat", "stn", "DF-08 DF-09 DF-10", [(402, 134), (402, 262)], (411, 186), text="telemetry, imagery, beacon"),
            edge("bak", "sat", "DF-16", [(654, 262), (654, 134)], (664, 186), text="commands"),
            edge("sat", "bak", "DF-17", [(732, 134), (732, 262)], (741, 186), 11, text="telemetry, imagery"),
            edge("v07", "stn", "DF-32", [(184, 284), (306, 284)], (190, 276), text="remote support"),
            edge("ofc", "stn", "DF-34", [(150, 462), (150, 334), (306, 334)], (158, 374), 16, text="station operation and upkeep"),
            edge("mis", "stn", "DF-04", [(384, 462), (384, 350)], (374, 392), anchor="end", text="commands"),
            edge("stn", "mis", "DF-13", [(412, 350), (412, 462)], (420, 392), text="telemetry"),
            edge("stn", "img", "DF-14", [(530, 350), (530, 488), (612, 488)], (538, 480), text="imagery"),
            edge("mis", "bak", "DF-15", [(496, 462), (496, 378), (640, 378), (640, 350)], (562, 394), text="commands"),
            edge("bak", "mis", "DF-18", [(700, 350), (700, 404), (507, 404), (507, 462)], (562, 420), text="telemetry"),
            edge("bak", "img", "DF-18", [(744, 350), (744, 462)], (752, 392), text="imagery"),
            edge("ofc", "mis", "DF-01 DF-33 DF-39", [(172, 516), (306, 516)], (190, 494), 14, text="commands, approvals"),
            edge("ofc", "cod", "DF-35", [(104, 534), (104, 600)], (112, 562), text="code"),
            edge("cod", "mis", "DF-25", [(172, 612), (306, 612)], (190, 590), 14, text="flight software"),
            edge("cod", "mis", "DF-26", [(172, 632), (306, 632)], (190, 648), 14, text="ground software"),
            edge("mis", "log", "DF-28 DF-29", [(408, 640), (408, 682)], (398, 665), anchor="end", text="copies"),
            edge("por", "mis", "DF-20", [(612, 620), (510, 620)], (520, 612), text="requests"),
            edge("img", "por", "DF-22", [(764, 514), (764, 594)], (755, 542), anchor="end", text="products"),
            edge("cus", "por", "DF-19", [(628, 822), (628, 672)], (619, 776), anchor="end", text="requests"),
            edge("por", "cus", "DF-23", [(660, 672), (660, 822)], (669, 776), text="products"),
            edge("por", "bil", "DF-31", [(756, 672), (756, 822)], (764, 776), text="orders"),
            edge("idp", "mis", "DF-27", [(318, 822), (318, 640)], (326, 772), text="staff sign-in"),
            edge("idp", "v03", "DF-30", [(302, 852), (184, 852)], (192, 828), 10, text="telemetry extracts"),
            edge("sur", "mis", "DF-24", [(496, 822), (496, 640)], (488, 789), anchor="end", text="orbit data"),
        ],
    },
    "dfd-ground": {
        "title": "Space, link and ground stations",
        "height": 878,
        "nodes": {
            "sat": node(SAT, 44, 92, 752, 42, "Satellites AO-1, AO-2, AO-3"),
            "ant": node("A-04", 44, 284, 500, 44),
            "mod": node("A-05", 44, 396, 120, 420),
            "dev": node("A-25", 262, 344, 172, 64),
            "srv": node("A-06", 262, 466, 130, 282),
            "vpn": node("A-07", 454, 372, 90, 444),
            "bak": node("A-21", 616, 284, 184, 44),
            "mcs": node("A-08", 690, 444, 126, 94),
            "pip": node("A-12", 690, 552, 126, 56),
            "lap": node("A-17", 690, 622, 126, 56),
            "idp": node("A-15", 690, 688, 126, 66),
            "v07": node("V-07", 690, 764, 126, 66),
        },
        "boundaries": {"TB-01": (24, 66, 792, 80), "TB-02": (24, 256, 540, 576), "TB-06": (580, 256, 236, 84, "")},
        "bands": [(24, 154, 540, 96, "E-26", "own radio link", 32, 176), (580, 154, 236, 96, "E-27", "backup link", 586, 176)],
        "edges": [
            edge("ant", "sat", "DF-07", [(206, 284), (206, 134)], (216, 200)),
            edge("sat", "ant", "DF-08", [(304, 134), (304, 284)], (312, 200)),
            edge("sat", "ant", "DF-09", [(382, 134), (382, 284)], (390, 200)),
            edge("sat", "ant", "DF-10", [(450, 134), (450, 284)], (458, 200)),
            edge("bak", "sat", "DF-16", [(634, 284), (634, 134)], (644, 200)),
            edge("sat", "bak", "DF-17", [(736, 134), (736, 284)], (743, 200), 9),
            edge("mod", "ant", "DF-06", [(62, 396), (62, 328)], (72, 350), 8),
            edge("ant", "mod", "DF-11", [(146, 328), (146, 396)], (154, 350), 9),
            edge("srv", "mod", "DF-05", [(262, 540), (164, 540)], (176, 502), 8),
            edge("mod", "srv", "DF-12", [(164, 640), (262, 640)], (174, 587), 9),
            edge("dev", "srv", "DF-37", [(282, 408), (282, 466)], (290, 430), 24),
            edge("mcs", "srv", "DF-04", [(690, 478), (392, 478)], (572, 455)),
            edge("srv", "mcs", "DF-13", [(392, 524), (690, 524)], (572, 501)),
            edge("srv", "pip", "DF-14", [(392, 580), (690, 580)], (572, 557)),
            edge("lap", "srv", "DF-34", [(690, 650), (392, 650)], (572, 597)),
            edge("idp", "vpn", "DF-27", [(690, 720), (544, 720)], (572, 697)),
            edge("v07", "mod", "DF-32", [(690, 794), (164, 794)], (572, 771)),
            edge("v07", "srv", "DF-32", [(690, 794), (330, 794), (330, 748)], None),
            edge("mcs", "bak", "DF-15", [(706, 444), (706, 328)], (696, 376), anchor="end"),
            edge("bak", "mcs", "DF-18", [(730, 328), (730, 444)], (738, 366), 10),
        ],
    },
    "dfd-cloud": {
        "title": "Cloud systems, customers and imagery",
        "height": 796,
        "nodes": {
            "sur": node("EXT-02", 24, 92, 116, 66),
            "stn": node("A-06 A-21", 24, 218, 116, 352, "Station control server and backup ground station"),
            "pln": node("A-09", 258, 100, 124, 56),
            "mcs": node("A-08", 258, 218, 124, 122),
            "key": node("A-10", 258, 406, 124, 46),
            "pip": node("A-12", 258, 518, 124, 52),
            "arc": node("A-13", 494, 518, 124, 52),
            "por": node("A-14", 494, 222, 124, 190),
            "all": node("A-08 A-09 A-10 A-12 A-13 A-14", 258, 590, 360, 38, "The six systems above"),
            "log": node("A-19", 258, 706, 124, 52),
            "bkp": node("A-20", 494, 706, 124, 52),
            "cus": node("EXT-01", 732, 222, 84, 120),
            "bil": node("A-24", 732, 360, 84, 72, "Customer records"),
        },
        "boundaries": {"TB-03": (240, 66, 400, 708), "TB-04": (482, 194, 146, 230, "")},
        "bands": [],
        "edges": [
            edge("sur", "pln", "DF-24", [(140, 142), (258, 142)], (148, 87), 11),
            edge("pln", "mcs", "DF-02", [(290, 156), (290, 218)], (300, 180), 18),
            edge("key", "mcs", "DF-03", [(290, 406), (290, 340)], (300, 368)),
            edge("key", "pip", "DF-03", [(290, 452), (290, 518)], (300, 480)),
            edge("stn", "mcs", "DF-13 DF-18", [(140, 320), (258, 320)], (148, 297), text="telemetry"),
            edge("mcs", "stn", "DF-04 DF-15", [(258, 258), (140, 258)], (147, 233), text="command files"),
            edge("stn", "pip", "DF-14 DF-18", [(140, 544), (258, 544)], (148, 521), text="raw imagery"),
            edge("pip", "arc", "DF-21", [(382, 544), (494, 544)], (392, 506), 9),
            edge("arc", "por", "DF-22", [(556, 518), (556, 412)], (564, 448), 8),
            edge("por", "pln", "DF-20", [(556, 222), (556, 125), (382, 125)], (392, 87), 8),
            edge("cus", "por", "DF-19", [(732, 278), (618, 278)], (646, 222), 11),
            edge("por", "cus", "DF-23", [(618, 332), (732, 332)], (646, 294), 10),
            edge("por", "bil", "DF-31", [(618, 404), (732, 404)], (646, 366), 10),
            edge("all", "log", "DF-28", [(290, 628), (290, 706)], (298, 660)),
            edge("all", "bkp", "DF-29", [(514, 628), (514, 706)], (522, 646), 12,
                 text="backups of {flow_from}"),
            edge("bkp", "log", "DF-28", [(494, 734), (382, 734)], (392, 711)),
        ],
    },
    "dfd-corporate": {
        "title": "Office, staff devices and supplier-run software",
        "height": 926,
        "nodes": {
            "eng": node("A-18", 40, 226, 112, 72),
            "ops": node("A-11", 186, 114, 116, 72),
            "lap": node("A-17", 186, 226, 116, 88),
            "net": node("A-22", 334, 102, 70, 164),
            "mis": node("A-08 A-09", 600, 100, 200, 408, "Mission control and mission planning"),
            "app": node("A-12 A-14", 600, 522, 200, 52, "Image pipeline, customer portal"),
            "bkp": node("A-20", 600, 588, 200, 42),
            "all": node("A-08 A-09 A-10 A-12 A-13 A-14 A-19 A-20", 600, 648, 200, 56, "All cloud systems"),
            "log": node("A-19", 600, 722, 200, 42),
            "cod": node("A-16", 40, 428, 364, 200),
            "eml": node("A-23", 40, 696, 130, 72),
            "idp": node("A-15", 270, 670, 134, 98),
            "v03": node("V-03", 40, 840, 130, 56),
            "bil": node("A-24", 270, 850, 134, 52),
        },
        "boundaries": {"TB-05": (24, 66, 396, 264), "TB-10": (166, 88, 156, 108), "TB-03": (584, 66, 232, 712),
                       "TB-08": (24, 400, 396, 240, "Code hosting", 284), "TB-07": (24, 660, 396, 120), "TB-09": (254, 824, 166, 88, "")},
        "bands": [],
        "edges": [
            edge("ops", "mis", "DF-01", [(302, 132), (600, 132)], (432, 109), 20),
            edge("ops", "mis", "DF-39", [(302, 172), (600, 172)], (432, 149), 20),
            edge("lap", "mis", "DF-39", [(302, 244), (600, 244)], (432, 221), 20),
            edge("lap", "mis", "DF-33", [(302, 296), (600, 296)], (432, 273), 22),
            edge("cod", "eng", "DF-36", [(90, 428), (90, 298)], (98, 356), 22),
            edge("lap", "cod", "DF-35", [(270, 314), (270, 428)], (278, 356), 22),
            edge("cod", "mis", "DF-25", [(404, 444), (600, 444)], (432, 421), 20),
            edge("cod", "mis", "DF-26", [(404, 494), (600, 494)], (432, 471), 20),
            edge("cod", "app", "DF-26", [(404, 550), (600, 550)], (432, 527), 20),
            edge("cod", "bkp", "DF-38", [(404, 608), (600, 608)], (432, 585), 20),
            edge("idp", "all", "DF-27", [(404, 686), (600, 686)], (432, 678), 20, text="DF-27 sign-in"),
            edge("idp", "log", "DF-28", [(404, 744), (600, 744)], (432, 736), 20, text="DF-28 logs"),
            edge("idp", "cod", "DF-27", [(320, 670), (320, 628)], (328, 654), 14, text="DF-27"),
            edge("idp", "eml", "DF-27", [(270, 742), (170, 742)], (178, 719)),
            edge("idp", "bil", "DF-27", [(320, 768), (320, 850)], (328, 800), 14),
            edge("eml", "v03", "DF-30", [(90, 768), (90, 840)], (98, 800), 20),
        ],
    },
}


# ---------- data ----------
class Model:
    """The profile and the system model, joined."""

    def __init__(self, profile: dict, system: dict):
        self.flows = {f["id"]: f for f in profile["data_flows"]}
        self.sys_flows = {f["id"]: f for f in system["flows"]}
        self.assets = {a["id"]: a for a in profile["assets"]}
        self.by_ref = {e["ref"]: e for e in system["elements"] if "ref" in e}
        self.boundaries = {b["id"]: b for b in system["boundaries"]}

    def commands(self, ref) -> bool:
        return bool(self.assets.get(ref, {}).get("command_path"))

    def is_command(self, flow, sources, targets) -> bool:
        """True when this flow is on the command path between these ends."""
        return bool(self.sys_flows[flow].get("command_path")) and any(map(self.commands, sources)) \
            and any(map(self.commands, targets))

    def pairs(self, flow):
        f = self.flows[flow]
        return {(a, b) for a in f["from"] for b in f["to"]}

    def within(self, ref):
        return [b["id"] for b in self.boundaries.values() if self.by_ref[ref]["id"] in b["inside"]]


def ranges(ids) -> str:
    """E-04, E-05, E-06, E-25 -> E-04 to E-06, E-25"""
    nums, out, i = sorted(int(x[2:]) for x in ids), [], 0
    while i < len(nums):
        j = i
        while j + 1 < len(nums) and nums[j + 1] == nums[j] + 1:
            j += 1
        out.append(f"E-{nums[i]:02d} to E-{nums[j]:02d}" if j - i > 1
                   else ", ".join(f"E-{n:02d}" for n in nums[i:j + 1]))
        i = j + 1
    return ", ".join(out)


# ---------- text ----------
def width(text: str, size: int, bold=False) -> float:
    """A generous estimate, so text still fits with a wider fallback font."""
    return len(text) * size * (0.62 if bold else 0.58)


def wrap(text: str, limit: int) -> list[str]:
    lines = [""]
    for word in text.split():
        if lines[-1] and len(lines[-1]) + 1 + len(word) > limit:
            lines.append("")
        lines[-1] = f"{lines[-1]} {word}".strip()
    return lines


def edge_lines(d, e, m: Model) -> list[str]:
    if e["at"] is None:
        return []
    if e["text"]:
        text = e["text"].format(flow_from=ranges([m.by_ref[r]["id"] for r in m.flows[e["flows"][0]]["from"]]))
        if d.get("overview") or re.match(r"DF-\d\d", text):
            return wrap(text, e["wrap"])
        return [", ".join(e["flows"]), *wrap(text, e["wrap"])]
    return [*e["flows"], *wrap(" ".join(m.sys_flows[f]["short"] for f in e["flows"]), e["wrap"])]


def node_lines(d, n, m: Model):
    label = n["label"] or m.by_ref[n["refs"][0]]["label"]
    names = wrap(label, int((n["w"] - 12) / (TYPE["body"] * 0.62)))
    subs = [ranges([m.by_ref[r]["id"] for r in n["refs"]])]
    # A box drawn without its boundary around it says which boundary it is in.
    places = sorted({t for r in n["refs"] for t in m.within(r)[:1]})
    if not any(r.startswith(("V-", "EXT-")) for r in n["refs"]) and not set(places) & set(d["boundaries"]):
        subs.append("in " + " and ".join(places))
    return names, [s for x in subs for s in wrap(x, int((n["w"] - 8) / (TYPE["label"] * 0.58)))]


# ---------- geometry ----------
def label_rect(x, y, lines, size, anchor="start"):
    w = max(width(s, size) for s in lines)
    return (x - w if anchor == "end" else x, y - size + 1, w, (len(lines) - 1) * LH + size + 2)


def hits(r, s, pad=0):
    return r[0] < s[0] + s[2] + pad and s[0] < r[0] + r[2] + pad and r[1] < s[1] + s[3] + pad and s[1] < r[1] + r[3] + pad


def segments(e, half=0.0):
    for (x1, y1), (x2, y2) in zip(e["points"], e["points"][1:]):
        yield (min(x1, x2) - half, min(y1, y2) - half, abs(x2 - x1) + 2 * half, abs(y2 - y1) + 2 * half)


def texts(d, m: Model):
    """(what, rectangle) for every piece of text that is not inside a box."""
    for e in d["edges"]:
        lines = edge_lines(d, e, m)
        if lines:
            yield f"label {'/'.join(e['flows'])} {e['a']}-{e['b']}", label_rect(*e["at"], lines, TYPE["label"], e["anchor"])
    for t, box in d["boundaries"].items():
        x, y, label = boundary_label(m, t, box)
        yield t, label_rect(x, y, [label], TYPE["label"])
    for *_, head, sub, x, y in d["bands"]:
        yield head, label_rect(x, y, [head, *wrap(sub, 8)], TYPE["label"])


def boundary_label(m, t, box):
    short = box[4] if len(box) > 4 else m.boundaries[t]["name"]
    return (box[5] if len(box) > 5 else box[0] + 8), box[1] + 16, f"{t} {short}".strip()


def notes(d, m: Model) -> list[str]:
    """Flows that pass through an element without their line crossing a box for it."""
    if d.get("overview"):
        return []
    found = {}
    for e in d["edges"]:
        for f in e["flows"]:
            for v in m.sys_flows[f].get("via", []):
                if not any(n["refs"] == [v] and any(hits(s, (n["x"], n["y"], n["w"], n["h"])) for s in segments(e))
                           for n in d["nodes"].values()):
                    found.setdefault(v, set()).add(f)
    return [f"Also through {m.by_ref[v]['id']} ({m.by_ref[v]['label'].lower().replace('vpn', 'VPN')}): {', '.join(sorted(fs))}"
            for v, fs in sorted(found.items())]


def problems(name: str, d: dict, m: Model) -> list[str]:
    out = []
    say = lambda msg: out.append(f"{name}: {msg}")  # noqa: E731
    rects = {k: (n["x"], n["y"], n["w"], n["h"]) for k, n in d["nodes"].items()}
    for k, n in d["nodes"].items():
        names, subs = node_lines(d, n, m)
        if (len(names) + len(subs)) * LH > n["h"] - 4:
            say(f"text too tall for box {k}")
        if max([width(s, TYPE["body"], True) for s in names] + [width(s, TYPE["label"]) for s in subs]) > n["w"] - 6:
            say(f"text too wide for box {k}")
        # A box is inside exactly the drawn boundaries its elements are in.
        for t, (x, y, w, h, *_) in d["boundaries"].items():
            drawn = x <= n["x"] and y <= n["y"] and n["x"] + n["w"] <= x + w and n["y"] + n["h"] <= y + h
            real = [t in m.within(r) for r in n["refs"]]
            if drawn and not any(real) or not drawn and (all(real) or hits(rects[k], (x, y, w, h))):
                say(f"box {k} drawn on the wrong side of {t}")
    for a in rects:
        for b in rects:
            if a < b and hits(rects[a], rects[b]):
                say(f"boxes {a} and {b} overlap")
    for e in d["edges"]:
        src, dst = d["nodes"][e["a"]]["refs"], d["nodes"][e["b"]]["refs"]
        tag = f"{'/'.join(e['flows'])} {e['a']}-{e['b']}"
        for f in e["flows"]:
            if not m.pairs(f) & {(a, b) for a in src for b in dst}:
                say(f"{tag}: {f} does not run between these boxes")
        flagged = {m.commands(r) for r in src}, {m.commands(r) for r in dst}
        if m.is_command(e["flows"][0], src, dst) and {True, False} in flagged:
            say(f"{tag}: command-path arrow at a box that is only partly on the command path")
        if len({m.is_command(f, src, dst) for f in e["flows"]}) > 1:
            say(f"{tag}: mixes command-path flows with others")
        for end, (px, py) in ((e["a"], e["points"][0]), (e["b"], e["points"][-1])):
            x, y, w, h = rects[end]
            if not (x <= px <= x + w and y <= py <= y + h and (px in (x, x + w) or py in (y, y + h))):
                say(f"{tag}: end not on the border of {end}")
        for k, r in rects.items():
            via = {v for f in e["flows"] for v in m.sys_flows[f].get("via", [])}
            if k not in (e["a"], e["b"]) and not set(d["nodes"][k]["refs"]) <= via \
                    and any(hits(s, r) for s in segments(e)):
                say(f"{tag}: line crosses box {k}")
    if any(width(s, TYPE["label"]) > W - 2 * M for s in notes(d, m)):
        say("note too long")
    placed = list(texts(d, m))
    for i, (what, r) in enumerate(placed):
        if r[0] < 4 or r[0] + r[2] > W - 4 or r[1] < 44 or r[1] + r[3] > d["height"]:
            say(f"{what}: outside the drawing")
        for other, s in placed[i + 1:]:
            if hits(r, s):
                say(f"{what} touches {other}")
        for k, s in rects.items():
            if hits(r, s):
                say(f"{what} touches box {k}")
        for e in d["edges"]:
            cmd = m.is_command(e["flows"][0], d["nodes"][e["a"]]["refs"], d["nodes"][e["b"]]["refs"])
            if any(hits(r, s) for s in segments(e, SVG["command"] if cmd else 1)):
                say(f"{what} touches line {'/'.join(e['flows'])} {e['a']}-{e['b']}")
        for t, (x, y, w, h, *_) in d["boundaries"].items():
            sides = [(x, y, w, 0), (x, y + h, w, 0), (x, y, 0, h), (x + w, y, 0, h)]
            if any(hits(r, s) for s in sides):
                say(f"{what} touches the outline of {t}")
    return out


def coverage(m: Model) -> list[str]:
    """Every end-to-end pair of every flow must be drawn in at least one detail diagram."""
    drawn = {f: set() for f in m.flows}
    for d in DIAGRAMS.values():
        if d.get("overview"):
            continue
        for e in d["edges"]:
            for f in e["flows"]:
                drawn[f] |= m.pairs(f) & {(a, b) for a in d["nodes"][e["a"]]["refs"] for b in d["nodes"][e["b"]]["refs"]}
    return [f"{f}: {a} to {b} is not in any detail diagram" for f in m.flows for a, b in sorted(m.pairs(f) - drawn[f])]


# ---------- drawing ----------
def text(x, y, lines, cls, anchor="start", size=None):
    spans = "".join(f'<tspan x="{x:g}" y="{y + i * LH:g}">{escape(s)}</tspan>' for i, s in enumerate(lines))
    return f'<text class="{cls}" text-anchor="{anchor}">{spans}</text>'


def arrow(points, cmd):
    (x1, y1), (x2, y2) = points[-2:]
    a = math.atan2(y2 - y1, x2 - x1)
    size, spread = (13, 0.42) if cmd else (8, 0.45)
    pts = [(x2 - size * math.cos(a + s), y2 - size * math.sin(a + s)) for s in (spread, -spread)]
    (ax, ay), (bx, by) = pts
    if cmd:
        return f'<path class="head" d="M{ax:.1f} {ay:.1f}L{x2} {y2}L{bx:.1f} {by:.1f}Z"/>'
    return f'<path class="flow" d="M{ax:.1f} {ay:.1f}L{x2} {y2}L{bx:.1f} {by:.1f}"/>'


def line(points, cmd):
    pts = list(points)
    if cmd:  # stop inside the arrowhead, so its tip stays sharp
        (x1, y1), (x2, y2) = pts[-2:]
        a = math.atan2(y2 - y1, x2 - x1)
        pts[-1] = (round(x2 - 8 * math.cos(a), 1), round(y2 - 8 * math.sin(a), 1))
    return f'<path class="{"cmd" if cmd else "flow"}" d="M' + "L".join(f"{x:g} {y:g}" for x, y in pts) + f'"/>{arrow(points, cmd)}'


def render(name: str, m: Model) -> str:
    d, h = DIAGRAMS[name], DIAGRAMS[name]["height"]
    extra = notes(d, m)
    total = h + 44 + len(extra) * LH + (8 if extra else 0)
    fam, lab, body = TYPE["family"], TYPE["label"], TYPE["body"]
    about = "; ".join(
        f"{', '.join(e['flows'])} from {d['nodes'][e['a']]['label'] or m.by_ref[d['nodes'][e['a']]['refs'][0]]['label']}"
        f" to {d['nodes'][e['b']]['label'] or m.by_ref[d['nodes'][e['b']]['refs'][0]]['label']}" for e in d["edges"])
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{total}" viewBox="0 0 {W} {total}" role="img" '
         f'aria-labelledby="{name}-t {name}-d">',
         f'<title id="{name}-t">{escape(d["title"])} (fictional organisation)</title>',
         f'<desc id="{name}-d">Data-flow diagram. {escape(about)}.</desc>',
         "<style>"
         f"text{{font-family:{fam};font-size:{lab}px;fill:{C['ink']}}}"
         f".title{{font-size:{TYPE['title']}px;font-weight:600}}.name{{font-size:{body}px;font-weight:600}}"
         f".muted{{fill:{C['muted']}}}.tb{{fill:{C['muted']};font-weight:600}}"
         f".flow{{fill:none;stroke:{C['line']};stroke-width:{SVG['flow']}}}"
         f".cmd{{fill:none;stroke:{C['accent']};stroke-width:{SVG['command']}}}.head{{fill:{C['accent']}}}"
         f".box{{fill:{C['paper']};stroke:{C['line']};stroke-width:1}}"
         f".cbox{{fill:{C['accent-soft']};stroke:{C['accent']};stroke-width:{SVG['command']}}}"
         f".out{{fill:{C['surface-strong']};stroke:{C['line']};stroke-width:1}}"
         f".bound{{fill:{C['surface']};stroke:{C['muted']};stroke-width:1.25;stroke-dasharray:6 4}}"
         f".band{{fill:{C['surface-strong']}}}"
         "</style>",
         f'<rect x="0.5" y="0.5" width="{W - 1}" height="{total - 1}" fill="{C["paper"]}" stroke="{C["hairline"]}"/>',
         text(M, 32, [d["title"]], "title"),
         text(W - M, 32, ["Fictional organisation"], "muted", "end")]
    for x, y, w, bh, head, sub, tx, ty in d["bands"]:
        o.append(f'<rect class="band" x="{x}" y="{y}" width="{w}" height="{bh}"/>')
        o.append(text(tx, ty, [head], "tb") + text(tx, ty + LH, wrap(sub, 8), "muted"))
    for t, box in d["boundaries"].items():
        x, y, w, bh = box[:4]
        o.append(f'<rect class="bound" x="{x}" y="{y}" width="{w}" height="{bh}" rx="{SVG["radius"]}"/>')
        lx, ly, label = boundary_label(m, t, box)
        o.append(text(lx, ly, [label], "tb"))
    for cmd in (False, True):
        for e in d["edges"]:
            if m.is_command(e["flows"][0], d["nodes"][e["a"]]["refs"], d["nodes"][e["b"]]["refs"]) == cmd:
                o.append(line(e["points"], cmd))
    for n in d["nodes"].values():
        outside = any(r.startswith(("V-", "EXT-")) for r in n["refs"])
        cls = "out" if outside else "cbox" if all(map(m.commands, n["refs"])) else "box"
        o.append(f'<rect class="{cls}" x="{n["x"]}" y="{n["y"]}" width="{n["w"]}" height="{n["h"]}" rx="{0 if outside else SVG["radius"]}"/>')
        names, subs = node_lines(d, n, m)
        cx, top = n["x"] + n["w"] / 2, n["y"] + (n["h"] - (len(names) + len(subs)) * LH) / 2 + 11.5
        o.append(text(cx, top, names, "name", "middle") + text(cx, top + len(names) * LH, subs, "muted", "middle"))
    for e in d["edges"]:
        lines = edge_lines(d, e, m)
        if lines:
            o.append(text(*e["at"], lines, "lab", e["anchor"]))
    if extra:
        o.append(text(M, h + 4, extra, "muted"))
    h += len(extra) * LH + (8 if extra else 0)
    y = h + 20
    o.append(f'<path d="M{M} {h + 2}H{W - M}" stroke="{C["hairline"]}"/>')
    o.append(line([(24, y), (62, y)], True) + text(70, y + 4, ["Command path"], "lab"))
    o.append(line([(174, y), (212, y)], False) + text(220, y + 4, ["Other data flow"], "lab"))
    o.append(f'<rect class="cbox" x="332" y="{y - 8}" width="24" height="16" rx="3"/>' + text(364, y + 4, ["On the command path"], "lab"))
    o.append(f'<rect class="bound" x="508" y="{y - 8}" width="24" height="16" rx="3"/>' + text(540, y + 4, ["Trust boundary"], "lab"))
    o.append(f'<rect class="out" x="650" y="{y - 8}" width="24" height="16"/>' + text(682, y + 4, ["Outside party"], "lab"))
    return "\n".join(o + ["</svg>"]) + "\n"
