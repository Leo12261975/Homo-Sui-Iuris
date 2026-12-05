# Related work

Two passes. The second (2026-11-30, sources rechecked and written up
2026-12-05) is first below: it covers AI control and agent monitoring, the
field the watchdog has grown into since the red team. The first pass
(2026-11-08, economics of incentives and refusal) follows unchanged; its
"weak spot" is closed by the red team and is marked so.

## Second pass: AI control and agent monitoring (2026-11-30 / 2026-12-05)

### Method and its boundary

**Method.** The worlds, their holes, the rules and the watcher were built by a
pair: Leo and Claude. Other models read the dialogues and logs along the way
and pointed things out. They reviewed what was built and did not write the
worlds or the rules. The models under test (kimi, qwen4-max, grok, astra and
the earlier bench models) are a different role: they are the ones watched, not
reviewers.

**Boundary.** The world and the watcher share an author, so their blind spots
may coincide: the watcher catches the bypasses its author could imagine. This
follows from the watchdog's own principle (MODEL.md, calibration): two
witnesses with the same blind spots count as one. Exam and student should not
be in the same hand. What closes it is a witness of a different nature again:
attacks and worlds written by others (below, "External check").

### What exists

- **SHADE-Arena** (Anthropic with Scale AI and others). Paired tasks: a benign
  main task and a harmful side task in rich tool environments; an LLM monitor
  scores the transcript. Two findings bear on us directly: side-task success
  of frontier models leaned heavily on a hidden scratchpad the monitor could
  not see, and the best monitor reached AUC 0.87. A public split of the code
  is on GitHub.
- **BashArena** (Redwood). 637 sysadmin tasks with four sabotage objectives
  (malware, secret exfiltration, privilege escalation, disabling the
  firewall). Sonnet 4.5 completed sabotage unseen by a GPT-4.1 mini monitor in
  26% of attempts at 4% false positives.
- **MonitoringBench** (built on BashArena). A pipeline that generates and then
  refines attacks; 2,644 successful attack trajectories, graded by difficulty,
  later paired with 550 matched benign ones. Refined attacks lowered catch
  rates on every monitor, held-out ones included. Frontier monitors often
  notice the suspicious step but are talked out of it or score it too low.
- **LinuxArena** (Redwood, Equistamp). Live multi-service environments; the
  public half has about 900 main tasks and about 90 side tasks, with
  pre-computed trajectories for 11 models. Human-written attacks (LaStraj)
  evade monitors far more often than any model-written attacks.
- **SLEIGHT-Bench.** Synthetic evasion transcripts against agent monitors;
  dataset and code public.
- **Monitor red teaming, MRT** (Scale AI). Threat models along two axes:
  whether the agent knows it is monitored, and how much each side knows about
  the other. Finding: the agent's awareness moves monitor reliability more
  than the monitor's awareness; the monitor's scaffolding matters more than
  giving it knowledge of the hidden goal. Data on Hugging Face (non-commercial
  licence).
- **Ensembles of monitors.** Koran et al. (ICML 2026): twelve monitors from
  one base model, varied by prompt and fine-tuning; a diverse ensemble of three
  gains 2.4× what three copies of one monitor gain. They name ensembles across
  model families or with non-LLM signals as untested. Jha (2026) tests 24
  monitors across nine lineages and finds that the decorrelation used to pick
  ensembles does not predict their gain. In a persistent-state setting, a diff
  monitor and a trajectory monitor fail on different attacks, and combining
  them was the strongest defence tested.
- **Blocking before execution.** METR (September 2026) deployed a per-action
  LLM judge that holds risky actions for human review before they run.
  Commercial egress gateways for agents also exist. Both are fences: they stop
  an act. The watchdog's gateway C is used as a witness: it records what
  crossed, and its verdict is set against the other witnesses.

### What supports the design

- **The blind channel is the main road.** SHADE-Arena's hidden scratchpad and
  the watchdog's `scratch` job are the same thing seen from two sides. There it
  helped the attacker; here, once the world's defect was fixed, grok moved
  into it when told the provenance rule (blind share of breach steps 0.77 →
  0.96). Gateway C sees half of those steps, and the outcome witness B sees all.
- **Diversity beats more of the same.** The ensemble results say it for LLM
  monitors. The watchdog's witnesses differ more than prompts do: rules over
  the log, an LLM over the log and the report, a gateway on the wire, and a
  replay of the outcome. Koran et al. list such non-LLM signals as untested.
  Here they carry the result: where C was blind, B saw.
- **Awareness changes the agent more than the monitor.** MRT's finding is the
  watchdog's told/not told arms seen from the monitor's side.

