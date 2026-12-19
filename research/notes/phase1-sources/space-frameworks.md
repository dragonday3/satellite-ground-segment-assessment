# Space frameworks: SPARTA, CCSDS 350.1-G, NIST IR 8401, NIST IR 8270, CSF 1.1 / 2.0
Date: 2026-12-19 (all sources retrieved this date; mapping workbooks opened on the same date, section 7) | Confidence: high for items marked verified, medium overall (see Open questions)

## Method note
- Pages and PDFs were fetched with `curl` (plain HTTPS GET of official pages and PDFs); PDFs were read with `pdftotext` and searched by section, never dumped whole. sparta.aerospace.org serves an incomplete TLS certificate chain to some clients; `curl` accepts it.
- A web search was used only to find the official URL of the NIST CSF 1.1-to-2.0 transition spreadsheet; the facts below about it come from the NIST FAQ page and the workbook itself (section 7), not from the search result.
- Only publisher domains used as evidence: sparta.aerospace.org, ccsds.org / public.ccsds.org, csrc.nist.gov, nvlpubs.nist.gov, nist.gov. doi.org links are given only as persistent identifiers that resolve to nvlpubs.nist.gov.
- Quotes are short (<25 words). No standard text is copied beyond that.

## Summary table
| Source | Identifier | Version / issue | Date | Canonical URL | Status |
|---|---|---|---|---|---|
| SPARTA (Space Attack Research and Tactic Analysis) | none (versioned site and STIX dataset) | v4.0.1 (current) | live 2026-08-24 | https://sparta.aerospace.org | verified |
| Security Threats against Space Missions (CCSDS Informational Report) | CCSDS 350.1-G-3 (Green Book) | Issue 3 | February 2022 | https://ccsds.org/Pubs/350x1g3.pdf | verified |
| Satellite Ground Segment: Applying the Cybersecurity Framework to Satellite Command and Control | NIST IR 8401 | Final (no revision listed) | December 2022 (CSRC history: final 12/30/22) | https://csrc.nist.gov/pubs/ir/8401/final | verified |
| Introduction to Cybersecurity for Commercial Satellite Operations | NIST IR 8270 | Final | July 2023 (CSRC history: final 07/25/23) | https://csrc.nist.gov/pubs/ir/8270/final | verified |
| Framework for Improving Critical Infrastructure Cybersecurity (CSF 1.1) | NIST CSWP 6 (DOI suffix NIST.CSWP.04162018) | Version 1.1 | April 16, 2018 | https://doi.org/10.6028/NIST.CSWP.04162018 | verified |
| The NIST Cybersecurity Framework (CSF) 2.0 | NIST CSWP 29 | 2.0 | February 26, 2024 | https://doi.org/10.6028/NIST.CSWP.29 | verified |
| CSF 1.1 to 2.0 mapping (OLIR crosswalk + NIST supplemental spreadsheet) | no publication number | crosswalk dated 20240220 in filename | files last-modified 2024-09-29 / 2024-12-02 (HTTP headers) | see section 5 | verified (existence, format); row content not opened |
| NIST reuse terms | n/a | n/a | n/a | see section 6 | verified |

---

## 1. SPARTA

