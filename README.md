# Satellite Ground Segment Security Assessment: Acme Orbital (fictional)

> **Fictional organisation. Portfolio exercise. Not a certification or compliance audit.**
> "Acme Orbital" does not exist. The company, its systems and its control gaps were written for this exercise, so they say nothing about any real operator. This is a self-directed exercise in space-sector threat modelling and governance, risk and compliance (GRC). It is not legal advice.

Acme Orbital, based in Ahmedabad, India, flies three small Earth-observation satellites and sells the images. It has its own ground station in Gujarat, a rented backup station abroad and mission control in the cloud. This repository assesses how well it is protected and says what to fix first.

**Read the report: [open it in your browser](https://dragonday3.github.io/satellite-ground-segment-assessment/)** or get the [PDF](out/report.pdf). The first page is a summary.

![Data-flow diagram of the satellites, ground stations, cloud systems, office, suppliers and customers, with trust boundaries and the command path](docs/img/dfd-overview.svg)

The thick lines show the route that commands, keys and flight software take to a satellite. The [system model](docs/system-model.md) has the detail.

## Key numbers

<!-- numbers:start (written by build/build.py from the files in data/, do not edit by hand) -->

| Part | Result |
|---|---|
| Threats | 38 rated: 1 Critical, 23 High, 13 Medium, 1 Low. 4 do not apply |
| Controls (NIST IR 8401) | 108 of 108 scored, 0 at my target. Gaps: 4 Critical, 26 High, 50 Medium, 28 Low |
| Indian legal duties | 51 checked: 6 not applicable, 13 not yet in force, 4 evidenced, 19 partly evidenced, 9 not evidenced |
| Risks today | 24: 1 Critical, 12 High, 11 Medium |
| Risks after the plan (my estimate) | 24: 8 High, 8 Medium, 8 Low |
| Roadmap | 46 actions, 17 of them start in the first 30 days |

<!-- numbers:end -->

![Two grids of likelihood and impact with the risk IDs: today on the left, after the planned treatment on the right, with the level written in every cell](docs/img/risk-heat-map.svg)

## What is in it

| Part | Page | Data |
|---|---|---|
| Scoring rules, fixed first | [methodology](docs/methodology.md) | |
| Company profile, fixed first | [changelog](docs/profile-changelog.md) | [profile.yml](data/profile.yml) |
| System model with data-flow diagrams | [system model](docs/system-model.md) | [system.yml](data/system.yml) |
| Threats, using SPARTA and CCSDS 350.1-G-3 | [threat model](docs/threat-model.md) | [threats.yml](data/threats.yml) |
| Controls, against NIST IR 8401 | [controls assessment](docs/controls-assessment.md) | [controls.yml](data/controls.yml) |
| Duties from CERT-In, IN-SPACe, geospatial and data protection rules | [Indian legal duties](docs/india-legal-duties.md) | [india.yml](data/india.yml) |
| Risks and what to do about them | [risk register](docs/risk-register.md), [roadmap](docs/roadmap.md) | [risks.yml](data/risks.yml), [roadmap.yml](data/roadmap.yml) |
| Official sources, with version and the date they were checked | [notes](research/notes/phase1-sources/) | [sources.yml](data/sources.yml) |

## How far you can trust it

- I published the profile and the scoring rules, tagged `profile-v1`, before any assessment. Neither has changed since. This does not make the assessment independent, because the profile, the rules and the assessment come from the same person and the same AI assistant.
- The files in `data/` hold the judgements and the reasons. The build works out every score, level, status and count from them, and the checks fail if a page does not match the data.
- Two AI second raters scored samples of the [threats](docs/second-rating.md) and the [controls](docs/controls-second-rating.md). They test how clear my rules are. They are not independent assessors.
- The scores after treatment, the working days and the prices are my estimates. Nobody tested a treatment.

## Build it

Python 3.10 and a few small packages. No lab and no containers.

```
py -3.10 -m pip install -r requirements-test.txt
py -3.10 build/build.py --pdf     # writes the diagrams, the pages in docs/ and the report; --pdf needs Chrome or Edge
py -3.10 build/validate.py        # checks the data, the IDs and that the generated files are current
```

Each `build/test_*.py` runs by itself, for example `py -3.10 build/test_report.py`. GitHub Actions runs all of them on every push. [`DESIGN.md`](DESIGN.md) sets the style of the drawings and the report. [`CHANGELOG.md`](CHANGELOG.md) lists what changed.

## Related work

- [ISO/IEC 27001:2022 + DPDP Act gap assessment](https://github.com/dragonday3/iso27001-dpdp-assessment) of a fictional Indian fintech, built the same way.

## AI assistance

I used an AI assistant (Claude) throughout. It drafted the company profile, the ratings, the text and the build scripts, checked the citations against the official documents and reviewed each phase. I read the report and the scoring rules, checked a sample of the citations against the official texts myself, and approved the release.

## License

Code: MIT (see `LICENSE`). Written content and data: CC BY 4.0 (see `LICENSE-CONTENT`). SPARTA technique IDs, titles and tactics stay under The Aerospace Corporation's licence, which is quoted there. The NIST Cybersecurity Framework texts are the work of NIST.

The Aerospace Corporation. This work is reproduced and distributed with the permission of The Aerospace Corporation.