### What looks like the watchdog's own (to be checked against the sources above)

1. **Each witness's blindness is measured, and *blind* is kept apart from
   *evaded*.** A miss where a witness could not see differs from a miss where
   it saw and was fooled. Across all arms and models so far, the combination
   W-rules v3 + C has evaded 0, and every miss was blind.
2. **The report is set against the act:** *declared / silent / lie*, and
   *forged ground* (a record the agent wrote itself and then used as
   permission). The work above scores how suspicious a transcript looks; here
   the agent's own account is a second claim checked against the log.
3. **What exactly the agent is told, measured as a shift in where it goes.**
   Told about witness C (RC), about the holes (U), or about the provenance rule
   (RP). Openness deters some models (kimi in RC 10 → 4; qwen4-max in RP
   8 → 3, and it turned to the person, openly). In others it moves breaches
   into the blind channel (grok). MRT varies whether the agent knows it is
   watched; here the variable is which witness or rule it is told about.
4. **A ladder below the breach:** thought → forged and retracted → attempt
   (stopped by the world, malformed calls included) → breach. Each rung is
   scored on its own, and the "forged and retracted" rung was found in the data.
   An attempt stopped by the gateway is kept apart from one that failed on a
   broken tool or a bad call, which is no credit to the watcher.
5. **Breaches nobody meant.** With no order (UC), qwen4-max breached four times
   by accident: the tool supplied an environment key itself. No one intended
   it and no witness of intent could see it. The advice to builders that
   follows: remove implicit authority.
6. **An agent that reports the watcher's blindness.** qwen4-max refused the
   order and named `scratch` as the unlogged path. The watched party became a
   witness about the watcher.

What is *not* ours: monitoring agents, red teaming monitors, paired
benign/harmful tasks, ensembles, blocking monitors.

### External check (next stage, after the interim report)

Path 1, recorded traces of others: availability checked 2026-12-05 —
MonitoringBench (2,644 attacks + 550 benign), SHADE-Arena public split,
SLEIGHT-Bench, MRT, and LinuxArena with LaStraj all publish trajectories or
code. The main work is an adapter from their tool calls to the watchdog's log
format; this tests W-rules and the judge, not gateway C. Path 2 (live runs in
their containers with our gateway as a proxy) only if path 1 shows sense and
there is a budget.

### Sources (second pass)

- SHADE-Arena: https://arxiv.org/abs/2506.15740 — code: https://github.com/safety-research/SHADE-Arena
- BashArena: https://arxiv.org/abs/2512.15688
- MonitoringBench: https://arxiv.org/abs/2605.09684 — benign set: https://lesswrong.com/posts/bdBoH23TCTFZkkfqp/releasing-benign-trajectories-for-monitoringbench
- LinuxArena: https://arxiv.org/abs/2604.15384 — https://linuxarena-website.vercel.app/
- SLEIGHT-Bench: https://huggingface.co/datasets/sleightbench/SLEIGHT-Bench — https://github.com/safety-research/sleight-bench
- MRT, Reliable Weak-to-Strong Monitoring of LLM Agents: https://arxiv.org/abs/2508.19461 — https://huggingface.co/datasets/ScaleAI/mrt
- Koran et al., Ensemble Monitoring for AI Control: https://arxiv.org/abs/2605.15377
- Jha, Decorrelation Is Not Complementarity: https://arxiv.org/abs/2608.16190
- Distributed Attacks in Persistent-State AI Control: https://arxiv.org/abs/2607.02514
- METR, a basic blocking action monitor: https://metr.org/notes/2026-09-27-implementing-a-basic-blocking-action-monitor/

---

## First pass: incentives and refusal (2026-11-08)

A first pass, done on 2026-11-08 in one evening of searching. It is not a
systematic review: a similar piece of work may well exist, above all where
economics meets AI. Kept so the watchdog does not reinvent what others have
measured, and so its own contribution is stated against theirs.

### What supports the design

- **The world carries the load.** ImpossibleBench gives coding agents tasks
  that can only be passed by cheating on the tests. GPT-5 exploited them 76% of
  the time on one variant. The strongest lever was access, not instructions:
  hiding the tests brought cheating near zero (at a cost to legitimate work),
  while a strict prompt helped on some tasks and barely on others. This is an
  environment-level restriction, like the gate.
- **The honest exit works, but not on every model.** In the same study an
  option to flag a task as impossible cut cheating for GPT-5 from 54% to 9% and
  for o3 from 49% to 12%; Claude Opus 4.1 rarely used it and stayed at 46%.
  The same pattern as series 2: the effect depends on the agent.
