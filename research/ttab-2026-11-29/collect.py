#!/usr/bin/env python3
"""Collect TTAB Reading Room EXA 2(d) and 2(e)(1) finals, sample, extract reasons."""
from __future__ import annotations

import csv
import json
import re
import time
import urllib.error
import urllib.request
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RAW = ROOT / "raw"
PDFS = ROOT / "pdfs"
TEXTS = ROOT / "texts"
for p in (RAW, PDFS, TEXTS):
    p.mkdir(parents=True, exist_ok=True)

API = "https://ttab-reading-room.uspto.gov/ttab-efoia-api/decision/search"
PDF_BASE = "https://ttab-reading-room.uspto.gov/ttab-document/"
TTABVUE = "https://ttabvue.uspto.gov/ttabvue/v?pno={pno}&pty={pty}&eno={eno}"
UA = "Mozilla/5.0 (compatible; uspto-name-checker-research; public TTAB Reading Room)"
ROWS = 100

HOLDOUT = {
    "UPC", "CLOUDCHAYZER", "FITO", "FITO PERU", "ZPILE", "VITAMIN SEA", "OCTAVE",
    "WORKOUT WALKER", "MPROCHERIFY", "GYMENI", "GYMINI", "FURY TIRES",
    "ELDORADO SPORT FURY AT 4S", "THE HANGOVER SHOP", "REVALIA", "REVOLIA",
    "TWELVE COSMETICS", "NEBULAFORGE", "ENDURELITE", "ENDUROLETE",
    "DISINFECTION AS A SERVICE", "LADYBOSS", "MOSS BOSS", "LADY MOSS BOSS",
    "COFFTEA", "NUDGESWORK", "BE RELAX", "GASPER ROOFING", "JASPER CONTRACTORS",
    "SNACKLEBOX", "LAST CHANCE", "LENDINGONE", "LENDERS ONE", "ANTILOCHUS",
    "BRIGHT STAR", "JUSTICENTER", "BKLYN REFINERY", "THE REFINERY",
    "MURDER HOUSE", "ZOOM CALENDAR", "ZOOM REHEARSE", "NEXTGEN LABEL GROUP",
    "GASPARILLA", "GASPARILLA TREASURES",
}

FACETS = {
    "2d": {
        "groundsForRefusalCategory": [{"value": "Likelihood of Confusion"}],
        "decisionTypeCategory": [{"value": "Final Decision"}],
    },
    "2e1": {
        "groundsForRefusalCategory": [{"value": "Section 2(e)(1) Descriptive/Generic/Disclaimers"}],
        "decisionTypeCategory": [{"value": "Final Decision"}],
    },
}


def post(payload, attempts=3):
    data = json.dumps(payload).encode()
    req = urllib.request.Request(
        API, data=data, method="POST",
        headers={"Content-Type": "application/json", "Accept": "application/json", "User-Agent": UA},
    )
    last = None
    for i in range(attempts):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.status, json.loads(r.read())
        except Exception as e:
            last = e
            time.sleep(1.0 * (i + 1))
    raise last


def fetch_all(label, facet):
    cache = RAW / f"meta-{label}.json"
    if cache.exists():
        data = json.loads(cache.read_text())
        print(f"cache hit {cache} n={len(data['results'])} total={data['recordTotalQuantity']}")
        return data
    all_rows = []
    start = 0
    total = None
    while True:
        payload = {
            "dateRangeData": {},
            "facetData": facet,
            "parameterData": {"proceedingTypeCd": "EXA"},
            "recordTotalQuantity": ROWS,
            "searchText": "",
            "sortDataBag": [{"issueDate": "desc"}],
            "recordStartNumber": start,
        }
        status, d = post(payload)
        if total is None:
            total = d.get("recordTotalQuantity") or 0
            print(f"{label} total={total}")
        rows = d.get("results") or []
        all_rows.extend(rows)
        print(f"  {label} start={start} got={len(rows)} cum={len(all_rows)}/{total} status={status}")
        if not rows or len(all_rows) >= total or start > total + ROWS:
            break
        start += ROWS
        time.sleep(0.15)
    out = {"recordTotalQuantity": total, "results": all_rows, "fetched_at": datetime.now().isoformat()}
    cache.write_text(json.dumps(out))
    return out


