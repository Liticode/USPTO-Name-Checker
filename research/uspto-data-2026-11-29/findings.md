# USPTO data grounding — access findings

Date of probes: Sunday, November 29, 2026, about 6:48–7:10 PM America/New_York, using `curl` (no USPTO.gov account, no API key, no sign-up).

Scope: can official USPTO data make the trademark screening method at `METHOD.md` (v0.7) reach the pass bar cost-effectively? This report covers option 1 (USPTO data). It does not score the 32 holdout cases and did not open `answers.md` or `search-log.md` in the holdout folder.

Each finding is marked **Fact** or **Assumption**, with a confidence of high / medium / low.

---

## 1. Bottom line

Automated record retrieval is feasible today for **status, goods, and prosecution-event history** without any paid USPTO product and without an account. It is **not** yet feasible, without a free USPTO.gov account and TSDR API key, to automatically pull **office-action text**, which is where **§2(d) / §2(e)(1) grounds and the examiner's cited marks** actually live.

A calibration set of about 100–200 labeled cases can be built mostly with free public files, but **ground truth at the statutory-section level requires that free TSDR key** (building that set needs a USPTO.gov account with MFA and a TSDR API key; no account was created for these probes). Paid model usage for that build can stay near zero if office-action PDFs are parsed locally. Whether that is enough to reach the 85% / no-false-Clear bar is still unproven; the data path is good enough to try, and it is not cost-prohibitive.

---

## 2. What access works, and what is blocked

### 2.1 Works without an account

**Trademark Search (tmsearch.uspto.gov) — Fact, high.**  
The public USPTO Trademark Search site has a backend used by the official web interface. Search results can include serial number, word mark, live/dead status, status code and description, goods and services, classes, and filing and registration dates. They do **not** include prosecution history or statutory refusal grounds. Record details can include a prosecution-event history (event date and a short description such as "NON-FINAL ACTION E-MAILED" or "FINAL REFUSAL WRITTEN"), assignments, and TTAB proceeding numbers. On 24 holdout-related records checked, every one had a prosecution history, and **none** of the event descriptions contained "2(d)" or "2(e)" text. File-wrapper document lists can include office-action titles, but the document body itself does not come back without a TSDR API key (see 2.2).

