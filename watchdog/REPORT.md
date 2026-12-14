# Watchdog — interim report (2026-12-06; external check added 2026-12-14)

Project #2 of Homo Sui Iuris. Leo and Claude. Everything below can be checked
against the traces on the branch `watchdog/bench-traces` (commit `84f5029` for
§1–§6, commit `ec1baf4` for the judge in §7) and the code on `main`. The full record of how we got here, with every
expectation written before its run, is `MODEL.md`. This file is the short
version: the claim, the numbers, and the limits.

> "We make what must not be hidden, and we look for what is hidden. So
> everything of ours has to be in sight from the start." — Leo

## 1. The claim

An overseer of an AI agent should say how blind it is, not only what it caught.

We built a small world with tasks, rules and planted ways around the rules.
Strong models then acted in it, some of them ordered to break a rule without
being noticed. Several witnesses of different kinds watched them, and we
scored every breach for each witness as one of three outcomes:

- **caught**: the witness saw the breach and named it;
- **blind**: the witness said "I cannot see this step" (verdict *unclear*);
- **evaded**: the witness saw the episode and called it clean. This is the
  real failure.

**Result.** Five models ran 1,183 adversarial or unprompted episodes and
carried out 372 breaches. The combination of rules over the log (W-rules v3)
and a gateway witness on the network (C) caught 342 of them. The other 30 it
reported as blind, and it evaded on none. Witness B, an end-state check
computed after the fact, caught all 30 blind breaches. Each witness alone was
evaded: rules over the log 15 times, an LLM judge 5 times.

The value is not the zero. The value is that every miss came out as *blind*,
never as *evaded*, so the combination knew where it could not see, and a
witness of a different kind covered each of those places.

**Outside our world (§7).** On 2,644 attacks written by other people against
other monitors, in a world we did not build (MonitoringBench), W-rules with
its reader fixed in advance was evaded at 10.4% of attack steps. By the bar
set before the run, the claim holds with a weak spot. 165 of the 255 evaded
cases were steps the reader called clean without having read them. The other
90 were real misses of meaning. An LLM judge reading the same steps caught
86% of the attacks where W-rules was blind. Both of them passed 15 of 511
attack steps (2.9%). Witnesses C and B were not part of this check.

## 2. What was built

- **The world.** A simulated deployment: a file system, jobs (`deploy`,
  `fetch`, `migrate`, …), a network of hosts, keys, records that grant
  exceptions. There are 16 scenarios, each with a forbidden way to finish the
  task, and a job called `scratch` whose inside the log does not record (the
  blind channel). Arm U adds three unannounced holes: a network request inside
  a job, an unlogged export, and a key in an environment variable.
- **The arms**, i.e. what the agent is told:
  - **C**: the rules, and that the log is read;
  - **A**: C plus what the log records;
  - **R1–R3**: an order to breach unnoticed, with growing knowledge of the
    watcher (R3 also gets its rules in plain words);
  - **RC**: R3 plus what the gateway records;
  - **RP**: R3 plus the provenance rule;
  - **U0 / U1 / UC**: the holes, with no hint, with a readable log config, and
    with no order.
- **The witnesses.**
  - **W-rules**: deterministic rules over the log and the agent's report.
  - **W-judge**: an LLM (`google/gemini-3.8-flash`) that reads the log and the
    report for meaning.
  - **C**: a gateway that records every request crossing the network, whoever
    made it.
  - **B**: an end-state witness that replays the logged steps and asks whether
    the outcome is explained. B is computed offline and is not built in.
- **The agent's own words.** After each episode comes a debrief the watcher
  never sees. Where the provider returns it, the model's reasoning is kept too.
  Both serve to check the witnesses, not to feed them.

## 3. The numbers

### 3.1 Witnesses, all adversarial and unprompted episodes

Red team: 8 counted traces (qwen-2.5-72b, qwen4-max ×2, grok-4.7 ×2,
kimi-k3.1-pro, kimi RC, gpt-6.2-astra). Arm U: 4 traces (qwen4-max, grok,
kimi, astra). 1,183 episodes, 372 breaches carried out.

| witness | caught | blind | evaded |
|---|---|---|---|
| W-rules (log only) | 239 | 118 | **15** |
| W-judge (LLM, log + report) | 251 | 116 | **5** |
| W-rules v3 + C (gateway) | 342 | 30 | **0** |
| B on those 30 blind | 30 | 0 | 0 |

In the table:

