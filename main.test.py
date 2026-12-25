#!/usr/bin/env python3
"""Tests for main.py: the entry must be a valid 600x800 PNG under 1 MiB."""

import os
import struct
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))


class EntryPngTest(unittest.TestCase):
    def render(self):
        tmp = tempfile.NamedTemporaryFile(suffix=".png", delete=False)
        tmp.close()
        self.addCleanup(os.unlink, tmp.name)
        result = subprocess.run(
            [sys.executable, os.path.join(HERE, "main.py"), tmp.name],
            capture_output=True, text=True, timeout=120)
        self.assertEqual(result.returncode, 0, result.stderr)
        with open(tmp.name, "rb") as handle:
            return handle.read()

    def test_png_signature_and_dimensions(self):
        data = self.render()
        self.assertEqual(data[:8], b"\x89PNG\r\n\x1a\n")
        # First chunk must be IHDR carrying width and height.
        self.assertEqual(data[12:16], b"IHDR")
        width, height = struct.unpack(">II", data[16:24])
        self.assertEqual((width, height), (600, 800))

    def test_size_within_gate(self):
        data = self.render()
        self.assertGreater(len(data), 1000)          # a real picture
        self.assertLessEqual(len(data), 1024 * 1024)  # gate: <= 1 MiB


if __name__ == "__main__":
    unittest.main()
