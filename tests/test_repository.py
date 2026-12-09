# SPDX-FileCopyrightText: 2026 Matthias Muhlert
# SPDX-License-Identifier: MIT
import json
import sys
import tempfile
import unittest
from pathlib import Path

from support import EXAMPLE, SCRIPTS, command, sample


class RepositoryReview(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.repo = Path(temporary.name)
        self.git("init", "-q")
        self.git("config", "user.name", "Fixture")
        self.git("config", "user.email", "fixture@example.invalid")
        self.git("config", "commit.gpgsign", "false")
        self.git("commit", "--allow-empty", "-qm", "Start")
        self.base = self.git("rev-parse", "HEAD")
        self.case = self.repo / ".gegenakte/cases/weekend.json"

    def git(self, *args):
        return command(self.repo, ["git", *args])

    def tool(self, action, target="main", succeeds=True):
        return command(self.repo, [sys.executable, str(SCRIPTS / "gegenakte.py"), action,
                       "--case", "weekend", "--base", self.base, "--target", target], succeeds)

    def save(self):
        self.git("add", ".")
        self.git("commit", "-qm", "Example change")

    def change(self, name="rfcs/weekend.md", text="Service cover\n"):
        path = self.repo / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        self.save()

    def draft(self, target="production"):
        self.change()
        self.tool("new", target)
        return json.loads(self.case.read_text(encoding="utf-8"))

    def store(self, record):
        self.case.write_text(json.dumps(record), encoding="utf-8")
        self.save()

    def filled(self):
        record = self.draft()
        record.update(sample())
        return record

    def test_empty_production_change(self):
        self.assertIn("Routine", self.tool("check", "production"))

    def test_routine_edit(self):
        self.change("notes.txt")
        self.assertIn("Routine", self.tool("check"))

    def test_production_target(self):
        self.change("notes.txt")
        self.assertEqual(json.loads(self.tool("route", "production"))["level"], "required")

    def test_missing_case(self):
        self.change()
        self.assertIn("weekend.json", self.tool("check", "production", False))

    def test_rfc_is_advisory(self):
        self.change()
        self.assertEqual(json.loads(self.tool("route"))["level"], "advisory")

    def test_review_packet_contains_change(self):
        self.change()
        self.assertIn("Service cover", self.tool("packet"))

    def test_existing_case_survives_second_new(self):
        self.draft()
        before = self.case.read_bytes()
        self.assertIn("retained", self.tool("new", "production", False))
        self.assertEqual(before, self.case.read_bytes())

    def test_worktree_case_cannot_satisfy_gate(self):
        self.draft()
        self.assertIn("weekend.json", self.tool("check", "production", False))

    def test_committed_blank_is_incomplete(self):
        self.draft()
        self.save()
        self.assertIn("incomplete", self.tool("check", "production", False))

    def test_advisory_skip(self):
        record = self.draft("main")
        self.store(dict(record, skip_reason="Tabletop requested by the duty lead."))
        self.assertIn("skipped", self.tool("check"))

    def test_packet_excludes_the_case(self):
        self.store(dict(self.draft("main"), skip_reason="distinct private rationale"))
        self.assertNotIn("private rationale", self.tool("packet"))
        self.assertNotIn(".gegenakte/cases", self.tool("packet"))

    def test_different_target_invalidates_evidence(self):
        self.store(dict(self.draft("main"), skip_reason="Tabletop."))
        self.assertIn("different", self.tool("check", "production", False))

    def test_required_gate_disallows_skip(self):
        self.store(dict(self.draft(), skip_reason="Tabletop."))
        self.assertIn("does not permit", self.tool("check", "production", False))

    def test_completed_case(self):
        self.store(self.filled())
        self.assertIn("Record complete", self.tool("check", "production"))

    def test_self_review(self):
        record = self.filled()
        record["review"]["input"] = "self-review"
        self.store(record)
        self.assertIn("artifact-only", self.tool("check", "production", False))

    def test_self_assessment(self):
        record = self.filled()
        record["witness"]["assessor"] = record["witness"]["respondent"].upper()
        self.store(record)
        self.assertIn("second person", self.tool("check", "production", False))

    def test_retry_is_pending(self):
        record = self.filled()
        record["witness"]["judgment"] = "retry"
        self.store(record)
        self.assertIn("successful", self.tool("check", "production", False))

    def test_none_found_can_pass(self):
        record = self.filled()
        record["disposition"].update(kind="none-found", basis="Assessor examined the documented boundary.")
        self.store(record)
        self.assertIn("Record complete", self.tool("check", "production"))

    def test_negative_switching_cost(self):
        record = self.filled()
        record["shadow"]["hours"] = -1
        self.store(record)
        self.assertIn("nonnegative", self.tool("check", "production", False))

    def test_edited_artifact_invalidates_review(self):
        self.store(self.filled())
        self.change(text="Revised service cover\n")
        self.assertIn("different", self.tool("check", "production", False))

    def test_sensitive_path_takes_priority(self):
        self.change()
        self.change("auth/duty")
        self.assertEqual(json.loads(self.tool("route"))["level"], "required")

    def test_rename_out_of_sensitive_path(self):
        self.change("auth/duty")
        self.base = self.git("rev-parse", "HEAD")
        self.git("mv", "auth/duty", "ordinary name")
        self.save()
        self.assertEqual(json.loads(self.tool("route"))["level"], "required")

    def test_below_diff_threshold(self):
        self.change("many.txt", "line\n" * 199)
        self.assertEqual(json.loads(self.tool("route"))["level"], "routine")

    def test_at_diff_threshold(self):
        self.change("many.txt", "line\n" * 200)
        self.assertEqual(json.loads(self.tool("route"))["level"], "advisory")

    def adopt_rules(self, **fields):
        self.change(".gegenakte/rules.json", json.dumps(fields))
        self.base = self.git("rev-parse", "HEAD")

    def test_equivalent_production_refs(self):
        self.change("service.txt")
        routes = [json.loads(self.tool("route", target)) for target in
                  ("production", "origin/production", "upstream/production",
                   "refs/heads/production", "refs/remotes/team/production")]
        self.assertTrue(all(route == routes[0] for route in routes))
        self.assertEqual(routes[0]["level"], "required")
        self.assertEqual(json.loads(self.tool("route", "feature/production"))["level"], "routine")

    def test_main_can_be_a_release_branch(self):
        self.adopt_rules(production_branches=["main", "production", "release/eu"])
        self.change("service.txt")
        for target in ("main", "origin/main", "refs/heads/release/eu"):
            self.assertEqual(json.loads(self.tool("route", target))["level"], "required")
        self.assertIn("Routine", self.tool("check", "develop"))

    def test_upstream_main_uses_same_policy_and_fingerprint(self):
        self.adopt_rules(production_branches=["main"])
        self.change("service.txt")
        expected = json.loads(self.tool("route", "main"))
        self.assertEqual(expected["level"], "required")
        for target in ("upstream/main", "origin/main", "refs/remotes/upstream/main"):
            with self.subTest(target=target):
                self.assertEqual(json.loads(self.tool("route", target)), expected)
        self.assertIn("weekend.json", self.tool("check", "upstream/main", succeeds=False))
        self.assertIn("Routine", self.tool("check", "refs/heads/upstream/main"))
        self.assertIn("Routine", self.tool("check", "feature/main"))

    def test_upstream_rule_preserves_nested_branch_names(self):
        self.adopt_rules(production_branches=["upstream/release/eu"])
        self.change("service.txt")
        for target in ("upstream/release/eu", "release/eu", "refs/remotes/team/release/eu"):
            with self.subTest(target=target):
                route = json.loads(self.tool("route", target))
                self.assertEqual(route["level"], "required")
                self.assertEqual(route["target"], "release/eu")
        self.assertIn("Routine", self.tool("check", "eu"))

    def test_default_sensitive_directories(self):
        self.change("lib/payment/checkout.py")
        self.change("monorepo/db/migrate/2026.rb")
        route = json.loads(self.tool("route"))
        self.assertCountEqual(route["reasons"], ["payment", "db/migrate"])
        self.assertEqual(route["level"], "required")

    def test_directory_rules_match_whole_segments(self):
        self.adopt_rules(required_directories=["büro/archive"], advisory_directories=["decisions"])
        self.change("team/büro/archives/items.txt")
        self.assertIn("Routine", self.tool("check"))
        self.change("docs/decisions/site.md")
        self.assertEqual(json.loads(self.tool("route"))["level"], "advisory")
        self.change("team/BÜRO/archive/items.txt")
        self.assertEqual(json.loads(self.tool("route"))["level"], "required")

    def test_lockfiles_only_excluded_from_line_count(self):
        self.change("frontend/package-lock.json", "entry\n" * 300)
        self.change("src/other.txt", "real\n" * 199)
        route = json.loads(self.tool("route"))
        self.assertEqual(route["level"], "routine")
        self.assertEqual(route["lines"], 199)
        self.assertEqual(route["excluded_from_line_count"], ["frontend/package-lock.json"])
        self.assertIn("package-lock.json", self.tool("packet"))
        self.assertEqual(json.loads(self.tool("route", "production"))["level"], "required")
        self.change("frontend/package-lock.json", "changed\n" * 300)
        self.assertNotEqual(json.loads(self.tool("route"))["fingerprint"], route["fingerprint"])

    def test_lockfile_in_sensitive_location(self):
        self.change("payment/yarn.lock", "line\n" * 210)
        route = json.loads(self.tool("route"))
        self.assertEqual(route["level"], "required")
        self.assertEqual(route["lines"], 0)

    def test_threshold_and_file_patterns(self):
        self.adopt_rules(line_threshold=2, line_count_exclusions=["autogen/*.json", "*.tmp"])
        self.change("autogen/snapshot.json", "skip\n" * 30)
        self.change("other/cache.tmp", "skip\n" * 30)
        self.change("file.json", "one\n")
        self.assertIn("Routine", self.tool("check"))
        self.change("file.json", "one\ntwo\n")
        self.assertEqual(json.loads(self.tool("route"))["level"], "advisory")

    def test_head_cannot_relax_its_own_policy(self):
        self.adopt_rules(production_branches=["main"], required_directories=["finance"])
        self.change(".gegenakte/rules.json", '{"production_branches":[],"required_directories":[]}')
        self.change("finance/settlement.txt")
        route = json.loads(self.tool("route"))
        self.assertCountEqual(route["reasons"], ["target main", "finance", "review rules changed"])

    def test_policy_change_alone_requires_review(self):
        self.change(".gegenakte/rules.json", '{"line_threshold": 210}')
        self.assertEqual(json.loads(self.tool("route"))["level"], "required")

    def test_uncommitted_policy_ignored(self):
        self.change("service.txt")
        policy = self.repo / ".gegenakte/rules.json"
        policy.parent.mkdir()
        policy.write_text('{"production_branches": ["main"]}', encoding="utf-8")
        self.assertIn("Routine", self.tool("check"))

    def test_invalid_rules_report_the_setting(self):
        for body, explanation in [
            ('{"line_threshold":true}', "positive integer"),
            ('{"targte":[]}', "Unknown rule"),
            ('{"required_directories":["../escape"]}', "Invalid entry"),
            ('{"line_threshold":2,"line_threshold":3}', "Duplicate rule"),
            ('{"production_branches":"live"}', "array"),
            ('{"line_threshold":', "Invalid .gegenakte/rules.json"),
        ]:
            with self.subTest(body=body):
                self.change(".gegenakte/rules.json", body)
                self.assertIn(explanation, self.tool("route", succeeds=False))

    def test_bom_case_and_rules(self):
        self.change(".gegenakte/rules.json", '\ufeff{"production_branches":["production"]}')
        self.base = self.git("rev-parse", "HEAD")
        self.case.write_text(json.dumps(self.filled()), encoding="utf-8-sig")
        self.save()
        self.assertIn("Record complete", self.tool("check", "production"))

    def test_explicit_error_on_unrelated_histories(self):
        self.git("checkout", "--orphan", "other-history")
        self.change("another.txt")
        self.assertIn("No common ancestor", self.tool("route", succeeds=False))

    def test_symlink_policy_in_git_tree_is_rejected(self):
        self.change("other.json", "{}")
        blob = self.git("rev-parse", "HEAD:other.json")
        self.git("update-index", "--add", "--cacheinfo", f"120000,{blob},.gegenakte/rules.json")
        self.git("commit", "-qm", "Simulated link")
        self.assertIn("regular file", self.tool("route", succeeds=False))

    def test_ci_merge_reproduces_review_fingerprint(self):
        self.git("checkout", "-qb", "proposal")
        self.change("données/straße.txt")
        original = json.loads(self.tool("route"))
        self.git("config", "color.ui", "always")
        self.git("checkout", "-qb", "integration", self.base)
        self.git("merge", "--no-ff", "-qm", "Trial merge", "proposal")
        self.assertEqual(original, json.loads(self.tool("route")))

    def test_sample_policy_routes_main_and_billing(self):
        rules = (EXAMPLE.parent / "gegenakte-rules.json").read_text(encoding="utf-8")
        self.change(".gegenakte/rules.json", rules)
        self.base = self.git("rev-parse", "HEAD")
        self.change("generated/fixture.json", "item\n" * 250)
        self.assertEqual(json.loads(self.tool("route"))["level"], "required")
        self.assertEqual(json.loads(self.tool("route", "develop"))["level"], "routine")
        self.change("app/billing/month.py")
        self.assertEqual(json.loads(self.tool("route", "develop"))["level"], "required")

    def test_changed_base_policy_invalidates_prior_review(self):
        self.adopt_rules(production_branches=["production", "main"])
        self.store(self.filled())
        self.git("branch", "reviewed")
        self.git("checkout", "-qb", "newbase", self.base)
        self.change(".gegenakte/rules.json", '{"production_branches":["production","main","other"]}')
        self.base = self.git("rev-parse", "HEAD")
        self.git("checkout", "-q", "reviewed")
        self.assertIn("review rules changed", self.tool("check", "production", False))
