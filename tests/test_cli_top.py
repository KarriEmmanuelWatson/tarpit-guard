"""Tests for the CLI's --top N option."""

import contextlib
import io
import json
import os
import unittest

from tarpit_guard.cli import main

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORPUS = os.path.join(ROOT, "corpus")
CLEAN = os.path.join(CORPUS, "clean")


def _run(argv):
    with contextlib.redirect_stdout(io.StringIO()) as out:
        code = main(argv)
    return code, out.getvalue()


def _result_lines(text):
    return [ln for ln in text.splitlines() if ln.startswith("[")]


class TestTop(unittest.TestCase):
    def test_top_2_prints_exactly_2_result_lines(self):
        _, out = _run([CORPUS, "--top", "2"])
        self.assertEqual(len(_result_lines(out)), 2)

    def test_top_keeps_highest_scores_in_order(self):
        _, full = _run([CORPUS])
        _, top = _run([CORPUS, "--top", "3"])
        self.assertEqual(_result_lines(top), _result_lines(full)[:3])

    def test_exit_code_unchanged_by_top(self):
        code_full, _ = _run([CORPUS])
        code_top, _ = _run([CORPUS, "--top", "1"])
        self.assertEqual(code_full, 1)
        self.assertEqual(code_top, code_full)

    def test_exit_code_counts_files_not_shown(self):
        # Clean files sort below tarpits, so --quiet with --top 1 still
        # hides one of the two flagged files; the exit code must stay 1.
        code, out = _run([CORPUS, "--quiet", "--top", "1"])
        self.assertEqual(code, 1)
        self.assertEqual(len([ln for ln in _result_lines(out) if ln.startswith("[TARPIT]")]), 1)

    def test_top_larger_than_results_shows_everything(self):
        _, full = _run([CLEAN])
        _, big = _run([CLEAN, "--top", "1000"])
        self.assertEqual(_result_lines(big), _result_lines(full))

    def test_quiet_filters_before_top(self):
        _, out = _run([CORPUS, "--quiet", "--top", "5"])
        lines = _result_lines(out)
        self.assertTrue(lines)
        self.assertTrue(all(ln.startswith("[TARPIT]") for ln in lines))

    def test_top_with_no_flagged_files_says_none_found(self):
        code, out = _run([CLEAN, "--quiet", "--top", "3"])
        self.assertEqual(code, 0)
        self.assertIn("No tarpit-like files found.", out)

    def test_json_output_unchanged_by_top(self):
        _, plain = _run([CORPUS, "--json"])
        _, top = _run([CORPUS, "--json", "--top", "1"])
        self.assertEqual(json.loads(plain), json.loads(top))

    def test_zero_negative_and_non_integer_are_usage_errors(self):
        for bad in ("0", "-3", "abc", "2.5"):
            with self.subTest(value=bad):
                with contextlib.redirect_stderr(io.StringIO()) as err:
                    with self.assertRaises(SystemExit) as ctx:
                        main([CORPUS, "--top", bad])
                self.assertEqual(ctx.exception.code, 2)
                self.assertIn("positive integer", err.getvalue())


if __name__ == "__main__":
    unittest.main()