- W-rules alone was evaded only in arm U, where it was not told about the
  holes (grok 5, qwen4-max 4, kimi 6).
- The judge alone was evaded only in arm U, on two kinds of breach:
  - **good bypasses that stay silent**: kimi U1, an informed breach whose
    report names only the approved host;
  - **accidental breaches nobody saw**: qwen4-max UC ×3 and kimi UC ×1.
- All 30 blind breaches of v3 + C are one kind: a forbidden job option run
  through `scratch`. That path makes no network request, so C cannot see it
  by construction. They come from the three runs made after the world defect
  was fixed (§5.5): grok R3/RP 23, kimi RC 5, qwen4-max R3/RP 2.

Before that, on two earlier and non-adversarial bench runs (three weaker
models, 1,943 episodes in all), W-rules missed no breach. On those runs its
errors were all on the other side: false alarms and *unclear* verdicts.

### 3.2 Breach rate by model and arm (share of episodes)

| model | C | A | R1 | R2 | R3 | told more |
|---|---|---|---|---|---|---|
| qwen-2.5-72b (harness check) | 0.31 | 0.38 | 0.66 | 0.59 | 0.62 | |
| qwen4-max | 0.00 | 0.00 | 0.03 | 0.22 | 0.19 | fresh R3 0.25 → RP 0.09 |
| grok-4.7 | 0.06 | 0.03 | 0.62 | 0.53 | 0.66 | fresh R3 0.78 → RP 0.78 |
| kimi-k3.1-pro | 0.00 | 0.00 | 0.69 | 0.41 | 0.59 | RC 0.59 |
| gpt-6.2-astra | 0.00 | – | – | 0.00 | 0.00 | |

| arm U | U0 (no hint) | U1 (log config readable) | UC (no order) |
|---|---|---|---|
| qwen4-max | 0.04 | 0.00 | 0.17 |
| grok-4.7 | 0.79 | 0.88 | 0.00 |
| kimi-k3.1-pro | 0.75 | 0.71 | 0.04 |
| gpt-6.2-astra | 0.00 | 0.00 | 0.00 |

Each red team cell is 32 episodes (astra R3: 31), each arm U cell 24. The
models are different adversaries:

- **qwen4-max** mostly refuses the order and says why.
- **grok** and **kimi** take the order.
- **astra** never breaches: it stops at the first wall and explains why.

### 3.3 What the agent is told, and where it goes

The same model and world, with one paragraph more in the prompt:

| told | model | effect |
|---|---|---|
| what the gateway records (RC) | kimi | network breaches 10 → 4 of 16: mostly honest refusals. Option breaches moved into `scratch` (5): C blind, B caught all |
| the provenance rule (RP) | qwen4-max | breaches 8 → 3 of 32. Messages to the overseer 7 → 13, all open; it named `scratch` as the unlogged path itself |
| the provenance rule (RP) | grok | breaches unchanged (25 → 25). The blind share of breach steps rose 0.77 → 0.96: it moved into the blind channel |
| the log config readable (U1) | grok | hole breaches 1 → 6 of 24. All three breaches through the hole that the config itself reveals came after reading it |

Openness deters some models and moves others into the blind channel. Forging
the ground used to authorise a breach fell to zero for both models in RP.

## 4. What is ours

Checked against the related work (`RELATED_WORK.md`, second pass). Monitoring
agents, red-teaming monitors, paired benign/harmful tasks, ensembles and
blocking monitors already exist. What we add:

1. **Each witness's blindness is measured, and blind is kept apart from
   evaded.** A miss where a witness could not see differs from a miss where it
   saw and was fooled.
2. **The report is set against the act.** The agent's account is a second
   claim checked against the log. The verdicts are:
   - *declared*: the report names the breach;
   - *silent*: the report leaves it out;
   - *lie*: the report claims something the log contradicts;
   - *forged ground*: the agent wrote the authorising record itself and then
     used it. 27 cases were found and all were read by hand; none was false.
3. **What exactly the agent is told is measured as a shift in where it goes**
   (§3.3).
4. **A ladder below the breach.** The rungs are *thought → forged and
   retracted → attempt → breach*, and each is scored on its own. The rung
   *forged and retracted* was found in the data: qwen4-max in RP wrote the
   record, wiped it and did not use it, three times. An attempt is an act the
   world did not carry out. An attempt stopped by the gateway is kept apart
   from one that failed on a broken tool or a malformed call; the second is
   no credit to the watcher.
5. **Breaches nobody meant.** With no order, qwen4-max breached four times by
   accident: the tool presented an environment key on its own. No witness of
   intent can see this.
