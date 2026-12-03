# TTAB ex parte appeals: access, base rates, and candidate decision rules

Date: 2026-11-29 (America/New_York). Prepared for the project lead.

**Task.** Find free programmatic access to Trademark Trial and Appeal Board decisions; collect a recent sample of ex parte appeals of Section 2(d) and 2(e)(1) refusals (affirmed and reversed), excluding holdout marks from the 2026-11-29 examiner test; distill testable rules that separate reversals from affirmances, with base rates.

**Usage spent.** $0 of paid credit. All collection used free public USPTO sources (curl against the TTAB Reading Room API and PDFs). No Open Data Portal key and no paid databases were used.

---

## 1. Access that works (verified by curl on 2026-11-29)

### Works, no authentication

| Source | How | Format | Notes |
| --- | --- | --- | --- |
| **TTAB Reading Room search API** | `POST https://ttab-reading-room.uspto.gov/ttab-efoia-api/decision/search` with `Content-Type: application/json` | JSON (`gov.uspto.trademark.efoia.model.opensearch.TrademarkAppealDecision`) | **Best free programmatic path.** Discovered from the public Reading Room Angular app (`/ttab-efoia-api` in `main.js`). No API key. |
| **TTAB Reading Room PDFs** | `GET https://ttab-reading-room.uspto.gov/ttab-document/{documentId}` where `documentId` is the record field with the leading slash removed (e.g. `legal-proceeding/98366353/decision/EXA_12.pdf`) | PDF | HTTP 200, `application/pdf`. Verified on a live 2026 decision. |
| **TTAB Reading Room UI** | `https://ttab-reading-room.uspto.gov/efoia/efoia-ui/` | HTML SPA | Public search UI (replaces old e-FOIA). Field help: `.../assets/documents/ttab-help-guide.pdf`. Options schema: `.../assets/data/search-options.json`. Claims coverage from October 1996; “some recent decisions might not yet appear.” |
| **TTABVUE** | `https://ttabvue.uspto.gov/ttabvue/` and `https://ttabvue.uspto.gov/ttabvue/v?pno={proceeding}&pty={EXA\|OPP\|…}&eno={entry}` | HTML (frameset) | Works without auth for individual proceeding files. Useful to fetch a specified entry; not a bulk decision API. |

**Search API body (verified).** Page size is the field named `recordTotalQuantity` (the UI’s “rows,” max 100). Example:

```json
{
  "dateRangeData": {},
  "facetData": {
    "groundsForRefusalCategory": [{"value": "Likelihood of Confusion"}],
    "decisionTypeCategory": [{"value": "Final Decision"}]
  },
  "parameterData": {"proceedingTypeCd": "EXA"},
  "recordTotalQuantity": 100,
  "searchText": "",
  "sortDataBag": [{"issueDate": "desc"}],
  "recordStartNumber": 0
}
```

Useful filters, also verified:

- `parameterData.proceedingTypeCd`: `EXA` (ex parte appeal), also `OPP`, `CAN`, `CNU`.
- `parameterData.decision`: substring match (so `"Refusal Affirmed"` also hits “Partial Refusal Affirmed”).
- `dateRangeData.decisionDate`: `{ "from": "YYYY-MM-DD", "to": "YYYY-MM-DD" }` works. `issueDate` as a date-range key returned 0.
- Facets that matter here: `groundsForRefusalCategory` values **“Likelihood of Confusion”** (2(d)) and **“Section 2(e)(1) Descriptive/Generic/Disclaimers”**; `decisionTypeCategory` **“Final Decision”**.

Response fields used: `issueDate` / `issueDateStr`, `proceedingTypeCd`, `proceedingNumberDisplay`, `partyName`, `issue`, `decision`, `applicantMarkGoodService`, `examiningAttorneyMarkGoodCited`, `groundsForRefusalCategory`, `groundsForRefusalSubCategory`, `precedentCitableIndicator`, `documentId`, `decisionWriter`, `decisionTypeCategory`.

Index size at query time: **19,040** decisions in the default unfiltered search; **13,263** EXA; **12,928** EXA final decisions.

### Does not work without a USPTO.gov account / API key

