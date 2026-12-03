# USPTO Name Checker

> Unvalidated quick screen of trademark names against USPTO records. Not legal advice.

## Disclaimer

USPTO Name Checker is a research tool for screening a proposed trademark before you talk to a lawyer. This is a quick reference tool that provides an incomplete conclusion that should never be relied upon - it is proven to be insufficiently robust to rely on without more training data which is the user's obligation to provide, verify, and validate.

- **Not legal advice.** Its output is not legal advice or a legal opinion, and using it does not create an attorney-client relationship with anyone. The authors are not acting as your lawyer.
- **Not a clearance search.** It checks federal USPTO records only. It does not cover state registrations, unregistered (common-law) use, domain names, or other countries, so a "low risk" result can still miss a real conflict.
- **Not validated.** On three blind tests against real USPTO outcomes it scored 78%, 72% and 61%, below the project's own 85% pass bar, and it missed real refusals. Treat its results as a starting point, never a verdict.
- **Examiners decide, and they vary.** Whether a mark is refused depends on human judgment at the USPTO, which this tool cannot predict reliably.
- **Not affiliated with the USPTO.** This project is not endorsed by or connected to the United States Patent and Trademark Office. If you use USPTO data or APIs, follow the USPTO's own terms of use.
- **No warranty.** The software is provided "as is" under the Apache License 2.0, without warranty of any kind. You use it at your own risk.

Before you file an application, adopt a brand, or respond to a refusal, have a licensed trademark attorney review the full record.

## Quick start

