# Test set

Each case is a real, citable outcome: a TTAB or Federal Circuit decision, or a TSDR office action or registration. Each case records the source citation and link, the applied-for mark, its goods and services, the cited mark or marks, and the known outcome (refused under 2(d), affirmed or reversed, registered over a similar mark, or refused as descriptive).
Cases must mix knockouts, clear passes, and close calls, and must cover phonetic, foreign-equivalent, compound-mark, and related-goods traps.
Never invent a case. A case enters cases.md only once its source has been opened and quoted.
A run takes the method blind (it does not look at the outcome first), compares its conclusion to the outcome, and logs pass or fail with the node that went wrong in results/<date>-v<version>.md.
Pass bar: at least 20 cases, all knockouts caught, no false Clear on a refused case, and at least 85% agreement overall.

Files (added 2026-11-26): the test set is split so a run can be blind. cases.md holds inputs only (mark, goods and services, prior marks and any record context the search needs). answers.md holds tags, citation, source link, known outcome, and the quote; a run opens it only after logging its conclusions. sources/ holds the fetched texts. The pass bar above is unchanged.

## Holdout (added 2026-11-27)
Some cases are held back from method drafting; tests/holdout.md lists them and the recorded selection method (SHA-256 of the case id, lowest 5 of the batch). Held-back cases stay in cases.md and answers.md, run in every blind run, and are scored separately as a check against tuning the method to the visible cases. The pass bar above is unchanged and applies to the full set.

Scoring set (2026-11-29): a separately built holdout set and answer key replaced this original set for scoring from METHOD v0.7 on. The original set is kept here as cases.md and answers.md (two practice cases built from private searches were removed). Scores on the original set are development-set results, not validation: the method was tuned against it.

Notes on this public copy: sources/ holds court and Board opinions and TMEP extracts. TSDR record captures and an examiner's brief cited in answers.md are not included (they carry contact details); fetch them from the URLs given. The build log is not published. Files were scrubbed of internal names and paths, so hashes quoted in older notes do not match these copies.
