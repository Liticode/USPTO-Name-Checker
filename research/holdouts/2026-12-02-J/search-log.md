# Search log: holdout 2026-12-02 (SCORER ONLY, never shown to the runner or runners)

Date: 2026-12-02 (America/New_York). Built for the project lead.
No TSDR API key was available or used. No accounts created. No paid tools. All collection by curl/python against free public USPTO endpoints.

## Sources used
1. TTAB Reading Room JSON API (POST https://ttab-reading-room.uspto.gov/ttab-efoia-api/decision/search), no key. Metadata for ex parte appeals (EXA), Final Decision. Reused a cached 2026-11-29 metadata pull of 2(d) and 2(e)(1) decisions, plus three fresh queries (see below).
2. TTAB Reading Room PDFs (GET https://ttab-reading-room.uspto.gov/ttab-document/{documentId}), downloaded and read with pdftotext. Every mark, identification, class, filing basis, cited registration and holding below was taken from the opinion text, not from the metadata alone.
3. Trademark Search public backend (tmsearch.uspto.gov): one search (registered, standard character, filed 2024-03-01 to 2025-03-31, registered since 2025-06-01, Principal Register, not Madrid 79*, random_score seed 20261202, 150 hits) and 150 details calls for the prosecution history. Rate: about 1 call per second.

## Steps
1. Exclusion sets were built from all 72 proceedings and all applied/cited marks in the 2026-11-29 TTAB sample, and from every mark string in the 2026-11-29 holdout case list (read for exclusion only; the answer key and search log of that holdout were NOT opened).
2. Candidate pool from cached TTAB metadata, 2024-2026, ex parte, Final Decision, single ground (2(d) only or 2(e)(1) only), plain "Refusal Affirmed" or "Refusal Reversed" (no partial, no multi-application, no consent agreement). Pool counts after exclusions: 2(d) affirmed 282, 2(d) reversed 15 rows (13 distinct proceedings), 2(e)(1) affirmed 65, 2(e)(1) reversed 0.
3. 2(e)(1) reversed shortfall. Fresh queries: facet 2(e)(1) + decision "Reversed" 2023-2026 (32 rows); all Reversed 2024-2026 (146 rows); facet 2(e)(1) + "Refusal Reversed" 2020-2023 (15 rows) and 2016-2019 (68 rows). In 2024-2026 every clean single-ground 2(e)(1) reversal except PILATES 80/20 (2026) was already in sample.csv (MUSEUM OF NAMES, GHOSTWRITTEN INC., NATIVE NATIONS CANNABIS, PHYSICIANCARE, ARBATA, DAILY MIND, MOTO CLUB, KORN FERRY ARCHITECT, BLOCK OUT), or was mixed/multi-application/contingent. So five of the six 2(e)(1) reversals are older (2018-2020): FETAL LIFE, MOBILIZER, LEDGERDOMAIN (2020), COMPANION CARE SOLUTIONS (2019), THE HALAL SHACK (2018). The index looks thin for 2021-2023.
4. 2(d) affirmed: random sample (seed 20261202) among single-class, single-cited-mark candidates; hand-picked 10 for variety and for a clean, readable record. 2(d) reversed: chose 8 of 13 distinct by range of reversal theory (weakness 5, relatedness not shown 2, goods/care 1). 2(e)(1) affirmed: random sample, hand-picked 6 for variety.
5. Replaced two picks after checks: AGAVE BLACK (identification too long and cut by page break) replaced by VELOCITAS BULLET SYSTEMS; COUSABLANCA replaced by ONE DROP CONFERENCE because the cited mark CASABLANCA is in the training sample.
6. Overlap check: grep of every final mark and cited mark name against sample.csv and the old holdout cases.md. No overlap remains.
7. Clean registrations: of the 150 details pulled, 41 had a prosecution history with no NON-FINAL ACTION, FINAL REFUSAL, SUSPENSION, EXAMINER'S AMENDMENT, PRIORITY ACTION, RESPONSE, PROTEST, PETITION or ABANDON entries and a APPROVED FOR PUB entry. Most of the 41 were coined letter strings from overseas sellers (NYIJEMQ, ZKRWW and similar); I deliberately chose six real-word or phrase marks from the 41 so the set tests judgement (SNAPPY SCOOPS, HOLY PEÑO, WE ARE LOST, CURATE, TAPERED TASTE, SECURE BY VALIDATION). Selection among the 41 is manual, not random.
8. Case order shuffled with random.seed(20261202+36). Inputs only in cases.md; answers.md has everything else.

## Final counts
- 2(d) affirmed: 10 (J4, J5, J7, J11, J14, J18, J22, J23, J25, J31)
- 2(d) reversed: 8 (J1, J2, J3, J8, J9, J10, J13, J32)
- 2(e)(1) affirmed: 6 (J6, J15, J17, J24, J33, J36)
- 2(e)(1) reversed: 6 (J12, J19, J26, J29, J30, J34)
- Clean on first action: 6 (J16, J20, J21, J27, J28, J35)
Total 36.

## Caveats
- Appeals-only bias. Every refused and reversed case went all the way to a Board decision. Applicants who gave up after the first refusal are absent, and applicants who appealed are the ones who thought they could win, so reversals are over-represented relative to all refusals. Do not read the affirmed-versus-reversed mix as a base rate.
- Age. Five of six 2(e)(1) reversals are 2018-2020 decisions. The 2(e)(1) standard has not changed, but registers and usage have moved on.
- 2(d) cases give no cited mark in the input (task order). A runner must find the conflict by search. The cited registration may since have been cancelled, expired or assigned, and a runner searching the register today may find different or additional marks. Where the cited mark is a design or stylized mark (J5, J7, J22 partly, J4, J1, J32, J9) a word search should still find it.
- Disclaimers are not in inputs (they were often entered or required during prosecution). Several decisions turn partly on a disclaimed term.
- Identifications are as they stood on appeal. In several cases they were amended in prosecution (for example MAINSAIL REAL ESTATE, SYCAMORE GROWTH GROUP, ONE DROP CONFERENCE, HEALTHCARE METAVERSE, MOBILIZER), so they may differ from the originally filed wording.
- Filing basis is as filed (1(a) or 1(b)).
- Clean cases: "approved on first action" shows the examiner found no 2(d) or 2(e)(1) problem, not that no conflict exists. A runner that finds a real conflicting mark in J16, J20, J21, J27, J28 or J35 has not necessarily erred; flag for the scorer to review rather than auto-fail. The six also skew toward arbitrary, suggestive or fanciful marks, so they test false Refusals more than false Clears.
- Knockout counting: task spec counts any affirmed refusal (16 cases) as a knockout. METHOD.md line 100 counts only 2(d) affirmed (10 cases). Both flags are in answers.md.
- Shell Oil: no case is In re Shell Oil. Four opinions cite it in passing as a standard authority (J14, J18, J23, J32); it is not exposed to runners.
- Several 2(d) affirmed cases (J18 SILHOUETTE: identical marks) are easy; several reversals (J10 PEGASUS PROTEIN, J2 VERSAMAX, J8 ONE DROP CONFERENCE) are decided on relatedness or purchaser care, where a screening method will tend to over-call.

## Spend
No paid API, no paid database. Model usage by this builder: roughly well under $1 (script-heavy; opinion text read in excerpts only). Exact figure not metered by me.
