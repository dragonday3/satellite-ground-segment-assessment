# Satellite Ground Segment Security Assessment: Acme Orbital (fictional)

> **Fictional organisation. Portfolio exercise. Not a certification or compliance audit.**
> "Acme Orbital" does not exist. This repository is a self-directed space-sector threat modelling and governance, risk and compliance (GRC) exercise. It is not an accredited audit, it does not certify or claim compliance with any framework, and it is not legal advice.

## What this is

A cybersecurity assessment of a fictional small-satellite operator: Acme Orbital, based in Ahmedabad, India, runs three Earth-observation cubesats, one ground station in Gujarat and cloud-hosted mission operations, and sells imagery to customers.

I am building it in stages:

1. **Sources.** Every framework fact used here is taken from the official publication and cited with its URL, version and the date I checked it.
2. **Operator profile.** Mission, segments, assets, data flows and the security controls Acme Orbital says it has today. I commit and tag the profile before any assessment starts, so the findings cannot quietly reshape the facts they are judged against.
3. **System model.** Space, ground, link and user segments, a data-flow diagram and trust boundaries.
4. **Threat model.** Threats per system element, drawn from the SPARTA framework (The Aerospace Corporation) and the CCSDS 350.1-G report on security threats to space missions, each with an ID.
5. **Controls assessment.** Against NIST IR 8401 (applying the Cybersecurity Framework to the satellite ground segment), with NIST IR 8270 as background.
6. **India regulatory layer.** IN-SPACe authorisation, CERT-In directions and the Digital Personal Data Protection Act, 2023, where customer or imagery data is personal data.
7. **Risk register, remediation roadmap and report** (HTML and PDF), all generated from YAML data, with a validator in CI.

## Status

Work in progress: the repository scaffold. Nothing has been assessed yet.

## How it is built

Documents and data only: no lab, no containers. Python 3.10 with PyYAML and Jinja2; the PDF is printed by headless Chrome or Edge.

```
py -3.10 -m pip install -r requirements.txt
```

## Related work

- [ISO/IEC 27001:2022 + DPDP Act gap assessment](https://github.com/dragonday3/iso27001-dpdp-assessment) of a fictional Indian fintech, built the same way.

## AI assistance

I used an AI coding assistant (Claude) to help draft text, write the build scripts and review each stage. I choose the scope, check every framework citation against its official source and review each change before committing it.

## License

Code: MIT (see `LICENSE`). Written content and data: CC BY 4.0 (see `LICENSE-CONTENT`).
