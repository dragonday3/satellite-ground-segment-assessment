# Assessment methodology

> **Fictional organisation. Portfolio exercise. Not a certification or compliance audit.**
> Acme Orbital does not exist. I wrote the company, its systems and its control gaps for this exercise.

I fixed this method before rating any threat, control or risk. It is in the same commit as the Acme Orbital profile v1, tagged `profile-v1`. Any later change goes in the changelog at the end, with a date and a reason.

The scales are mine. They follow common risk-management and maturity practice, but they are not taken from SPARTA, CCSDS or NIST. In particular, NIST IR 8401 (S-03) gives no priority or rating scale, so every rating in this assessment is my own judgement under the rules below.

## 1. What pre-registration does and does not show

The pushed tag shows that I published the profile and the scales before I published any assessment. After that I can't change a fact or a scale without it showing.

It does not make the assessment independent. I wrote the company and I assess it. I had also read the sources, including SPARTA's tactic list and the structure of NIST IR 8401, before I wrote the profile. I tried to describe a believable small operator, with some things done well, some partly done and some missing, and I did not add a gap to match a listed technique. A reader can't verify that intention, so treat the number of gaps as a product of the exercise, not as evidence about real operators.

## 2. Evidence basis

- Every statement about Acme Orbital's current state cites at least one profile fact (`P-NNN`) in [`data/profile.yml`](../data/profile.yml).
- Each assessed item cites **every** fact that bears on it, good or bad, not only the ones that support its score.
- The `assets` list of a fact decides which assets it covers. A fact with an empty list covers everything in the company.
- If no fact supports a statement, I don't make the statement. The item is recorded as "not evidenced".
- Facts about frameworks and laws cite a source (`S-NN`) in [`data/sources.yml`](../data/sources.yml).

## 3. Threat rating

Each threat names the system elements it affects, the profile facts that make it possible or limit it, and matching SPARTA or CCSDS 350.1-G-3 entries.

1. **Applicability.** A threat is *applicable* if the profile has an element it could act on. Otherwise it is *not applicable*, with a reason that cites a fact. Threats that don't apply stay in the list and are not rated.
2. **Likelihood** comes from the lookup table in §6.1 and **impact** from the table in §6.2. Both describe the current position, with the controls in the profile in place.
3. The level is computed from the score (§6.3).

A technique listed in SPARTA is something that could be done. Its presence there is not a reason for a higher likelihood.

## 4. Control maturity (0–5)

Used for each applicable subcategory of NIST IR 8401.

### 4.1 Scope of a subcategory

NIST IR 8401 is a profile for the ground segment, so the satellites themselves (`site: orbit`) are not scored here. Weaknesses on board are covered by the threat model and the risk register.

What "everything in scope" means depends on the category. I fixed the type of scope for each one now:

| Scope type | Categories | Everything in scope means |
|---|---|---|
| Company | ID.BE except ID.BE-5; ID.GV; ID.RM; RS.CO; RS.IM; RC.IM; RC.CO; ID.AM-6; ID.RA-2 to ID.RA-6; PR.IP-7; PR.IP-8 | The company as a whole |
| People | PR.AT; PR.IP-11 | The group of people the subcategory names. If it names none, all staff. PR.AT-3 is about supplier staff only, so staff training doesn't count there. |
| Suppliers | ID.SC | All suppliers in the profile, or the group of suppliers the subcategory names |
| Assets | Everything else: ID.AM, ID.BE-5, ID.RA-1, PR.AC, PR.DS, PR.IP, PR.MA, PR.PT, DE.AE, DE.CM, DE.DP, RS.RP, RS.AN, RS.MI, RC.RP | All assets with `site` station, cloud, office or supplier |

For asset scope, an asset is left out only if the subject of the subcategory does not exist there. For example, an antenna stores no data. Each exclusion is listed in the row with its reason.

### 4.2 Levels

| Level | Name | Meaning in this assessment |
|---|---|---|
| 0 | Absent | No fact shows it done for anything in scope. |
| 1 | Ad hoc | Something is done, but it does not meet level 2. |
| 2 | Repeatable | It is assigned to a role or supplier, it runs continuously, at a fixed interval or at a defined event, and it covers at least one whole unit of the scope. For asset scope, a unit is all in-scope assets of the station, the cloud or the office, or one supplier asset. For the other scopes, a unit is one team or one supplier, or the company if the practice is company-wide. |
| 3 | Defined | As 2, and all four conditions in §4.3 are met. |
| 4 | Managed | As 3, and the facts show that results are measured or reviewed and that problems found are fixed. |
| 5 | Optimised | As 4, and the facts show the practice itself being improved from those results. |

