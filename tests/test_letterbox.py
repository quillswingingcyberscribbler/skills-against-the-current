# SPDX-FileCopyrightText: 2026 Matthias Muhlert
# SPDX-License-Identifier: MIT
import contextlib
import io
import json
import os
import sys
import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from support import ROOT, load

pigeon = load("pigeon", ROOT / "apps" / "Brieftaube.py")
SATURDAY = "2026-12-05T13:00"
MONDAY = "2026-12-07T08:00"


class Letterbox(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        home = patch.object(Path, "home", return_value=self.root)
        home.start()
        self.addCleanup(home.stop)
        self.db = pigeon.open_box()
        self.addCleanup(self.db.close)

    def send(self, day=SATURDAY):
        return pigeon.submit(self.db, "Change our cover?", "Read the rota.",
                             "Calls follow shifts.", "rota", datetime.fromisoformat(day))

    def open(self, day=MONDAY):
        return pigeon.deliver(self.db, self_addressed=True, now=datetime.fromisoformat(day))

    def recall(self, number, reason, day=MONDAY):
        return pigeon.recall(self.db, number, reason, datetime.fromisoformat(day))

    def model(self, sentences, question, day=MONDAY):
        payload = json.dumps({"sentences": sentences, "question": question})
        class Model:
            def __init__(self, **kwargs):
                pass

            def create_chat_completion(self, **kwargs):
                return {"choices": [{"message": {"content": payload}}]}

        path = self.root / "fixture.gguf"
        path.touch()
        with patch.dict(sys.modules, {"llama_cpp": SimpleNamespace(Llama=Model)}):
            return pigeon.deliver(self.db, model=str(path), now=datetime.fromisoformat(day))

    def send_four(self):
        for day in range(7, 11):
            self.send(f"2026-12-{day:02}T13:00")
            if day < 10:
                self.recall(day - 6, "solved", f"2026-12-{day:02}T14:00")

    def test_empty_box(self):
        self.assertIn("empty", pigeon.inbox(self.db))
        self.assertIn("No recalls", pigeon.monthly(self.db, "2026-12"))

    def test_requires_all_fields(self):
        with self.assertRaisesRegex(ValueError, "three|question"):
            pigeon.submit(self.db, "Hi?", "", "Maybe.", now=datetime.fromisoformat(SATURDAY))

    def test_151_words(self):
        with self.assertRaisesRegex(ValueError, "150"):
            pigeon.submit(self.db, "a " * 149, "one", "two three", now=datetime.fromisoformat(SATURDAY))

    def test_150_words_and_saturday_delay(self):
        result = pigeon.submit(self.db, "a " * 148, "one", "two", now=datetime.fromisoformat(SATURDAY))
        self.assertIn("2026-12-07 08:00", result)

    def test_one_letter_per_day(self):
        self.send()
        with self.assertRaisesRegex(ValueError, "One flight"):
            self.send()

    def test_sunday_dispatch(self):
        with self.assertRaisesRegex(ValueError, "Sunday"):
            self.send("2026-12-06T09:00")

    def test_sunday_opening(self):
        self.send()
        self.assertIn("roosts", self.open("2026-12-06T09:00"))

    def test_early_opening(self):
        self.send()
        self.assertIn("No letter", self.open("2026-12-07T07:59"))

    def test_explicit_delivery_mode(self):
        self.send()
        with self.assertRaisesRegex(ValueError, "Choose"):
            pigeon.deliver(self.db, now=datetime.fromisoformat(MONDAY))

    def test_missing_model_retains_queue(self):
        self.send()
        with self.assertRaisesRegex(ValueError, "existing"):
            pigeon.deliver(self.db, model=str(self.root / "absent.gguf"), now=datetime.fromisoformat(MONDAY))
        self.assertIn("queued", pigeon.inbox(self.db, 1))

    def test_self_addressed_question(self):
        self.send()
        self.assertTrue(self.open().endswith("?"))

    def test_letter_keeps_dispatch_date(self):
        self.send()
        self.assertIn("On 2026-12-05", self.open())

    def test_delivered_letter_readable(self):
        self.send()
        self.open()
        self.assertIn("self-addressed", pigeon.inbox(self.db, 1))

    def test_delivered_letter_cannot_be_recalled(self):
        self.send()
        self.open()
        with self.assertRaisesRegex(ValueError, "queued"):
            self.recall(1, "solved")

    def test_solved_recall(self):
        self.send()
        self.assertIn("solved", self.recall(1, "solved"))

    def test_recall_keeps_flight_limit(self):
        self.send()
        self.recall(1, "solved", SATURDAY)
        with self.assertRaisesRegex(ValueError, "One flight"):
            self.send()

    def test_fourth_flight_tired(self):
        self.send_four()
        self.assertEqual(self.db.execute("SELECT tired FROM letter WHERE id=4").fetchone()[0], 1)

    def test_one_overdue_delivery_per_day(self):
        self.send("2026-12-07T13:00")
        self.send("2026-12-08T13:00")
        self.open("2026-12-11T08:00")
        self.assertIn("Today's letter", self.open("2026-12-11T08:03"))
        self.assertIn("queued", pigeon.inbox(self.db, 2))

    def cross_month_recall(self):
        self.send()
        self.recall(1, "solved")
        self.send("2026-12-30T15:00")
        self.recall(2, "set-aside", "2027-01-01T10:00")

    def test_recurring_private_theme(self):
        self.cross_month_recall()
        report = pigeon.monthly(self.db, "2027-01")
        self.assertIn("2 months", report)
        self.assertIn("set-aside", report)

    def test_historical_month_hides_future(self):
        self.cross_month_recall()
        self.assertNotIn("2 months", pigeon.monthly(self.db, "2026-12"))

    def test_malformed_model_reply_preserves_queue(self):
        self.send()
        with self.assertRaisesRegex(ValueError, "incomplete"):
            self.model(["A response."], "A statement.")
        self.assertIn("queued", pigeon.inbox(self.db, 1))

    def test_tired_model_sentence_slots(self):
        self.send_four()
        with self.assertRaisesRegex(ValueError, "incomplete"):
            self.model(["One.", "Two.", "Three."], "Why?", "2026-12-11T08:00")

    def test_tired_model_budget_counts_entries_even_with_extra_periods(self):
        self.send_four()
        result = self.model(["One. Two. Three."], "Why?", "2026-12-11T08:00")
        self.assertIn("One. Two. Three.", result)

    def test_abbreviations_before_capitals_and_numbers_survive_delivery(self):
        batches = [
            (SATURDAY, MONDAY, ["Frag evtl. Anna", "das sog. Restrisiko", "2 Mio. Euro", "bspw. Montag"]),
            ("2026-12-07T10:00", "2026-12-08T08:00", ["max. Zeit", "Abs. 2", "Tel. Nummer"]),
        ]
        for number, (sent, due, entries) in enumerate(batches, start=1):
            self.send(sent)
            reply = self.model(entries, "Was sagt ggf. Frau Weiß zu Abs. 2?", due)
            stored = pigeon.inbox(self.db, number)
            for entry in entries:
                with self.subTest(entry=entry):
                    self.assertIn(entry, reply)
                    self.assertIn(entry, stored)
            self.assertIn("local-model", stored)
        self.assertNotIn("queued", pigeon.inbox(self.db))

    def test_incomplete_or_oversized_replies_can_be_retried(self):
        self.send()
        for entries in ([], ["One."] * 6, ["   "], ["One.", None], "One.", None):
            with self.subTest(entries=entries), self.assertRaisesRegex(ValueError, "incomplete"):
                self.model(entries, "Why?")
        for question in (None, 42, " ", "?", "Why?Who?"):
            with self.subTest(question=question), self.assertRaisesRegex(ValueError, "incomplete"):
                self.model(["One."], question)
        self.assertIn("queued", pigeon.inbox(self.db, 1))
        self.assertIn("local model", self.model(["One."] * 5, "Why?"))

    def test_model_adapter(self):
        self.send()
        self.assertIn("local model", self.model(["Trace the rota."], "Which holiday?"))

    def test_generated_reply_is_stored(self):
        self.send()
        self.model(["Trace the rota."], "Which holiday?")
        self.assertIn("Which holiday?", pigeon.inbox(self.db, 1))

    def test_reopen_preserves_recall(self):
        self.send()
        self.recall(1, "set-aside")
        with contextlib.closing(pigeon.open_box()) as new_handle:
            self.assertIn("set-aside", pigeon.inbox(new_handle, 1))

    def test_menu_lists_and_exits(self):
        self.send()
        with patch.object(sys, "argv", ["Brieftaube.py", "--lang", "en"]), patch("builtins.input", side_effect=["i", "", "q"]):
            output = io.StringIO()
            previous_mask = os.umask(0o077) if os.name == "posix" else None
            try:
                with contextlib.redirect_stdout(output):
                    pigeon.main()
            finally:
                if previous_mask is not None:
                    os.umask(previous_mask)
        self.assertIn("queued", output.getvalue())

    def test_ordinal_and_german_abbreviation_in_model_reply(self):
        self.send()
        reply = self.model(["Prüfe den Plan am 8. Dezember.", "Frag z. B. die Schichtleitung."],
                           "Ist am 9. Dezember jemand da?")
        self.assertIn("8. Dezember", reply)
        self.assertIn("z. B.", reply)
        self.assertIn("delivered", pigeon.inbox(self.db))

    def test_english_abbreviations_in_model_reply(self):
        self.send()
        answer = self.model(["Ask Dr. Smith.", "Try e.g. a second rota."], "Can Dr. Jones cover?")
        self.assertIn("Dr. Smith", answer)
        self.assertIn("e.g.", answer)

    def test_tired_letter_accepts_abbreviations(self):
        self.send_four()
        result = self.model(["Sprich mit Dr. Weiß.", "Frag z. B. nach dem 8. Dezember."],
                            "Was sagt Dr. Weiß?", "2026-12-11T08:00")
        self.assertTrue(result.endswith("Was sagt Dr. Weiß?"))

    def test_multiple_closing_questions_are_rejected(self):
        self.send()
        with self.assertRaisesRegex(ValueError, "incomplete"):
            self.model(["First idea."], "What now? Who else?")
        self.assertIn("queued", pigeon.inbox(self.db, 1))

    def test_german_recall_uses_existing_storage_format(self):
        with patch.object(pigeon, "LANGUAGE", "de"):
            self.assertIn("07.12.2026", self.send())
            self.assertIn("unterwegs", pigeon.inbox(self.db))
            self.assertIn("gelöst", self.recall(1, "gelöst"))
            self.assertIn("gelöst", pigeon.monthly(self.db, "2026-12"))
            self.send("2026-12-08T11:00")
            self.recall(2, "beiseitegelegt", "2026-12-08T11:05")
        self.assertIn("solved", pigeon.inbox(self.db, 1))
        self.assertIn("set-aside", pigeon.inbox(self.db, 2))

    def test_rotating_questions_survive_reopening(self):
        with patch.object(pigeon, "LANGUAGE", "de"):
            self.send()
            first = self.open()
            self.assertIn("05.12.2026", first)
            self.send("2026-12-07T09:00")
            with contextlib.closing(pigeon.open_box()) as reopened:
                second = pigeon.deliver(reopened, self_addressed=True, now=datetime.fromisoformat("2026-12-08T08:00"))
            self.assertNotEqual(first.splitlines()[-1], second.splitlines()[-1])
            self.assertIn(first.splitlines()[-1], pigeon.inbox(self.db, 1))

    @patch.object(pigeon, "LANGUAGE", "en")
    @patch.object(sys, "argv", ["Brieftaube.py", "--lang", "de", "inbox"])
    @patch.object(pigeon, "default_language", side_effect=AssertionError("unexpected detection"))
    def test_language_override_in_cli(self, detect):
        with patch.object(os, "umask", return_value=0), contextlib.redirect_stdout(io.StringIO()) as output:
            pigeon.main()
        detect.assert_not_called()
        self.assertIn("Postfach ist leer", output.getvalue())

    def test_message_locale_precedence(self):
        for env, expected in [
            ({"LC_MESSAGES": "de_AT.UTF-8", "LC_CTYPE": "en_US.UTF-8", "LANG": "en"}, "de"),
            ({"LC_MESSAGES": "en_GB", "LC_CTYPE": "de", "LANG": "de_DE"}, "en"),
            ({"LC_ALL": "C.UTF-8", "LC_MESSAGES": "de_DE"}, "en"),
            ({"LC_ALL": "de-CH", "LC_MESSAGES": "en"}, "de"),
            ({"LC_ALL": "", "LC_MESSAGES": "", "LANG": "de_DE@euro"}, "de"),
        ]:
            with self.subTest(env=env), patch.dict(os.environ, env, clear=True):
                self.assertEqual(pigeon.default_language(), expected)

    @patch.dict(os.environ, {"LC_CTYPE": "UTF-8"}, clear=True)
    @patch.object(sys, "platform", "darwin")
    @patch.object(pigeon.subprocess, "run")
    def test_mac_with_only_an_encoding_uses_preferred_languages_in_order(self, run):
        for prefs, expected in [('("de-DE", "en-US")', "de"), ('(en, de)', "en"),
                                ('(\n "fr-FR",\n "de-CH"\n)', "de")]:
            run.return_value = SimpleNamespace(returncode=0, stdout=prefs)
            with self.subTest(prefs=prefs):
                self.assertEqual(pigeon.default_language(), expected)
                self.assertEqual(run.call_args.args[0], ["/usr/bin/defaults", "read", "-g", "AppleLanguages"])

    @patch.dict(os.environ, {"LC_CTYPE": "UTF-8"}, clear=True)
    @patch.object(sys, "platform", "darwin")
    def test_mac_unavailable_preferences_and_invalid_locale(self):
        with patch.object(pigeon.subprocess, "run", side_effect=OSError), \
                patch.object(pigeon.locale, "getlocale", side_effect=ValueError):
            self.assertEqual(pigeon.default_language(), "en")

    @patch.dict(os.environ, {}, clear=True)
    @patch.object(sys, "platform", "win32")
    def test_native_locale_fallback(self):
        with patch.object(pigeon.locale, "getlocale", return_value=("German_Germany", "1252")):
            self.assertEqual(pigeon.default_language(), "de")
