#!/usr/bin/env python3
"""
ats_check.py — Simulate what a typical ATS (Workday, Greenhouse, Lever,
Taleo, iCIMS) sees when it parses a resume PDF. Runs locally, no network.

Usage:
    python ats_check.py <resume.pdf> --jd <jd.txt-or-jd.json>
    python ats_check.py <resume.pdf>                  # skips keyword coverage

Output:
    - JSON report to stdout
    - Human-readable summary to stderr
    - Writes ats_report.txt alongside the PDF

Exit code 0 regardless of score — the report itself carries the signal.
Scores are weighted; see WEIGHTS below.
"""

import argparse
import json
import re
import sys
import subprocess
import shutil
from dataclasses import dataclass, field, asdict
from pathlib import Path

# --- dependencies -----------------------------------------------------------

def _ensure_pdfplumber():
    try:
        import pdfplumber  # noqa
        return
    except ImportError:
        pass
    print("[ats] Installing pdfplumber...", file=sys.stderr)
    subprocess.run(
        [sys.executable, "-m", "pip", "install", "--quiet", "--break-system-packages", "pdfplumber"],
        check=True,
    )


_ensure_pdfplumber()
import pdfplumber  # noqa: E402


# --- scoring configuration --------------------------------------------------

WEIGHTS = {
    "text_extractable":     15,
    "sections_detected":    15,
    "dates_parseable":      10,
    "contact_extractable":  10,
    "unicode_hygiene":       5,
    "single_column":        10,
    "keyword_coverage":     25,
    "bullet_hygiene":        5,
    "length_reasonable":     5,
}
TOTAL = sum(WEIGHTS.values())  # = 100


# --- data structures --------------------------------------------------------

@dataclass
class Check:
    name: str
    passed: bool
    weight: int
    score: float   # points awarded, 0..weight
    detail: str

@dataclass
class Report:
    total_score: float
    max_score: int
    checks: list = field(default_factory=list)
    extracted_text_preview: str = ""
    missing_must_have: list = field(default_factory=list)
    missing_nice_to_have: list = field(default_factory=list)
    fixes: list = field(default_factory=list)


# --- extraction -------------------------------------------------------------

def extract_text(pdf_path: Path) -> tuple[str, int, list]:
    """
    Returns (full_text, page_count, per_page_text_list).
    Uses pdfplumber which approximates what most ATSes use under the hood
    (pdfminer.six).
    """
    pages = []
    with pdfplumber.open(str(pdf_path)) as pdf:
        for page in pdf.pages:
            pages.append(page.extract_text() or "")
    return "\n".join(pages), len(pages), pages


# --- individual checks ------------------------------------------------------

STANDARD_SECTIONS = [
    # (canonical name, patterns)
    ("experience", [r"\bexperience\b", r"\bwork experience\b", r"\bemployment\b", r"\bprofessional experience\b"]),
    ("education",  [r"\beducation\b", r"\bacademic\b"]),
    ("skills",     [r"\bskills\b", r"\btechnical skills\b", r"\bcore competencies\b"]),
]

DATE_PATTERNS = [
    # "Jan 2020 - Present", "January 2020 - Dec 2022", "2020 - 2022"
    r"\b(?:jan|feb|mar|apr|may|jun|jul|aug|sep|sept|oct|nov|dec)[a-z]*\.?\s*\d{4}\s*[\-\u2013\u2014]\s*(?:present|current|(?:jan|feb|mar|apr|may|jun|jul|aug|sep|sept|oct|nov|dec)[a-z]*\.?\s*\d{4})",
    r"\b\d{4}\s*[\-\u2013\u2014]\s*(?:\d{4}|present|current)\b",
    r"\b\d{1,2}/\d{4}\s*[\-\u2013\u2014]\s*(?:\d{1,2}/\d{4}|present|current)\b",
]

SUSPICIOUS_UNICODE = {
    "\uf0b7": "private-use bullet (Wingdings leak)",
    "\uf0a7": "private-use glyph",
    "\ufb01": "ligature 'fi' (breaks keyword matching on 'fi...')",
    "\ufb02": "ligature 'fl'",
    "\u2028": "line separator",
    "\u2029": "paragraph separator",
}


def check_text_extractable(text: str, page_count: int) -> Check:
    chars = len(text.strip())
    weight = WEIGHTS["text_extractable"]
    if chars < 200:
        return Check(
            "text_extractable", False, weight, 0,
            f"Only {chars} chars extracted from {page_count} page(s). "
            "Likely the PDF is a scanned image or uses a font without a "
            "Unicode map. ATS parsers will see almost nothing.",
        )
    if chars < 800:
        return Check(
            "text_extractable", True, weight, weight * 0.5,
            f"Only {chars} chars extracted — suspicious for a resume. "
            "Check for text-inside-images or an encoding issue.",
        )
    return Check(
        "text_extractable", True, weight, weight,
        f"{chars} chars extracted cleanly from {page_count} page(s).",
    )


