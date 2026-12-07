# Changelog

Version history of the method and the results recorded for each version. The full text of every earlier version is in `archive/method/`. The detailed working notes behind these entries are not published.

Pass bar throughout: at least 85% agreement, every knockout caught, no false Clear. Results on the original hand-built set (versions 0.1 to 0.6) are development-set results: the method was written and tuned against that set. Only the independent holdouts H, J and K (versions 0.7 to 0.9) measure accuracy on cases the method had not seen.

| Version | Date | What changed | Result |
|---|---|---|---|
| 0.1 | 2026-11-26 | Initial method: intake, classify, variants, query, screen, analyze, conclude, validate. | Blind run 24/29 (82.8%). Every miss was over-cautious. Not cleared. |
| 0.2 | 2026-11-27 | Analysis rewritten as checks (a) to (f): weak shared terms counted from live third-party registrations, dominant part of composite marks, purchaser care, suggestive vs descriptive, Section 2(c) and 2(a), and a rule that a crowding count never decides 2(a). Dead records never count. | Run by its own builder: 37/39. Independent blind run: 35/39 (89.7%), knockouts 15/15. The pass depended on weighing rules the method did not yet state. |
| 0.3 | 2026-11-27 | Weighing rules W1 (consent and market-division agreements), W2 (food or beverage goods against restaurant services) and W3 (the applicant's own coexisting registration); conceptual weakness of shared terms; the applicant's own registrations pulled at screening. | Independent run 35/39 (89.7%) as first scored; read literally, without rules the method did not state, 33/39 (84.6%), below the bar. Clearance withdrawn. |
| 0.4 | 2026-11-28 | Checks (g) for 2(e)(2) and 2(e)(3) and (h) for 2(f); a near-identical definition for purchaser care; W4 on relatedness (the more similar the marks, the less similar the goods need to be; identifications can themselves be evidence); one official risk level with a "(provisional)" qualifier for pending prior applications. | Independent rerun 40/43, knockouts 16/17, one knockout called Moderate. Not validated. |
| 0.5 | 2026-11-29 | W4 reworked to follow TMEP 1207.01(a) and (a)(vi) literally; relatedness judged from the identifications and the record, not general knowledge. | Rerun 39/43, knockouts 16/17. Not validated. |
| 0.6 | 2026-11-29 | Practitioner guidance checked against the TMEP and folded in only where the TMEP confirmed it: goods judged as identified, use-based registrations probative, non-use registrations of little weight. | 79.1%, knockouts 14/17, one false Clear. Failed. |
| 0.7 | 2026-11-29 | High and Knockout defined as what the search shows; translations allowed only when logged with their source and the "stop and translate" limits; the "lean suggestive" default in the descriptiveness check replaced by a logged descriptive-use search, with a floor of Moderate when that search was not run. | **Holdout H: 25/32 (78.1%)**, knockouts 12/13, one false Clear. Failed. |
| 0.8 | 2026-12-02 | Records rule: open and log the actual record pages before calling anything, search snippets are leads only. TTAB-derived rules T1 to T5 (marks differing in their entireties can decide a case; similar marks do not replace proof of relatedness; weakness helps only with another difference; purchaser care is supporting only; composites are compared as a whole). A Clear on 2(e)(1) only when the wording does not immediately describe the goods and a descriptive-use search was run. | **Holdout J: 26/36 (72.2%)**; lenient 69.4%; strict 61.1%. Failed. |
| 0.9 | 2026-12-02 | TSDR API access through `scripts/tsdr-get.sh`; examiner evidence (office actions in a candidate's file, including ones citing it against other applications) logged for W4 and the weakness checks; a recall step for sound-alikes, foreign equivalents and stem splits; the subject-record firewall. | **Holdout K: 22/36 (61.1%)**; strict 55.6%; 12/22 final refusals caught. Failed. |

## Closed

Method development was closed on 2026-12-07 at version 0.9, with status "NOT VALIDATED, CLOSED". Three independent holdouts scored 78.1%, 72.2% and 61.1%, each below the pass bar. Two failure modes are on record:

1. **Recall.** Near-spelling variants and conflicts in related but different classes were missed, so those marks never reached the comparison step.
2. **Prediction.** The method could not reliably predict when an examiner would withdraw a refusal or how an examiner would rule on descriptiveness (Section 2(e)(1)).

Single runs are not fully repeatable: on identical input, some calls shifted by one risk level between runs. Use the method only as a screening aid; every result needs a trademark attorney's review.
