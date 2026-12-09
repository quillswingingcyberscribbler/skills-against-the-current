#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Matthias Muhlert
# SPDX-License-Identifier: MIT
"""Check a counterfile against a committed change. Python 3.9+ and Git."""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
from datetime import date
from fnmatch import fnmatchcase
from pathlib import Path


class CaseError(ValueError):
    pass


def git(*args, cwd=None, missing_message=None):
    proc = subprocess.run(["git", *args], cwd=cwd, capture_output=True)
    if proc.returncode == 1 and missing_message:
        raise CaseError(missing_message)
    if proc.returncode:
        raise CaseError(proc.stderr.decode(errors="replace").strip() or "Git failed")
    return proc.stdout


def commit(repo, ref):
    return git("rev-parse", "--verify", "--end-of-options",
               ref + "^{commit}", cwd=repo).decode().strip()


EXCLUDE = ":(top,exclude,glob).gegenakte/cases/*.json"
POLICY = ".gegenakte/rules.json"
DEFAULTS = {
    "production_branches": ["production"],
    "required_directories": ["auth", "authentication", "payment", "payments", "migrations", "db/migrate"],
    "advisory_directories": ["adr", "adrs", "rfc", "rfcs", "strategy", "strategie"],
    "line_threshold": 200,
    "line_count_exclusions": [
        "package-lock.json", "npm-shrinkwrap.json", "pnpm-lock.yaml", "yarn.lock",
        "bun.lock", "bun.lockb", "Cargo.lock", "Gemfile.lock", "composer.lock",
        "Pipfile.lock", "poetry.lock", "uv.lock", "pdm.lock", "go.sum",
    ],
}


def branch_name(ref):
    if ref.startswith("refs/heads/"):
        name = ref.removeprefix("refs/heads/")
    elif ref.startswith("refs/remotes/"):
        name = ref.removeprefix("refs/remotes/").partition("/")[2]
    elif ref.startswith(("origin/", "upstream/")):
        name = ref.partition("/")[2]
    else:
        name = ref
    if not name or name.strip() != name or name.startswith("refs/"):
        raise CaseError("Supply the destination branch, for example main or origin/production")
    return name


def committed_file(repo, revision, path, optional=False):
    entry = git("ls-tree", "-z", revision, "--", path, cwd=repo)
    if not entry and optional:
        return None
    if not entry.startswith((b"100644 blob ", b"100755 blob ")):
        raise CaseError(f"{path} must be a committed regular file at {revision[:12]}")
    return git("cat-file", "blob", revision + ":" + path, cwd=repo)


def unique_rules(pairs):
    values = {}
    for key, value in pairs:
        if key in values:
            raise CaseError(f"Duplicate rule {key} in {POLICY}")
        values[key] = value
    return values


def read_rules(repo, revision):
    data = committed_file(repo, revision, POLICY, optional=True)
    if data is None:
        return DEFAULTS
    try:
        custom = json.loads(data.decode("utf-8-sig"), object_pairs_hook=unique_rules)
    except (UnicodeError, json.JSONDecodeError) as error:
        raise CaseError(f"Invalid {POLICY} at {revision[:12]}: {error}") from None
    if not isinstance(custom, dict):
        raise CaseError(f"{POLICY} must contain a JSON object")
    for key, value in custom.items():
        if key not in DEFAULTS:
            raise CaseError(f"Unknown rule {key} in {POLICY}")
        if key == "line_threshold":
            if type(value) is not int or value < 1:
                raise CaseError("line_threshold must be a positive integer")
            continue
        if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
            raise CaseError(f"{key} must be an array of strings")
        for item in value:
            if (not item or item != item.strip() or "\\" in item or "\0" in item
                    or any(part in {"", ".", ".."} for part in item.split("/"))):
                raise CaseError(f"Invalid entry in {key}: {item!r}")
            if key != "line_count_exclusions" and any(char in item for char in "*?[]"):
                raise CaseError(f"{key} accepts only literal names")
        if key == "production_branches":
            custom[key] = [branch_name(item) for item in value]
    return {**DEFAULTS, **custom}