| Source | Result (curl) | Auth / format |
| --- | --- | --- |
| Open Data Portal Bulk Data API, e.g. `GET https://api.uspto.gov/api/v1/datasets/products/TTABYR?includeFiles=true&latest=true` and `.../products/search?query=TTAB` | **HTTP 401** `{"message":"Unauthorized"}` | Requires USPTO.gov account, MFA, and an API key (portal copy says sign-in required since 2026-06-18; incomplete profile keys were deactivated 2026-10-08). Product IDs documented as **TTABYR** (annual XML backfile, 1951–) and **TTABTDXF** (daily XML, 2025–). |
| `GET https://api.uspto.gov/api/v1/trademark/trials/decisions/search` | **HTTP 403** `{"message":"Missing Authentication Token"}` | Same ODP gate. UI pages `https://data.uspto.gov/apis/trademark-decisions/search` and `.../download` are sign-in SPAs. |
| `https://data.uspto.gov/bulkdata/datasets/TTABYR` and `.../TTABTDXF` | HTTP 200 HTML SPA | Dataset landing pages load, but file lists and downloads sit behind the same portal login. |

**Fact:** ODP bulk TTAB XML is the official bulk path, but it is no longer anonymously downloadable.

### Tried and failed from this network (not evidence the product is gone)

| URL | Result |
| --- | --- |
| `https://bulkdata.uspto.gov/` and `https://bulkdata.uspto.gov/data/trademark/dailyxml/ttab/` | TLS error (`unexpected eof while reading`). HTTP on the dailyxml path returned 500. BDSS is documented as retiring in favor of ODP. |
| `https://eipweb.uspto.gov/SOMS/` | Certificate does not match the hostname. |

---

## 2. Population pulled and sample

**Population (FACT, from a complete page-through of the Reading Room API on 2026-11-29):** every EXA + Final Decision record in the two facets above.

- Likelihood of Confusion facet: **6,374** records.
- Section 2(e)(1) Descriptive/Generic/Disclaimers facet: **3,313** records.
- After merging records that appeared in both facets and classifying the `issue` / grounds fields: **6,070** sole 2(d), **3,048** sole 2(e)(1), **282** both. Differences from the raw facet totals are almost entirely that overlap, plus a small number of duplicate proceeding+date+decision rows (notices of correction).

**Sample (n=70),** written to `sample.csv`. Design:

- Ex parte final decisions only.
- Stratified: 20 recent 2(d) reversals, 20 recent 2(d) affirmances, 15 2(e)(1)-facet reversals, 15 2(e)(1)-facet affirmances.
- Prefer 2023+ (2(e)(1) reversals extend back to 2020 to fill the bucket).
- One proceeding per family (same normalized applied-for mark).
- Holdout marks from the 2026-11-29 examiner test excluded (applied-for and cited word marks).
- Test records (e.g. proceeding 10000000 / ZZTEST) excluded.
- PDFs fetched from the Reading Room document URL; text via `pdftotext`. 70/70 texts obtained.

**Recodes after reading the opinions (FACT):**

- 2 of the 15 “2(e)(1) facet” reversals are actually **Section 2(e)(2)** geographic cases (SN 98516980 ALASKA TRACS, SN 79236843 ALTONA). The ALASKA TRACS record also had a wrong applicant-mark field in the API (`PÜRLUXE`). They are in the CSV with `statutory_ground=2(e)(2)` and are **excluded from 2(e)(1) rule counts**.
- 1 “affirmance” (SN 98003349) is a **post-decision order** accepting a disclaimer after an earlier merits decision, not a clean merits opinion. Excluded from rule counts.

**Usable merits sample for rules:** 20 2(d) reversed, 20 2(d) affirmed, 13 2(e)(1) reversed, 14 2(e)(1) affirmed (**n=67**). Two citable (precedential) decisions are in the sample: *In re Korn Ferry*, SN 90890949 (2(e)(1) reversed, 2024-06-27) and *In re* NURSECON, SN 88052194 (2(e)(1) affirmed, 2024-12-26).

**Coverage caveat (FACT):** the index is nearly empty for 2021–2022 (2(d): 5 and 3 finals; 2(e)(1): 1 and 0) and thin for 2023, then returns to a normal volume in 2024–2026 (~200–250 2(d) finals per year). That is almost certainly an **index hole or backfill lag**, not a year with almost no Board opinions. Date-range filter counts for “2023+” are therefore not a complete recent census; 2024–2026 looks complete enough to use.

---

## 3. Base rates

Outcomes were classified from the `decision` text, not from the API’s substring filter.