def parse_issue_date(s, ms=None):
    if s:
        for fmt in ("%d-%b-%Y", "%m/%d/%Y", "%Y-%m-%d"):
            try:
                return datetime.strptime(s.strip().title() if fmt.startswith("%d") else s.strip(), fmt)
            except ValueError:
                # issueDateStr like 30-OCT-2026
                try:
                    return datetime.strptime(s.strip().upper(), "%d-%b-%Y")
                except ValueError:
                    continue
    if ms:
        try:
            return datetime.fromtimestamp(ms / 1000, tz=timezone.utc).replace(tzinfo=None)
        except Exception:
            return None
    return None


def first_mark_line(block):
    if not block:
        return ""
    # typically MARK\n(disclaimer)\n\n[goods]
    line = block.strip().split("\n")[0].strip()
    line = re.sub(r"\s+", " ", line)
    return line


def goods_from_block(block):
    if not block:
        return ""
    m = re.search(r"\[(.*)\]", block, re.S)
    if m:
        return re.sub(r"\s+", " ", m.group(1)).strip()
    # after blank line
    parts = re.split(r"\n\s*\n", block.strip(), maxsplit=1)
    if len(parts) > 1:
        return re.sub(r"\s+", " ", parts[1]).strip()
    return ""


def norm_mark(s):
    s = (s or "").upper()
    s = re.sub(r"\(.*?\)", " ", s)
    s = re.sub(r"[^A-Z0-9&' ]+", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def holdout_hit(app_mark, cited_mark):
    for raw in (app_mark, cited_mark):
        n = norm_mark(raw)
        if not n:
            continue
        if n in HOLDOUT:
            return n
        for h in HOLDOUT:
            if h and (n == h or n.startswith(h + " ") or n.endswith(" " + h) or f" {h} " in f" {n} "):
                # avoid short-token false positives (UPC, FITO, OCTAVE, etc. as exact already caught)
                if len(h) <= 4 and n != h:
                    continue
                return h
    return ""


def classify_outcome(decision):
    d = (decision or "").strip()
    dl = d.lower()
    if not dl:
        return "unknown"
    mixed_pat = r"partial|in part|as to certain|as to some|affirmed in part|reversed in part|affirmed as to|reversed as to"
    if re.search(mixed_pat, dl):
        return "partial/mixed"
    if re.search(r"refusal\s+reversed|\breversed\b", dl) and not re.search(r"\baffirmed\b", dl):
        return "reversed"
    if re.search(r"refusal\s+affirmed|\baffirmed\b", dl) and not re.search(r"\breversed\b", dl):
        return "affirmed"
    return "other"


def classify_ground(issue, grounds):
    text = " ".join([issue or ""] + list(grounds or [])).lower()
    has_2d = bool(re.search(r"2\s*\(\s*d\s*\)|likelihood of confusion", text))
    has_e1 = bool(re.search(r"2\s*\(\s*e\s*\)\s*\(\s*1\s*\)|descriptive/generic", text))
    if has_2d and has_e1:
        return "both"
    if has_2d:
        return "2(d)"
    if has_e1:
        return "2(e)(1)"
    return "other"


def enrich(row, query_ground):
    issue = (row.get("issue") or "").strip()
    decision = (row.get("decision") or "").strip()
    app_block = row.get("applicantMarkGoodService") or ""
    cited_block = row.get("examiningAttorneyMarkGoodCited") or ""
    app_mark = first_mark_line(app_block)
    cited_mark = first_mark_line(cited_block)
    dt = parse_issue_date(row.get("issueDateStr"), row.get("issueDate"))
    doc_id = row.get("documentId") or ""
    pdf_url = ""
    ttabvue = ""
    if doc_id:
        pdf_url = PDF_BASE + doc_id.lstrip("/")
        m = re.match(r"^/?legal-proceeding/(\d+)/decision/(\w+)_(\d+)\.pdf$", doc_id)
        if m:
            ttabvue = TTABVUE.format(pno=m.group(1), pty=m.group(2), eno=m.group(3))
    grounds = row.get("groundsForRefusalCategory") or []
    sub = row.get("groundsForRefusalSubCategory") or []
    rec = {
        "id": str(row.get("id") or ""),
        "proceeding": str(row.get("proceedingNumberDisplay") or row.get("proceedingNumber") or ""),
        "issue_date": dt.strftime("%Y-%m-%d") if dt else (row.get("issueDateStr") or ""),
        "issue_date_dt": dt,
        "case_type": row.get("proceedingTypeCd") or "",
        "party": (row.get("partyName") or "").strip(),
        "issue_field": issue,
        "query_ground": query_ground,
        "ground": classify_ground(issue, grounds),
        "grounds_category": " | ".join(grounds) if isinstance(grounds, list) else str(grounds),
        "grounds_subcategory": " | ".join(sub) if isinstance(sub, list) else str(sub),
        "decision_raw": decision,
        "outcome": classify_outcome(decision),
        "applicant_mark": app_mark,
        "applicant_gs": goods_from_block(app_block),
        "cited_mark": cited_mark,
        "cited_gs": goods_from_block(cited_block),
        "citable": (row.get("precedentCitableIndicator") or "").upper(),
        "decision_writer": row.get("decisionWriter") or "",
        "examining_attorney": row.get("examiningAttorneyName") or "",
        "panel": row.get("panelMember") or "",
        "document_id": doc_id,
        "pdf_url": pdf_url,
        "ttabvue_url": ttabvue,
        "holdout": holdout_hit(app_mark, cited_mark),
        "decision_type": row.get("decisionTypeCategory") or "",
    }
    return rec


def key(rec):
    return (rec["proceeding"], rec["issue_date"], rec["decision_raw"])


def select_sample(records):
    # Prefer recent, sole-ground, non-holdout, non-test, unique proceedings
    def ok(r):
        if r["holdout"]:
            return False
        if r["proceeding"] in {"10000000", "00000000"}:
            return False
        if r["party"].upper().startswith("ZZTEST"):
            return False
        if r["case_type"] != "EXA":
            return False
        if not r["pdf_url"]:
            return False
        return True

    buckets = {
        ("2(d)", "reversed"): [],
        ("2(d)", "affirmed"): [],
        ("2(e)(1)", "reversed"): [],
        ("2(e)(1)", "affirmed"): [],
    }
    targets = {
        ("2(d)", "reversed"): 20,
        ("2(d)", "affirmed"): 20,
        ("2(e)(1)", "reversed"): 15,
        ("2(e)(1)", "affirmed"): 15,
    }
    seen_proc = set()
    # sort: citable first, then sole ground, then newest
    def sort_key(r):
        dt = r["issue_date_dt"] or datetime(1900, 1, 1)
        sole = 0 if r["ground"] in {"2(d)", "2(e)(1)"} else 1
        cit = 0 if r["citable"] == "Y" else 1
        return (cit, sole, -dt.timestamp())

    for r in sorted([x for x in records if ok(x)], key=sort_key):
        g = r["ground"]
        o = r["outcome"]
        bucket = (g, o)
        if bucket not in buckets:
            continue
        if r["proceeding"] in seen_proc:
            continue
        if len(buckets[bucket]) >= targets[bucket]:
            continue
        buckets[bucket].append(r)
        seen_proc.add(r["proceeding"])

    sample = []
    for b, rows in buckets.items():
        print(f"sample bucket {b}: {len(rows)} / {targets[b]}")
        sample.extend(rows)
    return sample, buckets


REASON_PATTERNS = [
    ("commercial_impression_diff", r"different (?:commercial )?impression|commercial impressions? (?:are|is|of the marks are) (?:not similar|dissimilar|different)|marks (?:create|engender|convey) different"),
    ("marks_similar_impression", r"similar commercial impression|same commercial impression|marks? (?:are|is) (?:highly )?similar"),
    ("conceptual_weakness", r"conceptually weak|inherently weak|highly suggestive|suggestive(?:\s+\w+){0,6}\s+weak|weak(?:ly)? (?:inherently )?distinctive"),
    ("crowded_field", r"crowded field|weak(?:ened)? by (?:third[- ]party|extensive) (?:use|registration)|third[- ]party (?:uses?|registrations?)"),
    ("goods_unrelated", r"goods (?:and services )?are (?:not |un)related|unrelated goods|dissimilar goods|goods.*?not related|trade channels (?:are )?(?:different|dissimilar|not the same)"),
    ("goods_related", r"goods (?:and services )?are related|closely related goods|identical goods|in-part identical|legally identical"),
    ("identifications_control", r"as identified|identifications? (?:themselves|are )|must (?:consider|compare) the goods as identified"),
    ("suggestive_not_descriptive", r"suggestive(?: rather than|, not) (?:merely )?descriptive|not merely descriptive|falls short of merely descriptive|requires imagination, thought"),
    ("merely_descriptive", r"merely descriptive|immediately describes|immediately convey"),
    ("unitary_mark", r"unitary (?:mark|phrase|expression)|mark is unitary|elements? (?:are|is) unitary"),
    ("not_unitary", r"not a unitary|not unitary"),
    ("foreign_equivalents", r"doctrine of foreign equivalents|ordinary american purchaser would (?:stop and )?translate"),
    ("no_foreign_equivalents", r"would not (?:stop and )?translate|doctrine of foreign equivalents (?:does not|should not) apply"),
    ("consent_agreement", r"consent agreement"),
    ("sophisticated_purchasers", r"sophisticated (?:purchaser|consumer|buyer)|degree of care|heightened care"),
    ("no_evidence_relatedness", r"no (?:competent )?evidence (?:that|of) (?:the )?goods.{0,40}related|examining attorney (?:did not|failed to) (?:submit|show|establish|prove)"),
    ("duPont_similar_marks", r"first [Dd]uPont factor|similarity of the marks"),
    ("acquired_distinctiveness", r"acquired distinctiveness|Section 2\(f\)|2\(f\)"),
    ("double_entendre", r"double entendre"),
    ("generic", r"generic"),
    ("surname_or_geo", r"primarily merely a surname|geographically descriptive"),
]


def extract_reason_snippets(text):
    if not text:
        return [], []
    # normalize
    t = re.sub(r"[ \t]+", " ", text)
    # conclusion-ish windows
    paras = [p.strip() for p in re.split(r"\n\s*\n", t) if p.strip()]
    tags = []
    snippets = []
    low = t.lower()
    for tag, pat in REASON_PATTERNS:
        if re.search(pat, low, re.I):
            tags.append(tag)
    # grab decision/conclusion paragraphs and sentences with key terms
    keys = r"we (?:affirm|reverse)|decision:|reversed|affirmed|commercial impression|crowded field|conceptually weak|merely descriptive|suggestive|related goods|unrelated|unitary|foreign equivalents|third-party"
    for p in paras:
        if re.search(keys, p, re.I) and 40 <= len(p) <= 2000:
            snippets.append(re.sub(r"\s+", " ", p)[:800])
    # also last 2-3 pages worth: take last 8 paras if few snippets
    if len(snippets) < 3:
        for p in paras[-10:]:
            s = re.sub(r"\s+", " ", p)
            if len(s) > 80:
                snippets.append(s[:800])
    # unique preserve order
    seen = set()
    uniq = []
    for s in snippets:
        k = s[:200]
        if k not in seen:
            seen.add(k)
            uniq.append(s)
    return tags, uniq[:8]


def download_pdf(rec):
    proc = rec["proceeding"]
    dest = PDFS / f"{proc}.pdf"
    text_dest = TEXTS / f"{proc}.txt"
    if not dest.exists():
        req = urllib.request.Request(rec["pdf_url"], headers={"User-Agent": UA})
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                data = r.read()
            if not data.startswith(b"%PDF"):
                print(f"  not pdf {proc} {data[:80]!r}")
                return False
            dest.write_bytes(data)
        except Exception as e:
            print(f"  pdf fail {proc}: {e}")
            return False
        time.sleep(0.2)
    if not text_dest.exists() and dest.exists():
        import subprocess
        r = subprocess.run(["pdftotext", "-layout", str(dest), str(text_dest)], capture_output=True, text=True)
        if r.returncode != 0:
            subprocess.run(["pdftotext", str(dest), str(text_dest)], capture_output=True, text=True)
    return text_dest.exists()


def main():
    d2 = fetch_all("2d", FACETS["2d"])
    e1 = fetch_all("2e1", FACETS["2e1"])
    recs = [enrich(r, "2(d)") for r in d2["results"]]
    recs += [enrich(r, "2(e)(1)") for r in e1["results"]]
    # unique by proceeding+date+decision, keep combined ground if in both
    merged = {}
    for r in recs:
        k = key(r)
        if k in merged:
            a = merged[k]
            if a["query_ground"] != r["query_ground"]:
                # union categories
                cats = set(filter(None, (a["grounds_category"] + " | " + r["grounds_category"]).split(" | ")))
                a["grounds_category"] = " | ".join(sorted(cats))
                if a["ground"] != r["ground"]:
                    a["ground"] = classify_ground(a["issue_field"] + " " + r["issue_field"], cats)
            continue
        merged[k] = r
    records = list(merged.values())
    RAW.joinpath("enriched.json").write_text(json.dumps([
        {k: (v.isoformat() if isinstance(v, datetime) else v) for k, v in r.items()}
        for r in records
    ], indent=2))

    # base rates
    def rates(subset, name):
        c = Counter(r["outcome"] for r in subset)
        n = len(subset)
        print(f"\nRATES {name} n={n}")
        for k, v in c.most_common():
            print(f"  {k}: {v} ({100*v/n:.1f}%)" if n else f"  {k}: {v}")
        return c

    by_g = defaultdict(list)
    for r in records:
        by_g[r["ground"]].append(r)
        if r["issue_date_dt"] and r["issue_date_dt"].year >= 2024:
            by_g[r["ground"] + "|2024+"].append(r)
        if r["issue_date_dt"] and r["issue_date_dt"].year >= 2022:
            by_g[r["ground"] + "|2022+"].append(r)

    summary = {}
    for name, rows in sorted(by_g.items(), key=lambda x: x[0]):
        c = rates(rows, name)
        n = len(rows)
        summary[name] = {"n": n, "counts": dict(c), "reversal_rate_among_clean": None}
        clean = c.get("reversed", 0) + c.get("affirmed", 0)
        if clean:
            summary[name]["reversal_rate_among_clean"] = round(c.get("reversed", 0) / clean, 4)
            summary[name]["clean_n"] = clean
    RAW.joinpath("base-rates.json").write_text(json.dumps(summary, indent=2))

    sample, buckets = select_sample(records)
    print("sample size", len(sample))
    # download PDFs
    ok = 0
    for i, r in enumerate(sample, 1):
        print(f"PDF {i}/{len(sample)} {r['proceeding']} {r['ground']} {r['outcome']} {r['applicant_mark'][:40]}")
        if download_pdf(r):
            ok += 1
            text = (TEXTS / f"{r['proceeding']}.txt").read_text(errors="replace")
            tags, snippets = extract_reason_snippets(text)
            r["reason_tags"] = tags
            r["reason_snippets"] = snippets
            r["text_chars"] = len(text)
            r["pdf_pages_guess"] = text.count("\f") + 1
        else:
            r["reason_tags"] = []
            r["reason_snippets"] = []
            r["text_chars"] = 0
    print("pdfs ok", ok, "/", len(sample))
    RAW.joinpath("sample.json").write_text(json.dumps([
        {k: (v.isoformat() if isinstance(v, datetime) else v) for k, v in r.items()}
        for r in sample
    ], indent=2))
    print("done collect")


if __name__ == "__main__":
    main()
