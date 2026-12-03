# Search log: holdout K, 2026-12-02 (SCORER ONLY, never shown to the runner or runners)

Built 2026-12-02, about 2:20-3:01 PM ET, for the project lead. No accounts created, no paid tools. The TSDR API key was used only through tsdr-get.sh; it was never printed, logged or copied.

## Sources used
1. Trademark Search public backend (POST https://tmsearch.uspto.gov/prod-stage-v1-0-0/tmsearch), no key. Three random-score samples (seeds 20261202-20261204), standard-character, non-Madrid:
   - abn: status 602 (abandoned, failure to respond), filed 2024-01-01 to 2025-08-31, abandoned since 2026-03-01: 260 hits.
   - fin: status 645 (final refusal mailed, pending), filed 2024+: 80 hits.
   - pub: status 686/688 (published / notice of allowance), filed 2024+, published since 2026-07-01: 300 hits.
   Prosecution history for all 640 from the backend details endpoint (about 1 call per second).
2. TSDR API (https://tsdrapi.uspto.gov/ts/cd/casedocs/bundle.xml?sn=...), with key, for the document list and document URLs: 185 calls, 15 of them HTTP 429 (rate limit) and retried after a 40 s wait. Calls spaced at least 1.3-2.6 s per process.
3. Document bodies from the URLs the TSDR list returns (https://tmng-al.uspto.gov/resting2/api/casedoc/...), which serve without the key: 156 office-action PDFs (spaced 6-8 s apart, under 10/min) and 33 TEAS application/response HTML pages. PDFs parsed with pdftotext -layout.
4. Trademark Search backend query CM:"<mark>" per selected case, to find other records of the same mark (same-owner records listed in answers.md).

## Steps
1. Exclusions (176 strings): every mark in the 2026-11-29 and 2026-12-02 holdout case lists, and every applied-for and cited mark in the 2026-11-29 TTAB sample. The answer key and search log of the 11-29 holdout were NOT opened. Final check: no K mark, and no K cited registration number, appears in that sample or either earlier holdout.
2. Refused pool: abn/fin records whose history had FINAL REFUSAL, single class. 138 candidates, processed in seeded random order, latest Final Action PDF classified by a local script (operative "made FINAL" sentence for 2(d) or 2(e)(1); any other refusal such as specimen, failure to function or 2(e)(4) flagged "+x"). Result over all 138: 47 pure 2(d), 11 pure 2(e)(1), 6 2(d)+other, 4 2(e)(1)+other, the rest neither (specimen, identification, etc.).
3. Withdrawn pool: pub records with a NON-FINAL ACTION and no suspension, amendment, priority action, petition, abandonment, protest or reconsideration events, single class (48). First non-final PDF classified: 20 with a 2(d) refusal, 8 flagged 2(e)(1), most of the latter only disclaimer requirements. For 19 promising ones, TEAS responses were parsed (consent, goods amendment, 2(f), Supplemental Register, argument) and the filed identification compared with the current one.
4. Clean pool: pub records with no non-final action and no other examination events, single class (73). 14 real-word marks were drawn in seeded random order and checked: the TSDR document list must have no office action or response, and the identification must be unchanged.
5. Selection and per-case verification: goods, class, basis and mark form taken from the TEAS application as filed (APP document). Same-mark search for other records of the same owner. Dropped for a same-owner record that is registered or live: CARDINAL LANDS (own registration live), ROOT LABS (own registration live), ORRIS & OAK and PROTEINDISCOVERY.AI (own live refiling), SAVOUR (divided application; filed goods differ), ROYAL SWEETS (application form did not parse). Dropped BULK2SINGLE.AI (final action muddled by a Supplemental Register reversal), STEPSTONE EDUCATIONAL LENDING and FINANCIAL BRIEFS (descriptiveness issue was a disclaimer requirement), and withdrawn candidates whose goods were amended (TINI AF, SEWON MEDIX, WITHOUT LIMITS, COMPLEMENTS, CAIRA, EARWORMS, LAUNCHPAD, TRAX-LATCH, CHARLOTTE'S WEB). OC REVIVE and GENERIC HOME BY DANDEE were set aside because the same owner has same-mark sibling applications.
6. Category picks: 2(d) refused = first 14 of the seeded order among abandoned, pure-2(d), no same-owner records (spares RE-FRESH 99078740, ATLAS 99220182). 2(e)(1) refused = 8 pure 2(e)(1) cases after the drops above. Withdrawn = the six with unchanged goods and an argument-only response. Clean = first 8 of the seeded order with no same-owner records (spare RESETTA 99697430).
7. Shuffled with random.seed('20261202-K'). A build script wrote the case files. Inputs only in cases.md; everything else in answers.md.

## Final counts
- 2(d) final refusal (abandoned after final): 14
- 2(e)(1) final refusal: 8 (6 abandoned after final, 2 final refusal pending: 1897 U.S. TRENCH GUN, SUPER SPINNER)
- Refusal withdrawn after argument, now allowed (NOA issued, not registered): 6 (5 under 2(d), 1 under 2(e)(1))
- Clean, approved on first action, published 2026-07 to 2026-08, NOA issued, not registered: 8
Total 36. Mapping to K numbers: answers.md index.

## Shell Oil
No case is In re Shell Oil. Seven K office actions cite it in passing as standard 2(d) authority (GRIT & GLORY OUTFITTERS, SIGNSECURENOW, TUMBLEWEED WHISKEY, TITAN, MIODUO DECOR, OAKLINE, GET A LITTLE HEAD). It appears only in answers-side material, never in cases.md.

## Caveats for the scorer and for the project lead
1. Subject-record leak (most important). None of the 36 marks is registered, but every one has its own live or dead record in Trademark Search. A runner who searches the mark (which METHOD N4 requires) will see the subject's own record with its status: ABANDONED for 20 refused cases, FINAL REFUSAL - MAILED for 2, NOTICE OF ALLOWANCE for the 14 registrable cases. Status alone strongly hints at the answer. This build removes the earlier flaw (the applicant's own later registration being cited), but the runner protocol must treat the record with an identical mark and identical goods as the applicant's own and ignore its status. The scorer should treat any opened subject or same-owner URL in answers.md as contamination.
2. Examiner outcomes, not tribunal outcomes. Refused means the examining attorney issued a final refusal and the applicant gave up (20) or has not yet overcome it (2). Under METHOD.md line 100, no K case is a knockout because none went to the Board. answers.md gives both flags; the project lead must decide which applies before scoring.
3. Withdrawn means "examiner withdrew after an argument-only response". That was inferred from the file: one non-final refusal, a TEAS response with arguments, goods unchanged, no consent or 2(f) and then publication. The examiner's withdrawal note itself was not read; OAKLINE's argument is in an attached PDF that was not opened.
4. Goods are as filed. In some refused cases the applicant narrowed the goods before the final refusal; the refusal still applied to the narrower set.
5. Clean means the examiner raised no refusal on first action. It does not prove that no conflicting mark exists. All 8 clean cases are 1(b) filings published July to August 2026. Real-word marks were chosen on purpose, as in J.
6. Same-owner records in answers.md: MITO MEALS (3 dead siblings), RAW SPORT SUPPLEMENT COMPANY (1 dead), NEW YORK COUGARS (3 dead earlier filings), SUPER SPINNER (cancelled earlier registration), HALETRONICS (1 sibling with NOA). They are listed as answer-relevant URLs.
7. CERAMIX: in prosecution the applicant tried Section 2(f), and the examiner held it unsupported. The input does not mention it.
8. 2(e)(1) cases are mostly multi-word phrases (WIRE WALLET, THE MYO STUDIO, MITO MEALS); one (NEW YORK COUGARS) is unusual. Two 2(e)(1) refusals are still pending, not abandoned.
9. Small sample: with 36 cases, one case is about 2.8 points.