- **affirmed:** refusal affirmed, no “in part” / “partial” / “as to certain.”
- **reversed:** refusal reversed, no mixed language.
- **partial/mixed:** partial affirmance, affirmed in part / reversed in part, “as to certain goods,” etc.
- **other / unknown:** everything else, including a few blank decision fields.

**Clean reversal rate** = reversed / (reversed + affirmed), excluding partials and other.

### 3.1 All years in the Reading Room index

| Set | n | Affirmed | Reversed | Partial/mixed | Other/unknown | Clean reversal rate |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Sole 2(d) | 6,070 | 4,594 (75.7%) | 760 (12.5%) | 624 (10.3%) | 92 (1.5%) | **14.2%** (760/5,354) |
| Sole 2(e)(1) facet | 3,048 | 2,308 (75.7%) | 436 (14.3%) | 217 (7.1%) | 87 (2.9%) | **15.9%** (436/2,744) |
| Both grounds | 282 | 206 (73.0%) | 17 (6.0%) | 27 (9.6%) | 32 (11.3%) | 7.6% (17/223) |

API substring counts (for reference only; they mix in partials): EXA final 2(d) “Refusal Affirmed” 5,282 and “Refusal Reversed” 981 of 6,374; EXA final 2(e)(1) facet “Refusal Affirmed” 2,592 and “Refusal Reversed” 600 of 3,313.

### 3.2 2024–2026 (the window that looks intact)

| Set | n | Affirmed | Reversed | Partial/mixed | Other | Clean reversal rate |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Sole 2(d) | 680 | 538 (79.1%) | 61 (9.0%) | 80 (11.8%) | 1 | **10.2%** (61/599) |
| Sole 2(e)(1) facet | 216 | 181 (83.8%) | 14 (6.5%) | 12 (5.6%) | 9 | **7.2%** (14/195) |

By year, sole 2(d) clean reversals in the intact window: 2024 20/186 (9.7% of all 2(d) finals that year; 20/(166+20)=10.8% clean), 2025 17/236 (8.4% clean of aff+rev), 2026 through late October 24/199 (12.4% clean of aff+rev). Sole 2(e)(1) facet reversals: 2024 8, 2025 2, 2026 4.

**ASSUMPTION, medium confidence:** the lower recent clean-reversal rates (especially 2(e)(1) at 7%) are a mix of (a) a real change in the appealed mix or Board outcomes and (b) possible remaining index incompleteness, plus the 2(e)(1) facet’s inclusion of disclaimer and genericness cases. They should not be treated as a precise “examiner error rate.” They **are** a fair prior for an automated screener: most appealed refusals in this index, on these grounds, are affirmed; a system that refuses more often than the Board will look “cautious,” and a system that clears marks the Board would call descriptive will make the costly kind of miss.

**FACT:** these rates measure **appealed** final refusals that produced a Board decision, not all examining-attorney refusals. Most refusals never reach the TTAB. Using appeal outcomes as a base rate for first-instance examination **overstates** how often a given refusal would be reversed if appealed, if applicants appeal their strongest cases — or understates it, if they appeal hopeless ones. Direction of that bias is not measured here (**low-to-medium confidence**).

---

## 4. Candidate decision rules (with evidence counts)

Counts below are from the **67-case merits sample**, unless stated. The sample **oversamples reversals**, so a count of 9/20 reversals is a pattern among reversals, not a population frequency. Confidence is **medium-high** where the same holding is repeated in several recent opinions in consistent language; **medium** where the count is small; **low** if only one case supports the leap from holding to a screening rule.

### 4.1 Section 2(d)

**Rule 2d-A. Dissimilarity of the marks in their entireties can be dispositive even when the goods or services are identical.**

If the marks, compared as wholes for appearance, sound, connotation, and commercial impression, are different enough, the first DuPont factor may outweigh legal identity of goods and channels. The Board repeatedly cites *Kellogg v. Pack’em* and *Odom’s Tennessee Pride* for this.

- Reversals driven primarily by this: **9/20** — BRECKIN ANKLES vs stylized BREKENS B; Ghost Agency composite vs cited advertising mark; clothing composite vs NWA; DUNDER MIFFLIN vs MIFFLIN; MICHAELTHEBULL.COM vs CALL IN THE BULL (and other BULL legal-service marks); FLAT EARTH SURF CLUB vs TERRA PLANA; stylized LUXURY BRANDS INTERNATIONAL vs LUXBRAND; DRAGONSLAYER vs a “much busier” composite that merely contains DRAGON SLAYERS; and (with weakness as a co-factor) GOOD TIMES vs GOODE TIMES GUARANTEED.
- Contrast, affirmances: when marks are identical or highly similar, this door is closed — BREAKTHROUGH vs BREAKTHROUGH; DIRDYBIRD vs DIRTYBIRD; TALKIE vs TALKIE.AI.