1. Get a free USPTO API key at [account.uspto.gov/api-manager](https://account.uspto.gov/api-manager) and set it as `USPTO_TSDR_API_KEY`.
2. Clone this repo and open it in any AI agent harness that can browse the web and run shell commands, such as Claude Code, Cursor, Codex or a Grok Bot.
3. Paste this prompt: *"Follow METHOD.md exactly to screen the proposed trademark [MARK] for [goods or services]. Log every search and decision as the method requires, and produce the report it describes."*
4. Read the report as a starting point, and have a trademark attorney review it before you rely on it.

## What this is

A written, step-by-step method (`METHOD.md`, nodes N1 to N8) for a first-pass screen of a proposed U.S. trademark under Lanham Act Section 2, mainly likelihood of confusion (Section 2(d)) and mere descriptiveness (Section 2(e)(1)). It is meant to be followed by a person or by an AI agent that can search USPTO records, and it asks the runner to log every query, count and decision so a lawyer can check the work.

There is **no turnkey program** here. The repository holds the method, a small helper for the USPTO TSDR API, the test sets used to measure it, the scored results, and one example report.

Development is **paused**. The method is **closed at version 0.9** and is not validated.

## Status and scores

The project's own pass bar was: at least **85%** agreement with real outcomes, **every knockout caught**, and **no false Clear**. No version met it on an independent holdout.

| Holdout | Method | Date | Agreement | Refusals caught | Calls that should have been refusals but were Clear or Low |
|---|---|---|---|---|---|
| H (32 cases) | v0.7 | 2026-11-29 | 25/32 = **78.1%** | 12/13 knockouts | 1 (a 2(e)(1) refusal called Low). Two further cases were contaminated and counted as misses. |
| J (36 cases) | v0.8 | 2026-12-02 | 26/36 = **72.2%** (lenient 69.4%, strict 61.1%) | 12/16 affirmed refusals (7/10 of the 2(d) ones) | No Clear calls; one refusal (J14) called Low |
| K (36 cases) | v0.9 | 2026-12-02 | 22/36 = **61.1%** (95% interval 44.9% to 75.2%; strict 55.6%) | 12/22 final refusals (8/14 of the 2(d) ones) | 0 Clear; 5 Low, all 2(d) final refusals |

On K the method also called all 8 clean applications correctly.

What the misses look like:

- **Search recall.** It missed conflicts that differ by a letter, a sound or a word stem, for example WINGROW against WINDGRO, BESTŌ against BESTTO, and SignSecureNow against SIGNNOW, and some related goods in other classes.
- **Examiner judgment.** It over-called some refusals the examiner later withdrew and capped some descriptive names at Moderate when examiners refused them. The method cannot predict that judgment reliably.
- **Noise.** Single runs are not fully repeatable. In earlier tests on identical input, one case moved between Moderate and High and several calls moved by one level.

Scores on the original hand-built set in `tests/` (82.8% for v0.1 up to 89.7% on an independent run of v0.2 and v0.3) are **development-set results, not validation**: the method was tuned against that set, and the independent holdouts above are the honest measure. The version history is in `CHANGELOG.md`.

## How to run it

1. **Get data access.** See "Getting the data" below. You need a TSDR API key to read office actions and file documents.
2. **Give the runner `METHOD.md` and one case:** the mark, the goods or services in plain words, the filing basis if known, and whether it is a word mark, a design or both. An AI agent needs web access and a shell. A person can follow the same nodes by hand.
3. **Follow N1 to N8.** Intake, classify, build variants (sound-alikes, misspellings, translations with a logged source, dominant parts), query, screen candidates on their actual records, analyze (DuPont factors, weighing rules W1 to W4, TTAB-derived rules T1 to T5), conclude with one overall level (Clear, Low, Moderate, High or Knockout, plus "(provisional)" when driven by a pending application), and hand the folder to an independent checker. Log each node in a `logic-tree.md`.
4. **Pull records with the helper.**

   ```bash
   export USPTO_TSDR_API_KEY=...            # or point at a file outside this repo:
   export USPTO_TSDR_KEY_FILE="$HOME/.config/uspto/tsdr-key"
   scripts/tsdr-get.sh ts/cd/casestatus/sn<serial>/info          # status
   scripts/tsdr-get.sh ts/cd/casedocs/sn<serial>/info            # document list
   scripts/tsdr-get.sh "ts/cd/casedocs/bundle.pdf?sn=<serial>&type=<code>" out.pdf
   ```

   The script reads the key from `USPTO_TSDR_API_KEY`, or from the file named in `USPTO_TSDR_KEY_FILE`, and never prints it. It refuses to run if neither is set. Never put a key in this repository, in a command you paste into a chat, or in a log.
5. **Every report must carry** the method version and its status line, the UNVALIDATED METHOD banner, the search limits (no state, common-law or international search unless you actually ran one) and the attorney-review line. `examples/LITICODE-search-report.md` shows the format.

## Getting the data

This repository does **not** include USPTO bulk files, office-action PDFs or record captures. Get what you need from the USPTO yourself, and follow its terms of use: <https://www.uspto.gov/terms-use-uspto-websites>. Those terms say the USPTO website interfaces are not meant as a source for bulk downloads and that unusually heavy automated access may be blocked, so use the official APIs and bulk products for volume.

- **TSDR API (status, document lists, office actions).** Base URL `https://tsdrapi.uspto.gov/`, with your key in the `USPTO-API-KEY` header. Get a key in the API Key Manager at <https://account.uspto.gov/api-manager>. That needs a free USPTO.gov account, and the USPTO requires multi-factor authentication. Requirements change, so check the USPTO's current instructions. The documented limits when this was written were **60 requests per minute** and **4 PDF or ZIP downloads per minute**, rising to 120 and 12 off-peak (10 PM to 5 AM Eastern). Without a key the API returns HTTP 401.
- **TTAB decisions.** The Trademark Trial and Appeal Board Reading Room, <https://ttab-reading-room.uspto.gov/efoia/efoia-ui>, searches Board decisions from 1996 on and needs no key. Individual proceeding files are on TTABVUE, <https://ttabvue.uspto.gov/>. The Reading Room's own JSON search endpoint worked without a key when we used it. It is not a documented public API and may change; `research/ttab-2026-11-29/collect.py` shows how we called it. The Open Data Portal also lists a Trademark Decisions and Proceedings API, which needs an Open Data Portal key.
- **Bulk data (Open Data).** The USPTO Open Data Portal, <https://data.uspto.gov>, carries the bulk trademark datasets, for example the daily trademark application XML (product code `TRTDXFAP`). It needs a USPTO.gov account and an Open Data Portal API key. At the time of writing its download endpoint allows 20 downloads of the same file per year per key.
- **Interactive search.** USPTO Trademark Search, <https://tmsearch.uspto.gov>, is the official search interface.

`research/uspto-data-2026-11-29/findings.md` and `research/ttab-2026-11-29/findings.md` record what we found when probing these sources on 2026-11-29. Treat them as a snapshot, not documentation.

## Tests, holdouts and the firewall rule

- **Blind runs.** A runner gets only the case inputs and `METHOD.md`. It must not open answer keys, scoring files or anything else that states an outcome until every call is written down. The run file ends with a list of everything the runner consulted.
- **Scoring.** Clear, Low and Moderate count as "registrable". High and Knockout count as "refused". For 2(d), a "knockout" case is one whose known outcome is a refusal affirmed, a registration cancelled, or an opposition or cancellation sustained under Section 2(d). Holdouts J and K also report a broader "final refusal" count that includes 2(e)(1) refusals.
- **Subject-record firewall.** If a search returns the record for the mark being tested (the same mark for the same goods, or its serial or registration number), the runner must not open it, and must log "subject record seen, not opened". Records from the same owner are also off limits in test runs. Opening one contaminates the case: the lenient score counts it as a miss only if the record itself was opened, and the strict score also counts any status or document title shown in a search result.
- **Retired benchmarks.** `tests/` (the original hand-built set) and `research/holdouts/` (H, J and K) are published with their answer keys, so they **cannot be used as blind tests again**. They are here so the reported scores can be checked. Build a new holdout to measure a new version, and do not tune a method against a set you will then score it on. The copies here are scrubbed, so the hashes in older notes do not match them.

## Layout

```
METHOD.md                 current method (v0.9, closed)
CHANGELOG.md              version history and results
GUIDANCE.md               sources used, with a reliability tier for each
LICENSE, NOTICE           Apache-2.0; USPTO material and third-party marks
archive/method/           METHOD-v0.1.md to METHOD-v0.8.md
scripts/tsdr-get.sh       TSDR helper (key from the environment or an outside file)
examples/                 one example search report
tests/                    original hand-built set: cases, answers, sources, and the three holdout score reports
research/holdouts/        holdouts H, J and K: cases, answer keys, how each was built
research/ttab-2026-11-29/ TTAB decision sample, base rates and the rules drawn from them
research/uspto-data-2026-11-29/ notes on what USPTO data access looked like
```

## License and notices

Apache License 2.0; see `LICENSE`. `NOTICE` explains that USPTO materials are U.S. government works and that third-party marks and images are not free to use as marks. This project is not affiliated with the USPTO.
