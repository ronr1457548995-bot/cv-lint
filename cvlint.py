#!/usr/bin/env python3
"""cvlint: a small ATS sanity checker for Arabic and English CVs.

Reads a plain-text CV and scores it against ten rules that decide whether a
recruiter or an applicant tracking system can read it at all. No network, no
dependencies, nothing stored.

    python3 cvlint.py examples/sample-cv.txt --keyword "python"
    python3 cvlint.py my-cv.txt --json
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, asdict

STRONG_VERBS = (
    "قدت", "بنيت", "أدرت", "طورت", "خفضت", "زدت", "صممت", "أطلقت", "درّبت", "أنشأت",
    "led", "built", "managed", "increased", "reduced", "designed", "developed",
    "launched", "delivered", "owned", "created",
)
WEAK_PHRASES = (
    "مسؤول عن", "مسئول عن", "responsible for", "hardworking", "team player",
    "متفاني", "مجتهد", "سريع التعلم", "fast learner",
)
ROLE_WORDS = (
    "مهندس", "مطور", "محاسب", "ممرض", "مدرس", "مصمم", "مسوق", "محام", "طبيب",
    "engineer", "developer", "accountant", "nurse", "teacher", "designer",
    "marketer", "lawyer", "doctor", "specialist", "analyst",
)


@dataclass
class Check:
    key: str
    ok: bool
    label: str
    fix: str
    points: int


def _count_words(text: str) -> int:
    return len([w for w in re.split(r"\s+", text.strip()) if w])


def lint(text: str, keyword: str = "") -> dict:
    clean = text.strip()
    words = _count_words(clean)
    lines = [line.strip() for line in clean.splitlines() if line.strip()]
    bullets = sum(1 for line in lines if re.match(r"^[-•·*–]", line))
    numbers = len(re.findall(r"\d+", clean))
    years = len(re.findall(r"(?:\b(?:19|20)\d{2}\b|[\u0660-\u0669]{4})", clean))
    verb_lines = sum(
        1 for line in lines if line.lstrip("-•·*– ").lower().startswith(STRONG_VERBS)
    )
    weak = sum(clean.lower().count(p.lower()) for p in WEAK_PHRASES)
    has_contact = bool(
        re.search(r"[\w.+-]+@[\w-]+\.[\w.]+", clean)
        or re.search(r"\+?\d[\d\s\-()]{7,}\d", clean)
    )
    head = " ".join(lines[:3]).lower()
    has_headline = any(word in head for word in ROLE_WORDS)
    has_experience = bool(re.search(r"(خبرة|الخبرة|experience|عمل سابق)", clean, re.I))
    has_education = bool(re.search(r"(تعليم|دراس|مؤهل|education|university|جامعة)", clean, re.I))
    has_skills = bool(re.search(r"(مهار|skills|أدوات|tools)", clean, re.I))
    kw = keyword.strip().lower()
    kw_hits = clean.lower().count(kw) if kw else 0

    checks = [
        Check("length", 250 <= words <= 700, "الطول مناسب لصفحة واحدة",
              f"{words} كلمة. المقبول بين ٢٥٠ و٧٠٠.", 10),
        Check("contact", has_contact, "بيانات تواصل موجودة",
              "ضيف إيميل ورقم في أول الصفحة.", 10),
        Check("headline", has_headline, "أول سطرين فيهم مسمى وظيفي",
              "أول سطر يكون المسمى اللي بتقدم عليه.", 10),
        Check("sections", has_experience and has_education and has_skills,
              "الأقسام الأساسية موجودة",
              "الخبرة والتعليم والمهارات لازم يكونوا موجودين.", 10),
        Check("bullets", bullets >= 6, "مكتوبة نقاط مش فقرات",
              f"{bullets} نقطة. خلي كل مهمة في سطر.", 10),
        Check("numbers", numbers >= 8, "فيها أرقام ونتائج",
              f"{numbers} رقم. ضيف نتائج قابلة للقياس.", 10),
        Check("verbs", verb_lines >= 3, "كل نقطة تبدأ بفعل",
              f"{verb_lines} نقطة بتبدأ بفعل قوي.", 10),
        Check("dates", years >= 2, "تواريخ الخبرة موجودة",
              f"{years} سنة مكتوبة. حط تاريخ لكل وظيفة.", 10),
        Check("weak", weak == 0, "مفيش عبارات محفوظة",
              f"{weak} عبارة محفوظة زي مسؤول عن أو متفاني.", 10),
        Check("keyword", kw_hits >= 3, "كلمة الوظيفة مكررة",
              f"كلمة {keyword!r} اتكررت {kw_hits} مرة." if kw else "اكتب الكلمة الأساسية من الإعلان.", 10),
    ]

    total = sum(c.points for c in checks if c.ok)
    return {
        "score": total,
        "words": words,
        "checks": [asdict(c) for c in checks],
    }


def render(result: dict) -> str:
    lines = [f"النتيجة: {result['score']} من ١٠٠  ({result['words']} كلمة)", ""]
    for check in result["checks"]:
        mark = "تمام" if check["ok"] else "ناقص"
        lines.append(f"[{mark}] {check['label']}")
        if not check["ok"]:
            lines.append(f"        {check['fix']}")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check a plain-text CV for the ten things that stop it being read.")
    parser.add_argument("path", help="path to a UTF-8 text file containing the CV")
    parser.add_argument("--keyword", default="", help="main keyword from the job advert")
    parser.add_argument("--json", action="store_true", help="print the result as JSON")
    args = parser.parse_args(argv)

    try:
        with open(args.path, encoding="utf-8") as handle:
            text = handle.read()
    except OSError as error:
        print(f"cvlint: cannot read {args.path}: {error}", file=sys.stderr)
        return 2

    result = lint(text, args.keyword)
    print(json.dumps(result, ensure_ascii=False, indent=2) if args.json else render(result))
    return 0 if result["score"] >= 70 else 1


if __name__ == "__main__":
    raise SystemExit(main())
