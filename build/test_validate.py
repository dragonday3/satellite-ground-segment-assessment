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
    test_all()
    print("ok")
