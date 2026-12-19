"""Checks for the report: no outside requests, working links, contrast, and the text and numbers of the committed PDF.
The PDF is compared by its text, not its bytes. Run: py -3.10 build/test_report.py"""
import base64
import re
import sys
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path

import pypdf

sys.path.insert(0, str(Path(__file__).resolve().parent))
import controls  # noqa: E402
import india  # noqa: E402
import report  # noqa: E402
import risks  # noqa: E402
import threats  # noqa: E402
from diagrams import TOKENS  # noqa: E402

HTML = report.HTML.read_text(encoding="utf-8")
PAGES = [p.extract_text() for p in pypdf.PdfReader(report.PDF).pages]
N = report.numbers(risks.load(), india.load(), controls.load())
BLOCKS = {"h1", "h2", "h3", "p", "li", "td", "th", "dt", "dd", "caption", "figcaption"}
FOOTER = re.compile(r"AcmeOrbitalisfictional\.Portfolioexercise,notacertificationorlegaladvice\.|Page\d+of\d+")
squeeze = lambda s: re.sub(r"[\s\u00ad\u200b]+", "", s)  # noqa: E731


class Reader(HTMLParser):
    """The text of every block, the links, the IDs and the pictures."""
    def __init__(self):
        super().__init__()
        self.open, self.blocks, self.ids, self.links, self.images, self.levels, self.section = [], [], [], [], [], [], ""

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.section = a["id"] if tag == "section" else self.section
        self.ids += [a["id"]] if "id" in a else []
        self.links += [a["href"]] if tag == "a" else []
        if tag == "img":
            self.images.append(base64.b64decode(a["src"].split(",")[1]).decode("utf-8"))
        if "sev" in a.get("class", "").split():
            self.levels.append([self.section, a["class"].split()[1], ""])
            self.open.append(self.levels[-1])
        elif tag in BLOCKS:
            self.open.append([tag, "", ""])
            self.blocks.append(self.open[-1])
        elif tag == "span":
            self.open.append(["span", "", ""])

    def handle_endtag(self, tag):
        if tag in BLOCKS or tag == "span":
            self.open.pop()

    def handle_data(self, data):
        for x in self.open:
            x[2] += data


R = Reader()
R.feed(HTML)
HEADS = [re.findall(r"<th[^>]*>(.*?)</th>", x) for x in re.findall(r"<thead>(.*?)</thead>", HTML, re.S)]
TEXTS = [squeeze(t) for *_, t in R.blocks if squeeze(t)]
PDF = "".join(FOOTER.sub("", squeeze(p)) for p in PAGES)


def test_no_outside_requests():
    assert not re.search(r"<(script|link|iframe|object|embed|video|audio)\b|@import|url\(|\son\w+=", HTML)
    assert len(re.findall(r'\bsrc="', HTML)) == len(re.findall(r'\bsrc="data:image/svg\+xml;base64,', HTML)) == len(R.images) == 4
    assert all("href" not in x and "url(" not in x for x in R.images)


def test_links():
    assert len(R.ids) == len(set(R.ids)), sorted(i for i in R.ids if R.ids.count(i) > 1)
    assert not {x[1:] for x in R.links if x.startswith("#")} - set(R.ids)
    here = report.validate.ROOT
    for x in R.links:
        if x.startswith(f"{report.REPO}/blob/main/"):
            assert (here / x.split("/blob/main/")[1]).exists(), x


def test_levels_are_words():
    assert all(css == word.lower() and word in threats.LEVELS for _, css, word in R.levels)
    count = lambda section: {k: sum(s == section and w == k for s, _, w in R.levels) for k in reversed(threats.LEVELS)}  # noqa: E731
    assert count("appendix-a") == N["threats"] and count("appendix-b") == N["gaps"]
    assert count("appendix-d") == {k: N["today"][k] + N["after"][k] for k in N["today"]}


def test_contrast():
    def light(c):
        v = [int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        return sum(w * (x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for w, x in zip((0.2126, 0.7152, 0.0722), v))

    def ratio(a, b):
        hi, lo = sorted((light(a), light(b)), reverse=True)
        return (hi + 0.05) / (lo + 0.05)
    c, sev = TOKENS["colors"], [TOKENS["severity"][k.lower()] for k in threats.LEVELS]
    assert all(ratio(s["fill"], s["text"]) >= 4.5 for s in sev)
    assert all(ratio(c[a], c[b]) >= 4.5 for a in ("ink", "muted", "accent") for b in ("paper", "surface", "accent-soft"))
    grey = [light(s["fill"]) for s in sev]
    assert grey == sorted(grey, reverse=True)                                        # the order survives a greyscale print


def test_pdf_text():
    """Every heading, paragraph and table cell of the HTML is in the PDF, in the same order. So is every text of the drawings."""
    at = 0
    for t in TEXTS:
        found = PDF.find(t, at)
        assert found >= 0, f"not in the PDF after position {at}: {t[:120]}"
        at = found + len(t)
    for x in R.images:
        for t in ET.fromstring(x).iter("{http://www.w3.org/2000/svg}text"):
            assert squeeze("".join(t.itertext())) in PDF, "".join(t.itertext())


def test_pdf_pages():
    pdf = pypdf.PdfReader(report.PDF)
    for n, (p, t) in enumerate(zip(pdf.pages, PAGES), 1):
        assert (round(p.mediabox.width), round(p.mediabox.height)) in ((595, 842), (596, 842)), f"page {n} is not A4"
        assert f"Page {n} of {len(PAGES)}" in t and "Acme Orbital is fictional" in t
        assert len(squeeze(t)) > 400, f"page {n} is almost empty"
    heads = {squeeze("".join(x)) for x in HEADS}
    for n, p in enumerate(PAGES, 1):                                                 # no table head alone at the foot of a page
        body = FOOTER.sub("", squeeze(p))
        assert not any(body.endswith(h) for h in heads), f"page {n} ends with a table head"
    assert "Contents" in PAGES[1] and "Whattostartinthefirst30days" in squeeze(PAGES[0])    # the summary fits on one page


def test_key_numbers():
    """The sentences and the README state the counts of the data."""
    first = squeeze(PAGES[0])
    for k, what in (("rated", "threats"), ("scored", "securitycontrols"), ("duty_count", "dutiesinIndianlaw"), ("risks", "risks")):
        assert f"{N[k]}{what}" in first, what
    high = sum(N["after"][k] for k in ("Critical", "High"))
    assert f"{high}stayHigh" in first and not N["after"]["Critical"]
    readme = (report.validate.ROOT / "README.md").read_text(encoding="utf-8")
    assert f"| Risks today | {N['risks']}: " in readme and f"{N['actions']} actions" in readme


def test_typed_conclusions():
    """Sentences in the report that I typed, and the data they rest on."""
    reg, duties = risks.load(), india.load()
    status = {r["id"]: duties.status(r) for r in duties.rows}
    top = max(reg.risks, key=lambda r: reg.current(r)["score"])
    assert (top["id"], reg.current(top)["level"], N["today"]["Critical"]) == ("R-01", "Critical", 1)           # "the Critical risk is losing that station"
    assert all(status[i] == "evidenced" for i in ("L-04", "L-09", "L-11"))          # "holds the main authorisations and has a working contact"
    assert status["L-27"] == "not evidenced"                                         # "the clearest gap"


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
