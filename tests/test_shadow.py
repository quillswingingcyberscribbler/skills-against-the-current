# SPDX-FileCopyrightText: 2026 Matthias Muhlert
# SPDX-License-Identifier: MIT
import json
import sqlite3
import sys
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path

from support import SCRIPTS, command, load, sample

bell = load("shadow", SCRIPTS / "shadow.py")


class ShadowBell(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.today = date.today()
        self.card = sample()["shadow"]
        self.card["expires"] = (self.today + timedelta(days=20)).isoformat()
        self.case = self.root / "case.json"
        self.case.write_text(json.dumps({"shadow": self.card}), encoding="utf-8")
        self.ledger = self.root / "bell.sqlite"
        self.db = sqlite3.connect(self.ledger)
        self.addCleanup(self.db.close)

    def observe(self, value, ref, observed=None):
        return bell.record(self.db, "rota", self.card, self.today, value,
                           observed or self.today, ref, "fixture")

    def cli(self, *args):
        return command(self.root, [sys.executable, str(SCRIPTS / "shadow.py"), str(self.case),
                                   "--id", "rota", "--ledger", str(self.ledger), *args])

    def test_empty_status(self):
        self.assertIn("no observation", self.cli())

    def test_unknown_is_quiet(self):
        self.assertIn("QUIET", self.observe("unknown", "email"))

    def test_threshold_rings(self):
        result = self.cli("--observe", "true", "--observed-on", str(self.today),
                          "--evidence", "signed-v1", "--by", "fixture")
        self.assertIn("BELL", result)
        self.assertIn("12 hours", result)

    def test_duplicate_is_idempotent(self):
        self.observe("true", "signed")
        self.assertIn("already", self.observe("true", "signed"))

    def test_another_true_is_quiet(self):
        self.observe("true", "v1")
        self.assertIn("QUIET", self.observe("true", "v2"))

    def test_unknown_preserves_latch(self):
        self.observe("true", "signed")
        self.observe("unknown", "source unavailable")
        self.assertIn("QUIET", self.observe("true", "source restored"))

    def test_false_rearms(self):
        self.observe("true", "old")
        self.observe("false", "lapsed")
        self.assertIn("BELL", self.observe("true", "new"))

    def test_conflicting_evidence(self):
        self.observe("true", "same")
        with self.assertRaisesRegex(ValueError, "conflicting"):
            self.observe("false", "same")

    def test_stale_assessment(self):
        with self.assertRaisesRegex(ValueError, "today"):
            self.observe("true", "stale", self.today - timedelta(days=1))

    def test_missing_reference(self):
        with self.assertRaisesRegex(ValueError, "reference"):
            self.observe("true", "")

    def test_changed_terms(self):
        self.observe("true", "v1")
        self.card["condition"] = "A new condition"
        with self.assertRaisesRegex(ValueError, "fresh ID"):
            self.observe("true", "v2")

    def test_expiry_is_exclusive(self):
        self.card["expires"] = self.today.isoformat()
        self.assertIn("ARCHIVED", self.observe("true", "late"))

    def test_persists_across_processes(self):
        self.observe("false", "unsigned")
        self.assertIn("Last observation: false", self.cli())

    def test_ledger_counts_transitions(self):
        for i, value in enumerate(["false", "true", "true", "unknown", "false", "true"]):
            self.observe(value, f"evidence-{i}")
        self.assertEqual(self.db.execute("SELECT SUM(rang) FROM observation").fetchone()[0], 2)

    def test_bom_and_sentence_punctuation(self):
        self.case.write_text(json.dumps({"shadow": self.card}), encoding="utf-8-sig")
        result = self.cli("--observe", "true", "--observed-on", str(self.today),
                          "--evidence", "Signed schedule", "--by", "fixture")
        self.assertIn("BELL", result)
        self.assertNotIn(".).", result)