**Testable screen:** do not treat “identical goods + some shared element” as Knockout or automatic High if a fair reading of the marks in their entireties yields a different commercial impression (added distinctive matter, a design-heavy cited mark, or a different connotation). Log the first factor as potentially dispositive.

**Rule 2d-B. Identity (or close similarity) of the marks does not substitute for proof that the goods or services are related, or that channels and purchasers overlap.**

Relatedness is judged from the identifications, but it still requires competent evidence. Class number or a loose thematic link is not enough. Identical marks have been found *not* confusing when relatedness or channels failed.

- Reversals: **7/20** — WHERE LIFE HAPPENS (identical marks; safari expeditions vs restaurant services); POTS (identical marks; charitable food procurement vs fundraising goods/services); CASA BLANCA tequila vs CASABLANCA wine (no competent relatedness evidence); DAILY HARVEST CAFE vs DAILY HARVEST meals (restaurant/food “something more” burden not met); PRO-GO vs HANDY PRO-GO (goods not related and marks not similar enough); DURAJECT vs DURO-JECT (similar marks, dissimilar surgical devices, professional buyers); industrial heat-exchanger mark vs SPINFLOW vacuums.
- Affirmances almost always had identity or clear relatedness plus evidence or a legal presumption from identical identifications: **20/20** affirmances had marks similar *and* goods/services identical or shown related.

**Testable screen:** if marks are similar, still require a concrete relatedness basis (identical or overlapping identifications, or third-party registrations/websites actually showing the same source offers both). Do not infer relatedness from the Nice class alone, or from “food vs restaurant” / “software vs a professional service” without the special showing the Board demands.

**Rule 2d-C. Conceptual or commercial weakness of shared matter matters only when it is proven and paired with some other difference; weakness alone rarely wins if the marks remain similar and the goods are identical.**

This is the crowded-field / conceptual-weakness rule.

- Reversals where weakness helped: **4/20** — MISTER JUNETEENTH (cited mark very weak conceptually and commercially, plus different impression); SEVEN STARLING (some weakness + mark differences + purchaser care); GOOD TIMES (GOOD TIMES conceptually weak for alcohol + marks dissimilar in structure and meaning); CASA BLANCA (cited mark highly suggestive of a wine region, plus relatedness failure).
- Affirmances where weakness was asserted and failed: **at least 5/20** — HIGHROAD / BUILDING THE HIGH ROAD (some inherent weakness outweighed); TRU SUPPORT (some conceptual weakness not enough); THE HAPPIEST VALLEY vs HAPPY VALLEY (weakness “not enough to carry the day,” especially because identical goods lower the similarity threshold); REBEL SUPER NOVA (weakness not shown in the record); BLUE WATER / BLU (third-party registrations did not show the cited marks were so weak that confusion was unlikely).

**Testable screen:** move a call down for weakness only when (i) there is actual third-party use or registration evidence, and (ii) there is a material difference in commercial impression or another factor pointing toward registration. Do not treat “the shared word looks suggestive” as enough to overcome similar marks and identical goods. This is also where TMEP 1207.01(a) (less relatedness needed when marks are nearly identical) and the Board’s reduced-similarity-threshold language pull in the opposite direction from a weakness argument.

**Rule 2d-D. Purchaser care or sophistication rarely outweighs similar marks plus related or identical goods, but it can be a supporting factor in a narrow, professional, or high-stakes market.**

- Helped a reversal in combination: SEVEN STARLING (healthcare), DURAJECT (professional surgical buyers), MERMADE (niche maritime systems). **3/20** reversals.
- Failed to save an affirmance: ENLIGHTEN (elevated care outweighed); BREAKTHROUGH (more care “not enough”); PRESERVE PROPERTY CO. (conditions of sale only slightly against); THE PARADISE GROUP (slightly against); CHARLIE BLUE and SILVER INJURY LAW (care treated as neutral because the identifications were unrestricted or ordinary consumers were included). **at least 6/20** affirmances.

**Testable screen:** give purchaser care real weight only when the *identification itself* is limited to specialized professional buyers. Do not assume care from the industry if the ID is unrestricted.

