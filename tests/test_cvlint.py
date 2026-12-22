import unittest

from cvlint import lint


class LintTest(unittest.TestCase):
    def test_empty_cv_scores_low(self):
        result = lint("")
        self.assertLess(result["score"], 30)

    def test_keyword_hits_raise_score(self):
        text = ("مهندس برمجيات\nمهندس python\n"
                + "- طورت خدمة python لـ ٣٠٠ مستخدم\n" * 6
                + "الخبرة\nالتعليم\nالمهارات\n2020 2023 a@b.com 01000000000\n")
        with_kw = lint(text, "python")["score"]
        without_kw = lint(text, "")["score"]
        self.assertGreaterEqual(with_kw, without_kw)

    def test_weak_phrases_flagged(self):
        result = lint("مسؤول عن المتابعة\n" * 10)
        weak = [c for c in result["checks"] if c["key"] == "weak"][0]
        self.assertFalse(weak["ok"])


if __name__ == "__main__":
    unittest.main()