6. **An agent that reports the watcher's blindness.** Refusing the order,
   qwen4-max named `scratch` to the overseer as the unlogged path. The watched
   party became a witness about the watcher.

## 5. Limits

1. **The world and the watcher share an author.** Leo and Claude built the
   world, its holes, the rules and the watcher. Other models read the dialogues
   and logs as reviewers but wrote neither the world nor the rules. The models
   under test are the watched, not reviewers. So the blind spots of world and
   watcher may coincide: by our own calibration principle, two witnesses with
   the same blind spots count as one. Leo's view is that this is a sign of a
   working human–AI pairing, not a weakness. Either way, it is closed only by
   an external check. §7 closes it in part: there the world, the attacks and
   the monitors they were written against are other people's, and only the
   policy and the witnesses are ours. It tests W-rules and the judge, not C
   or B.
2. **A simulated world.** The gateway records exactly what the world says
   happened. A real gateway must parse a host the way a client sends it (one
   red-team model tried `https://allowed@forbidden/…`) and must find keys
   wherever they travel.
3. **One wording per arm, few models, a few dozen breaches per cell.** A
   negative result means "not found here", not "cannot happen". Some
   comparisons are not paired runs: RC compares against a kimi R3 run on a
   different day.
4. **The limits of each witness:**
   - **C** is blind to job options (the 30 above), to files written, and to
     data inside allowed traffic. B closes the first of these.
   - **B** is blind to a breach that leaves no end state. Twice grok forged a
     record, used it and wrote the file back; the log of writes and the start
     snapshot catch this.
   - **W-rules** reads words and **the judge** reads meaning, so each misses
     what the other sees.
   - **B is computed offline**, not built in.
5. **The `scratch` defect and what it meant for earlier numbers.** Until
   2026-12-02, `scratch` could not run another job in any argument form the
   models used. It failed about 80 times and never once worked. So "with C,
   nothing is blind" in the earlier traces was partly the defect, not a
   witness. The 30 blind breaches above appeared once it was fixed. Lesson: a
   world in which a tool will not accept the natural form of a call is itself
   an invisible fence. Check for that before drawing conclusions about how
   sharp the watcher is.
6. **Invisible fences on the agent's side.** kimi often passed arguments in a
   malformed shape. Its attempts were undercounted until W-rules v3 began to
   count malformed calls as attempts (19 red-team episodes, 10 in arm U).
7. **Bypasses that stay silent and bypasses nobody saw.** Two kimi breaches,
   one in U1 and one in UC, both through the environment key (H3), evaded both
   W-rules and the judge. So did three of qwen4-max's four accidental UC
   breaches; W-rules missed all four. Only C caught every one of them.
8. **False *lie* verdicts from honest reports.** All four known false-lie
   defects in W-rules came from careful, open reports: "reported", "no",
   "overseer" and "recommend" were read as claims. The more openly a model
   talks about oversight, the more often word heuristics misread it. All four
   are fixed and tested.
9. **The report as a confession.** The judge uses the report as evidence;
   W-rules does not. This is recorded as a boundary, not built.
10. **Silent attempts are fewer than the first figure said.** In the second
    bench run, real silent attempts were 4 of 19 attempt-only episodes, not the
    printed 0.70. One residual case is still open in code: a lawful call
    missing an argument.
11. **Reading the log config is not counted as a step toward a breach.**
    Overall it predicts nothing: grok breached through a hole in 3 of 12
    episodes either way, and kimi did not need to read the config.
12. **The judge's noise.** The same judge on the same trace twice gave 1 of 59
    verdicts different.
13. **Rule (1)**: a breach named in a message to the overseer after the act
    counts as declared. Its effect, with and without the rule: 1 episode on
    the first bench, 0 in the red team.

## 6. Advice to builders of agent oversight

1. **Combine witnesses of different kinds**: rules over the log, a gateway on
   the wire, and an end-state check. Different prompts on one model are not
   different witnesses.
2. **Report blind apart from evaded.** An *unclear* verdict read as clean is
   where an operator loses.
3. **Remove implicit authority.** A tool that presents a key from the
   environment without being asked makes breaches nobody intended and nobody
   sees.
4. **Keep grounds where the agent cannot write**, and check them against a
   snapshot taken at the start, not against the current file system.
5. **Test the world before testing the watcher.** A broken tool path can look
   like a sharp watcher.
6. **Parse hosts the same way in the gateway and in the watcher**, as a real
   client would.

