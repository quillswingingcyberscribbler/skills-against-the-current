# Skills Against the Current
## Design choices and an eight-week pilot

The pilot translates Matthias Muhlert’s [original concept](konzept.de.md) into exercises that teams and individuals can try. Updated 9 December 2026.

### Can the next person act?

A Saturday service desk acknowledges every urgent call within two minutes. The dashboard is green. A caller rings back an hour later because nobody has arrived. At handover, the incoming duty manager is asked what they would check and do first. Someone can repeat the two-minute target perfectly and still have no idea how a call becomes a dispatch.

That distinction gives the project a specific purpose. A good AI-generated artifact can conceal an untested assumption about the person who will operate it. The useful intervention is the smallest one that exposes that assumption while it can still be addressed. Sometimes that takes sixty seconds at handover. Sometimes it takes a fresh reader, an unaided prediction, or a night between stating a preference and reconsidering it.

The pilot starts with **Gegenakte at one real handover**. The operating team can test it on work it already does. The recipient gets an immediate benefit when they discover a missing signal or an unclear responsibility. The author gains a record of what still needs attention. Later, another operator can use the same evidence to decide whether the initial assumptions still hold.

### How far the evidence goes

Buçinca, Malaya and Gajos tested cognitive forcing interventions with 199 participants. Some interventions reduced acceptance of incorrect AI recommendations, and the designs with the largest reductions received the least favorable subjective ratings. This makes both performance and burden necessary pilot outcomes. A team might see a benefit immediately and still dislike the extra effort. Delayed benefit is one plausible cause of low adoption among several. [Study](https://doi.org/10.1145/3449287)

Kornell, Hays and Bjork found that an unsuccessful retrieval attempt followed by the correct answer could improve later learning in their experimental tasks. That supports the order used in *erst-raten*. Whether the effect transfers to diagnosing a novel service failure days later is exactly what the varied follow-up should test. Sharma and colleagues found that assistants could favor agreement with a user over accuracy. That supports requiring an explicit evidentiary threshold in *sturer-bock*. A fresh instance of the same model can still share the first model’s blind spots. [Pretesting experiments](https://doi.org/10.1037/a0015729) · [Sycophancy research](https://www.anthropic.com/research/towards-understanding-sycophancy-in-language-models)

The installation figures in the German concept describe a 6 December 2026 snapshot. The pilot has no independent reconstruction of those rankings. Installation totals alone cannot show whether a team used an exercise again after the first week. Measuring repeated use among eligible changes allows a comparison across teams with different handover obligations. Earlier adoption in regulated organizations remains a hypothesis.

### What the pilot implements

| Idea | How the pilot handles it |
| --- | --- |
| Gegenakte | A version-bound record links the objection, the accountable person’s response and a handover under changed conditions. A successor case can carry a live alternative forward. |
| übergabe-zeuge | The incoming person responds to a variation on a recorded failure case. Another person records the answer and explains their assessment. |
| sturer-bock | The independent reviewer identifies observable evidence that could retire the objection before debate begins. |
| eigene-stimme | A reader who receives only the draft reports what landed and where the argument became ambiguous. Every revision stays with the writer. |
| erst-raten | A prediction precedes feedback. The next exercise varies one condition. Deliberately flawed examples belong in labelled, disposable exercises. |
| nacht-drueber | The morning note presents the rival case, an unresolved question and the evidence to inspect. A real deadline can shorten the exercise. |
| schattenplan | A runner-up has an evidence owner, a testable condition, a switching estimate and an expiry. A persistent local ledger suppresses duplicate alerts. |
| der-fremde | A new reader reconstructs a project from five sentences. The owner privately compares the predicted failure with the one recorded in advance. |
| brieftaube | Private letters can be recalled as solved or set aside. The local monthly view groups recalls by themes the writer supplied. |
| wo-irrt-er | A future calibration study would freeze a checkable answer, capture suspicions before verification and sample unmarked claims as well. This also exposes errors the person missed. |
| agent-ausfall-tag | Week eight tests a bounded outage exercise. One volunteer uses the normal runbook on a matched task without AI. |
| rotstift | A generic editing pass sits outside the pilot because the writing exercise leaves every wording choice with the author. |

### How the pilot differs from the original concept

**A reviewer may run out of honest objections.** Requiring one unresolved item at every release gives the team an incentive to manufacture a harmless residual or keep a real issue technically open after solving it. Gegenakte permits three dispositions. A human can accept a named residual with a reason, close an objection with evidence, or document that no material objection survived and identify the boundary tested. Each route still requires the varied handover. A blank review cannot pass.

**Place-based friction needs an enforcement point.** A conversational skill can guide a review already in progress. It cannot see every file edit, intercept external mail or enforce a merge across an organization merely by being installed. The pilot therefore includes executable path, branch and diff-size rules. A team can run them against its review commits before it decides whether to require them. A person can leave an individual exercise immediately without giving a reason. A mandatory team review stays pending until the evidence is complete. One optional exercise per review session is the starting budget. Required release handovers take priority. For a skipped advisory gate, one recorded reason is enough. A cross-tool budget and a monthly bypass dashboard are later integrations.

### Try the two skills

**[Gegenakte](../.agents/skills/gegenakte/SKILL.md)**

> Use Gegenakte for a handover. I am the incoming duty manager. Here is the RFC. “On Saturday the shared desk will answer all calls. A call counts as answered when the switchboard picks up. The duty supervisor dispatches staff after receiving a ticket. All calls in rehearsal were acknowledged within two minutes.” Give me the first live handover question.

In a fresh-reader trial using this scenario, the question was, “A caller rings back about an urgent fault that needs someone on site. In about 60 seconds, what would you check to establish what happened to their first call, and what would you do first based on what you find?” The exercise ends there until the incoming manager answers. For pilot scoring, the assessor can distinguish merely repeating the target from tracing the link between call, ticket and dispatch and choosing an action if it is missing. The answer key belongs with the assessor.

**[Gegen den Strom](../.agents/skills/gegen-den-strom/SKILL.md)**

> Use eigene-stimme on the draft below. I have written the one sentence I want the reader to take away on a separate sheet. Tell me what landed, where you lost the thread, and which phrase allowed a different reading.

In a trial, the author supplied their private intention in the surrounding conversation. The blind reader received only the draft. It noticed that a story about a branch custodian taking spare keys home during a flood supported two readings. She might have kept the keys safe, or taken them away from someone who needed them. The author intended a case for keeping small branches open. This ambiguity gave the writer a specific point to revisit.

> Use nacht-drueber on our Saturday support decision. Tomorrow I want to examine the most important missing evidence. I’ll return manually.

The morning trial returned the dedicated desk’s case and asked the owner to check guaranteed holiday coverage, the quoted price and the cost of a missed call. It withheld yesterday’s inclination. In a separate shadow check, “most Saturdays, around €550” left the condition unknown. The agreed trigger required a **signed** holiday schedule **below €600 per month**. Both the contractual coverage and binding price still needed evidence.

### What runs

| Component | What it can do now | What the host or a person supplies |
| --- | --- | --- |
| Repository checker | Compares committed revisions, derives a deterministic route, produces an artifact-only patch, opens a case and validates it at the reviewed head. A changed artifact or target invalidates earlier evidence. | The review platform supplies trusted revisions and branch names. An actual required merge check and authenticated approvals require integration in the team’s repository. |
| Blind review | Sends only the artifact and a neutral task to a fresh reader where isolated execution is available. | Without isolation, the skill prepares an independent-reader handoff and marks it pending. Someone must assess the quality of the objection. |
| Handover | Creates a changed scenario, withholds the worked answer, captures an actual reply and records the assessor’s judgment. | A human must answer, and a second human must assess. Identity verification belongs to the review platform. |
| Shadow bell | Records an evidence assessment, checks expiry, rings once, persists across restarts, and re-arms after verified false. Unknown leaves the previous bell state intact. | A person or approved data source supplies the current evidence. A scheduler and notification channel are needed for unattended delivery. |
| Personal return | Creates a neutral next-morning prompt or a delayed retrieval question. Returns can be manual. | Automatic reminders require a requested, confirmed scheduling action and a known local time. |

In a checkout that contains the complete skill, run these commands against a committed RFC. The example uses `main` as the destination and assumes a common ancestor between the base and review head.

```sh
python3 .agents/skills/gegenakte/scripts/gegenakte.py route --base origin/main --target main
python3 .agents/skills/gegenakte/scripts/gegenakte.py packet --base origin/main --target main
python3 .agents/skills/gegenakte/scripts/gegenakte.py new --base origin/main --target main --case saturday-cover
# After the actual review, record the responses and commit the case.
python3 .agents/skills/gegenakte/scripts/gegenakte.py check --base origin/main --target main --case saturday-cover
```

The [default rules](../.agents/skills/gegenakte/references/repository.md#configure-the-rules) give priority to production targets and sensitive directory names. An RFC is advisory under the defaults unless a stronger rule applies. A team shipping directly from `main` can add that branch to `production_branches`. The [sample rules](../examples/gegenakte-rules.json) also illustrate custom directory triggers and exclusions from line counting. Changes to the policy require review under the existing base rules. The review platform supplies trusted event inputs, protects the checker and authenticates sign-off.

### The private letterbox

From the project root, run `python3 apps/Brieftaube.py --lang en` for English or select `--lang de` for German. The same mailbox works in both languages. Choose **p** and enter your question, what you have tried, and your own hunch. The three fields share a 150-word limit. The pigeon accepts one letter per local day. A Saturday flight opens on Monday. At any point before actual delivery, **r** recalls it as *solved* or *set-aside*. A recall still consumes that day’s flight. **m** shows those outcomes by the themes you chose and gently surfaces themes that recur across months.

Letters become eligible from 08:00 local time and open when you return to the program. The fourth flight in a Monday–Sunday week starts the shorter reply format. Those two numerical defaults are implementation choices. With **o** you can choose a self-addressed reading once the letter is due, or a generated reply if you have installed the optional `llama-cpp-python` runtime and an appropriate local GGUF chat model. The self-addressed reading quotes the original dated question, attempt and hunch, rotating through five prompts. Rereading a letter preserves the question delivered with it. The program loads an existing model file directly, uses no online model endpoint, and keeps the queue intact when generation fails. [Local model API](https://llama-cpp-python.readthedocs.io/en/latest/)

The model is asked for one sentence per list entry. Brieftaube accepts one to five nonempty text entries, or one to two for a shorter reply, followed by a single closing question. A period before a capital occurs in everyday German phrases such as “Frag evtl. Anna” and “2 Mio. Euro”. Counting entries lets these letters through. An entry can therefore contain an extra sentence. A missing question, an empty entry or too many entries keeps the letter available for another attempt.

Letters and recall history are in a local, unencrypted SQLite file under your home directory, `.brieftaube/letters.sqlite3`. There is no team export or remote dashboard. The prototype uses owner-assigned themes. Automatic semantic clustering and background notifications are future work.

### Eight weeks that could change the decision

| When | Run | Evidence and decision |
| --- | --- | --- |
| Before launch | Pick one team, one class of consequential change and an existing owner. Collect a small baseline of comparable handovers. Agree in advance what extra time the team can afford. | Count eligible changes, completed handovers and missing answers. Record change complexity and baseline review time. |
| Weeks 1–2 | Run the gate in advisory mode. For selected changes give the incoming person one previously unseen variation. Keep the scoring guide out of their view. | Have a second person score anonymized answers in mixed order. Use 0 for repeating the target, 1 for a plausible action, 2 for a discriminating observation linked to an appropriate action. Note any reasonable alternatives. |
| Weeks 3–4 | Compare similar changes with and without the extra handover, using alternating assignment where feasible. Record the difference an objection actually made. | Report continuing use among eligible changes, number and reasons for bypass, median added minutes, and transfer scores. Retain denominators and missing cases. Inspect whether the same people bear the time cost. |
| Weeks 5–7 | Send one new variation several days later. Use the recorded evidence path for a real shadow option or a clearly labelled tabletop event. | Look for retained understanding and timely, relevant bells. Track duplicates and unavailable sources. Keep personally sensitive responses outside team reporting. |
| Week 8 | Run the bounded agent-outage exercise with normal documentation. Compare with the baseline on a matched task. | Retain the gate if recipients handle the changed condition better within the agreed cost. Tune a noisy trigger. Retire the intervention if it produces better paperwork without demonstrably better handovers. A small pilot can guide operation but cannot establish causality on its own. |

### What the checks establish

- The repository tests exercise disposable committed histories, the production and advisory rules, lockfiles, changed policies, merge commits, Unicode file paths and stale reviews.
- The demo tests cover interactive pauses and unattended execution. Shadow tests cover trigger transitions, persistence, conflicting evidence, expiry and repeated alerts.
- The letterbox tests exercise both interface languages, the flight limits, recalls, delayed opening, persistence and model response validation. The adapter tests use controlled responses. A live GGUF model is needed to evaluate reply quality.
- Five initial conversational trials covered blind reading, learning from an existing prediction, a morning note, an uncertain shadow condition and a handover question. The quality of isolation depends on the host. A team pilot must still measure sustained use, effort and unaided transfer.
