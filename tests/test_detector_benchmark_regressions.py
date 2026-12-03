import unittest

from tarpit_guard.detector import analyze_text


class HexLiteralTrickTests(unittest.TestCase):
    """js-confuser style output writes booleans/undefined as hex literals."""

    def test_flags_hex_encoded_booleans(self):
        text = (
            "const a=[0x0,0x1,'length',!0x1,null];"
            "function f(){return !0x0}var b=void 0x0;var c=!0x1;"
        )
        result = analyze_text(text)

        self.assertTrue(result["hardened"])
        self.assertGreaterEqual(result["evidence"]["hex_literal_tricks"], 3)
        self.assertIn(
            "hex_literal_tricks",
            [m["signal"] for m in result["markers"]],
        )

    def test_minifier_style_booleans_are_not_hex_tricks(self):
        text = "var a=!0,b=!1,c=void 0;var d=0x10ff,e=0x1;"
        result = analyze_text(text)

        self.assertEqual(result["evidence"]["hex_literal_tricks"], 0)
        self.assertFalse(result["hardened"])

    def test_identifiers_ending_in_hex_are_not_hex_tricks(self):
        text = "var x=a!0x1y;var y=foovoid 0x0bar;var z=!0x10;"
        result = analyze_text(text)

        self.assertEqual(result["evidence"]["hex_literal_tricks"], 0)


class DecoderLoopsAloneTests(unittest.TestCase):
    """Text/zip/crypto libraries use fromCharCode/charCodeAt legitimately."""

    def test_many_decoder_pairs_alone_do_not_flag(self):
        chunk = (
            "function enc(s){var o='';for(var i=0;i<s.length;i++)"
            "{o+=String.fromCharCode(s.charCodeAt(i)^0)}return o}\n"
        )
        result = analyze_text(chunk * 10)

        self.assertGreaterEqual(result["evidence"]["decoder_pairs"], 3)
        self.assertNotIn(
            "decoder_loops",
            [m["signal"] for m in result["markers"]],
        )
        self.assertFalse(result["hardened"])


if __name__ == "__main__":
    unittest.main()
