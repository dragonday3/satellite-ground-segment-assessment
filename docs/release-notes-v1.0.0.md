# Release notes for v1.0.0, 20 December 2026

A cybersecurity assessment of a small satellite operator, from the company profile to a risk register and a roadmap.

> **Fictional organisation. Portfolio exercise. Not a certification or compliance audit.**
> "Acme Orbital" does not exist. This is not legal advice.

**Start here:** the [report as PDF](https://github.com/dragonday3/satellite-ground-segment-assessment/blob/v1.0.0/out/report.pdf). Its first page is a summary.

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

## What is in it

- A company profile and scoring rules, pre-registered with the public tag `profile-v1` before any assessment.
- A system model with data-flow diagrams and trust boundaries.
- Threats, using SPARTA and CCSDS 350.1-G-3.
- Controls, against NIST IR 8401. It is built on CSF 1.1, so each row also has its place in CSF 2.0.
- Indian legal duties: CERT-In, IN-SPACe, geospatial rules, the IT Act and the DPDP Act.
- A risk register and a roadmap that says what to do first.
- The data as YAML, the build that works out every score, and the checks.

## Know the limits

- The profile, the rules and the assessment come from the same person and the same AI assistant. Pre-registration shows what came first. It does not make the result independent.
- Two AI second raters scored samples. They belong to the same model family as the assistant.
- The scores after the plan are estimates. Nobody tested a treatment.
- One source, the Remote Sensing Data Policy of 2011, could not be opened and is marked unverified.

## AI assistance

I used an AI assistant (Claude) throughout. It drafted the company profile, the ratings, the text and the build scripts, checked the citations against the official documents and reviewed each phase. I read the report and the scoring rules, checked a sample of the citations against the official texts myself, and approved the release.

## Licences

Code: MIT. Text and data: CC BY 4.0. SPARTA technique IDs, titles and tactics stay under The Aerospace Corporation's licence:

> The Aerospace Corporation. This work is reproduced and distributed with the permission of The Aerospace Corporation.

The [changelog](https://github.com/dragonday3/satellite-ground-segment-assessment/blob/v1.0.0/CHANGELOG.md) lists the steps and the corrections.
