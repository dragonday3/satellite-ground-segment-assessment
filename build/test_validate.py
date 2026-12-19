"""Small checks for the validator. Run: py -3.10 build/test_validate.py"""
import copy
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import validate  # noqa: E402

GOOD = {
    "id": "S-01", "title": "T", "publisher": "P", "identifier": "X", "version": "1", "published": "2024-01-01",
    "doc_status": "final", "url": "https://csrc.nist.gov/pubs/ir/8401/final", "retrieved_on": "2026-12-19",
    "terms": "t", "used_for": ["controls"], "notes": "README.md#ai-assistance", "status": "verified",
    "facts": [{"claim": "c", "locator": "p. 1", "status": "verified"}],
}


def errs(**change):
    s = copy.deepcopy(GOOD)
    s.update(change)
    return validate.validate_sources([s])


def perrs(change):
    """Errors after one change to a copy of the real profile."""
    p = copy.deepcopy(validate.load("profile.yml"))
    change(p)
    return validate.validate_profile(p)


def test_profile():
    control = next(i for i, f in enumerate(validate.load("profile.yml")["facts"]) if f["kind"] == "control" and f["who"])
    fact = lambda **kw: perrs(lambda p: p["facts"][control].update(kw))  # noqa: E731
    assert fact() == []
    assert len(fact(what="Maps to REC-0001.")) == 1               # SPARTA technique
    assert len(fact(what="Maps to PR.AC-1.")) == 1                # NIST subcategory
    assert len(fact(what="Maturity is 2.")) == 1                  # rating
    assert fact(severity="High")                                  # extra field
    assert len(fact(who=[])) == 1                                 # nobody assigned, yet done
    assert len(fact(how_often="not done")) == 1                   # assigned, yet not done
    assert fact(who=["ROLE-NOPE"])
    assert fact(assets=["A-99"])
    for bad in ("critical risk", "Rated 2/5", "level 2", "spoofing", "an attacker", "NIST IR 8401", "AC-2", "a@example.com",
                "2045.5 MHz", "Risk: high", "High-risk", "Priority 1", "scored 2/5", "adversary", "rec-0001", "IR 8401",
                "CVE-2024-1234", "see P-999", "see S-01"):
        assert len(fact(what=bad)) == 1, bad
    assert perrs(lambda p: p.update(threats=[{"id": "x"}]))       # unexpected section
    assert perrs(lambda p: p["assets"][0].update(severity="High"))
    assert perrs(lambda p: p["meta"].update(overall="High"))
    assert perrs(lambda p: p["company"].update(priority="High"))
    assert fact(area="High priority")
    assert perrs(lambda p: p["assets"][0].update(name="REC-0001 target"))
    assert perrs(lambda p: p["data_flows"][0].update(data="threat data"))
    assert perrs(lambda p: p["assets"][0].update(site="moon"))
    assert len(fact(how_often="")) == 1
    assert len(perrs(lambda p: p["facts"].append(p["facts"][0]))) == 1            # duplicate id
    assert len(perrs(lambda p: p["company"].update(staff=99))) == 1
    assert perrs(lambda p: p["data_flows"][0].update(to=["A-99"]))
    assert len(perrs(lambda p: p["assets"][0].update(command_path="yes"))) == 1
    assert validate.validate_refs("see P-999 and S-01", "x.md", {"S-01"}) == ["x.md: unknown reference P-999"]
    assert validate.validate_refs("see ROLE-NOPE", "x.md", set())


def test_all():
    assert errs() == []
    assert errs(url="https://example.com/x")                      # unofficial host
    assert errs(url="http://csrc.nist.gov/x")                     # not https
    assert errs(url="https://nist.gov.evil.com/x")                # look-alike host
    assert errs(status="unverified")                              # needs a reason
    assert errs(status="unverified", unverified_reason="r", facts=[]) == []
    assert errs(status="unverified", unverified_reason="r", version=None, published=None, facts=[]) == []
    assert errs(version=None)                                     # verified source needs version
    assert errs(retrieved_on="19 Dec 2026")
    assert errs(published="Dec 2022") and errs(published="2024-99-99")  # published format
    assert errs(published="undated") == [] and errs(published="2000") == []
    assert errs(pdf_url="https://example.com/a.pdf")              # every URL field is host-checked
    assert errs(data_url="https://doi.org/10.1/x")                # DOIs can point anywhere: not accepted
    assert errs(status="unverified", unverified_reason="r")       # verified fact under unverified source
    assert errs(facts=[{"claim": "c", "locator": "p. 1", "status": "unverified"}])   # no reason
    assert errs(notes="research/notes/missing.md")
    assert errs(notes="README.md#nope")               # anchor missing
    assert len(validate.validate_sources([GOOD, GOOD])) == 1      # duplicate id
    assert validate.validate() == [], validate.validate()         # repo data is clean


if __name__ == "__main__":
    test_profile()
    test_all()
    print("ok")
