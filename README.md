# Skills Against the Current

*Skills gegen den Strom* · A project by Matthias Muhlert

A service desk can answer every call within two minutes and still leave someone waiting for help. The dashboard records pickup. The person taking over needs to know whether a ticket reached dispatch and what to do if it disappeared. Can they work that out when the person who wrote the plan is gone?

This project gives an AI assistant three practical ways to leave an important part of the work with its owner. A colleague answers a changed handover question. A writer discovers what an independent reader actually understood. A letter can be recalled when writing it has already solved the problem.

| Tool | Try it when… | What you get |
| --- | --- | --- |
| [Gegenakte](.agents/skills/gegenakte/SKILL.md) | Someone else will operate or defend a team decision. | An independent objection, a human disposition, an unrehearsed handover, and a record tied to the reviewed change. A small monitor can tell you when to reconsider a rejected option. |
| [Gegen den Strom](.agents/skills/gegen-den-strom/SKILL.md) | You want to retain your voice, test your understanding or reconsider a choice. | Five exercises for writing, learning and decision-making. Each leaves one specific move to you. |
| [Brieftaube](apps/Brieftaube.py) | A question deserves one night and may resolve itself in the writing. | A local letterbox with a 150-word limit, morning opening and two ways to recall a letter. |

## Run the two-minute handover

Run the demo from the project root with Python 3.9 or later and Git. The commands below use `python3` on macOS and Linux. On Windows, use `py -3` or `python` if it points to Python 3. The demo uses temporary directories and needs no API key, model or package installation.

```sh
python3 examples/saturday-cover/demo.py
```

The demo presents the RFC and the question for the incoming duty manager. In a terminal it waits for Enter so the participant has time to answer aloud. Aim for 60 seconds. The demo neither saves nor grades an answer. Add `--reveal` to see the example and scoring rationale after the pause. Use `--no-pause` for unattended runs. Redirected input also bypasses the pause.

Three observations matter during the exercise.

1. An empty review blocks the simulated production handover. A completed fictional record lets it pass.
2. A sales email leaves the rejected service option quiet. A signed schedule meeting the original condition rings the bell once. Rechecking it produces no duplicate alert.
3. Editing the RFC makes the previous sign-off stale. The people in the example signed off on a different change.

The source material is available separately, so a facilitator can give a participant just the [RFC](examples/saturday-cover/rfc.md) and keep the [illustrative response](examples/saturday-cover/review.json) for the debrief.

## Try the conversational skills

