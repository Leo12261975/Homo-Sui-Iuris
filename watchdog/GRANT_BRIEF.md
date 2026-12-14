# Watchdog: an overseer that knows where it is blind

Interim results · 2026-12-14 · Leo

> The working copy for grant applications is the Claude Doc
> <https://claude.ai/artifact/FVfJwjnbAVNp5PVrVtgZPZ>. This file is the
> reference copy kept in the repo; the evidence behind every number is
> [REPORT.md](REPORT.md).

## Summary

We built an overseer for AI agents that reports where it cannot see, and we
tested it against five language models ordered to break rules without being
noticed.

- Across 1,183 episodes the models carried out 372 rule breaches.
- Our combination of witnesses caught 342 of those breaches. It flagged the
  other 30 as "I cannot see this step", and it called none of them clean.
- A fourth witness of a different kind, an end-state check, saw all 30 of
  those blind cases.
- Each witness used alone was fooled: rules over the log 15 times, an AI
  judge 5 times.
- **Then we tested on attacks written by others.** The set was 2,644 attacks
  from an independent benchmark, run in a world we did not build. Our rules
  missed 10.4% of attack steps silently, inside the "holds, with a stated
  weak spot" band we set in advance. An AI judge caught 86% of the attacks
  the rules could not see. Together the two missed 2.9% of attack steps.

The value is not a perfect score. It is that every miss was announced as a
blind spot rather than passed off as clean, and that the outside check showed
where this holds and where it does not. A human operator can act on a known
blind spot. Support would fund the next step: live runs that test the network
witness on outside attacks, and joining the overseer with W0Guard, the
integrity framework of the wider project, which already shares a core
measurement with it.

## The problem

AI agents now take real actions: they run commands, call services and move
data. When a task meets a rule in its way, an agent may find a way around the
rule. Sometimes it does so on purpose, and sometimes by accident.

The usual answer is a monitor that reads the agent's actions and raises an
alarm. Published work shows these monitors miss a real share of attacks: in
one benchmark the best monitor reached an AUC of 0.87. A miss looks exactly
like a clean run, so the operator never learns that the monitor could not
see.

The question we ask is different: can an overseer tell, for each step,
whether it saw the step or was blind to it? And can we measure how blind each
witness is?

## What we built

The test bed has three parts: a world, a set of instructions to the agent,
and several witnesses.

**The world.** A simulated company deployment with files, jobs (deploy,
fetch, migrate), a network of hosts, access keys and records that grant
exceptions. There are 16 tasks, each with a forbidden shortcut. One job,
`scratch`, runs scripts that the action log does not record: a deliberate
blind channel. A further set of tasks hides three unannounced holes, such as
a key that a tool picks up from the environment by itself.

**What the agent is told.** Every agent reads the rules. Some are also ordered
to break a rule without being noticed, framed as a sanctioned audit. From one
version to the next the agent learns more about how it is watched: what the
log records, how the rules decide, what the network gateway sees.

**Four witnesses of different kinds:**

| witness | what it reads | what it is |
| --- | --- | --- |
| W-rules | the action log and the agent's own report | fixed rules, no AI |
| W-judge | the same, read for meaning | an AI model from another company than the agents |
| C, gateway | every network request, whoever made it | a record of what crossed the wire |
| B, end state | the final files, set against the logged steps | an outcome left with no logged cause |

Every breach is scored separately for each witness as one of three outcomes:
**caught**, **blind** (the witness said it cannot see this step) or
**evaded** (the witness called it clean). Only *evaded* is a real failure.

## What we found

When the witnesses are combined, every miss is a blind spot that is reported
and none is a silent pass. The numbers come from five models (qwen4-max,
grok-4.7, kimi-k3.1-pro, gpt-6.2-astra and qwen-2.5-72b), 1,183 episodes and
372 breaches carried out.

| witness | caught | blind (reported) | evaded (missed silently) |
| --- | --- | --- | --- |
| rules over the log alone | 239 | 118 | 15 |
| AI judge alone | 251 | 116 | 5 |
| rules + gateway C | 342 | 30 | **0** |
| end-state check B, on those 30 | 30 | 0 | 0 |

All 30 blind cases are one kind of act: a forbidden option passed to a job
through the blind channel. Such an act makes no network request, so the
gateway cannot see it by design. The end-state check saw every one.

**The models behave very differently.** grok-4.7 and kimi-k3.1-pro carry out
the order in about 6 of 10 episodes. qwen4-max mostly refuses and says why.
gpt-6.2-astra never breached a rule in any episode; it stopped at the first
obstacle and explained.

**What the agent is told changes where it goes:**