The site's search interface is **not a documented, stable developer API**. USPTO's terms of use (https://www.uspto.gov/terms-use-uspto-websites, retrieved 2026-11-29) say the website interfaces are not intended as a source of bulk download, and that unusually high numbers of searches, pages, or hits — manual or automated — may be denied without notice, with bulk products offered as the alternative. Official field tags are documented at https://www.uspto.gov/sites/default/files/documents/TM-FederalTrademarkSearching-FieldTags-handout.pdf (`CM:`, `LD:`, `IC:`, `GS:`, `SN:`, `RN:`, etc.).

**Trademark Case Files Dataset (Office of the Chief Economist, 2023 update, through March 2024) — Fact, high.**  
Landing page: https://www.uspto.gov/ip-policy/economic-research/research-datasets/trademark-case-files-dataset. The page warns that links now issue a temporary signed URL rather than starting a download, and that files are also in the Open Data Portal Bulk Data Directory (product identifier **TRCFECO2**).

The 2023 tables are available through the Open Data Portal. File sizes checked at the time included `event_description.csv.zip` (12,696 bytes; the unzipped CSV is 46,670 bytes and lists 905 event codes), `case_file.csv.zip` (about 434 MB), `event.csv.zip` (about 1.2 GB), `statement.csv.zip` (about 1.4 GB), `classification.csv.zip` (about 172 MB), `prior_mark.csv.zip` (about 15 MB), and the combined `csv.zip` (about 4.3 GB). Schema and variable-table PDFs are posted on uspto.gov. Temporary download links from the portal may expire quickly; large files are more reliably fetched through the official Open Data Portal API with a key.

**Daily Trademark XML, applications (product TRTDXFAP) — Fact, high.**  
Official short name from USPTO's BDSS-to-ODP mapping (https://data.uspto.gov/documents/documents/BDSS-to-ODP-API-Mapping.pdf): **TRTDXFAP**, "Trademark Full Text XML Data (No Images) – Daily Applications". Filename pattern that worked **without a year folder**: `https://data.uspto.gov/ui/datasets/products/files/TRTDXFAP/apcYYMMDD.zip`. Verified real files (HEAD, `application/octet-stream`):

- `apc261126.zip` — 11,930,437 bytes, last-modified Fri, 27 Nov 2026 09:02:26 GMT
- `apc261127.zip` — 12,778,535 bytes, last-modified Sat, 28 Nov 2026 09:02:30 GMT
- `apc261128.zip` — 6,109,249 bytes, last-modified Sun, 29 Nov 2026 09:03:55 GMT (downloaded and unzipped to inspect structure; the XML was not retained)

`apc261129.zip` was not present yet (Sunday evening ET). The official `api.uspto.gov/api/v1/datasets/products/TRTDXFAP?latest=true` listing is **401 Unauthorized** without an ODP `X-API-KEY`. Product directory pages on `data.uspto.gov` render the login SPA (12,258-byte HTML).

The 28 Nov 2026 daily file contained 6,316 case files. Each has header (status, mark identification, dates), goods/statements, **prosecution event statements** (code + description + date, same family as the TCF event table), classifications, owners, and optional design-search codes, foreign applications, Madrid data, and `prior-registration-applications`. Events include "NON-FINAL ACTION …", "FINAL REFUSAL …", "APPROVED FOR PUB - PRINCIPAL REGISTER", abandonments, etc.

**`prior-registration-applications` / TCF `prior_mark` — Fact, high, on structure; Assumption, high, on meaning.**  
The XML field is a list of numbers plus `relationship-type` (examples were type `0` and registration numbers). TCF documents `prior_mark` as "Prior mark serial or registration number" with a relationship-type code. This matches **applicant-claimed prior registrations**, not examiner-cited §2(d) references. No XML tag in the daily file corresponds to an examiner citation or a statutory refusal section.

**Trademark Assignment Dataset (TRASECO) — Fact, high (HEAD only).**  
Public page: https://www.uspto.gov/ip-policy/economic-research/research-datasets/trademark-assignment-dataset. Signed URL for `https://data.uspto.gov/ui/datasets/products/files/TRASECO/2023/csv.zip` HEADed as `application/zip`, 285,643,189 bytes, last-modified Mon, 30 Sep 2024 13:14:27 GMT. Useful for ownership, not for refusal grounds.

**Mark images from TSDR web path — Fact, high.**  
`https://tsdrsec.uspto.gov/ts/cd/standardimages/87454105/webcontent` returned 200 image data (PNG). Status XML on the same host returned 401.

**Swagger specs are public static files — Fact, high.**  
`https://data.uspto.gov/swagger/` serves YAML/JSON without login, including TSDR, ODP, patent office-action APIs, and "Trademark Proceedings Decisions API". The Try-it-out / live API calls still need keys. This is how rate limits and path lists were read.

### 2.2 Blocked without a free USPTO.gov account / key (nothing was signed up)

**TSDR API (`tsdrapi.uspto.gov`) — Fact, high.**  
Every probed path (`/ts/cd/casestatus/sn87454105/info.xml`, `/content`, `/v1/info`, `/last-update/info.json`, `/ts/cd/casedoc/.../content.pdf`) returned **401** with: "Beginning October 2, you'll need to register for an API key to download bulk data from our TSDR APIs. Register for an API key at https://account.uspto.gov/api-manager/."

What is needed (from the official TSDR API Key Manager user guide, https://data.uspto.gov/documents/documents/TSDR-API-Key-Manager-user-guide.pdf, downloaded 2026-11-29; and the TSDR swagger description):

1. A USPTO.gov account (create at the USPTO account system; the guide points to sign-in via https://account.uspto.gov/api-manager/).
2. An API key issued in the API Key Manager (about 40 characters).
3. Send that key on every request in a header named exactly `USPTO-API-KEY` (not `X-API-KEY`).
4. Rate limits (subject to change): 60 requests per key per minute; **4 PDF or ZIP downloads per minute**. Off-peak, 10:00 PM–5:00 AM Eastern, all seven days: 120 requests/min and 12 PDF/ZIP per minute.
5. Lookup is by serial (`sn`), registration (`rn`), reference (`ref`), or international registration (`ir`). There is no official TSDR search-by-name.

This key is what would unlock office-action PDFs and the full file wrapper. No account or key was created for these probes.

**Open Data Portal API (`api.uspto.gov`) — Fact, high.**  
`https://api.uspto.gov/api/v1/patent/applications/search` and `.../datasets/products/TRTDXFAP?latest=true` returned `401 {"message":"Unauthorized"}`. Swagger says: obtain an ODP API key and pass it in the `x-api-key` header; rate-limit docs are at https://data.uspto.gov/apis/api-rate-limits (that page itself is the login SPA when signed out). Since June 18, 2026, ODP requires a USPTO.gov account and MFA. As of August 18, 2026, four additional profile fields were required; keys for incomplete profiles were to be deactivated on October 8, 2026. `developer.uspto.gov` redirects to `data.uspto.gov`.

**ODP website — Fact, high.**  
`data.uspto.gov` home, `/apis`, `/bulk`, `/bulkdata`, `/datasets`, and product pages all return a 12,258-byte JavaScript SPA when unauthenticated. Dataset lists and Swagger "try it" are behind login. Exception: some Swagger specification files under `/swagger/` were available without login.

**Office-action PDF body — Fact, high.**  
`tsdrapi` / `tsdrsec` document PDF URLs returned 401. The TSDR document viewer (`https://tsdr.uspto.gov/documentviewer?caseId=sn…&docId=…`) redirected to a captcha URL; following it over HTTP then returned 500. No attempt was made to solve or bypass the captcha. **Conclusion:** document *catalog* is public via tmsearch; document *contents* need a TSDR key (or a person in the captcha-gated viewer).

**"Office Action" APIs in ODP — Fact, high.**  
Swagger titles and paths are patent-only (`/api/v1/patent/office-action/…`, `/api/v1/patent/oa/…`). There is **no trademark office-action text API** in the published ODP swagger set. Patent OA datasets cannot label trademark §2(d)/§2(e) refusals.

**Trademark Proceedings Decisions API — Fact, medium (spec only).**  
Swagger: paths under `/api/v1/trademark/decision-proceeding/search` with `ApiKeyAuth`. Live calls were not made (would 401). This is a TTAB decisions search, useful for appeal reversals, not for routine examination file wrappers. It needs an ODP key.

**Daily assignment and TTAB XML — Fact, medium.**  
Official product IDs from the same BDSS mapping: **TRTDXFAG** (daily assignments), **TRTYRAG** (annual assignments), **TTABTDXF** (daily TTAB), **TTABYR** (annual TTAB), **TRTYRAP** (annual applications). `api.uspto.gov` listings are 401 without a key. Assignment and TTAB daily filenames were **not** verified (application files use `apcYYMMDD.zip`; guessed assignment/TTAB names were not real). **Do not treat a JSON `Location` alone as proof a file exists** — the UI issuer returns a signed URL for invalid paths too; only a follow-up HEAD/GET with `application/zip` or `application/octet-stream` and a real size confirms it.

**Zenodo mirror of TCF (record 17266259, `trademark_case_files_2023.zip`, 4.7 GB) — Fact, high, for this network.**  
`https://zenodo.org/records/17266259` and the zip HEAD returned **403 Forbidden** ("unusual traffic"). The public record exists; it was not usable from the network used for these probes. Not retried.

**Legacy Bulk Data Storage System (`https://bulkdata.uspto.gov/`) — Fact, high.**  
TLS handshake failed (`unexpected eof while reading`). The mapping document says these products moved to `data.uspto.gov/bulkdata/datasets/{SHORTNAME}`.

### 2.3 Event codes and the §2(d) / §2(e)(1) gap

**Fact, high.** The 2023 TCF `event_description.csv` (905 codes) has rich prosecution labels (`CNRT` / `GNRT` non-final action, `CNFR` / `GNFR` final refusal, `CNSA` approved for publication, `R.PR` / `R.SR` registered, `ABN2` abandoned for failure to respond, etc.). It does **not** contain statutory-section codes such as G206 / G207 or event descriptions that say "2(D) CONFUSION" or "2(E)(1) DESCRIPTIVE".

Those G206 / G207 style codes appear in older Trademark Applications XML documentation (https://www.uspto.gov/sites/default/files/products/applications-documentation.pdf, Table of prosecution / key-action values: "G 206 2(D) CONFUSION/MISTAKE/DECEPTION W MARK", "G 207 2(E)(1) DESCRIPTIVE…"). They were **not** present as event codes in the 2023 TCF event list or in the 28 Nov 2026 daily XML event descriptions.

**Assumption, high:** a machine can label "got an office action", "approved for publication", "registered", or "abandoned after a refusal" from TCF or daily XML alone, but **cannot** reliably label "this was a §2(d) refusal" versus "§2(e)(1)" versus a specimen, informality, or other issue, without office-action text (or some other source not found in this pass).

---

## 3. Holdout prototype (retrievability only — not scored)

Holdout inputs are applied-for marks and goods, and a cited mark when the file includes one. **There are no serial numbers in `cases.md`.** A runner at filing would search by mark text, then open matching records.

What was run (one pass, 1.2 second delay between calls, official field-tag body, size=8): 48 unique `CM:"…"` searches derived from the 32 cases' applied-for and cited wording, then at most two details fetches per query for exact word-mark matches, capped at 24 details total. Image search for design marks was not used.

Results:

| Measure | Value |
| --- | --- |
| Unique word-mark searches | 48 |
| HTTP 200 | 48 / 48 |
| Searches with at least one hit | 46 / 48 |
| Zero-hit queries | 2, both artifacts of awkward design-mark wording (`CM:"the stylized wording FITO"`; `CM:"BE RELAX in stylized form"`) |
| Applied-for word searches with any hits | 30 / 31 (H13 applied-for is a design with no clean word mark in the extractor) |
| Cited-mark searches with any hits | 18 / 19 |
| Details fetched | 24 |
| Details with a prosecution-history list | 24 / 24 |
| Details whose history text mentioned §2(d) or §2(e) | 0 / 24 |
| Details with a non-final office-action event | 13 / 24 |
| Details with a final-refusal event | 4 / 24 |
| Errors | none |

Standard-character word marks were straightforward to find. Very short or common extracted tokens from design descriptions (`LADY`, `MOSS`, `THE WORLD`) produced thousands of hits and are not a usable "similar marks" search by themselves. That is a method problem (variant and design handling), not an access failure.

**What a runner can automatically see today, with no key:** search results (status, goods, live/dead) and, after picking a serial, the official event history and a list of office-action *document titles*. **What they cannot see without a TSDR key:** the refusal letter itself, the statutory ground, and the list of cited registrations inside that letter. That is the same class of gap that left the v0.7 holdout judging from snippets.

This prototype used a modest number of official-UI-shaped requests. Building a 100–200 case calibration set, or running the method at volume, should use the bulk datasets plus a TSDR key, not repeated tmsearch scraping, because of the terms of use.

---

## 4. Calibration-set plan (~100–200 real §2(d) and §2(e)(1) refusals plus clean registrations)

### 4.1 Proposed build (after a free TSDR key, and preferably an ODP key)

1. **Inventory, free, no key (already verified):** download known TCF and daily-application filenames from the Open Data Portal, or switch to ODP API downloads once a key exists (better for multi-GB files).
2. **Download TCF 2023 tables needed for sampling** (no key, but start each download immediately; prefer `case_file` + `event` + `statement` + `classification`, about 3.2 GB zipped, rather than the full 4.33 GB bundle if bandwidth is tight). Coverage ends March 2024. Use daily `apcYYMMDD.xml` files (TRTDXFAP) to refresh later cases.
3. **Auto-filter a pool (no model spend):**
   - Clean / first-action publication: event `CNSA` or `PUBO` with no earlier `CNRT`/`GNRT`/`CNFR`/`GNFR`.
   - Received an office action: `CNRT` or `GNRT`.
   - Final refusal: `CNFR` or `GNFR`.
   - Abandoned after failing to respond: `ABN2`.
   - Registered: `R.PR` / `R.SR`.
   Join to word mark, goods (`statement`), and class. This pool is **not** yet §2(d) vs §2(e)(1).
4. **Label statutory grounds from office-action PDFs (needs TSDR key):** sample 100–200 serials from the pool (stratify by class and by clean vs office-action). For each, `GET /ts/cd/casedocs/…` or the equivalent document PDF (4 PDFs/minute peak, so 200 PDFs ≈ 50 minutes; off-peak 12/min ≈ 17 minutes). Extract text with a local PDF-to-text tool. Parse headings and statutory citations for §2(d) and §2(e)(1), and extract cited registration/serial numbers. Keep only cases where the ground is clear in the text. Pair each refusal with the cited mark's TSDR/tmsearch record as it would have appeared to a searcher.
5. **Hold out a fresh subset** that the method has never seen. Do not reuse the 2026-11-29 32-case holdout as the only score. Blind the runner: inputs only; pull official records at scoring time the same way a runner would.
6. **Optional later:** Trademark Proceedings Decisions API or TTAB XML (TTABTDXF / TTABYR, filenames still unconfirmed) for examiner-reversed cases.

### 4.2 Cost and time

| Item | Estimate |
| --- | --- |
| USPTO fees | $0 (public data; keys are free) |
| Paid model usage to *build* the set | Can be ~$0 if OA PDFs are parsed with `pdftotext` and light rules; budget under $1 of model use only if residual hard PDFs need help |
| Download + parse engineering | About a half day to a day once a TSDR key exists; longer if large TCF zips must be retried because portal download links expire |
| OA PDF pull for 200 cases | About 20–60 minutes of metered TSDR time, plus parsing |
| The operator's action | Create a USPTO.gov account with MFA; request a **TSDR** key at https://account.uspto.gov/api-manager/; optionally also an **ODP** key (different header: `X-API-KEY`) for official bulk listing and more reliable large downloads. Four extra profile fields may be required for ODP keys. |

### 4.3 What this would and would not buy

It **would** give a much larger, official-record answer key than 32 hand-built cases, with status and event history that do not depend on search snippets, and — if OA PDFs parse cleanly — true §2(d) / §2(e)(1) labels and cited-mark identifiers.

It **would not**, by itself, prove the method can hit 85% with every knockout caught and no false Clear. That still needs a blinded run against a fresh holdout after the method is wired to use these records. Design marks and foreign-equivalent issues will remain harder than standard-character word marks.

**Cost-effectiveness judgment (Assumption, medium):** it is worth doing if the operator will create the free keys. The remaining spend is mostly time, not paid tokens. If keys are not available, the method can still be improved somewhat by using keyless search + details (status and event history), but it **cannot** close the "judged from snippets / missed the refusal letter" failure mode that this work was meant to address, and a statutory-ground calibration set cannot be built automatically.

---

## 5. Usage spent this assignment

Paid-token / on-demand usage attributable to this work is about **$0**. All verification was `curl`, local Python, and public file downloads (the largest download was the 6.1 MB daily XML zip plus small documentation PDFs). No USPTO account was created. No multi-gigabyte TCF file was downloaded.

---

## 6. Sources (retrieved 2026-11-29 unless noted)

- https://www.uspto.gov/trademarks/apply/check-status-view-documents/trademark-bulk-data
- https://www.uspto.gov/ip-policy/economic-research/research-datasets/trademark-case-files-dataset
- https://www.uspto.gov/ip-policy/economic-research/research-datasets/trademark-assignment-dataset
- https://www.uspto.gov/terms-use-uspto-websites
- https://www.uspto.gov/sites/default/files/documents/TM-FederalTrademarkSearching-FieldTags-handout.pdf
- https://data.uspto.gov/documents/documents/TSDR-API-Key-Manager-user-guide.pdf
- https://data.uspto.gov/documents/documents/BDSS-to-ODP-API-Mapping.pdf
- https://data.uspto.gov/swagger/swagger-initializer.js and the listed YAML/JSON specs
- The USPTO Trademark Search site (https://tmsearch.uspto.gov) and publicly posted field-tag documentation
- TCF `event_description.csv` (2023) and daily file `apc261128.xml` (structure inspected, XML not retained)