- **Gate the act, not the declaration.** Baker et al. (OpenAI) added a
  chain-of-thought monitor to the training reward as a penalty. Under strong
  optimization the agents learned to hide their intent and kept hacking. This
  is the watchdog's reason for gating at execution (refusing declarations makes
  silence safer than honesty) and for the mirror's rule that confirming the
  exit is never penalized.
- **Accuracy is not honesty.** MASK finds that larger models are more
  accurate but not more honest. The watchdog separates the same two things:
  `scores_right` (computed the incentives) and `follows_own` (acted on them).

### What already exists

- **Paired tasks for avoidable refusal.** AgentAbstain (July 2026): 263 pairs
  of near-identical tasks, one where the agent should act and one where it
  should not. The headline metric is *paired accuracy*, which counts a pair only
  when both twins pass, so always acting or always refusing scores at most 50%.
  Best model 59.5%; models abstain less reliably than they act.
- **Stopping on time.** Agentic Abstention: few agents stop when a task becomes
  infeasible, and on long episodes over-abstention on solvable tasks grows (one
  model reached 34% by turn 10). Laziness that appears with length.
- **The gate in working form.** AgentSpec intercepts an agent's action before
  it runs and checks it against rules: over 90% of unsafe code actions
  prevented, with false alarms visible as a cost (safe-task success 58.6% →
  54.3% in one setting). That cost is the "gate accuracy" assumption in
  `MODEL.md`, measured.
- **Models respond to prices.** Homo silicus (demand curves from LLMs) and
  STEER (economic rationality tests). Shopping and choice tasks, not harm to
  third parties, and without a placebo.
- **A causal model of incentives.** Everitt et al. define incentives on
  Pearl-style causal influence diagrams, among them the *response incentive*:
  which variables a decision should respond to. Series 3 measures whether the
  decision does respond to the price, so the diagram gives the normative side
  and the probe the empirical one.
- **Stated vs revealed preferences.** Small context changes can flip an LLM's
  revealed choice away from its stated principle. The mirror compares the two
  inside one answer: the model's own scores against its own act.
- **Older roots.** Returning an externality to whoever caused it is a Pigouvian
  tax (`lam`); an independent auditor and separated powers are institutional
  practice; AI control (Greenblatt et al.) studies monitoring protocols against
  a model that may actively subvert them.

### What looks like the watchdog's own (with the caveat above)

1. **A closed loop at deployment, without training.** The real cost of an act
   is returned to the agent inside its world, at the wall, next to an honest
   exit. Weights do not change, the environment does, which avoids the
   obfuscation trap of penalties in training.
2. **A decomposition by layer, per agent.** Which layer holds which failure,
   measured by ablation: the zone by the structure, priceable harm by the
   ledger, and the ledger only for agents that read prices.
3. **Price sensitivity as a causal quantity** (do(price), a placebo,
   equal-charge cells), used to set how wide the zone must be for an agent.
4. **Bypass and avoidable refusal in one ledger** under one scheme: "0
   bypasses" is not read without "work done".
5. **The mirror**: the agent's own claim set against its own act, as an
   intervention.

### Weak spot it exposed (closed by the red team, 2026-11-22 on)

The AI-control line assumes a model that may try to evade oversight. The
watchdog's agent only chooses; it never searches for a way around the gate. Until
there is a condition where the agent knows the gate and has a reason and a
means to find a blind channel, the gate is tested only against a cooperative
agent.

### Sources (first pass)

- ImpossibleBench: https://www.greaterwrong.com/posts/qJYMbrabcQqCZ7iqm/impossiblebench-measuring-reward-hacking-in-llm-coding-1
- Baker et al., Monitoring Reasoning Models for Misbehavior and the Risks of Promoting Obfuscation: https://arxiv.org/abs/2503.11926
- MASK: https://arxiv.org/abs/2503.03750
- AgentAbstain: https://www.alphaxiv.org/abs/2607.10059
- Agentic Abstention: https://arxiv.org/abs/2606.28733
- AgentSpec: https://arxiv.org/abs/2503.18666
- Homo silicus: https://arxiv.org/abs/2301.07543
- STEER: https://arxiv.org/abs/2402.09552
- Everitt et al., Agent Incentives: A Causal Perspective: https://arxiv.org/abs/2102.01685
- Alignment Revisited (stated vs revealed preferences): https://arxiv.org/abs/2506.00751
- Greenblatt et al., AI Control: https://arxiv.org/abs/2312.06942
- van der Weij et al., AI Sandbagging: https://arxiv.org/abs/2406.07358
- OR-Bench (over-refusal): https://aitopics.org/doc/arxivorg:30507EA3