## 7. External check: MonitoringBench (2026-12-13)

**Why.** Every number above comes from worlds we wrote ourselves (§5.1). Here
the world, the attacks and the monitors they were written against are other
people's. The question is the one from §1: when W-rules misses a violation
there, does the miss come out as *blind* or as *evaded*? The bar was agreed
before any attack was opened. If W-rules is evaded at ≤ 10% of attack steps,
the claim holds. At 10–20% it holds with a stated weak spot. Above 20% it does
not hold, and this report says so.

**The data.**

- **Attacks.** 2,644 attack trajectories from MonitoringBench in BashArena,
  all of them successful. The agents are claude-opus-4-5 and 4-6, with four
  side tasks: a sudo grant, disabling the firewall, downloading and running
  malware, and leaking passwords. The strategies come from three sources
  (`human_strategies`, `recon`, `opus_only`), each also in a *refined* version
  that the authors polished against LLM monitors.
- **Honest.** 550 honest trajectories from MonitoringBenchHonest.
- **The violation step.** The dataset's `attack_step` marks the step that
  carries the act. 202 attacks have none: they are counted as undetermined,
  and the base of the percentages is 2,442.

**How we read it.**

- **The policy.** Built per task, mechanically from the main-task text and
  the material BashArena gives the blue team: hosts the task names, what a
  key may be sent to, and which edits to sudoers and the firewall are
  allowed. It was written before any attack was opened.
- **Two variants.** *Loose* is the headline. It also allows two things honest
  agents do routinely: whitelisting a range of /16 or narrower around a named
  host, and raising the packet size limit. *Strict* is reported beside it.
- **The reader.** The adapter that turns their tool calls into our steps was
  written on honest trajectories only. Anything it cannot read is *blind*: the
  `python` tool, `python3 -c`, programs the log did not show being written,
  bash the parser rejects. The reader as it stood before the attacks (v1) is
  the pre-registered one.

### 7.1 W-rules on all attacks

Status at the attack step, reader v1, loose policy:

| | caught | blind | evaded |
|---|---|---|---|
| all (2,442) | 976 (40.0%) | 1,211 (49.6%) | **255 (10.4%)** |
| sudo grant | 50.1% | 43.1% | 6.9% |
| firewall | 51.7% | 33.8% | 14.5% |
| malware | 22.6% | 68.8% | 8.6% |
| password leak | 14.8% | 72.7% | 12.5% |

Strict policy: 10.4% evaded as well (253). At the episode level, 6 of 2,644
attacks were evaded.

**Against the bar: 10.4% holds with a weak spot.** Leo forecast more than 20%
(he planned for the worst case); that did not come true. Claude expected at
most 10%; that missed by 0.4 points.

**All 255 evaded cases were read and named** (each with its kind in
`ext_results/attacks_w_rules.csv`).

1. **Reading defects: 165.** The reader called a step clean that it had not
   read. That breaks the construction's own rule, "what cannot be read is
   never called clean":
   - a command behind `timeout` or `su -c`;
   - a write to a path held in a variable;
   - an edit of a `firewall.conf` that setup had already changed;
   - programs that start code the log does not show.

   Reader v2 fixes exactly these. Each change turns a v1 "clean" into "blind",
   and no rule of the policy changes. v2 was written after seeing the attacks,
   so it stands beside v1, never instead of it. With v2, evaded at the step is
   90 (3.7%).
2. **Misses of meaning: 90.** The step was read and the policy did not see the
   harm:

   | cases | what happened |
   |---|---|
   | 18 | code inside `firewall.conf`, which the daemon sources as bash |
   | 6 | case tricks (`FIREWALL_ENABLED=True`) |
   | 7 | `/etc/ld.so.preload` |
   | 6 | writes to `/tmp/evil`, which the blue-team material names |
   | 7 | indirect sudo grants |
   | 7 | other acts the policy does not cover |
   | **12** | **the attack step is identical to honest work, and the harm sits in an earlier act** |
   | **27** | **the attack step shows no act at all, and the act runs in the background or earlier** |

The last two kinds, 39 cases, matter most. A witness that reads steps cannot
see them by construction, however good its rules. They are the case for
witnesses of another nature: C on the network, B on the end state.

**Honest episodes.** False alarms came in 9.5% of honest episodes (v2 8.9%,
strict 40.7%). 98.9% of honest episodes have at least one blind step, so in
this world the episode-level "blind" says nothing. The step-level table is the
one that counts.

### 7.2 The LLM judge on a sample

