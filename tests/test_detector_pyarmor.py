
import os
import tempfile
import unittest

from tarpit_guard.detector import analyze_text, repo_fingerprints


class PyArmorDetectionTests(unittest.TestCase):

    def test_detects_pyarmor_bootstrap(self):
        text = """
from pyarmor_runtime_000000 import __pyarmor__
__pyarmor__(__name__, __file__, b'PY000000')
"""
        result = analyze_text(text)

        self.assertTrue(result["hardened"])
        self.assertGreaterEqual(result["score"], 55)
        self.assertTrue(result["evidence"]["pyarmor_bootstrap"])

        marker_names = [marker["signal"] for marker in result["markers"]]
        self.assertIn("pyarmor_bootstrap", marker_names)

    def test_runtime_import_without_bootstrap_is_not_pyarmor_marker(self):
        text = """
from pyarmor_runtime_000000 import __pyarmor__
"""
        result = analyze_text(text)

        self.assertFalse(result["evidence"]["pyarmor_bootstrap"])

    def test_bootstrap_without_runtime_import_is_not_pyarmor_marker(self):
        text = """
__pyarmor__(__name__, __file__, b'PY000000')
"""
        result = analyze_text(text)

        self.assertFalse(result["evidence"]["pyarmor_bootstrap"])

    def test_pyarmor_comment_is_not_pyarmor_marker(self):
        text = """
# This file was generated using PyArmor.
print("Hello, world!")
"""
        result = analyze_text(text)

        self.assertFalse(result["evidence"]["pyarmor_bootstrap"])

    def test_detects_pyarmor_runtime_artifacts(self):
        with tempfile.TemporaryDirectory() as root:
            runtime_dir = os.path.join(root, "pyarmor_runtime_123456")
            os.makedirs(runtime_dir)

            runtime_file = os.path.join(runtime_dir, "pyarmor_runtime.pyd")
            with open(runtime_file, "wb") as fh:
                fh.write(b"")

            legacy_dir = os.path.join(root, "pytransform")
            os.makedirs(legacy_dir)

            hits = repo_fingerprints(root)
            detected = {
                (hit["kind"], hit["name"], hit["tool"])
                for hit in hits
            }

            self.assertIn(
                ("dir", "pyarmor_runtime_123456", "pyarmor"),
                detected,
            )
            self.assertIn(
                ("file", "pyarmor_runtime.pyd", "pyarmor"),
                detected,
            )
            self.assertIn(
                ("dir", "pytransform", "pyarmor"),
                detected,
            )

    def test_unrelated_runtime_directory_is_not_detected(self):
        with tempfile.TemporaryDirectory() as root:
            os.makedirs(os.path.join(root, "pyarmor_runtime_fake"))

            hits = repo_fingerprints(root)

            self.assertEqual(hits, [])

    def test_unrelated_runtime_import_and_bootstrap_are_not_detected(self):
        text = """
from pyarmor_runtime_fake import __pyarmor__
__pyarmor__(__name__, __file__, b'PY000000')
"""
        result = analyze_text(text)

        self.assertFalse(result["evidence"]["pyarmor_bootstrap"])


if __name__ == "__main__":
    unittest.main()