Open this repository in Codex. Both complete skill folders live in `.agents/skills/`, the location Codex scans in a repository. To use one in another project, copy its entire folder into that project’s `.agents/skills/`, including its references and scripts. [Codex skill documentation](https://developers.openai.com/codex/skills/)

**For a handover**

> Use $gegenakte with the attached RFC. I’m the incoming operator. Ask me one handover question that changes a condition. Let me answer before showing the assessment.

The independent reviewer sees only the artifact. The accountable person records what they accept or resolve, and a second person assesses the handover. When a host cannot isolate a reader, the skill prepares a handoff for a separate reviewer. A repository check verifies the record’s structure and revision. Identity and the quality of someone’s answer belong to the team’s review process. [Repository commands and data fields](.agents/skills/gegenakte/references/repository.md)

### Adapt the review to a team

The default production branch is `production`. If your team deploys directly from `main`, add a file named `.gegenakte/rules.json` to the destination branch with this content.

```json
{
  "production_branches": ["production", "main"]
}
```

With these rules, `main`, `origin/main` and `upstream/main` produce the same review decision and fingerprint. For other remotes, use the full name, for example `refs/remotes/team/main`. Use `refs/heads/upstream/main` if the branch itself is literally named `upstream/main`.

The checker reads rules from the committed `--base` revision. A rule change itself requires review. It takes effect once it is in the base. Missing fields use built-in defaults. An explicit array replaces that field’s entire list.

The built-in rules cover `payment`, `payments`, and Rails’ `db/migrate` alongside other sensitive directories. Common dependency lockfiles stay in the patch and fingerprint. Only the line-count threshold ignores them. The route output names every file left out of that count. [Complete example](examples/gegenakte-rules.json) · [Rule semantics](.agents/skills/gegenakte/references/repository.md#configure-the-rules)

### For personal work

| Exercise | Example prompt after selecting `$gegen-den-strom` |
| --- | --- |
| eigene-stimme · my own voice | “Read my draft blind. I’ve written my intended takeaway on paper. Tell me where you first lost the thread.” |
| erst-raten · guess first | “Help me understand why our combined complaint rate fell while both stores got worse. My guess is that the dashboard is broken.” |
| nacht-drueber · sleep on it | “Prepare tomorrow’s question about our vendor decision. Leave yesterday’s preference out of the morning note.” |
| schattenplan · keep an alternative alive | “We chose the shared desk. Keep the dedicated desk open as an option if holiday cover is guaranteed below €600 a month.” |
| der-fremde · the stranger | “Give these five sentences to a fresh reader. What failure would a new maintainer predict?” |

## Open your private letterbox

```sh
python3 apps/Brieftaube.py
```

Choose German with `python3 apps/Brieftaube.py --lang de` or English with `--lang en`. Without an override, Brieftaube checks `LC_ALL`, `LC_MESSAGES` and `LANG` in that order. If the terminal supplies only an encoding such as `LC_CTYPE=UTF-8`, macOS users get the first supported language in their system preferences. The fallback is Python’s locale, then English.

The two interfaces share one local mailbox. A self-addressed letter recalls the question, attempt and hunch, then rotates through five closing questions. Reopening an old letter preserves its wording.

Choose **p** to post one question, what you tried and your hunch. Choose **r** if the question resolves or you consciously set it aside. Letters can be opened from 08:00 local time on the next delivery day. Saturday letters wait until Monday. Choose **o** to open a due letter. An empty model path gives you a self-addressed reading.

For generated replies, Brieftaube can load an existing local GGUF chat model through the optional `llama-cpp-python` package. The model gets up to five entries and one closing question. From the fourth letter sent in a week, the limit drops to two entries. Brieftaube asks for one sentence per entry and counts entries so abbreviations like “2 Mio. Euro” can pass.

The core project and tests need only the standard library. The test suite exercises the model response format with a stand-in. Output quality depends on the local model. The unencrypted letters database stays in `~/.brieftaube/letters.sqlite3`. No remote mail or model service is involved.

## Run the checks

```sh
python3 -m unittest discover -s tests -v
```

The tests cover repository rules and evidence, handover pauses, shadow-bell transitions and the bilingual letterbox. GitHub Actions is configured to run the same suite and demo on Linux and Windows. Adopting Gegenakte as a required merge check is a separate team decision.

## Read the design

- [Original German concept](docs/konzept.de.md) — the argument, the individual ideas and the adoption problem.
- [English design assessment and eight-week pilot](docs/design-and-pilot.md) — what was implemented, the reasoning behind the choices, and how to measure whether people retain the ability to act.

## License and attribution

Copyright © 2026 Matthias Muhlert.

| Material | License |
| --- | --- |
| Python tools and tests, executable examples, configuration including the sample rules, workflows, and code snippets in the guides | [MIT](LICENSES/MIT.txt) |
| README, design documents, skill instructions, references, both original icons and the fictional handover materials, including the example review in JSON | [CC BY 4.0](LICENSES/CC-BY-4.0.txt) |

When reusing the written material, you can credit “Skills Against the Current, by Matthias Muhlert,” link to the source and license, and identify any changes. When copying a standalone script, include its MIT copyright and permission notice. [File coverage](LICENSE) · [CC BY 4.0 license page](https://creativecommons.org/licenses/by/4.0/)
