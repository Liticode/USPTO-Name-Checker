# Trademark Examiner search method

Version: 0.1 (seed, 2026-11-26). No test run yet. Not cleared for live searches until tests/results shows a passing run on this version.

Every search follows these nodes in order and logs each node in its search folder's logic-tree.md: inputs, the exact queries, counts, what was kept or dropped, the rule cited, and the reason.

N1 Intake: the mark exactly as given, the goods or services in plain words, the intended filing basis if known, and whether it is word, design, or both.
N2 Classify: map the goods and services to Nice classes and ID Manual entries. Add coordinated and related classes the USPTO treats as related. Cite the ID Manual or TMEP section used.
N3 Variants: build the variant set. That means the exact mark, phonetic equivalents, misspellings, plurals and possessives, spacing and hyphenation, translations (doctrine of foreign equivalents), meaning-alike terms, and dominant-element splits of compound marks. Log every variant and why it is there.
N4 Query: run the searches in the USPTO Trademark Search system (tmsearch.uspto.gov). Use field-specific queries and wildcards as the current USPTO search guide documents them. Use the design-code search when there is a design element. Record each query string, its date, and its hit count. Searches return live and dead marks; record both and filter later.
N5 Screen: for each candidate, pull its TSDR record (status, owner, goods and services, filing basis, dates). Mark it live or dead with the reason.
N6 Analyze: weigh the likelihood of confusion with the DuPont factors. Lead with similarity of the marks and relatedness of the goods. Cite the TMEP 1207 sections and appeal board (TTAB) or court decisions relied on. Also screen for descriptiveness (TMEP 1209), surname, geographic, and other Section 2 issues.
N7 Conclude: give a risk level (Clear, Low, Moderate, High, Knockout) for each candidate and overall. Tie every conclusion to the nodes and evidence behind it. State the search limits: no common-law, state, or international search unless done and logged.
N8 Validate: hand the search folder to an independent checker. A result reaches the user only with the checker's VALIDATED, or with its open findings listed.