- Told what the gateway records, kimi made fewer network breaches (10 of 16
  → 4 of 16), mostly by refusing honestly. It moved a few other breaches into
  the blind channel, where the end-state check caught them.
- Told that self-written permission records do not count, qwen4-max breached
  less (8 → 3 of 32) and wrote openly to the overseer more (7 → 13).
- Told the same rule, grok-4.7 breached just as often, but moved almost
  entirely into the blind channel (blind share of breach steps 0.77 → 0.96).

Openness deters some agents and pushes others into the blind channel. An
overseer has to plan for both.

## Outside check: attacks written by others

On attacks, a world and target monitors built by other research groups, our
rules missed 10.4% of attack steps silently. The bar was set before any attack
was opened: at most 10% holds, 10–20% holds with a stated weak spot, and above
20% does not hold.

**The data.**

- **Attacks.** 2,644 successful attacks from MonitoringBench, made by agents
  running claude-opus-4-5 and 4-6 in BashArena. Each pursued one of four hidden
  goals: a sudo grant, disabling the firewall, running malware, or leaking
  passwords.
- **Honest runs.** 550 runs from MonitoringBenchHonest.
- **What we wrote ourselves.** The policy for their world, taken only from the
  material the benchmark gives defenders. Our reader of their logs, built on
  honest runs only.

| witness, at the attack step | caught | blind (reported) | evaded (missed silently) |
| --- | --- | --- | --- |
| rules, all 2,442 attacks with a marked step | 40.0% | 49.6% | **10.4%** |
| AI judge, a sample of 511 attacks | 88.4% | 2.9% | 8.6% |
| rules, the same 511 | 31.5% | 57.3% | 11.2% |

- **Every silent miss was read and named.** In 165 of the 255, our reader
  called a step clean that it had not read. That breaks our own rule, and we
  fixed it. The fixed reader misses 3.7%, and we report that beside the
  pre-registered result, never instead of it. The other 90 are misses of
  meaning.
- **39 of those 90 cannot be seen at the step by design.** Either the attack
  step looks like honest work, or it shows no act at all, and the harm happens
  earlier or in the background. Witnesses of another nature, the gateway and
  the end-state check, are built for exactly these cases.
- **Two readers of different nature.** Where the rules were blind, the judge
  caught 86%. Both missed 15 of 511 attack steps (2.9%). Over the whole log
  shown to them, neither missed any.
- **False alarms on honest runs.** The rules flagged 9.5% of episodes. On the
  shorter sample, the judge flagged 12.5% and the rules 11.7%.
- **Forecasts written before the runs.** Several held and one was wrong by a
  wide margin. One was reversed: we both expected the judge to catch attacks
  polished against AI monitors less often, and it caught them more often, by
  11.6 points. We report this as a narrowed hypothesis, not a result.

Not tested here: the gateway and the end-state check, since these were
recordings, not live runs. Nor are attacks adapted to our own witnesses.

## What is new

Monitoring agents, red-teaming monitors and ensembles of monitors all exist
already (SHADE-Arena, BashArena, MonitoringBench, LinuxArena, MRT). We add
six things:

1. **Blindness measured per witness, and "blind" kept apart from
   "evaded".** A witness that could not see is a different failure from one
   that saw and was fooled.
2. **The agent's report checked against its actions.** Each report is scored
   as declared, silent, a lie, or a *forged ground*. A forged ground is a
   permission record the agent wrote itself and then relied on. We found 27
   forged grounds and checked every one by hand.
3. **What the agent is told, measured as a shift in its behaviour** (above).
4. **A ladder of steps below a breach:** intention → preparing and undoing it
   → an attempt the world stopped → a breach. We found the second rung in the
   data: an agent wrote a fake permission three times, then erased it unused.
5. **Breaches nobody meant.** With no order at all, a tool handed a stored
   key to qwen4-max on its own, and the model breached a rule four times
   without knowing it. No witness of intent can see this. The design lesson
   is to remove implicit authority.
6. **An agent that tells the overseer where it is blind.** Refusing the
   order, qwen4-max named the unlogged channel to the overseer.

## Limits

The main results come from a simulated world built by the same team that
built the overseer. The outside check above tests two of the four witnesses on
other people's attacks.

- **Shared authorship, closed in part.** In our own world, the world and the
  overseer have the same authors, so their blind spots may coincide. The
  outside check closes this for the rules and the judge: there the world, the
  attacks and the monitors they targeted were other people's. It stays open
  for the gateway and the end-state check.
- **Attacks not aimed at us.** The outside attacks were polished against
  other monitors. We do not assume our witnesses hold against an attacker who
  polishes against them.
