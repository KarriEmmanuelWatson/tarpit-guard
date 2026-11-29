"""Direct tests for the small scoring helpers in tarpit_guard.detector."""

from __future__ import annotations

import unittest

from tarpit_guard.detector import _clamp, _is_garbled, _shannon_entropy


class ShannonEntropyTests(unittest.TestCase):
    def test_empty_string(self):
        self.assertEqual(_shannon_entropy(""), 0.0)

    def test_single_repeated_character(self):
        self.assertEqual(_shannon_entropy("aaaa"), 0.0)

    def test_two_equally_likely_symbols(self):
        self.assertAlmostEqual(_shannon_entropy("ab"), 1.0)

    def test_four_equally_likely_symbols(self):
        self.assertAlmostEqual(_shannon_entropy("abcd"), 2.0)


class ClampTests(unittest.TestCase):
    def test_negative_is_clamped_to_zero(self):
        self.assertEqual(_clamp(-0.5), 0.0)

    def test_value_in_range_is_unchanged(self):
        self.assertEqual(_clamp(0.3), 0.3)

    def test_value_above_one_is_clamped_to_one(self):
        self.assertEqual(_clamp(1.7), 1.0)


class IsGarbledTests(unittest.TestCase):
    def test_short_identifier_is_not_garbled(self):
        self.assertFalse(_is_garbled("aBcDe12"))

    def test_long_identifier_without_digits_is_not_garbled(self):
        self.assertFalse(_is_garbled("someLongVariableName"))

    def test_long_lowercase_identifier_with_digits_is_not_garbled(self):
        self.assertFalse(_is_garbled("somelongvariablename12"))

    def test_mixed_case_long_identifier_with_digit_in_tail_is_garbled(self):
        self.assertTrue(_is_garbled("aBcDeFgHiJkLm12"))


if __name__ == "__main__":
    unittest.main()