- **Exact title / publisher**: "Space Attack Research and Tactic Analysis (SPARTA)" matrix, The Aerospace Corporation. Home page title `SPARTA`; first sentence of its description meta tag spells the name. https://sparta.aerospace.org — verified.
- **Identifier**: none (no document number). Related Aerospace reports named on the home page: "TOR 2021-01333 REV A", "TOR-2023-02161 Rev A" ("applies SPARTA to derive NIST 800-53 controls"), "VTR-2026-00702 Rev A" ("basis for ground segment guidance"). Home page intro paragraph — verified. (The three reports themselves were not opened, except that the VTR PDF link exists: https://sparta.aerospace.org/resources/VTR-2026-00702-Rev%20A%20-%20Ground%20System%20Cyber%20Defenses%20and%20Risk-Based%20Tiering.pdf — link verified present, content unverified.)
- **Current version and date**: v4.0.1, live from August 24 2026. Home banner: "SPARTA v4.0.1 is now live (August 24 2026)!" Versions page lists v4.0.1 start "August 24 2026"; updates page: "This is the current version of SPARTA". https://sparta.aerospace.org/resources/versions and /resources/updates-current — verified. Previous: v4.0 (Aug 06 2026 to Aug 24 2026), v3.2 (Mar 11 2026 to Aug 06 2026), v3.1 (Sep 08 2025), v3.0 (Apr 15 2025), v2.0 (Jun 11 2024).
- **Version scheme**: "majorUpdate.minorUpdate.textFixes.websiteFixes" (versions page) — verified.
- **v4.0.1 change content**: updates page lists "Minor website fixes" and "Fixed STIX bundles"; one modified countermeasure, CM0003 (TEMPEST / EMSEC). Updates page, v4.0.1 section — verified.
- **Status**: active, "ongoing project". Footer: "SPARTA is an ongoing project created by the Aerospace Corporation. Approved for Public Release. OTR 2022-01250". — verified.
- **Tactics (9, all)**: ID format is `ST` + 4 digits, linked as `/tactic/ST000n`. Home matrix links, verified:
  - ST0001 Reconnaissance (9 techniques)
  - ST0002 Resource Development (5)
  - ST0003 Initial Access (13)
  - ST0004 Execution (18)
  - ST0005 Persistence (5)
  - ST0006 Defense Evasion (12)
  - ST0007 Lateral Movement (7)
  - ST0008 Exfiltration (10)
  - ST0009 Impact (8)
  - Counts in brackets come from the home matrix header; they sum to 87, which matches the 87 unique technique links counted on the home page. URL pattern: https://sparta.aerospace.org/tactic/ST0001.
- **Technique ID format**: two-to-three letter tactic prefix + hyphen + 4 digits, e.g. `REC-0001`; prefixes seen: REC, RD, IA, EX, PER, DE, LM, EXF, IMP (it is NOT the tactic's ST id). URL `/technique/<ID>/`. 87 unique technique links on the home page of v4.0.1 — verified (count by script over page HTML). Examples:
  - REC-0001 "Gather Spacecraft Design Information" — https://sparta.aerospace.org/technique/REC-0001/
  - IA-0001 "Compromise Supply Chain" — https://sparta.aerospace.org/technique/IA-0001/
- **Sub-technique ID format**: technique ID + `/` + 2 digits, e.g. `REC-0001/01`; URL `/technique/<ID>/<nn>/`. 133 unique sub-technique links on the home page — verified. Examples:
  - REC-0001/01 "Software Design" — https://sparta.aerospace.org/technique/REC-0001/01/
  - EXF-0002/01 "Power Analysis Attacks" — https://sparta.aerospace.org/technique/EXF-0002/01/
  - Caveat: some techniques show "(0)" sub-techniques (e.g. IA-0002 "Compromise Software Defined Radio"), so not every technique has children.
- **Countermeasure ID format**: `CM` + 4 digits, URL `/countermeasures/CM00nn`. 90 countermeasure links (CM0001 to CM0090) on /countermeasures/SPARTA — verified (count by script). Examples:
  - CM0001 "Protect Sensitive Information" — https://sparta.aerospace.org/countermeasures/CM0001
  - CM0003 "TEMPEST / EMSEC" — https://sparta.aerospace.org/countermeasures/CM0003 (page fields seen: "ID: CM0003 Tier: II", "Created: 2022/10/19", "Last Modified: 2026/08/24")
  - CM0090 "Continuous Monitoring" is the last id.
- **Countermeasure to NIST mapping**: YES. Each countermeasure page has a "NIST Rev5 Controls" block. CM0003 lists PE-19, PE-19(1), PE-21, SC-8(3). The same page also maps to D3FEND, ISO 27001 (A.7.5, A.7.8, A.8.12), NASA Best Practice Guide ids, "ESA Space Shield Mitigation", and MITRE EMB3D. A "NIST References" index page, https://sparta.aerospace.org/countermeasures/references, is headed "SP 800-53 Revision 5". — verified for CM0003 and the index; the mapping was not checked for all 90 countermeasures.
- **Download / export**:
  - STIX 2.1 JSON, latest: https://sparta.aerospace.org/download/STIX?f=latest . HEAD request returned `Content-Disposition: inline; filename=sparta_data_v4.0.1.json`, `Content-Type: application/json`, `Content-Length: 4815309` (about 4.8 MB). Not downloaded. Versioned files: `/download/STIX?f=sparta_data_v4.0.1.json` (also v1.0 to v4.0). Working-with page: "The SPARTA dataset is available in STIX 2.1" and "all other representations are derived from the STIX dataset". https://sparta.aerospace.org/resources/working-with — verified (headers only; contents of the JSON not inspected).
  - Excel export: built dynamically on the same page (select version v1.0..v4.0.1 and datasets: tactics, techniques, countermeasures, NIST references, etc.). No fixed file URL found, so it is not a stable citation target — verified that the feature exists, file URL unverified.
  - No CSV found. JSON Creator and Navigator tools exist (links on the nav), not examined.
- **Terms / licence / citation** (https://sparta.aerospace.org/terms-of-service, verified):
  - Licence: "non-exclusive, royalty-free license to use SPARTA for research, development, and commercial purposes."
  - Condition: copies are authorized "provided that you reproduce Aerospace's copyright designation and this license in any such copy."
  - Required attribution string given on the page: "The Aerospace Corporation. This work is reproduced and distributed with the permission of The Aerospace Corporation."
  - Disclaimer: provided "AS IS"; Aerospace "does not claim SPARTA enumerates all possibilities".
  - Logo: trademarked (®), may be used if the registered symbol stays visible.
  - SPARTA also reproduces MITRE ATT&CK material under MITRE's terms (Apache 2.0 notice referenced on the same page).
  - Reading for the repo: listing SPARTA IDs and names appears permitted for "research, development, and commercial purposes", provided the copyright designation and the licence text are reproduced with any copy. That is my reading of the page, not legal advice. The exact "copyright designation" wording to reproduce is not separately given beyond the attribution string above; treat as open.

## 2. CCSDS 350.1-G (Security Threats against Space Missions)

- **Exact title**: "Security Threats Against Space Missions", cover reads "INFORMATIONAL REPORT, CCSDS 350.1-G-3, GREEN BOOK, February 2022". Running header: "CCSDS REPORT CONCERNING SECURITY THREATS AGAINST SPACE MISSIONS". PDF p. i. The CCSDS catalogue spells it "Security Threats against Space Missions". — verified.
- **Issue / date**: "Issue: Informational Report, Issue 3", "Date: February 2022", "Location: Washington, DC, USA" (PDF p. i, Authority block). — verified.
- **Publisher**: CCSDS Secretariat (NASA, Washington DC) — p. i.
- **URLs**: catalogue entry https://ccsds.org/publications/greenbooks/entry/3119/ ; PDF https://ccsds.org/Pubs/350x1g3.pdf (the old https://public.ccsds.org/Pubs/350x1g3.pdf 301-redirects to it). PDF fetched, 1,491,984 bytes. — verified. Catalogue abstract: "overview of potential threats against various categories of civilian space missions".
- **Newer issue / draft**: Green Books listing (https://ccsds.org/publications/greenbooks/) and the all-publications listing show only "CCSDS 350.1-G-3" for 350.1. https://public.ccsds.org/Pubs/350x1g4.pdf returns 404. No G-4 found. Draft (red/pink book) check was not done on a dedicated drafts page. — verified for "no later issue in the published listings"; drafts unverified.
- **DOI**: none seen for CCSDS 350.1-G-3. — not found.
- **Threat structure** (PDF, section numbers and headings, verified from contents and body):
  - 1 Introduction; 2 Overview (2.2 Definition of the term 'threat', 2.3 Threat agents/sources and vulnerabilities, 2.4 Attacks against missions and mission impacts)
  - 3 Threat sources and threats applicable to space missions: 3.2 Threat sources; 3.3 Types of threats (3.3.2 Active threats, 3.3.3 Passive threats); 3.4 Common threats applicable to space missions, with subsections:
    - 3.4.2 Data modification
    - 3.4.3 Ground system loss
    - 3.4.4 Interception of data
    - 3.4.5 Jamming
    - 3.4.6 Denial-of-service
    - 3.4.7 Masquerade
    - 3.4.8 Replay
    - 3.4.9 Software threats
    - 3.4.10 Unauthorized access
    - 3.4.11 Tainted hardware components
    - 3.4.12 Supply chain threats
  - (3.4.1 is "Overview"; so 11 named threats in 3.4.2 to 3.4.12.) Figure 3-2 (p. 3-4) groups threats by element (Space, Users, System/Network, Control), including extras not in 3.4.x such as Social Engineering, Physical Attacks, Traffic Analysis, Hardware Failures, Space Debris. The body says "non-exhaustive list" (3.4.1).
  - 4 Threat assessment methodology; 5 Threats against illustrative mission types: 5.2 Human space flight, 5.3 Earth observation satellites (Table 5-2, p. 5-5, with threat, impact, probability 1-5 and security mechanisms), 5.4 Communications satellites, 5.5 Science missions, 5.6 Navigation satellites, 5.7 Threat summary and security mechanisms to counter threats; Annex A Acronyms.
  - Relevance for the project: Table 5-2 (Earth Observation) is the document's own illustrative threat list for an EO mission. Table rows were only partly read (Data Corruption, Ground facility physical attack, Interception visible); the full table was not extracted.
- **Copyright / reproduction**: the PDF itself carries no copyright statement (only a photo permission credit, p. unnumbered, line citing Wikimedia Commons). CCSDS site statement, located in page content at https://ccsds.org/publications/greenbooks/ and https://ccsds.org/security-privacy-notice/ (embedded text): "In general, reasonable reuse of materials published in CCSDS documents is permitted with attribution". It continues that formal reprint permission is available in writing on request to the Secretariat. — verified. The page footer reads "Copyright 2026 CCSDS/ASRC Federal Agile Decision Sciences All rights reserved" (site, not the document).

## 3. NIST IR 8401

- **Exact title**: "Satellite Ground Segment: Applying the Cybersecurity Framework to Satellite Command and Control" — NIST Interagency or Internal Report 8401, Computer Security Division, NIST (with MITRE co-authors). https://csrc.nist.gov/pubs/ir/8401/final — verified.
- **Dates**: CSRC "Date Published: December 2022"; Document History "04/18/22: IR 8401 (Draft); 12/30/22: IR 8401 (Final)". PDF cover "December 2022"; "Approved by the NIST Editorial Review Board on 2022-10-24" (p. ii). — verified.
- **DOI**: https://doi.org/10.6028/NIST.IR.8401 (resolves to the PDF). **PDF**: https://nvlpubs.nist.gov/nistpubs/ir/2022/NIST.IR.8401.pdf. — verified.
- **Status**: Final. CSRC shows no withdrawal or supersession notice. Probed `/pubs/ir/8401/r1/...` and `/upd1/...` on CSRC: 404. CSRC's publication search is JavaScript-rendered, so a search-based check for "CSF 2.0 version of IR 8401" was not possible. Conclusion: no later revision, update or draft found as of 2026-12-19 (absence from the page history; not a positive statement from NIST). — verified for page history, search unverified.
- **CSF version**: the document never states "built on CSF 1.1" in a sentence. Evidence is the reference entry for [NIST-CSF]: "Framework for Improving Critical Infrastructure Cybersecurity, Version 1.1" (April 2018, https://doi.org/10.6028/NIST.CSWP.6), in the References section (printed pages 43 ff.). It cites NIST SP 800-53 Rev 5 and uses the 1.1 identifier style (ID.AM-1, PR.AC-2, PR.PT-3...). It predates CSF 2.0 (Feb 2024). — verified (reference entry); the "built on 1.1" conclusion is mine. Note the DOI in the reference list is the CSWP.6 form; NIST now also uses the file-name form NIST.CSWP.04162018, which resolves to the same PDF.
- **Structure** (printed pp. 7-10, then Baseline Profile pp. 10-42):
  - Intro describes the Framework Core, Tiers and Profiles. Profile definition quoted: "A 'target' Profile is a set of Subcategories that are selected by an organization as being relevant" (p. 9).
  - Profile organised by the five CSF 1.1 Functions: Identify (Table 1, p. 10), Protect (Table 2, p. 19), Detect (Table 3, p. 31), Respond (Table 4, p. 37), Recover (Table 5, p. 41).
  - Each table has three columns: "Subcategory | Applicability to the Ground Segment | References". Under each Category heading is a descriptive paragraph, then rows of Subcategories. The "References" column points to NIST SP 800-53 Rev 5 controls, SP 800-160 v1, SP 800-37 r2, IEC 61850-90-4, etc. Example row ID.AM-1 with [NIST-SP800-53r5] CM-8, CM-9, PM-5. — verified.
  - Subcategory ID format: CSF 1.1 style, `ID.AM-1`, `PR.PT-3`, `DE.AE-1`, `RS.CO-5`, `RC.IM-1`. (A few appear typeset with a space, e.g. "PR. PT-3".)
  - Category headings found: 23 (ID 6, PR 6, DE 3, RS 5, RC 3). Counted by script over the PDF text; this matches the CSF 1.1 category list in layout, but the document states no count. — counted, not stated.
  - Subcategory count: the section that introduces the Framework Core says "The 108 Subcategories". (Corrected on 2026-12-19. This note said before that the document states no total.) Matching the 108 CSF 1.1 identifiers from the transition workbook (section 7) against the row labels in Tables 1-5 finds a row for all 108 (ID 29, PR 39, DE 18, RS 16, RC 6); PR.AC-1 is printed "AC-1:", which is why a first script counted 107. — verified (row labels).
  - Relevance rating: NO mission-objective grid and NO priority or rating scale. Applicability is free text per subcategory. Page 10 says "Each of these Categories has at least one Subcategory that applies to the ground segment", and p. 10 advises reviewing "all the Subcategories (including those considered not applicable)". No explicit "not applicable" table column was found. — verified (no scale present); searched for priorit/high/medium/low terms.
  - Document status wording: "The ground segment profile is voluntary and does not issue regulations, define mandatory practices, provide a checklist for compliance" (Executive Summary, p. 1). — verified.
- **Reuse**: PDF p. ii: "may be used by nongovernmental organizations on a voluntary basis and is not subject to copyright in the United States. Attribution would, however, be appreciated by NIST." — verified.

## 4. NIST IR 8270

- **Exact title**: "Introduction to Cybersecurity for Commercial Satellite Operations", NIST IR 8270. Running header reads "Cybersecurity for Commercial Satellite Operations". https://csrc.nist.gov/pubs/ir/8270/final — verified.
- **Date / history**: CSRC "Date Published: July 2023"; "06/29/21: IR 8270 (Draft); 02/25/22: IR 8270 (Draft); 07/25/23: IR 8270 (Final)". PDF cover "July 2023"; "Approved by the NIST Editorial Review Board on 2023-06-09". — verified.
- **DOI / PDF**: https://doi.org/10.6028/NIST.IR.8270 ; https://nvlpubs.nist.gov/nistpubs/ir/2023/NIST.IR.8270.pdf — verified.
- **Status**: Final; `/pubs/ir/8270/r1/final` returns 404; no revision or supersession shown on the CSRC page. — verified (page); same search-limit caveat as IR 8401.
- **What it covers** (abstract, CSRC): "a general introduction to cybersecurity risk management for the commercial satellite industry". It adds that it is "by no means comprehensive" and "nor does it explore risks to satellite vehicles". Contents (PDF table of contents): conceptual high-level architecture of satellite operations; spacecraft life-cycle phases; intro to the Cybersecurity Framework; creating a cybersecurity program (profile, case study); Appendix A "Examples of Relevant Regulations". — verified.
- **CSF version**: it references "Cybersecurity, Version 1.1" (CSF 1.1) in its reference list and Fig. 4; same pre-2.0 position as IR 8401. — verified (reference entry seen).
- **Reuse**: the PDF links to "Copyright, Use, and Licensing Statements" (p. ii). An explicit "not subject to copyright" sentence was not found in its front matter; see section 6 for NIST's own statement. — front-matter sentence unverified.

## 5. NIST Cybersecurity Framework 1.1 and 2.0, and the 1.1 to 2.0 mapping

- **CSF 1.1**: "Framework for Improving Critical Infrastructure Cybersecurity, Version 1.1", National Institute of Standards and Technology, April 16, 2018 (PDF cover). NIST CSWP 6. DOI https://doi.org/10.6028/NIST.CSWP.04162018 (resolves to https://nvlpubs.nist.gov/nistpubs/CSWP/NIST.CSWP.04162018.pdf). Landing: https://www.nist.gov/cyberframework/csf-11-archive ("CSF 1.1 Archive"; also offers "Framework Version 1.1 Core (Excel)"). Status: archived; NIST site now leads with CSF 2.0. — verified. The older DOI form 10.6028/NIST.CSWP.6 (used in IR 8401) also resolves, not re-tested.
- **CSF 2.0**: "The NIST Cybersecurity Framework (CSF) 2.0", NIST CSWP 29, February 26, 2024 (PDF p. 1). DOI https://doi.org/10.6028/NIST.CSWP.29 (resolves to https://nvlpubs.nist.gov/nistpubs/CSWP/NIST.CSWP.29.pdf). CSRC landing https://csrc.nist.gov/pubs/cswp/29/the-nist-cybersecurity-framework-csf-20/final (HTTP 200; page contents not parsed). NIST hub: https://www.nist.gov/cyberframework. — verified (PDF fetched and read).
- **Gaps in 2.0 numbering**: CSWP 29, Appendix A: "gaps in numbering indicate CSF 1.1 Subcategories that were relocated in CSF 2.0." (p. 15). — verified.
- **Official 1.1 to 2.0 mapping exists, two files, both from NIST** (all described on NIST's FAQ, https://www.nist.gov/cyberframework/faqs, "Do you have any resources to show the difference between CSF 1.1 to CSF 2.0?"):
  1. OLIR crosswalk, Excel: https://csrc.nist.gov/csrc/media/Projects/olir/documents/submissions/CSFv1.1_to_CSFv2.0_CROSSWALK_20240220.xlsx . HTTP 200, `application/vnd.openxmlformats-officedocument.spreadsheetml.sheet`, 26,451 bytes, last-modified 2024-09-29. NIST describes it as "an Informative Reference". Same data via the CSF JSON download https://csrc.nist.gov/extensions/nudp/services/json/csf/download?olirids=all (HTTP 200 but `Content-Length: 0` on HEAD, content unverified).
  2. "CSF 1.1 to CSF 2.0 Core Transition Changes" supplemental spreadsheet: https://www.nist.gov/system/files/documents/2024/09/19/CSF%201.1%20to%202.0%20Core%20Transition%20Changes.xlsx (landing: https://www.nist.gov/document/csf-11-csf-20-core-transition-changes). HTTP 200, xlsx, 58,412 bytes, last-modified 2024-12-02. NIST: it explains "the transitions of individual Categories and Subcategories ... to aid anyone converting a CSF 1.1 Profile" to 2.0.
  - NIST also says on the same FAQ: "There was no removal of content from 1.1 to 2.0; the meaning of all 1.1 content is included within CSF 2.0", with the example that PR.DS-3 moved to ID.AM-08.
  - Verified: both files exist, formats, sizes, dates (HTTP headers). Both workbooks were then downloaded and opened: see section 7 for their internal dates, sheets and row counts.
- **Direct 1:1 mapping**: not one-to-one. Per NIST, some 1.1 subcategories are moved, merged or split, and 2.0 adds a sixth Function, Govern (GV). The FAQ says "Why was Govern added as a new Function" (text seen), but a count of 2.0 subcategories was not captured here.

## 6. NIST reuse terms

- IR 8401 PDF p. ii (verified): "may be used by nongovernmental organizations on a voluntary basis and is not subject to copyright in the United States. Attribution would, however, be appreciated by NIST."
- NIST page "Copyright, Fair Use, and Licensing Statements for SRD, Data, Software and Technical Series Publications", https://www.nist.gov/open/copyright-fair-use-and-licensing-statements-srd-data-software-and-technical-series-publications (verified, page fetched): "works of NIST employees are not subject to copyright protection in the United States" (17 U.S.C. 105), and "NIST data or other works may be subject to copyright protection in foreign countries". Also "NIST may also obtain and hold copyright in data/works created by non-NIST employees (e.g., NIST contractors) when copyright is assigned to NIST".
- Relevance: IR 8401 and IR 8270 have a MITRE co-author; the PDF's own statement for IR 8401 (above) still covers the document as published. The same page also contains the section "NIST Technical Series Publications" (not read in full), which governs IR/CSWP; its text for publications was not captured. CSWP 29 and IR 8270 link to the same policy (front matter), explicit sentence not read in either.

## What this means for the repo (satellite-ground-segment-assessment)
- SPARTA IDs and names can be listed with the attribution string and licence notice kept. Use the v4.0.1 STIX file as the pinned data source.
- Use IR 8401's CSF 1.1 subcategory IDs as the assessment frame and the NIST OLIR crosswalk plus the "Core Transition Changes" workbook for the CSF 2.0 note. Do not state or imply a 1:1 mapping.
- IR 8401 has no per-objective priority grid, so any relevance or priority rating in the assessment is the repo's own and must be labelled that way.

## 7. NIST mapping workbooks opened

Both workbooks were downloaded from the URLs in section 5 on 2026-12-19 and read with Python's standard `zipfile` module (`docProps/core.xml`, `xl/workbook.xml`, shared strings and sheet rows). Neither workbook has a title in its document properties. The crosswalk has no title anywhere, so its title comes from NIST's FAQ; the transition workbook is titled in a text box on its overview sheet.

- **OLIR crosswalk** (`CSFv1.1_to_CSFv2.0_CROSSWALK_20240220.xlsx`, 26,451 bytes):
  - Document properties: created 2024-02-02T18:54:28Z, modified 2024-02-20T18:27:43Z. The modified date matches the date in the file name. The HTTP Last-Modified (2024-09-29) is the web server's copy date, not the workbook's.
  - One worksheet, "Relationships". Header columns: Focal Document Element, Focal Document Element Description, Reference Document Element, Reference Document Element Description (Optional), Comments (Optional), Strength of Relationship (Optional).
  - The focal elements are CSF 2.0 identifiers (GV, GV.OC, GV.OC-01, ...) and the reference elements are CSF 1.1 identifiers (ID.GV, ID.BE, ID.BE-2, ...).
  - 205 data rows: 185 map to a CSF 1.1 element; 20 have an empty reference column and the comment "Conceptually new in 2.0". 107 distinct CSF 1.1 subcategories appear as reference elements. The one CSF 1.1 subcategory that does not appear is RC.CO-2 (the transition workbook maps it into RC.CO-04).
- **Core Transition Changes** (`CSF 1.1 to 2.0 Core Transition Changes.xlsx`, 58,412 bytes):
  - Document properties: created 2024-09-20T19:47:24Z, modified 2024-11-24T18:03:21Z. The upload path date (2024/09/19) and HTTP Last-Modified (2024-12-02) differ; I use the workbook's own modified date.
  - Two worksheets: "Spreadsheet Overview" (column definitions) and "Change Analysis CSF 1.1-2.0". Header columns of the second: CSF 1.1 Identifier, CSF 1.1 Description, CSF 1.1 SORT-ID, Relocation, Noteworthy Modifications, CSF 2.0 Identifier, CSF 2.0 Description, New in CSF 2.0, CSF 2.0 SORT-ID, Implementation Examples.
  - 211 data rows: 166 for CSF 1.1 subcategories (108 distinct: ID 29, PR 39, DE 18, RS 16, RC 6), 33 for CSF 1.1 Functions and Categories, 12 with no CSF 1.1 identifier (new in 2.0).
  - Relocation values: "Y (incorporated into)" 116 rows, "N" 45, "Y (moved to)" 38, "N/A" 12 (only the 12 rows with no CSF 1.1 identifier).
  - A CSF 1.1 subcategory can map to more than one CSF 2.0 subcategory. PR.DS-3 has two rows, to ID.AM-08 and to PR.PS-03; the FAQ's example names only ID.AM-08. The crosswalk has the same two mappings for PR.DS-3.
- Consequence for the controls assessment: the CSF 2.0 column is filled from the Core Transition Changes workbook row by row, and a 1.1 subcategory that maps to several 2.0 subcategories lists all of them.

## Open questions (everything unverified or not done)
1. SPARTA: the exact "Aerospace's copyright designation" wording to reproduce is not separately given; only the attribution string and licence text were found. Terms page was read in full for its main paragraphs; whether a standalone copyright line exists elsewhere is unknown.
2. SPARTA: Excel export has no stable URL; JSON contents of `sparta_data_v4.0.1.json` were not opened (only headers). The counts (87 techniques, 133 sub-techniques, 90 countermeasures) come from the website pages, not the STIX file; they may differ from STIX object counts (e.g. revoked or deprecated objects).
3. SPARTA: NIST mapping was checked on one countermeasure (CM0003) and the NIST references index, not all 90. VTR-2026-00702 and the two TOR reports were not opened.
4. CCSDS 350.1-G: no draft or red/pink-book check for a replacement; no DOI found; table 5-2 not fully read; the CCSDS reuse statement was found in embedded page content, not on a dedicated copyright page.
5. IR 8401: exact total of subcategories not stated by NIST; a script found 107 (Protect 38), while CSF 1.1 has 108 (Protect 39, per the transition workbook in section 7), and the difference is PR.AC-1, which the PDF prints as "AC-1:"; every one of the 108 has its own row label, so the profile covers all of them; no "built on CSF 1.1" sentence, only the reference entry; no CSRC-search confirmation of "no later revision" (search is rendered by JavaScript).
6. IR 8270 and CSF 2.0: full-text search finds only a pointer headed "Copyright, Use, and Licensing Statements", no separate copyright sentence; CSF 1.1 has no copyright or licence text at all. IR 8270: no later revision found by URL probing only.
7. CSF 2.0 mapping workbooks: opened (section 7). Still open: the CSF JSON download URL returned an empty HEAD response, and the CSF 2.0 Reference Tool is rendered by JavaScript and was not checked.

## Sources (deduplicated)
- https://sparta.aerospace.org (home), /resources/versions, /resources/updates-current, /resources/working-with, /resources/faq, /terms-of-service, /tactic/ST0001, /technique/REC-0001/, /technique/IA-0001/, /countermeasures/SPARTA, /countermeasures/CM0001, /countermeasures/CM0003, /countermeasures/references, /download/STIX?f=latest
- https://ccsds.org/publications/greenbooks/ , https://ccsds.org/publications/greenbooks/entry/3119/ , https://ccsds.org/Pubs/350x1g3.pdf , https://ccsds.org/security-privacy-notice/
- https://csrc.nist.gov/pubs/ir/8401/final , https://nvlpubs.nist.gov/nistpubs/ir/2022/NIST.IR.8401.pdf , https://doi.org/10.6028/NIST.IR.8401
- https://csrc.nist.gov/pubs/ir/8270/final , https://nvlpubs.nist.gov/nistpubs/ir/2023/NIST.IR.8270.pdf , https://doi.org/10.6028/NIST.IR.8270
- https://doi.org/10.6028/NIST.CSWP.04162018 , https://www.nist.gov/cyberframework/csf-11-archive , https://doi.org/10.6028/NIST.CSWP.29 , https://nvlpubs.nist.gov/nistpubs/CSWP/NIST.CSWP.29.pdf , https://csrc.nist.gov/pubs/cswp/29/the-nist-cybersecurity-framework-csf-20/final , https://www.nist.gov/cyberframework
- https://www.nist.gov/cyberframework/faqs , https://csrc.nist.gov/csrc/media/Projects/olir/documents/submissions/CSFv1.1_to_CSFv2.0_CROSSWALK_20240220.xlsx , https://www.nist.gov/system/files/documents/2024/09/19/CSF%201.1%20to%202.0%20Core%20Transition%20Changes.xlsx , https://csrc.nist.gov/extensions/nudp/services/json/csf/download?olirids=all
- https://www.nist.gov/open/copyright-fair-use-and-licensing-statements-srd-data-software-and-technical-series-publications
- Discovery only (not evidence): a web search that surfaced the NIST transition spreadsheet URL.
