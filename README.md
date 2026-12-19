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

## Status

Work in progress. Sources are recorded in [`data/sources.yml`](data/sources.yml): each entry has its official URL, version, publication date and the date I checked it. Notes with locators and short quotes are in [`research/notes/phase1-sources/`](research/notes/phase1-sources/). Anything I could not confirm from the official text is marked unverified, with the reason.

The operator profile is in [`data/profile.yml`](data/profile.yml) and the scoring method is in [`docs/methodology.md`](docs/methodology.md). Both are tagged `profile-v1`. Any later change to the profile is logged in [`docs/profile-changelog.md`](docs/profile-changelog.md). The pushed tag shows that I published the profile and the method before any assessment. It does not make the assessment independent, because I wrote both.

The system model is done. It only restates the profile, so the profile has not changed since the tag. Nothing has been assessed yet: no threats, control ratings or risks.

## How it is built

Documents and data only: no lab, no containers. Python 3.10 with PyYAML and Jinja2; the PDF is printed by headless Chrome or Edge.

```
py -3.10 -m pip install -r requirements.txt
py -3.10 build/build.py           # writes the diagrams and docs/system-model.md from the data
py -3.10 build/validate.py        # checks the data, the IDs in the documents and that generated files are current
py -3.10 build/test_validate.py
py -3.10 build/test_build.py      # checks the system model and the diagram layout
```

## Related work

- [ISO/IEC 27001:2022 + DPDP Act gap assessment](https://github.com/dragonday3/iso27001-dpdp-assessment) of a fictional Indian fintech, built the same way.

## AI assistance

I used an AI coding assistant (Claude) to help draft text, write the build scripts and review each stage. I choose the scope, check every framework citation against its official source and review each change before committing it.

## License

Code: MIT (see `LICENSE`). Written content and data: CC BY 4.0 (see `LICENSE-CONTENT`).
