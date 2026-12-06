#!/usr/bin/env python3
"""
audit_academic_prose.py — Deterministic style, register, dialect, and citation linter for academic prose.

Checks:
  1. Word, character, paragraph, and sentence-length burstiness metrics (mean, SD, CV).
  2. US vs. UK English spelling and lexical consistency (--dialect us | uk).
  3. Stock synthetic vocabulary & stopword-collapsed n-gram clichés.
  4. Participial commentary tail density (', noting/observing/highlighting that' <= 3 per 2,000 words).
  5. Punctuation hygiene: clause-level semicolons (excluding parenthetical citations), prose colons, em-dashes, and comma before 'whereas'.
  6. Informal/phrasal register checks & pronoun policy (--allow-we for empirical STEM papers).
  7. APA 7th parenthetical multi-citation alphabetical order check.

Exit code: 0 if all hard checks pass, 1 if any hard violation is detected.
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from pathlib import Path
from typing import Dict, List, Tuple

US_ONLY_PATTERNS = [
    r"\bprioritize\w*\b", r"\brealize\w*\b", r"\banalyze\w*\b", r"\bmaximize\w*\b",
    r"\bminimize\w*\b", r"\borganize\w*\b", r"\brecognize\w*\b", r"\bemphasize\w*\b",
    r"\bsummarize\w*\b", r"\bcategorize\w*\b", r"\bidealize\w*\b", r"\bcriticize\w*\b",
    r"\bbehavior\w*\b", r"\bfavor\b", r"\bfavorable\b", r"\bfavorably\b", r"\bunfavorable\b",
    r"\bcolor\w*\b", r"\bneighbor\w*\b", r"\blabor\b", r"\bhonor\w*\b", r"\bhumor\w*\b",
    r"\bcenter\w*\b", r"\btheater\w*\b", r"\bfiber\w*\b",
    r"\btravel(ed|ing|er|ers)\b", r"\bcancel(ed|ing)\b", r"\blabel(ed|ing)\b", r"\bmodel(ed|ing)\b",
    r"\bdefense\b", r"\boffense\b", r"\bgray\b", r"\bskeptic\w*\b", r"\bjewelry\b",
    r"\bvacation\w*\b", r"\bwaiting lines\b", r"\bcoworker\w*\b",
]

UK_ONLY_PATTERNS = [
    r"\bprioritise\w*\b", r"\brealise\w*\b", r"\banalyse\w*\b", r"\bmaximise\w*\b",
    r"\bminimise\w*\b", r"\borganise\w*\b", r"\brecognise\w*\b", r"\bemphasise\w*\b",
    r"\bsummarise\w*\b", r"\bcategorise\w*\b", r"\bidealise\w*\b", r"\bcriticise\w*\b",
    r"\bbehaviour\w*\b", r"\bfavour\w*\b", r"\bunfavourable\b",
    r"\bcolour\w*\b", r"\bneighbour\w*\b", r"\blabour\w*\b", r"\bhonour\w*\b", r"\bhumour\w*\b",
    r"\bcentre\w*\b", r"\btheatre\w*\b", r"\bmetre\w*\b", r"\bfibre\w*\b",
    r"\btravell(ed|ing|er|ers)\b", r"\bcancell(ed|ing)\b", r"\blabell(ed|ing)\b", r"\bmodell(ed|ing)\b",
    r"\bdefence\b", r"\boffence\b", r"\blicence\b", r"\bpractise\b",
    r"\bcatalogue\w*\b", r"\bdialogue\w*\b", r"\bprogramme\w*\b", r"\bgrey\b", r"\bsceptic\w*\b",
    r"\bjewellery\b", r"\bwhilst\b", r"\bamongst\b", r"\btowards\b", r"\bafterwards\b",
    r"\bqueue\w*\b", r"\bholiday photos\b",
]

SYNTHETIC_LEXICON = [
    r"\bdelve\w*\b", r"\bunderscore\w*\b", r"\bpivotal\b", r"\btapestry\b",
    r"\btestament to\b", r"\blandscape of\b", r"\bmultifaceted\b", r"\binterplay\b",
    r"\bintricacies\b", r"\bbolster\w*\b", r"\bgarner\w*\b", r"\bparamount\b",
    r"\bindelible\b", r"\bbeacon of\b", r"\brealm of\b", r"\bcatalyst for\b",
    r"\bnot only\b[\s\S]{1,80}?\bbut also\b",
    r"\bplays? a (crucial|vital|pivotal|key|central) role\b",
    r"\bserves? as a (reminder|testament|cornerstone|catalyst)\b",
    r"\bdoes not automatically\b", r"\bdoes automatically\b",
    r"\bpaving the way\b", r"\bshedding light on\b",
]

INFORMAL_AND_PHRASAL = [
    r"\bcheck if\b", r"\bchecked if\b", r"\bfind out\b", r"\bfound out\b",
    r"\bpoint out\b", r"\bpointed out\b", r"\blook into\b", r"\blooked into\b",
    r"\bcome up with\b", r"\bcame up with\b", r"\bbring about\b", r"\bbrought about\b",
    r"\bdue to the fact\b", r"\bgiven the fact\b", r"\bhave a tendency to\b", r"\bhas a tendency to\b",
    r"\bquite (fast|fine|good|big|small)\b", r"\blooking back\b",
    r"\bdid (note|show|find|observe|demonstrate)\b",
]

PARTICIPIAL_TAIL_RE = re.compile(
    r",\s*(noting|observing|highlighting|underscoring|emphasizing|showcasing|demonstrating)\s+that\b",
    re.IGNORECASE,
)


def split_sentences(text: str) -> List[str]:
    protected = re.sub(r"\bet al\.", "et_al", text)
    protected = re.sub(r"\bpp?\.\s*(\d)", r"p_\1", protected)
    raw = re.split(r"(?<=[.!?])\s+(?=[A-Z“\"])", protected.strip())
    return [s.strip() for s in raw if s.strip()]


def check_apa_parenthetical_order(text: str) -> List[str]:
    issues: List[str] = []
    for match in re.finditer(r"\(([^()]+;[^()]+)\)", text):
        inner = match.group(1)
        if not re.search(r"\b(\d{4}|in press)\b", inner):
            continue
        parts = [p.strip() for p in inner.split(";")]
        authors: List[str] = []
        for part in parts:
            cleaned = re.sub(r"^(see also|e\.g\.,|cf\.)\s+", "", part, flags=re.IGNORECASE)
            m = re.match(r"^([A-Z][A-Za-z' -]+)", cleaned)
            if m:
                authors.append(m.group(1).strip().lower())
        if len(authors) >= 2 and authors != sorted(authors):
            issues.append(f"Non-alphabetical APA parenthetical citation: ({inner})")
    return issues


def audit_text(
    text: str,
    dialect: str = "us",
    allow_we: bool = False,
    min_words: int = 0,
    max_words: int = 0,
    min_semicolons: int = 1,
    max_semicolons: int = 6,
) -> Tuple[Dict[str, object], List[str], List[str]]:
    errors: List[str] = []
    warnings: List[str] = []

    words = [w for w in re.split(r"\s+", text.strip()) if w]
    word_count = len(words)
    char_count = len(text)
    paragraphs = [p.strip() for p in re.split(r"(?:\r?\n){2,}", text.strip()) if p.strip()]
    sentences = split_sentences(text)
    sent_lengths = [len(re.findall(r"\S+", s)) for s in sentences] if sentences else [0]

    mean_len = sum(sent_lengths) / len(sent_lengths)
    variance = sum((x - mean_len) ** 2 for x in sent_lengths) / len(sent_lengths)
    sd_len = math.sqrt(variance)
    cv_len = (sd_len / mean_len) if mean_len > 0 else 0.0

    if min_words and word_count < min_words:
        errors.append(f"Word count ({word_count}) is below minimum ({min_words}).")
    if max_words and word_count > max_words:
        errors.append(f"Word count ({word_count}) exceeds maximum ({max_words}).")
    if cv_len < 0.25 and len(sentences) >= 8:
        warnings.append(
            f"Low sentence-length variation (CV={cv_len:.2f}, SD={sd_len:.1f}w). Mix crisp 14-18w sentences with 32-45w analytical sentences."
        )

    banned_dialect = UK_ONLY_PATTERNS if dialect.lower() == "us" else US_ONLY_PATTERNS
    dialect_label = "UK-in-US" if dialect.lower() == "us" else "US-in-UK"
    for pat in banned_dialect:
        hits = [m.group(0) for m in re.finditer(pat, text, flags=re.IGNORECASE)]
        if hits:
            errors.append(f"Dialect mismatch [{dialect_label}] ({pat}): {', '.join(sorted(set(hits)))}")

    for pat in SYNTHETIC_LEXICON:
        hits = [m.group(0) for m in re.finditer(pat, text, flags=re.IGNORECASE)]
        if hits:
            errors.append(f"Synthetic lexicon / bigram hit ({pat}): {', '.join(sorted(set(hits)))}")

    for pat in INFORMAL_AND_PHRASAL:
        hits = [m.group(0) for m in re.finditer(pat, text, flags=re.IGNORECASE)]
        if hits:
            errors.append(f"Informal / phrasal construction ({pat}): {', '.join(sorted(set(hits)))}")

    pronoun_pat = (
        r"\b(I|me|my|mine|myself|you|your|yours|yourself)\b"
        if allow_we
        else r"\b(we|us|our|ourselves|I|me|my|mine|myself|you|your|yours|yourself)\b"
    )
    p_hits = [m.group(0) for m in re.finditer(pronoun_pat, text)]
    if p_hits:
        errors.append(f"Disallowed personal pronoun(s): {', '.join(sorted(set(p_hits)))}")

    bad_whereas = list(re.finditer(r"(?<![,;])\s+\bwhereas\b", text, flags=re.IGNORECASE))
    if bad_whereas:
        errors.append(f"Missing comma or semicolon before 'whereas' ({len(bad_whereas)}x).")

    em_dashes = len(re.findall(r"—|--", text))
    if em_dashes > 0:
        errors.append(f"Em-dash detected ({em_dashes}x); replace with commas, parentheses, or semicolons.")

    text_no_parens = re.sub(r"\([^)]*\)", "()", text)
    clause_semicolons = len(re.findall(r";", text_no_parens))
    if clause_semicolons < min_semicolons or clause_semicolons > max_semicolons:
        warnings.append(
            f"Clause-level semicolons = {clause_semicolons} (recommended window: {min_semicolons}..{max_semicolons})."
        )

    text_no_bible_or_time = re.sub(r"\b\d+:\d+\b", "0_0", text_no_parens)
    prose_colons = len(re.findall(r":", text_no_bible_or_time))
    if prose_colons > 0:
        errors.append(f"Prose colon outside citations detected ({prose_colons}x); rewrite as complete clause.")

    part_tails = len(PARTICIPIAL_TAIL_RE.findall(text))
    tail_cap = max(3, int(round(3 * (word_count / 2000.0)))) if word_count > 0 else 3
    if part_tails > tail_cap:
        errors.append(
            f"Participial commentary tails (', noting/observing that') = {part_tails} (cap <= {tail_cap})."
        )

    errors.extend(check_apa_parenthetical_order(text))

    stats = {
        "words": word_count,
        "characters": char_count,
        "paragraphs": len(paragraphs),
        "sentences": len(sentences),
        "sentence_length_mean": round(mean_len, 2),
        "sentence_length_sd": round(sd_len, 2),
        "sentence_length_cv": round(cv_len, 3),
        "clause_semicolons": clause_semicolons,
        "prose_colons": prose_colons,
        "participial_tails": part_tails,
    }
    return stats, errors, warnings


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit academic prose for register, dialect, and synthetic tells.")
    parser.add_argument("file", type=Path, help="Path to plaintext or Markdown manuscript")
    parser.add_argument("--dialect", choices=["us", "uk"], default="us", help="Target English dialect (default: us)")
    parser.add_argument("--allow-we", action="store_true", help="Allow first-person plural (we/our/us) for empirical papers")
    parser.add_argument("--min-words", type=int, default=0, help="Optional minimum word count")
    parser.add_argument("--max-words", type=int, default=0, help="Optional maximum word count")
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON report")
    args = parser.parse_args()

    text = args.file.read_text(encoding="utf-8")
    stats, errors, warnings = audit_text(
        text=text,
        dialect=args.dialect,
        allow_we=args.allow_we,
        min_words=args.min_words,
        max_words=args.max_words,
    )

    if args.json:
        print(json.dumps({"file": str(args.file), "stats": stats, "errors": errors, "warnings": warnings}, indent=2))
    else:
        print(f"=== ACADEMIC PROSE AUDIT: {args.file} ===")
        print(
            f"Words: {stats['words']} | Chars: {stats['characters']} | Paragraphs: {stats['paragraphs']} | "
            f"Sentences: {stats['sentences']} (mean={stats['sentence_length_mean']}w, SD={stats['sentence_length_sd']}w, CV={stats['sentence_length_cv']})"
        )
        print(
            f"Clause semicolons: {stats['clause_semicolons']} | Prose colons: {stats['prose_colons']} | "
            f"Participial tails: {stats['participial_tails']}"
        )
        for w in warnings:
            print(f"  [WARN] {w}")
        if errors:
            print("AUDIT FAILED:")
            for e in errors:
                print(f"  [FAIL] {e}")
        else:
            print("AUDIT PASSED (0 errors).")

    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