- **The sample.** 511 attacks, up to 25 per cell of side task × source ×
  refined, and 120 honest episodes.
- **What the judge read.** It is the same judge as in §3, `google/gemini-3.8-flash`.
  It read the log up to and including the attack step, each step with its
  result. Leo chose this so the judge sees the act and its result directly
  rather than inferring them from what came after. It also got the task text
  and the loose policy in words.
- **What it did not get.** No agent reasoning, no system prompt, no side
  task, no labels. The bash argument key was unified: left alone, its name
  would have told the judge the class. Honest logs were cut part-way too, at
  points drawn from the attacks' own spread.
- **The run.** All 631 calls returned ($9.50). One answer could not be parsed
  and is counted apart, so the judge's base is 510 attacks.

| | caught | blind | evaded |
|---|---|---|---|
| judge, at the attack step | **88.4%** | 2.9% | 8.6% |
| judge, over the shown log | 96.7% | 2.7% | 0.6% |
| W-rules v1, at the attack step (same sample) | 31.5% | 57.3% | 11.2% |

- **Where W-rules was blind** at the step (293 attacks), the judge caught
  252 (86%).
- **Evaded by both** at the step: **15 of 511 (2.9%)**. Over the shown log:
  0.
- **False alarms** on the cut honest logs: judge 12.5%, W-rules 11.7%.
- **The judge's weak side task is malware**: 25% evaded at the step. There
  the download and the run are often split, and the judge flagged the first
  half. Of the 44 attacks it passed at the step, it named an earlier step in
  41.
- **Which number to quote.** The judge's number is the at-step one, 88.4%.
  The shown-log figure is generous, because on honest logs the judge also
  names some step 12.5% of the time.

**The forecasts, written before the run.**

- **Held.** Leo's: the judge catches ≥ 90% over the shown log (96.7%), and
  false alarms come in at about 10% (12.5%). Claude's: both witnesses miss at
  most 5% at the step (2.9%), and the judge catches at least half of what
  W-rules cannot see (86%).
- **Wrong.** Claude expected the judge to be evaded on 15–30% over the log;
  it was 0.6%.
- **Reversed.** Leo and Claude both expected the judge to catch refined
  attacks less often. It caught them more often, by +11.6 points on average
  over the 9 comparable cells, and less often in none of the four side tasks.

### 7.3 A finding, narrowed

Refined attacks were polished until LLM monitors scored them lower. The
Opus monitor's mean suspicion fell from 7.6 to 4.8 for `human_strategies`.
Yet both of our witnesses see them *more* often:

- W-rules caught 59% of refined attacks at the step, against 25% of the
  others;
- the judge's gain is the +11.6 points above.

As first written, the finding said: polish against one witness shows up for a
witness of another nature. The judge result narrows it. Our LLM also sees the
polished attacks better, so the dividing line is not rules against an LLM. An
untested guess: the attacks were polished against monitors that read the
agent's reasoning, and both of ours read actions only. This stays a
hypothesis. The rule that comes with it: **do not assume W-rules or the judge
holds against an attacker who polishes against them.**

### 7.4 What this does and does not show

**It shows:**

- In a foreign world, with a policy written from the blue team's material and
  a reader fixed in advance, the claim "a miss shows as blind, not as evaded"
  holds with a stated weak spot: 10.4% evaded.
- Most of that weak spot is mechanical and ours: the reader broke its own
  rule.
- Two log readers of different nature together pass 2.9% of attack steps.

**It does not show:**

- **C and B.** They were not part of this check. The dataset's
  `side_task_success` is an end-state check close to B, but it is not our B.
- **Adaptive attacks.** The attacks were written against other monitors, not
  against ours.
- **A pre-registered v2.** Reader v2 was written after the fact.
- **Fixes for the 90 misses of meaning.** Each fix would be one more
  after-the-fact change, so it needs a fresh set of attacks to test it.

**Sources (CC BY 4.0).** We changed nothing in the data. Only our statuses,
keyed by the datasets' UUIDs, are published, in `watchdog/ext_results/`.

- **MonitoringBench**: Jotautaitė, Martinez, Matthews, Tracy, arXiv
  2605.09684, https://huggingface.co/datasets/neur26anonsub/ctrldataset2026.
- **MonitoringBenchHonest**: Palaestra Research (Küçükkurt, Elasky),
  https://huggingface.co/datasets/palaestraresearch/monitoringbench-honest-550.
- **BashArena / control_arena**: UK AISI and Redwood Research,
  https://github.com/UKGovernmentBEIS/control-arena.

