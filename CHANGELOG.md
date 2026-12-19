# Changelog

> **Fictional organisation. Portfolio exercise. Not a certification or compliance audit.**

Changes to the company profile and the scoring rules have [their own log](docs/profile-changelog.md). Commits in brackets.

## Not in a release yet

- The report can be read [online](https://dragonday3.github.io/satellite-ground-segment-assessment/), on GitHub Pages. Its content is the same.

## 1.0.0, 2026-12-20

### Added

- Official sources with version, dates and links (`6f6c663`).
- Company profile and scoring rules, pre-registered with the tag `profile-v1` before any assessment (`7633ae0`).
- System model with data-flow diagrams (`aebde00`).
- Threat model with SPARTA and CCSDS 350.1-G-3. The ratings were committed (`f758aab`) before an AI second rater rated a sample (`7409c41`).
- Controls assessment against NIST IR 8401. The scores were pushed (`31f06bd`) before an AI second rater scored a sample (`b2f63be`).
- Indian legal duties (`8dfdbff`), with section 43A of the IT Act and its rules of 2011 (`3439094`).
- Risk register, roadmap and heat map (`1f88419`).
- HTML and PDF report, and checks on GitHub Actions (`f4826ac`).

### Corrected before the release

- **AI disclosure.** The README and the report said that AI helped to draft and that I checked every citation and reviewed each change. AI did far more than that. The disclosure now says what it did and what I reviewed myself. Other lines that said I had opened, read or checked something now say only that it was done.
- **Threats.** A review found that insiders were treated unevenly. The ratings outside the second rater's sample were corrected, and one threat became Critical (`7409c41`).
- **Controls.** A review after the second rating lowered four levels: ID.GV-1, PR.DS-7, RS.AN-2 and RS.IM-1 (`b2f63be`).
- **Sources.** Three sources were marked verified on thin evidence and were checked again (`7f740db`).
- **Risk register.** The short version of the rules did not say that a legal duty with its own score drops when an action closes its gap. The methodology had it right, and no score changed (`f4826ac`).
- **PDF.** The right border of the figures was cut off.
- **Test package.** pypdf is updated to a version without known weaknesses. Only the tests use it, on the PDF in this repository.