def check_sections(text: str) -> Check:
    low = text.lower()
    found = []
    missing = []
    for name, patterns in STANDARD_SECTIONS:
        if any(re.search(p, low) for p in patterns):
            found.append(name)
        else:
            missing.append(name)

    weight = WEIGHTS["sections_detected"]
    if not missing:
        return Check("sections_detected", True, weight, weight,
                     f"All standard sections found: {', '.join(found)}.")
    score = weight * (len(found) / len(STANDARD_SECTIONS))
    return Check(
        "sections_detected", False, weight, score,
        f"Found: {found}. Missing: {missing}. "
        "ATS parsers require a header matching one of the canonical names "
        "(Experience, Education, Skills). 'Where I've Worked' won't parse.",
    )


def check_dates(text: str) -> Check:
    low = text.lower()
    matches = []
    for pat in DATE_PATTERNS:
        matches.extend(re.findall(pat, low))

    weight = WEIGHTS["dates_parseable"]
    if len(matches) >= 2:
        return Check("dates_parseable", True, weight, weight,
                     f"Found {len(matches)} parseable date ranges.")
    if len(matches) == 1:
        return Check("dates_parseable", True, weight, weight * 0.5,
                     "Only 1 parseable date range. Most resumes should have ≥2.")
    return Check(
        "dates_parseable", False, weight, 0,
        "No parseable date ranges found. ATS date extractors look for "
        "'Month YYYY - Month YYYY' or 'YYYY - YYYY'. Check for fancy "
        "dashes or non-standard formats.",
    )


def check_contact(text: str) -> Check:
    email_re = r"\b[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}\b"
    phone_re = r"(?:\+?\d{1,3}[\s\-]?)?\(?\d{2,4}\)?[\s\-]?\d{3,4}[\s\-]?\d{3,4}"
    linkedin_re = r"linkedin\.com/(?:in|pub)/[A-Za-z0-9\-_]+"

    email = re.search(email_re, text)
    phone = re.search(phone_re, text)
    linkedin = re.search(linkedin_re, text.lower())

    found = sum(bool(x) for x in (email, phone, linkedin))
    weight = WEIGHTS["contact_extractable"]
    missing = []
    if not email: missing.append("email")
    if not phone: missing.append("phone")
    if not linkedin: missing.append("linkedin")

    if found == 3:
        return Check("contact_extractable", True, weight, weight, "Email, phone, and LinkedIn all extractable.")
    if found >= 1:
        score = weight * (found / 3)
        return Check("contact_extractable", found >= 2, weight, score,
                     f"Missing contact fields: {missing}. "
                     "If your LinkedIn is there but not matched, make sure "
                     "the full URL (linkedin.com/in/...) is in plain text, "
                     "not hidden behind an icon hyperlink.")
    return Check("contact_extractable", False, weight, 0,
                 "No contact info extractable. Your header may be inside "
                 "an image, or your email/phone use non-standard characters.")


def check_unicode(text: str) -> Check:
    weight = WEIGHTS["unicode_hygiene"]
    hits = {ch: desc for ch, desc in SUSPICIOUS_UNICODE.items() if ch in text}
    if not hits:
        return Check("unicode_hygiene", True, weight, weight,
                     "No problematic Unicode detected.")
    details = "; ".join(f"U+{ord(ch):04X} ({desc})" for ch, desc in hits.items())
    return Check("unicode_hygiene", False, weight, 0,
                 f"Found {details}. These characters break keyword extraction on some ATSes.")


