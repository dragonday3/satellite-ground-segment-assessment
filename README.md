# Satellite Ground Segment Security Assessment: Acme Orbital (fictional)

> **Fictional organisation. Portfolio exercise. Not a certification or compliance audit.**
> "Acme Orbital" does not exist. I wrote the company, its systems and its control gaps for this exercise, so they say nothing about any real operator. This repository is a self-directed space-sector threat modelling and governance, risk and compliance (GRC) exercise. It is not an accredited audit, it does not certify or claim compliance with any framework, and it is not legal advice.

## What this is

A cybersecurity assessment of a fictional small-satellite operator: Acme Orbital, based in Ahmedabad, India, runs three Earth-observation cubesats, its own ground station in Gujarat, a rented backup ground station abroad and cloud-hosted mission operations, and sells imagery to customers.

I am building it in stages:

1. **Sources.** Every framework fact used here is taken from the official publication and cited with its URL, version and the date I checked it.
2. **Operator profile.** Mission, segments, assets, data flows and the security controls Acme Orbital says it has today. I commit and tag the profile before any assessment starts, so the findings cannot quietly reshape the facts they are judged against. The scoring scales are fixed in the same commit.
3. **System model.** Space, ground, link and user segments, a data-flow diagram and trust boundaries.
4. **Threat model.** Threats per system element, drawn from SPARTA (Space Attack Research and Tactic Analysis, The Aerospace Corporation) and CCSDS 350.1-G-3, *Security Threats against Space Missions*, each with an ID.
5. **Controls assessment.** Against NIST IR 8401, *Satellite Ground Segment: Applying the Cybersecurity Framework to Satellite Command and Control*, with NIST IR 8270, *Introduction to Cybersecurity for Commercial Satellite Operations*, as background.
6. **India regulatory layer.** IN-SPACe authorisation, CERT-In directions and the Digital Personal Data Protection Act, 2023, where customer or imagery data is personal data.
7. **Risk register, remediation roadmap and report** (HTML and PDF), all generated from YAML data, with a validator in CI.

## System overview

![Overview of Acme Orbital: satellites, ground stations, cloud systems, office, suppliers and customers, with trust boundaries and the command path](docs/img/dfd-overview.svg)

The thick lines show the command path: the route commands, keys and flight software take to a satellite. [`docs/system-model.md`](docs/system-model.md) has three detail diagrams and tables of every element, data flow and trust boundary. The diagrams are generated from [`data/system.yml`](data/system.yml) and the profile, in the style set in [`DESIGN.md`](DESIGN.md).

## Threats

![Threat matrix: likelihood by impact, with the level written in every cell and the threat IDs](docs/img/threat-matrix.svg)

[`docs/threat-model.md`](docs/threat-model.md) explains every threat: the elements it affects, the facts for and against it, the route and the size of the damage. It covers attacks, failures, mistakes and natural events, and keeps the threats that do not apply, with the reason. The build works out every likelihood, score and level from the judgements in [`data/threats.yml`](data/threats.yml).

An AI second rater rated ten of the threats without seeing my ratings. [`docs/second-rating.md`](docs/second-rating.md) shows where we agreed, where we did not and how I settled it. It is a check on how clear my rules are, not an independent assessment.

## Controls

![Maturity level of each NIST IR 8401 subcategory, one line per category, with the level as a number in every square](docs/img/maturity.svg)

[`docs/controls-assessment.md`](docs/controls-assessment.md) scores all 108 subcategories of NIST IR 8401 from 0 to 5 and lists the gaps by severity. Each row cites the facts for and against it, names the systems it affects, links to the threats that rest on the same facts and gives the matching CSF 2.0 subcategories. The build works out every level and severity from the judgements in [`data/controls.yml`](data/controls.yml).

The scale and the target are mine. IR 8401 is voluntary and has no rating scale. My rules are strict: one failed condition keeps the whole row below the target, and no row reaches it.

An AI second rater scored 15 random rows without seeing my scores, which were already public at that point. [`docs/controls-second-rating.md`](docs/controls-second-rating.md) shows the agreement, every difference, and the levels I lowered after a later review. It is not an independent assessment.

## Indian legal duties

