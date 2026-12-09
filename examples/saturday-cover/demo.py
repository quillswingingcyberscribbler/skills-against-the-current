# SPDX-FileCopyrightText: 2026 Matthias Muhlert
# SPDX-License-Identifier: MIT
"""Exercise the review and shadow bell with fictional evidence in a disposable repository."""
import argparse
import json
import os
import subprocess
import sys
import tempfile
from datetime import date, timedelta
from pathlib import Path

EXAMPLE = Path(__file__).resolve().parent
SCRIPTS = EXAMPLE.parents[1] / ".agents" / "skills" / "gegenakte" / "scripts"


def pause_for_answer():
    print("Take 60 seconds to answer aloud. Your answer stays with you.")
    try:
        input("Press Enter when you are ready to continue. ")
    except EOFError:
        pass


def demo(repo, reveal, pause=False):
    def run(args, succeeds=True):
        completed = subprocess.run(
            args, cwd=repo, text=True, encoding="utf-8", capture_output=True,
            env={**os.environ, "PYTHONUTF8": "1"},
        )
        if (completed.returncode == 0) != succeeds:
            raise RuntimeError(completed.stdout + completed.stderr)
        return (completed.stdout if succeeds else completed.stderr).strip()

    def git(*args):
        return run(["git", *args])

    def save(message):
        git("add", ".")
        git("commit", "-qm", message)

    git("init", "-q")
    git("config", "user.name", "Fictional pilot")
    git("config", "user.email", "pilot@example.invalid")
    git("config", "commit.gpgsign", "false")
    git("commit", "--allow-empty", "-qm", "Before the change")
    base = git("rev-parse", "HEAD")
    rfc = repo / "rfcs" / "saturday-cover.md"
    rfc.parent.mkdir()
    rfc.write_bytes((EXAMPLE / "rfc.md").read_bytes())
    save("Propose Saturday cover")

    def review(action, succeeds=True):
        return run([sys.executable, str(SCRIPTS / "gegenakte.py"), action,
                    "--base", base, "--target", "production", "--case", "saturday-cover"], succeeds)

    print("The change\n" + rfc.read_text(encoding="utf-8").strip())
    route = json.loads(review("route"))
    print("\nReview required because: " + ", ".join(route["reasons"]))
    review("new")
    case = repo / ".gegenakte" / "cases" / "saturday-cover.json"
    save("Open the review")
    failure = review("check", succeeds=False)
    if "incomplete" not in failure:
        raise RuntimeError(failure)
    print("The committed blank review is blocked.")

    record = json.loads(case.read_text(encoding="utf-8"))
    fixture = json.loads((EXAMPLE / "review.json").read_text(encoding="utf-8"))
    print("\nHandover exercise\n" + fixture["witness"]["changed_condition"])
    print(fixture["witness"]["question"])
    if pause:
        pause_for_answer()
    if reveal:
        print("\nIllustrative answer\n" + fixture["witness"]["answer"])
        print("Assessor's reason: " + fixture["witness"]["basis"])
    # Only the disposable example uses simulated people and a moving expiry.
    record.update(fixture)
    today = date.today()
    record["shadow"]["expires"] = (today + timedelta(days=180)).isoformat()
    case.write_text(json.dumps(record, indent=2), encoding="utf-8")
    save("Record the fictional review and handover")
    print("\nCompleted fixture: " + review("check"))

    with tempfile.TemporaryDirectory() as local:
        def observe(value, evidence):
            return run([sys.executable, str(SCRIPTS / "shadow.py"), str(case),
                        "--id", "saturday-cover", "--ledger", str(Path(local) / "bell.sqlite"),
                        "--observe", value, "--observed-on", str(today),
                        "--evidence", evidence, "--by", "Fictional observer"])
        print(observe("unknown", "Sales email estimates EUR 550"))
        print(observe("true", "Signed schedule covers all holiday Saturdays for EUR 550"))
        print(observe("true", "Same signed terms rechecked"))
    with rfc.open("a", encoding="utf-8") as draft:
        draft.write("\nUrgent calls may wait in the shared queue for up to ten minutes.\n")
    save("Revise the underlying decision")
    stale = review("check", succeeds=False)
    if "different change" not in stale:
        raise RuntimeError(stale)
    print("\nRevised RFC: the earlier sign-off is stale.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reveal", action="store_true", help="also show the fictional answer and scoring reason")
    parser.add_argument("--no-pause", action="store_true", help="run unattended in a terminal")
    options = parser.parse_args()
    with tempfile.TemporaryDirectory() as temporary:
        demo(Path(temporary), options.reveal, sys.stdin.isatty() and not options.no_pause)