### 4.3 The four conditions for level 3

1. **Coverage.** It covers everything in scope.
2. **Content.** It covers everything the subcategory asks for.
3. **Currency.** It is within its own stated interval and not described as out of date.
4. **Evidence.** A fact mentions a record of it, or a system enforces it.

If any condition fails, the item scores 2 when it meets level 2, otherwise 1. The row names the conditions that fail.

### 4.4 Further rules

1. When two levels seem possible, I take the lower one.
2. "Assigned" does not need a long document. For a company of 35 people, a short procedure, a ticket template or a rule enforced by a system is enough.
3. A practice that happens only as a side effect of another control, or that is a supplier's default which Acme Orbital neither chose nor checks, scores 1.
4. If one fact says a practice is "not done" for some assets and another shows it done for others, both are cited and the coverage condition fails.
5. A technical limit, such as a key that can't be changed, does not raise a score. It is recorded and dealt with in the risk treatment.

**Target.** The target is level 3 for every applicable subcategory. I chose one target for all so that I can't adjust targets row by row. Reaching 3 everywhere is not a requirement of NIST IR 8401, which is voluntary.

**Applicability.** A subcategory is *not applicable* only if Acme Orbital has nothing it could apply to. The reason cites a fact. A missing control is never a reason to mark a subcategory not applicable.

## 5. Gap severity

The build computes severity. It is never typed by hand.

1. `shortfall = target − maturity`. A shortfall of 0 or less is not a gap.
2. Base severity: shortfall 1 is **Low**, 2 is **Medium**, 3 is **High**.
3. **Command-path step.** Severity goes up one step (Low to Medium, Medium to High, High to **Critical**) when an asset-scope gap affects the command path.
   - Each asset-scope row records its in-scope assets and, for each asset that meets all four conditions in §4.3, the facts that show it. The coverage condition is read for that one asset.
   - The build takes every other in-scope asset as affected, whether a fact says the practice is missing there or no fact mentions it. The step applies if any affected asset has `command_path: true` in the profile.
   - So I never list affected assets myself, and silence never scores better than a recorded gap.
4. Company, people and supplier rows never get the step.

The `command_path` flag says where commands, keys, schedules and flight software go. It was set before any scoring. Indian legal duties do not change gap severity. They are assessed separately (§8).

## 6. Likelihood, impact and risk score

### 6.1 Likelihood (1–5)

A fictional company has no real incident frequencies, so for deliberate acts likelihood is looked up from two things.

**What the attacker needs:**

| Class | Needs |
|---|---|
| A | Common tools and remote access only. The target can be reached from the internet, by email or by phone. This includes stealing a login remotely. |
| B | An account or position the attacker already holds, in the company or at a supplier, or physical presence at a site. |
| C | Specialist radio or space equipment or skill. Tampering with a product before delivery is always class C. |

**State of the controls on the route:**

| State | Meaning |
|---|---|
| Open | No fact shows a control the attacker would have to get past. |
| Partial | There is at least one control, and a fact shows it can be avoided or does not cover part of the route. |
| Controlled | There is at least one control, and no fact shows a way around it. |

| Likelihood | Open | Partial | Controlled |
|---|---|---|---|
| Class A | 5 Almost certain | 4 Likely | 2 Unlikely |
| Class B | 4 Likely | 3 Possible | 2 Unlikely |
| Class C | 3 Possible | 2 Unlikely | 1 Rare |

When two states seem possible, I take the more open one. Only controls that stop the act count for the state. Controls that detect it or help recovery count towards impact. If a recorded incident (such as those in P-149) succeeded by the same route, the state is at least Partial.

If a route has several steps, the class is that of the hardest step and the state is that of the best-controlled step. If there are several routes, the one with the highest likelihood counts. Each threat records its class, its state and the facts behind them. I don't adjust the result.

For events nobody causes on purpose, likelihood is the frequency: 1 for less than once in 10 years, 2 for once in 5 to 10 years, 3 for once in 2 to 5 years, 4 for once in 1 to 2 years, 5 for more than once a year. If the profile gives no history, I use 3 for equipment, software or supplier failures and for mistakes, and 2 for natural events.

### 6.2 Impact (1–5)

Score each column for a realistic bad case, not the worst imaginable one, and take the highest.