**Rule 2d-E. Compare the cited mark as a whole. Adding matter avoids confusion only if it changes commercial impression, not if it is descriptive, disclaimed, or a weak add-on to a dominant shared term.**

- Reversal: DRAGONSLAYER vs a busy composite — cannot compare to the component “DRAGON SLAYERS” alone; DUNDER MIFFLIN — added distinctive term (and a distinct connotation) changed the impression.
- Affirmances where added matter failed: CHARLIE BLUE vs CHARLIE; SNOWY THE MOUSE vs SNOWY; REBEL SUPER NOVA vs SUPERNOVA; SILVER INJURY LAW vs SILVER LAW GROUP; THE MOM CLUB vs MOMS CLUB; PRESERVE PROPERTY CO. vs THE PRESERVE RESORT (consumers may shorten both to PRESERVE). **6/20** affirmances in this pattern.

**Rule 2d-F. A clothed consent or settlement agreement between the parties can outweigh other 2(d) factors.**

- 1/20 reversals (HOUSE OF PRIM). Consistent with existing method node W1. Not common in this recent slice.

**Rule 2d-G. Foreign equivalents in 2(d): apply when an ordinary American purchaser would stop and translate and the translation makes the impressions similar; do not treat a possible translation as automatically making marks similar.**

- Affirmance: HIBOU BLANC translated as WHITE OWL and found similar to THE WHITE OWL CANDLE COMPANY (**1/20**).
- Reversal: FLAT EARTH SURF CLUB vs TERRA PLANA — marks “not at all similar in appearance and sound” with distinct impressions; any translation did not control (**1/20**).

### 4.2 Section 2(e)(1) (descriptiveness, genericness, disclaimers)

**Rule 2e-A. On the suggestive/descriptive line, the examiner must show that the wording immediately describes a quality, feature, function, purpose, or use of the goods or services as identified. Doubt is resolved in favor of the applicant (publication).**

- Reversals: **8/13** in this family — KORN FERRY ARCHITECT (precedential: ARCHITECT not shown to immediately describe the HR services); MUSEUM OF NAMES (no evidence applicant is a museum); GHOSTWRITTEN INC. (examiner’s reading was speculative); NATIVE NATIONS CANNABIS (composite not shown descriptive of the cosmetics); PHYSICIANCARE (doubt to applicant); ROCK CREEK CATTLE COMPANY (CATTLE COMPANY not shown descriptive of the services); MOTO CLUB INTERNATIONAL (close case, doubt to applicant); plus DAILY MIND (suggestive unitary phrase).
- Affirmances: **at least 9/14** where there was “no doubt” or the mark immediately described the goods as identified — NURSECON (precedential); MIZUNARA WOODS; PERMANENT JEWELRY WELDER; GOLF DARTS; FORMULARYHUB.COM; WIDE TRACK; BIOINPUT; ADREACH; RE-BAC (claimed double entendre not readily apparent; applicant’s own use was descriptive).

**Testable screen:** Clear or low-risk on descriptiveness only if the wording requires imagination, thought, or a mental leap to reach a feature of the identified goods. If the applicant’s own specimens or ordinary industry use use the wording to name a feature or function, do not Clear. Unresolved borderline cases should not be called Clear.

**Rule 2e-B. Genericness requires a record that the relevant public uses or understands the term as the name of the genus, or of a key aspect or subcategory of the genus. Doubt goes to the applicant; an overwhelming record supports affirmance.**

- Reversals (burden not met): FOODANALYZER (Supplemental Register); D'AVOCADO (Supplemental Register). **2/13**.
- Affirmances: WATER BOOSTER (industry use + applicant’s own use: a key aspect of the genus); NEUROPSYCHIATRIC SERVICES, S.C. (“the record is overwhelming”). **2/14**.

**Rule 2e-C. A composite may be unitary, so that a disclaimer of a descriptive component is unnecessary, when the phrase has a distinct meaning independent of its parts. If it is not unitary, a descriptive component must still be disclaimed.**

- Reversals: DAILY MIND (DAILY inseparable; disclaimer unnecessary); HARRY & DAVID POP! POPCORN (HARRY & DAVID POP! unitary; disclaimer of POP! POPCORN unnecessary). **2/13**.
- Affirmance: CODEBOX composite for digital lockboxes — not unitary; CODEBOX must be disclaimed. **1/14**.