def directory_matches(paths, rules):
    parents = {"/" + path.rpartition("/")[0].casefold() + "/" for path in paths}
    return sorted({rule for rule in rules if any("/" + rule.casefold() + "/" in p for p in parents)})


def excluded_from_count(path, patterns):
    name = path.rsplit("/", 1)[-1]
    return any(fnmatchcase(path if "/" in pattern else name, pattern) for pattern in patterns)


def changes(repo, options):
    head = commit(repo, options.head)
    base = commit(repo, options.base)
    fork = git(
        "merge-base", base, head, cwd=repo,
        missing_message=(f"No common ancestor for {options.base!r} and {options.head!r}. "
                         "Check the selected revisions and fetch missing history in shallow clones."),
    ).decode().strip()
    # A proposal cannot select the rules used to review itself.
    rules = read_rules(repo, base)

    def diff(*flags):
        return git("diff", "--no-color", "--no-ext-diff", "--no-textconv", "--no-renames",
                   *flags, fork, head, "--", ".", EXCLUDE, cwd=repo)

    raw = diff("--raw", "-z", "--no-abbrev")
    paths, ignored = [], []
    lines = 0
    for entry in diff("--numstat", "-z").split(b"\0"):
        if not entry:
            continue
        added, removed, name = entry.split(b"\t", 2)
        path = name.decode("utf-8", "surrogateescape")
        paths.append(path)
        if excluded_from_count(path, rules["line_count_exclusions"]):
            ignored.append(path)
        elif added.isdigit() and removed.isdigit():
            lines += int(added) + int(removed)

    target = branch_name(options.target)
    hard = directory_matches(paths, rules["required_directories"])
    advisory = directory_matches(paths, rules["advisory_directories"])
    if POLICY in paths:
        read_rules(repo, head)  # Reject a malformed proposal before it can become policy.
        hard.append("review rules changed")
    if paths and target in rules["production_branches"]:
        hard.append("target " + target)
    if lines >= rules["line_threshold"]:
        advisory.append(f"{rules['line_threshold']} or more changed text lines")
    level = "required" if hard else ("advisory" if advisory else "routine")
    digest = hashlib.sha256(target.encode() + b"\0" + raw)
    # Keep existing case fingerprints valid when the built-in policy applies.
    if rules != DEFAULTS:
        digest.update(b"\0rules\0" + json.dumps(rules, sort_keys=True).encode())
    route = dict(level=level, reasons=hard + advisory, paths=paths, lines=lines,
                 excluded_from_line_count=ignored, fingerprint=digest.hexdigest(), target=target)
    return route, head, diff


def template(route):
    return {
        "version": 1, "fingerprint": route["fingerprint"],
        "artifact": "", "review": {"reviewer": "", "input": "", "anchor": "",
                    "failure_or_boundary": "", "would_change_if": ""},
        "disposition": {"kind": "", "owner": "", "basis": ""},
        "witness": {"changed_condition": "", "question": "", "respondent": "",
                    "answer": "", "assessor": "", "judgment": "", "basis": ""},
        "shadow": None, "skip_reason": ""
    }


def section(record, key):
    obj = record.get(key)
    return obj if isinstance(obj, dict) else {}


def required(obj, names, label):
    missing = [k for k in names if not isinstance(obj.get(k), str) or not obj[k].strip()]
    if missing:
        raise CaseError(label + " incomplete: " + ", ".join(missing))