def check_single_column(pdf_path: Path) -> Check:
    """
    Detect genuine multi-column layouts (sidebar resumes) without false-
    positiving on right-aligned dates. A real two-column resume has a
    substantial vertical strip in the middle of the page with no text,
    and *independent paragraphs* on both sides — not just a handful of
    short right-aligned strings (dates, locations).

    Heuristic: bucket word starts into 10 vertical bands. A real two-column
    layout has two bands of high density with a band of zero density
    between them. Right-aligned dates produce a few words in the right
    band, not hundreds.
    """
    weight = WEIGHTS["single_column"]
    try:
        with pdfplumber.open(str(pdf_path)) as pdf:
            for page in pdf.pages:
                words = page.extract_words()
                if len(words) < 50:
                    continue
                page_w = float(page.width)
                bands = [0] * 10
                for w in words:
                    idx = min(9, int(w["x0"] / page_w * 10))
                    bands[idx] += 1

                # Real two-column resume:
                #   - left cluster (bands 0-3) has substantial text
                #   - right cluster (bands 6-9) has substantial text
                #   - middle (bands 4-5) has ~zero
                #   - right cluster is >25% of total (not just dates)
                left = sum(bands[0:4])
                middle = sum(bands[4:6])
                right = sum(bands[6:10])
                total = left + middle + right

                right_share = right / total if total else 0
                middle_share = middle / total if total else 0

                # Right-aligned dates are typically <15% of words.
                # A genuine second column is 30%+ of words with a
                # near-empty middle.
                if right_share > 0.30 and middle_share < 0.05:
                    return Check("single_column", False, weight, 0,
                                 "Multi-column layout detected. ATS parsers "
                                 "read top-to-bottom and will interleave your "
                                 "columns — experience bullets get scrambled "
                                 "with skills.")
    except Exception as e:
        return Check("single_column", True, weight, weight * 0.7,
                     f"Could not verify layout ({e}). Assuming single-column.")
    return Check("single_column", True, weight, weight, "Single-column layout.")


def stem(word: str) -> str:
    """Poor-man's stemmer — strip common suffixes."""
    w = word.lower().strip()
    for suf in ("ing", "ed", "es", "s"):
        if w.endswith(suf) and len(w) > len(suf) + 2:
            return w[: -len(suf)]
    return w


def check_keywords(text: str, jd_data: dict | None) -> tuple[Check, list, list]:
    weight = WEIGHTS["keyword_coverage"]
    if not jd_data:
        return Check("keyword_coverage", True, weight, weight,
                     "No JD provided — skipped."), [], []

    must = [s.lower() for s in jd_data.get("must_have_skills", [])]
    nice = [s.lower() for s in jd_data.get("nice_to_have_skills", [])]
    low = text.lower()

    def present(term: str) -> bool:
        # Exact substring match first (handles multi-word like "ruby on rails")
        if term in low:
            return True
        # Stemmed match for single words
        if " " not in term:
            stemmed = stem(term)
            return bool(re.search(r"(?<![a-z0-9])" + re.escape(stemmed), low))
        return False

    must_hit = [s for s in must if present(s)]
    must_miss = [s for s in must if not present(s)]
    nice_hit = [s for s in nice if present(s)]
    nice_miss = [s for s in nice if not present(s)]

    # Scoring: must-have coverage is 80% of the weight, nice-to-have is 20%.
    must_cov = (len(must_hit) / len(must)) if must else 1.0
    nice_cov = (len(nice_hit) / len(nice)) if nice else 1.0
    score = weight * (0.8 * must_cov + 0.2 * nice_cov)

    summary = (
        f"Must-have coverage: {len(must_hit)}/{len(must)} "
        f"({must_cov:.0%}). Nice-to-have: {len(nice_hit)}/{len(nice)} "
        f"({nice_cov:.0%})."
    )
    if must_miss:
        summary += f" Missing must-haves: {must_miss[:8]}"
    passed = must_cov >= 0.7
    return Check("keyword_coverage", passed, weight, score, summary), must_miss, nice_miss


def check_bullet_hygiene(text: str) -> Check:
    weight = WEIGHTS["bullet_hygiene"]
    # Count bullet-like lines (starts with common bullet chars or a dash)
    bullets = re.findall(r"^\s*[•\-\*]\s+.+", text, flags=re.MULTILINE)
    if not bullets:
        return Check("bullet_hygiene", True, weight, weight * 0.5,
                     "No obvious bullet characters detected. Either bullets "
                     "use indentation only (OK) or this is a non-standard resume.")
    # Check bullet length: 10-40 words is the sweet spot
    too_short = sum(1 for b in bullets if len(b.split()) < 6)
    too_long = sum(1 for b in bullets if len(b.split()) > 45)
    issues = []
    if too_short: issues.append(f"{too_short} bullets <6 words (too terse)")
    if too_long: issues.append(f"{too_long} bullets >45 words (too wordy)")
    if not issues:
        return Check("bullet_hygiene", True, weight, weight,
                     f"{len(bullets)} bullets, all reasonable length.")
    score = weight * max(0, 1 - (too_short + too_long) / len(bullets))
    return Check("bullet_hygiene", False, weight, score,
                 f"{len(bullets)} bullets total. " + "; ".join(issues))


