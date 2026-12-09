# Repository operation

Use the bundled scripts/gegenakte.py with Python 3.9+ and Git. It works from any directory inside the team's checkout. For reproducible results, use the actual destination branch and the committed base and head revisions from the review service. The base must have a common ancestor with head. Changes in the worktree enter the check after commit. The script performs no network calls and installs no hooks. An owner may copy the single script into a pilot repository.

## Four operations

Run these from the team's checkout, substituting the absolute path to the bundled script for TOOL and their base revision and target for BASE and TARGET.

    python3 TOOL route --base BASE --target TARGET
    python3 TOOL packet --base BASE --target TARGET
    python3 TOOL new --base BASE --target TARGET --case weekend-cover
    python3 TOOL check --base BASE --target TARGET --case weekend-cover

1. Read the route. Required takes precedence over advisory. Routine changes proceed without a case. Both sides of a move count. JSON records directly under `.gegenakte/cases/` are excluded from the patch and fingerprint. Reserve this directory for case files only. Binary changes count by path, with no text-line estimate.
2. Send the clean packet to an independent reviewer. Text changes appear as a patch. If a binary or a thin hunk hides the decision, add the underlying artifact as input to the same independent reader and record the additional revision. Do not send the case. Give one scenario back to the human before suggesting an answer.
3. Open a named file. Enter the artifact ID and the actual review. Use input value artifact-only for a genuinely isolated read. An owner chooses accepted-residual, resolved or none-found and supplies their basis. A handover assessor records judgment pass or retry. Store who answered, their own answer, the variant and why it passed. For a shadow, use an object with alternative, condition, source, owner, hours (numeric), estimate_basis, expires (YYYY-MM-DD) and cadence. Add notes and history fields when needed. For a permitted skip record a one-line skip_reason. No counterfile is needed for routine changes.
4. Commit the case on the review branch. Run check against the same base, head (default HEAD) and target. It reads the case from the committed head. A different change fingerprint reopens review. The routing, input and result come from the same pair of committed revisions. An existing file is never overwritten by new. On revised content, open a successor such as weekend-cover-v2, add a predecessor pointer, carry forward still-live shadow terms and review again.
5. To enforce a protected-branch gate, the project owner must configure a required check using the protected copy of the checker, trusted event base/head/target, and authenticated sign-off in the review platform. This pilot checks structured evidence; typed names do not verify identity and the script cannot judge answer quality or enforce blind context. Use an established approval control for those. In advisory deployments the owner can run the commands manually. Nothing monitors a branch merely because the skill is installed.

## Configure the rules

Add `.gegenakte/rules.json` to the destination branch to override individual defaults. A file containing only `{"production_branches": ["production", "main"]}` also protects changes aimed at main. Use a UTF-8 JSON object with or without a byte order mark. Each supplied array replaces the corresponding list. Empty arrays disable that list. Unspecified fields retain their defaults.

| Field | Default and interpretation |
| --- | --- |
| `production_branches` | `["production"]`. Match branch names exactly, including case. Apply the same normalization to rule entries and the supplied target as described below. |
| `required_directories` | `auth`, `authentication`, `payment`, `payments`, `migrations`, `db/migrate`. Match one or more complete consecutive directory segments at any depth, ignoring case. |
| `advisory_directories` | `adr`, `adrs`, `rfc`, `rfcs`, `strategy`, `strategie`. Same directory matching as above. |
| `line_threshold` | 200 added plus deleted text lines. Use a positive integer. The threshold is inclusive. |
| `line_count_exclusions` | Built-in names are listed below. A pattern without a slash matches a basename at any depth. A pattern with a slash matches the full repository-relative path. Matching follows case-sensitive Python fnmatch rules, where `*` can span slashes. |

Branch names are independent of the remotes configured in a particular checkout. The checker removes one leading `origin/` or `upstream/` from a short name. For any other remote, use its full ref. For example, `upstream/release/eu` and `refs/remotes/team/release/eu` both resolve to `release/eu`. Other short names such as `feature/production` keep their first segment. An explicit `refs/heads/` always denotes a literal branch name, so `refs/heads/upstream/main` means the branch named `upstream/main`.

The default count excludes `package-lock.json`, `npm-shrinkwrap.json`, `pnpm-lock.yaml`, `yarn.lock`, `bun.lock`, `bun.lockb`, `Cargo.lock`, `Gemfile.lock`, `composer.lock`, `Pipfile.lock`, `poetry.lock`, `uv.lock`, `pdm.lock` and `go.sum`. See `excluded_from_line_count` in the route output. All these files remain in the artifact packet and revision fingerprint. Their path and target rules still apply.

Use the actual destination commit as `--base`. The checker reads its committed policy even when the working tree or review head proposes different terms. Every edit, addition or deletion of the rules file itself requires review. Invalid settings, duplicate keys and links in place of regular policy files cause an error. The fingerprint includes the effective custom policy. Review a new revision if the rules supporting a previous case change.

Keep the review platform's checker and event inputs under independent control. If Git cannot find a common ancestor, verify the refs and fetch sufficient history for both revisions. Use the same base, head and destination for every operation in a review.

## Minimal shadow example

    {"alternative":"dedicated Saturday desk","condition":"partner signs guaranteed holiday cover below the approved ceiling","source":"signed service schedule","owner":"service lead","hours":12,"estimate_basis":"one shift to transfer the rota and half a shift to run induction","expires":"2027-06-08","cadence":"monthly"}

Treat dates and estimates here as examples only. Keep the condition and its evidence reference available to the next decision owner.

## Operating the bell

Use scripts/shadow.py with a completed case's shadow object and a persistent local SQLite ledger explicitly selected by the owner. Reuse the same ledger and stable condition ID across sessions and revised cases. Keep it outside the reviewed change set. Use one designated operator or runner. A status query reports the last observation and its date. To record a check, the observer compares the current evidence to the complete condition and supplies a verifiable reference. Record unknown for an unavailable or ambiguous source. For example, substitute the current local date and an actual reference in these commands.

    python3 SHADOW case.json --id saturday-cover --ledger /path/to/shadow.sqlite
    python3 SHADOW case.json --id saturday-cover --ledger /path/to/shadow.sqlite --observe true --observed-on YYYY-MM-DD --by "Accountable reviewer" --evidence "Signed service schedule, revision 3, section 8"

The monitor remembers delivery across restarts. Unknown never re-arms a bell that has already rung. Only verified false re-arms it. The expiry date is the first inactive day. A change to the alternative, source or condition requires a fresh condition ID. The monitor reports a bell locally, does not contact sources or send messages, and never decides to switch. Reference prior observations in a revised case before opening a new condition.