def check_record(record, route):
    if not isinstance(record, dict) or type(record.get("version")) is not int or record["version"] != 1:
        raise CaseError("Unsupported case format")
    if record.get("fingerprint") != route["fingerprint"]:
        raise CaseError("Case belongs to a different change or target, or the review rules changed. Review this revision.")
    skip = record.get("skip_reason")
    if skip:
        if route["level"] != "advisory":
            raise CaseError("This route does not permit an advisory skip")
        required(record, ["skip_reason"], "skip")
        if len(skip.strip().splitlines()) != 1:
            raise CaseError("Use one line for the advisory skip reason")
        return "Advisory skipped with recorded reason"
    required(record, ["artifact"], "case")
    review = section(record, "review")
    required(review, ["reviewer", "input", "anchor", "failure_or_boundary", "would_change_if"], "review")
    if review["input"] != "artifact-only":
        raise CaseError("Review still needs an artifact-only reader")
    disposition = section(record, "disposition")
    required(disposition, ["kind", "owner", "basis"], "disposition")
    if disposition["kind"] not in {"accepted-residual", "resolved", "none-found"}:
        raise CaseError("Set a reviewed disposition before handover")
    witness = section(record, "witness")
    required(witness, ["changed_condition", "question", "respondent", "answer", "assessor",
                       "judgment", "basis"], "witness")
    if witness["judgment"] != "pass":
        raise CaseError("Varied handover still needs a successful human assessment")
    if witness["respondent"].strip().casefold() == witness["assessor"].strip().casefold():
        raise CaseError("A second person must assess the handover")
    if record.get("shadow") is not None:
        shadow = section(record, "shadow")
        required(shadow, ["alternative", "condition", "source", "owner", "expires",
                          "estimate_basis", "cadence"], "shadow")
        date.fromisoformat(shadow["expires"])
        cost = shadow.get("hours")
        if type(cost) not in (int, float) or not 0 <= cost < float("inf"):
            raise CaseError("Shadow hours must be a finite nonnegative estimate")
    return "Record complete. Authenticate people and assess evidence in the review system."


def relative_case(identifier):
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,63}", identifier):
        raise CaseError("Use a short lowercase case name with letters, digits or hyphens")
    return ".gegenakte/cases/" + identifier + ".json"


def run():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["route", "packet", "new", "check"])
    parser.add_argument("--base", required=True, help="base branch or commit, with history")
    parser.add_argument("--head", default="HEAD", help="committed review head")
    parser.add_argument("--target", required=True, help="actual destination branch")
    parser.add_argument("--case", help="stable case name, e.g. weekend-cover")
    args = parser.parse_args()
    repo = Path(os.fsdecode(git("rev-parse", "--show-toplevel").rstrip(b"\n")))
    route, head, diff = changes(repo, args)
    if args.action == "route":
        print(json.dumps(route, ensure_ascii=True, indent=2))
        return
    if args.action == "packet":
        sys.stdout.buffer.write(diff("--patch", "--full-index"))
        return
    if args.action == "check" and route["level"] == "routine":
        print("Routine change. No handover gate.")
        return
    if not args.case:
        raise CaseError("Supply --case NAME for this change")
    relative = relative_case(args.case)
    if args.action == "new":
        dest = repo / relative
        if dest.parent.resolve() != dest.parent or dest.is_symlink():
            raise CaseError("Case storage must be a regular directory inside this checkout")
        dest.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(mode="w", dir=dest.parent, delete=False,
                                         encoding="utf-8") as staged:
            temporary = Path(staged.name)
            try:
                json.dump(template(route), staged, indent=2)
                staged.write("\n")
                staged.flush()
                os.fsync(staged.fileno())
            except BaseException:
                staged.close()
                temporary.unlink(missing_ok=True)
                raise
        try:
            os.link(temporary, dest)
        except FileExistsError:
            raise CaseError("Existing case retained. Use a new revision suffix and link the prior case.") from None
        finally:
            temporary.unlink(missing_ok=True)
        print("Created " + relative)
        return
    record = json.loads(committed_file(repo, head, relative))
    print(check_record(record, route))


if __name__ == "__main__":
    try:
        run()
    except (OSError, ValueError, UnicodeError) as error:
        print("Gegenakte: " + str(error), file=sys.stderr)
        sys.exit(1)