def check_length(page_count: int, text_len: int) -> Check:
    weight = WEIGHTS["length_reasonable"]
    if page_count == 1:
        return Check("length_reasonable", True, weight, weight, "1 page — ideal.")
    if page_count == 2:
        return Check("length_reasonable", True, weight, weight * 0.8,
                     "2 pages — fine for experienced candidates.")
    return Check("length_reasonable", False, weight, weight * 0.3,
                 f"{page_count} pages — too long for most applications. "
                 "Cut to 1-2 pages.")


# --- orchestration ----------------------------------------------------------

def build_fixes(report: Report) -> list:
    fixes = []
    for c in report.checks:
        if c.score < c.weight * 0.8:
            fixes.append({"check": c.name, "detail": c.detail, "priority": c.weight})
    # Keyword-specific fixes
    if report.missing_must_have:
        fixes.append({
            "check": "keyword_coverage",
            "detail": (
                "Add these must-have keywords (only if the brain dump actually "
                f"supports them): {report.missing_must_have[:10]}"
            ),
            "priority": WEIGHTS["keyword_coverage"],
        })
    fixes.sort(key=lambda f: -f["priority"])
    return fixes


def load_jd(arg: str | None) -> dict | None:
    if not arg:
        return None
    p = Path(arg)
    if not p.exists():
        print(f"[ats] JD file not found: {p}", file=sys.stderr)
        return None
    text = p.read_text(encoding="utf-8", errors="replace")
    # If it's JSON, use directly. Otherwise run it through extract_jd.
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    # Run extract_jd
    here = Path(__file__).parent
    try:
        out = subprocess.run(
            [sys.executable, str(here / "extract_jd.py"), str(p)],
            capture_output=True, text=True, check=True,
        )
        return json.loads(out.stdout)
    except Exception as e:
        print(f"[ats] Failed to parse JD: {e}", file=sys.stderr)
        return None


def render_summary(report: Report) -> str:
    lines = []
    lines.append("=" * 60)
    lines.append(f"ATS SCORE: {report.total_score:.1f} / {report.max_score}")
    lines.append("=" * 60)
    lines.append("")
    for c in report.checks:
        mark = "✓" if c.score >= c.weight * 0.8 else ("~" if c.score > 0 else "✗")
        lines.append(f"  {mark} [{c.score:>4.1f}/{c.weight:>2}] {c.name}")
        lines.append(f"         {c.detail}")
    if report.fixes:
        lines.append("")
        lines.append("TOP FIXES (by impact):")
        for i, f in enumerate(report.fixes[:5], 1):
            lines.append(f"  {i}. [{f['check']}] {f['detail']}")
    lines.append("")
    verdict = (
        "SHIP IT" if report.total_score >= 85
        else "ITERATE" if report.total_score >= 70
        else "REWORK NEEDED"
    )
    lines.append(f"Verdict: {verdict}")
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf", help="Path to the resume PDF.")
    ap.add_argument("--jd", help="Path to JD file (.txt/.md) or extract_jd JSON output.")
    ap.add_argument("--json-only", action="store_true", help="Print only JSON to stdout.")
    args = ap.parse_args()

    pdf_path = Path(args.pdf)
    if not pdf_path.exists():
        print(f"[ats] PDF not found: {pdf_path}", file=sys.stderr)
        return 1

    jd_data = load_jd(args.jd)

    # Extract text
    text, page_count, pages = extract_text(pdf_path)

    # Run checks
    checks = [
        check_text_extractable(text, page_count),
        check_sections(text),
        check_dates(text),
        check_contact(text),
        check_unicode(text),
        check_single_column(pdf_path),
    ]
    kw_check, must_miss, nice_miss = check_keywords(text, jd_data)
    checks.append(kw_check)
    checks.append(check_bullet_hygiene(text))
    checks.append(check_length(page_count, len(text)))

    total = sum(c.score for c in checks)

    report = Report(
        total_score=total,
        max_score=TOTAL,
        checks=checks,
        extracted_text_preview=text[:500],
        missing_must_have=must_miss,
        missing_nice_to_have=nice_miss,
    )
    report.fixes = build_fixes(report)

    # Write human-readable report next to PDF
    summary = render_summary(report)
    report_path = pdf_path.with_name("ats_report.txt")
    report_path.write_text(summary, encoding="utf-8")

    # JSON to stdout
    out = {
        "total_score": report.total_score,
        "max_score": report.max_score,
        "checks": [asdict(c) for c in report.checks],
        "missing_must_have": report.missing_must_have,
        "missing_nice_to_have": report.missing_nice_to_have,
        "fixes": report.fixes,
        "report_path": str(report_path),
    }
    if args.json_only:
        print(json.dumps(out, indent=2))
    else:
        print(json.dumps(out, indent=2))
        print(summary, file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