| Score | Satellites | Delivery to customers | Money (INR) | Data exposed or altered | Regulation |
|---|---|---|---|---|---|
| 1 | Under 1 satellite-day of work lost | Stopped for under 12 hours | Under 2 lakh | Nothing confidential or personal | Nothing to report |
| 2 | 1 to under 7 satellite-days | 12 to under 48 hours | 2 lakh to under 20 lakh | 1 customer's images, or 1 to 10 people's personal data | A report is due, with no further action expected |
| 3 | 7 to under 30 satellite-days | 48 hours to under 7 days | 20 lakh to under 1 crore | 2 to 9 customers' images, or 11 to 100 people's personal data | A regulator asks formal questions |
| 4 | 30 satellite-days or more, or one satellite lost for good | 7 to under 30 days | 1 crore to under 5 crore | 10 or more customers' images, or more than 100 people's personal data | Formal action, or conditions on an authorisation |
| 5 | More than one satellite lost, or someone else can command a satellite | 30 days or more | 5 crore or more | Command keys exposed | Authorisation suspended |

- A satellite-day is one satellite out of work for one day. All three out for two days is 6 satellite-days.
- If fewer than half of the customers are affected, the delivery column scores one lower, but not below 1.
- Altered data counts in the data column if it reaches a customer. If it is used to run a satellite, its effect counts in the satellites column.
- The money bands are set against Acme Orbital's income of about INR 22 crore a year (P-002).

### 6.3 Score and level

`score = likelihood × impact`, computed by the build.

| Score | Level |
|---|---|
| 1–4 | Low |
| 5–9 | Medium |
| 10–16 | High |
| 20–25 | Critical |

No product of two whole numbers from 1 to 5 falls between 17 and 19.

## 7. Risk register

1. A risk groups one or more applicable threats that share a cause and a treatment. It names at least one system element. It also links to the control gaps behind it, or gives a reason if there are none.
2. **Nothing is dropped.** Every applicable threat is in at least one risk. A threat rated Low may instead be listed as "not carried forward" with a reason. The build fails if a threat is in neither place.
3. **Legal duties.** Every duty in force with status "partly evidenced" or "not evidenced" (§8) is in at least one risk. If it has no matching threat, its likelihood is fixed at 2 for "partly evidenced" and 3 for "not evidenced", and its impact comes from the regulation column. Duties with status "unclear" are handled as "partly evidenced" until the question is settled. Duties that are not yet in force go to the roadmap with their start date.
4. **Current risk** is not scored again. It takes the likelihood and impact of the linked threat or duty with the highest score. If two tie, the one with the higher impact is used.
5. **Residual risk** is scored as if the planned treatment were complete, with the same tables. Neither value may be higher than the current one. For deliberate acts, likelihood drops only if the treatment changes the class or the state in §6.1. For other events, it drops by at most 1, and only if the treatment removes a cause. For a legal duty with no matching threat, it becomes 1 if the treatment would make the duty "evidenced". Impact drops only if the treatment limits what one event can affect. Each drop names the treatment that causes it.
6. Every risk has one owner, which is a role in the profile.

| Level | What has to happen |
|---|---|
| Low | The owner may accept it. Reviewed every year. |
| Medium | Treated, or accepted by the owner and the CTO. Reviewed every 6 months. |
| High | Treated. Accepting it needs a written reason from the CEO and the CTO. |
| Critical | Treated, with work starting within 30 days. Accepting it needs a written reason from the CEO and the CTO. |

If the CTO owns a Medium risk, the CEO accepts it with them. Acme Orbital has not set its own acceptance rules (P-042), so these are my proposal, not the company's decision.

Treatment options: **reduce** (add or improve a control), **avoid** (stop the activity), **share** (insurance or contract; Acme Orbital stays accountable) and **accept**.

**Roadmap.** Actions are grouped into 0–30, 31–90 and 91–180 days, and later. Treatment of Critical risks starts in the first group and of High risks no later than the second. Within a group, the order is by current score, then by effort: **S** is up to 5 working days with nothing to buy, **M** is up to 30 working days or INR 5 lakh, and **L** is more than that.

## 8. Indian legal duties

Each duty cites the section, rule or paragraph and a source `S-NN`. The statuses are tested in this order, and the first that fits is used:

| Order | Status | Meaning |
|---|---|---|
| 1 | Not applicable | A profile fact shows the duty does not reach Acme Orbital, for example because a threshold is not met. The fact is cited. |
| 2 | Not yet in force | The duty has a later start date, which is given. Readiness is described in words, not scored. |
| 3 | Unclear | The official text is unclear, or sources conflict, and the readings lead to different results here. Both are given. |
| 4 | Evidenced | Profile facts show every part of the duty I checked. |
| 5 | Partly evidenced | Profile facts show some parts. The missing parts are named. |
| 6 | Not evidenced | No profile fact supports it, or a fact says it is not done. |

None of these statuses is a legal opinion or a finding of compliance or non-compliance.

## Changelog

| Date | Change | Reason |
|---|---|---|
| 2026-12-19 | v1, fixed before any assessment | First version |