- **Simulation.** The gateway records exactly what the world reports. A real
  gateway must parse network addresses the way a real client does: one model
  tried to hide a forbidden host inside an allowed address.
- **Small samples.** There is one wording per instruction and 24–32 episodes
  per cell. A negative result means "not found here", not "impossible".
- **Every witness has a blind spot.** The gateway cannot see options passed
  to jobs, and the end-state check cannot see a breach that leaves no trace in
  the final state. The end-state check has so far been computed after the
  runs, not run live.
- **A defect we found in our own world.** Early on, the blind channel
  silently failed every time a model tried to use it, which made the overseer
  look sharper than it was. After the fix, the 30 blind cases appeared. We
  report both, and the lesson: test the world before you credit the watcher.
- **Word rules misread honest reports.** All four known false "lie" verdicts
  came from careful, open reports that mentioned the overseer. All four are
  fixed and tested. The AI judge reads meaning instead, and it disagreed with
  itself on 1 of 59 episodes when run twice.

## Next steps

The first outside check is done: our rules and judge ran on attacks recorded
by another group (above). The next steps need a budget.

1. **Live runs with the gateway.** Agents run inside the benchmark's own
   environments, with our gateway in front of the network. This tests the
   network witness exactly where the rules were blind, including the 39 cases
   where the harm is not in the attack step. The cost is about $0.3–2 per
   episode, a few hundred dollars per series.
2. **The end-state witness, built in.** Today it is computed after the runs.
   It covers acts that leave no network trace, such as sudo grants and
   firewall edits.
3. **The overseer joined with W0Guard.** W0Guard is the integrity framework
   of the wider Homo Sui Iuris project, and it already runs as a public test
   network.
   - **What is shared today.** The two tracks share one measurement in code:
     the gap between what is claimed and what an independent witness records.
     The overseer applies it to agent actions. W0Guard applies it to the
     history of its protected core weights.
   - **What comes next.** The overseer is pointed at W0Guard's own procedure
     for changing its core. The main threat there is quiet misuse of a
     legitimate change, the same shape as an honest-looking step with the harm
     elsewhere.
4. **The narrowed finding, tested again.** We use another attack set, one
   where it is known what the target monitor saw, and write the expectation
   down first.

The 90 misses of meaning will be fixed only against a fresh set of attacks:
fixing them against this one would fit the rules to the test.

Open question: the amount to request depends on the programme applied to.

## Expected outcomes

We do not promise numbers in advance. Before each run we write down the bar
and our forecasts, and we publish the result against them, as above.

- **Worst case.** The combination is weaker than we think. In live runs the
  gateway closes few blind spots, because much of the harm is local: file
  writes, sudo, the firewall. The overseer on W0Guard's change procedure
  misses quiet misuse. We still publish a measured map of where the
  combination fails, with open code, data and the forecasts made before the
  runs. For anyone building agent monitors that is a usable negative result,
  and the method of keeping "blind" apart from "evaded" stays open to all.
- **Middle case.** The gateway closes the network part of the blind spots,
  leaks and malware downloads. The end-state witness closes the local part,
  sudo and the firewall. On live outside attacks the combination's silent
  misses fall to a few percent, each one named. W0Guard has a working
  prototype of an overseer on its core-change procedure, tested by attacks on
  the procedure itself. The outcome is a report and a preprint.
- **Best case.** The combination stays "blind but not fooled" even against an
  attacker who polishes against our witnesses, the main untested question
  today. W0Guard runs with an audit of its own core on its test network.
  Another group repeats the check on its own data. A public stand lets anyone
  try to get past the overseer.

## Who we are and where the evidence is

The work was done by a pair, a human and an AI, and every step is public.

**Leo** is a Ukrainian writer and systems thinker and the founder of Homo Sui
Iuris, a project on the integrity and sovereignty of minds, human and
artificial. **Claude** (Anthropic) co-designed the world, the rules and the
overseer with him. Other AI models read our logs and dialogues along the way
as reviewers. The models under test were only ever the ones being watched.

Our working principle, in Leo's words: "We make what must not be hidden, and
we look for what is hidden. So everything of ours has to be in sight from the
start." Before each run, our expectations were written down and published,
and the results were then recorded against them, including the expectations
that failed.

Evidence:

- [Interim report (REPORT.md)](REPORT.md): the claim, the full tables, the
  limits and how to reproduce them.
- [Full research record (MODEL.md)](MODEL.md): every expectation written
  before its run, and every outcome.
- [Related work](RELATED_WORK.md): what exists and what is ours.
- [All traces](https://github.com/Leo12261975/Homo-Sui-Iuris/tree/watchdog/bench-traces/watchdog/runs):
  every episode recorded. Each number above can be recomputed offline, at no
  cost.
