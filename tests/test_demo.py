# SPDX-FileCopyrightText: 2026 Matthias Muhlert
# SPDX-License-Identifier: MIT
import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from support import EXAMPLE, command, load

demo = load("saturday", EXAMPLE / "demo.py")


class Demo(unittest.TestCase):
    def test_interactive_pause_precedes_example(self):
        output = io.StringIO()

        def press_enter(prompt):
            self.assertIn("60 seconds", output.getvalue())
            self.assertIn("Enter", prompt)
            self.assertNotIn("Illustrative answer", output.getvalue())
            self.assertNotIn("Completed fixture", output.getvalue())
            return ""

        with tempfile.TemporaryDirectory() as work, contextlib.redirect_stdout(output):
            with patch("builtins.input", side_effect=press_enter) as key:
                demo.demo(Path(work), reveal=True, pause=True)
        key.assert_called_once()
        self.assertIn("Illustrative answer", output.getvalue())

    def test_no_pause_and_no_answer(self):
        with tempfile.TemporaryDirectory() as work:
            output = command(work, [sys.executable, str(EXAMPLE / "demo.py"), "--no-pause"])
        self.assertNotIn("Press Enter", output)
        self.assertNotIn("Illustrative answer", output)
        self.assertNotIn(".).", output)
        self.assertEqual(output.count("BELL ·"), 1)
        self.assertIn("stale", output)

    def test_end_of_input_is_safe(self):
        with patch("builtins.input", side_effect=EOFError), contextlib.redirect_stdout(io.StringIO()):
            demo.pause_for_answer()