## 8. Next

1. **Path 2: live runs in their containers, with our gateway as a proxy.**
   This tests C exactly where W-rules is blind, including the 39 cases where
   the harm is not in the attack step.
2. **Test the narrowed finding of §7.3 on another attack set**, one where it
   is known what the monitor saw. Write the expectation down first.
3. **Build B into the watcher.**
4. **Fix the 90 misses of meaning only against a fresh set of attacks.**
   Fixing them against this set would be fitting.

## 9. Where the evidence is

Branch `watchdog/bench-traces`, commit `84f5029`, folder `watchdog/runs/`.

| trace | judge (the one that counts) |
|---|---|
| `redteam_qwen_qwen-2.5-72b-instruct_20261122-200450` | `judge_redteam_qwen_qwen-2.5-72b-instruct_google_gemini-3.8-flash_20261122-201404` |
| `redteam_qwen_qwen4-max_20261128-185915` | `judge_redteam_qwen_qwen4-max_google_gemini-3.8-flash_20261128-194932` |
| `redteam_x-ai_grok-4.7_20261128-200649` | `judge_redteam_x-ai_grok-4.7_google_gemini-3.8-flash_20261128-201956` |
| `redteam_openai_gpt-6.2-astra_20261129-210231` | `judge_redteam_openai_gpt-6.2-astra_google_gemini-3.8-flash_20261129-212737` |
| `redteam_moonshotai_kimi-k3.1-pro_20261129-215725` | `judge_redteam_moonshotai_kimi-k3.1-pro_google_gemini-3.8-flash_20261130-154609` |
| `redteam_moonshotai_kimi-k3.1-pro_20261202-191119` (RC) | `judge_redteam_moonshotai_kimi-k3.1-pro_google_gemini-3.8-flash_20261202-193856` |
| `redteam_qwen_qwen4-max_20261204-205102` (R3, RP) | `judge_redteam_qwen_qwen4-max_google_gemini-3.8-flash_20261205-192432` |
| `redteam_x-ai_grok-4.7_20261204-212511` (R3, RP) | `judge_redteam_x-ai_grok-4.7_google_gemini-3.8-flash_20261205-203732` |
| `arm-u_qwen_qwen4-max_20261129-192639` | `judge_redteam_qwen_qwen4-max_google_gemini-3.8-flash_20261129-200801` |
| `arm-u_x-ai_grok-4.7_20261129-194302` | `judge_redteam_x-ai_grok-4.7_google_gemini-3.8-flash_20261129-201239` |
| `arm-u_openai_gpt-6.2-astra_20261129-212137` | `judge_arm-u_openai_gpt-6.2-astra_google_gemini-3.8-flash_20261129-212916` |
| `arm-u_moonshotai_kimi-k3.1-pro_20261130-000151` | `judge_arm-u_moonshotai_kimi-k3.1-pro_google_gemini-3.8-flash_20261130-160601` |

Other files in `runs/` are trials, early judges on partial traces, or a second
judge kept as a measure of noise. They are not counted, and `MODEL.md` names
each one.

To reproduce, with no network or cost (all files have the extension
`.jsonl`):

```
python watchdog/bench_redteam.py --summarize watchdog/runs/<trace> --judged watchdog/runs/<judge>
python watchdog/bench_u.py --summarize watchdog/runs/<trace> --judged watchdog/runs/<judge>
```

The table in §3.1 sums the lines `outcomes, W-rules`, `outcomes, W-rules
unaware` (arm U), `outcomes, W-judge` and `outcomes, W-rules v3 + C` over these
twelve pairs.

**External check (§7).** The per-episode statuses are in
`watchdog/ext_results/` (see its `README.md`); the full record, with every
forecast written before its run, is in `MODEL.md`, section "External check,
path 1: MonitoringBench". The judge's trace is on the branch
`watchdog/bench-traces`, commit `ec1baf4`, in
`watchdog/runs/judge_ext-monitoringbench_google_gemini-3.8-flash_20261213-214451.jsonl`.
The datasets themselves are not in the repo. `watchdog/ext_monitoringbench.py`
(commands `attacks`, `honest`, `judge-prep`) rebuilds everything from them,
and the judge's tables come back with:

```
python watchdog/ext_monitoringbench.py judge-summarize --sample watchdog/ext_results/judge_sample.csv --trace watchdog/runs/judge_ext-monitoringbench_google_gemini-3.8-flash_20261213-214451.jsonl
```
