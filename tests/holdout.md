# Holdout cases (v0.2 work)

Chosen 2026-11-27 08:55 ET, BEFORE any v0.2 METHOD drafting.

## Method (recorded before choosing)
For each new case id TC-30 to TC-39, take the SHA-256 of the ASCII string "TC-NN" (no newline), i.e. `printf "TC-NN" | sha256sum`. Sort ascending by the hex digest. The 5 lowest are held out.

| Case | sha256 (first 16 hex) | Held out |
|---|---|---|
| TC-37 | 0493951147abf9be | yes |
| TC-36 | 13df96723ce2fb1c | yes |
| TC-39 | 1705d7073f77f5e2 | yes |
| TC-35 | 5bac0b6234740f5f | yes |
| TC-38 | 67c243f18ac95b1c | yes |
| TC-34 | 6ef463b1fa37d8b3 | no |
| TC-31 | a0d1ae6567e63185 | no |
| TC-33 | a2cdfe4ebf635448 | no |
| TC-32 | af27612b551e289f | no |
| TC-30 | e9bc4c0d9d4dc464 | no |

HELD-BACK: TC-35, TC-37, TC-38, TC-39. (TC-36 was selected but withdrawn on 2026-11-27 as a duplicate of TC-29; see below.)

## Rules
- While drafting METHOD v0.2, do not read answers.md entries or sources for the held-back cases, and do not use their facts to shape rules.
- They are run in the same blind run as all other cases, and scored separately in the score file.
- Honest limit: the same agent that built these cases (and so has seen their outcomes) drafts v0.2 and does the blind run. The holdout guards against tuning rules to these cases, not against the runner's memory. A truly blind check needs a fresh runner given only cases.md and METHOD.md.

## Change log
- 2026-11-27: TC-36 withdrawn. It is the same decision as TC-29 (In re Jimenez, GASPER ROOFING), added by mistake. Found while reading cases.md for the blind run, after v0.2 was drafted. The holdout stays at 4 cases (within the 4-5 asked for); the selection method is not re-run, so no other case moves in or out.
- Cases added after v0.2 was drafted (TC-40 onward) were never available while drafting, so they are scored with the holdout group and labelled "post-draft".

## Status for v0.3 (noted 2026-11-27 09:34 ET)
The 2026-11-27 holdout (TC-35, 37, 38, 39, plus post-draft TC-40) was scored in both v0.2 runs (2026-11-27-v0.2-score.md and 2026-11-27-v0.2-indep-score.md), and v0.3 was drafted after those scores and the case-level miss analysis had been read. It no longer counts as held out for v0.3. A v0.3 run scores these cases with the visible set; any holdout claim for v0.3 needs new cases chosen and recorded before v0.3 is changed again. The pass bar is unchanged.


## Status for v0.4 (recorded 2026-11-28, before the v0.4 blind run)

The 2026-11-27 holdout (TC-35, 37, 38, 39, plus post-draft TC-40) remains spent. It does not count as held out for v0.4.

### New holdout for v0.4
Chosen 2026-11-28, after the v0.3 score of record was known and while METHOD v0.4 was being drafted, but before the v0.4 blind run. This is not a hash sample. The earlier hash method was used for the spent 2026-11-27 set. The v0.4 holdout is a targeted set of new precedential decisions chosen to test the v0.4 rules and remaining N6 traps, subject to these filters, applied in this order:
1. The decision is a precedential TTAB or Federal Circuit trademark decision, opened and quoted from a primary source (cafc.uscourts.gov PDF or TTABVUE PDF).
2. It is not already in cases.md (TC-01 to TC-40).
3. LOW TMEP leak: chapter 1200 of the Nov. 2026 TMEP does not state the marks together with the outcome. Candidates dropped for HIGH leak (outcome or marks stated) included In re Louisiana Fish Fry Products, In re Newbridge Cutlery, In re Miracle Tuesday, In re N.A.D., In re Heritage Alliance, In re Bayou Grande Coffee Roasting, In re GO & Assocs., In re Wemby, and In re White Rock Distilleries. Off-target drops included In re Locus Link USA (expungement for nonuse) and Iron Balls v. Bull Creek (Section 18 restriction).
4. The set should mix refused, registrable, and close or remanded outcomes.

HELD-BACK for v0.4: TC-41 (In re Charger Ventures LLC, 64 F.4th 1375 (Fed. Cir. 2023)), TC-42 (Fuente Marketing Ltd. v. Vaporous Technologies, LLC, 172 F.4th 1337 (Fed. Cir. 2026)), TC-43 (Spireon, Inc. v. Flex Ltd., 71 F.4th 1355 (Fed. Cir. 2023)), TC-44 (Look Cycle International v. Kunshan Qiyue Outdoor Sports Goods Co., Cancellation No. 92079409 (TTAB Aug. 9, 2024)). Four cases (the request was about five); four survived the leak and on-target filters.

### Rules
- While finishing METHOD v0.4 after these cases were identified, do not tune a rule to a holdout's private facts beyond the general TMEP propositions the case illustrates.
- They are run in the same v0.4 blind run as the rescored older cases, and scored separately in the score file.
- Honest limit: the same agent that opened these opinions drafted v0.4 and will do the run. The holdout guards against silent tuning, not against the runner's memory of the opinions just opened. A truly independent scorer was not used, in order to keep the budget lean as the operator asked.
