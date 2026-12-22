# cvlint

A small checker for Arabic and English CVs. It reads a plain-text CV and scores it against ten rules that decide whether a recruiter or an applicant tracking system can read it at all.

No network calls, no dependencies, no data stored. Python 3.8 or newer.

```
python3 cvlint.py examples/sample-cv.txt --keyword "محاسب"
python3 cvlint.py my-cv.txt --json
```

The score is out of 100, ten points per rule. The command exits 0 at 70 or above and 1 below it, so it works in a pre-commit hook or CI.

## What it checks

1. Length between 250 and 700 words.
2. An email or phone number is present.
3. A job title appears in the first three lines.
4. Experience, education and skills sections all exist.
5. At least six bullet lines instead of paragraphs.
6. At least eight numbers, for measurable results.
7. At least three bullets that open with a strong verb.
8. At least two four-digit years.
9. No stock phrases like "مسؤول عن" or "responsible for".
10. The job advert's keyword appears at least three times.

## What it does not do

It reads text, not layout. It cannot see fonts, tables, columns or images, so a CV that is a scanned image will score near zero even if it looks fine. It is a sanity check before a human reads the CV, not a hiring decision.

## Licence

MIT. See LICENSE.