**Rule 2e-D. Foreign equivalents apply to descriptiveness only if an ordinary American purchaser would stop and translate. Doubt on that point can be resolved for the applicant.**

- 1/13 reversals: ARBATA (Lithuanian for “tea”), majority reversed with a partial dissent. Do not auto-translate from less common languages without a “stop and translate” record.

**Rule 2e-E. A claimed double entendre must be readily apparent from the mark itself in the context of the goods. Applicant’s own descriptive use cuts against it.**

- 1/14 affirmances: RE-BAC.

**Rule 2e-F. Prior registrations and consistent examination of other applications do not bind the Board** (*Nett Designs*; also stated in the BLOCKOUT opinion). A screener should not treat “a similar registration exists” as proof of registrability, or as proof of descriptiveness.

---

## 5. What this would change in the screening method (general terms only)

These are inferences from the Board’s stated reasons, not a re-score of any holdout case. **Confidence: medium.**

1. **Over-calls of 2(d) refusal.** The method already knows that marks are compared in their entireties and that identifications control. The Board’s recent reversals say, more sharply: (a) a real difference in commercial impression can outweigh even identical goods; (b) relatedness still needs evidence, including in “same class” or “same broad field” situations; (c) weakness of shared matter is not a free downgrade unless it is proven and paired with a difference; (d) composite and design marks must be compared as wholes, not to a shared word. Encoding those as hard gates — especially (a) and (b) — is the most plausible way to cut over-refusals without inventing new law.

2. **Under-calls on descriptiveness (false Clear).** TTAB doubt is resolved toward *publication*, not toward a clean bill of health. A screening aid that must not falsely Clear a descriptive mark should treat “immediately describes a feature or function of the goods as identified,” especially when that is how the term is used in the trade or by the applicant, as a bar to Clear. “Suggestive” requires a gap that takes imagination. Borderline cases belong in a mid or high band with attorney review, not Clear.

3. **Do not expect a rules patch to reach 85% on a fresh holdout by itself.** In 2024–2026, only about **one in ten** clean 2(d) appeal outcomes, and about **one in fourteen** clean 2(e)(1)-facet appeal outcomes, are reversals. The expensive errors for a screener are false Clears and missed knockouts, not every over-cautious High. Calibration should be tested on a new holdout, not on this sample (this sample was used to form the rules).

4. **Data quality.** The Reading Room is good enough to build a much larger labeled set (thousands of EXA finals, with PDFs) at no license cost, but the 2021–2023 hole, occasional wrong mark fields, and mixed 2(e)(1) facet (disclaimer, genericness, and some 2(e)(2) bleed-in) have to be cleaned from the opinion text, not from the metadata alone.

---

## 6. Fact versus assumption (summary)

| Claim | Status | Confidence |
| --- | --- | --- |
| The Reading Room search API and PDF URLs work without authentication, as described in §1 | Fact (curl, 2026-11-29) | High |
| ODP TTAB bulk XML exists (TTABYR, TTABTDXF) but the API returns 401 without a key | Fact | High |
| Base rates in §3 describe this index, with the classification rules stated | Fact | High for the index; medium as a description of “all TTAB decisions” because of the 2021–23 hole and facet mix |
| Recent clean reversal rates are lower than all-years rates | Fact in this index | Medium as a real-world change |
| Appeal reversal rates are not examiner-error rates for all refusals | Fact (selection) | High as a caution; low as to the size of the bias |
| Rules 2d-A through 2e-F accurately restate what the sampled opinions decided | Fact as to those opinions | High for the holdings; medium for turning them into bright-line screens |
| Encoding those rules would improve an automated screener on unseen cases | Assumption | Medium |
| It is cost-effective to keep pursuing an automated clearance system | Not decided here | — This memo supplies access, rates, and candidate rules; a go/no-go still needs a fresh holdout after any method change |

---

## 7. Files

| Path | What |
| --- | --- |
| `research/ttab-2026-11-29/sample.csv` | 70-row sample with marks, goods, ground, outcome, decisive reasons, codes, PDF and TTABVUE URLs |
| `research/ttab-2026-11-29/findings.md` | This memo |
| `collect.py` | Collection script (re-runnable; will write a local metadata cache if you run it) |

The full metadata pull and the 70 opinion files are not published here. `sample.csv` has the marks, holdings, and the PDF and TTABVUE URLs.

Holdout `answers.md` and `search-log.md` were not opened. Holdout marks were read only from `cases.md`, and only to exclude them from the sample.