[`docs/india-legal-duties.md`](docs/india-legal-duties.md) compares the profile with duties from CERT-In's directions, IN-SPACe's norms, the geospatial guidelines, section 43A of the IT Act with its 2011 rules, and the Digital Personal Data Protection Act and Rules that follow them in May 2027. Each duty has its exact place in the official text, the date I checked it, the facts for and against, and one of six statuses that I fixed in advance. Duties that start later have their start date and a readiness note instead of a score. Where official texts differ, the page gives both readings. It also has the deadlines for reporting and the duties that go to the risk register.

This is not legal advice and not a finding of compliance. The judgements are in [`data/india.yml`](data/india.yml), and the build works out every status from them.

## Risks and roadmap

![Two grids of likelihood and impact with the risk IDs: today on the left, after the planned treatment on the right, with the level written in every cell](docs/img/risk-heat-map.svg)

[`docs/risk-register.md`](docs/risk-register.md) groups the threats and the open legal duties into risks. Each risk has an owner, a treatment, the control gaps behind it, a score today and a score as if the treatment were finished. Every drop names the action that causes it. Some risks stay High after the treatment, and the page says which. Every threat that applies is in a risk or is listed as left out with a reason, and the build fails if one is missing.

[`docs/roadmap.md`](docs/roadmap.md) puts the actions in order: by start date, then by the score of the risk they treat, then by effort. It also holds the data protection duties that start in May 2027. The judgements are in [`data/risks.yml`](data/risks.yml) and [`data/roadmap.yml`](data/roadmap.yml).

## Status

Work in progress. Sources are recorded in [`data/sources.yml`](data/sources.yml): each entry has its official URL, version, publication date and the date I checked it. Notes with locators and short quotes are in [`research/notes/phase1-sources/`](research/notes/phase1-sources/). Anything I could not confirm from the official text is marked unverified, with the reason.

The operator profile is in [`data/profile.yml`](data/profile.yml) and the scoring method is in [`docs/methodology.md`](docs/methodology.md). Both are tagged `profile-v1`. Any later change to the profile is logged in [`docs/profile-changelog.md`](docs/profile-changelog.md). The pushed tag shows that I published the profile and the method before any assessment. It does not make the assessment independent, because I wrote both.

The system model is done. It only restates the profile, so the profile has not changed since the tag.

The threat model is done. The controls assessment is done. The Indian legal duties are done. The risk register and the roadmap are done. The methodology has not changed since the tag. The report follows.

## How it is built

Documents and data only: no lab, no containers. Python 3.10 with PyYAML and Jinja2; the PDF is printed by headless Chrome or Edge.

```
py -3.10 -m pip install -r requirements.txt
py -3.10 build/build.py           # writes the diagrams, the matrix and the generated pages in docs/ from the data
py -3.10 build/validate.py        # checks the data, the IDs in the documents and that generated files are current
py -3.10 build/test_validate.py
py -3.10 build/test_build.py      # checks the system model and the diagram layout
py -3.10 build/test_threats.py    # checks the rating rules against the methodology, and the second rating
py -3.10 build/test_controls.py   # checks the scoring rules, the links to threats, the chart and the second rating of the controls
py -3.10 build/test_india.py      # checks the status rules for legal duties against the methodology, and the links on the page
py -3.10 build/test_risks.py      # checks the risk rules against the methodology, that nothing is dropped, the order of work and the heat map
```

`build/sparta.py` checks every SPARTA technique ID against the official v4.0.1 dataset, which you download from the address in [`data/sparta.yml`](data/sparta.yml). `build/csf.py` reads the subcategory texts and the CSF 2.0 mapping from a NIST workbook (S-08 in [`data/sources.yml`](data/sources.yml)) and writes [`data/csf.yml`](data/csf.yml).

## Related work

- [ISO/IEC 27001:2022 + DPDP Act gap assessment](https://github.com/dragonday3/iso27001-dpdp-assessment) of a fictional Indian fintech, built the same way.

## AI assistance

I used an AI coding assistant (Claude) to help draft text, write the build scripts and review each stage. I choose the scope, check every framework citation against its official source and review each change before committing it.

## License

Code: MIT (see `LICENSE`). Written content and data: CC BY 4.0 (see `LICENSE-CONTENT`). SPARTA technique IDs, titles and tactics stay under The Aerospace Corporation's licence, which is quoted there.

The Aerospace Corporation. This work is reproduced and distributed with the permission of The Aerospace Corporation.
