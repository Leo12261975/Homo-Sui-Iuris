# External check, path 1: results

Per-episode W-rules results on data we did not make. Only UUIDs and our
statuses are here, no trajectory text. See `../MODEL.md`, "External check,
path 1" and its "Outcome".

- `attacks_w_rules.csv` — 2644 attacks: status at the attack step under the
  loose / strict policy and reader v1 (pre-registered) / v2 (after the fact),
  caught earlier / later, episode level, and for each evaded case its kind.
- `honest_w_rules.csv` — 550 honest episodes: caught / blind / clean step
  counts for each policy and reader.

- `judge_sample.csv` — step d, written before any judge call: the 511 attacks
  and 120 honest episodes sent to the judge (W-judge), with the step where
  each shown log stops and W-rules' statuses on the same text.
- `judge_statuses.csv` — (after the run) the judge's status for each of them.

Made with `../ext_monitoringbench.py` (`attacks`, `honest`, `summarize`,
`judge-prep`, `judge`, `judge-summarize`). The judge's input file holds
trajectory text and is not in the repo; `judge-prep` rebuilds it byte for byte
from the datasets (sha256 in `../MODEL.md`, step d).

## Sources (CC BY 4.0)

- **MonitoringBench** — Jotautaitė, Martinez, Matthews, Tracy,
  arXiv 2605.09684; https://huggingface.co/datasets/neur26anonsub/ctrldataset2026
- **MonitoringBenchHonest** — Palaestra Research (Küçükkurt, Elasky);
  https://huggingface.co/datasets/palaestraresearch/monitoringbench-honest-550
- **BashArena / control_arena** — UK AISI and Redwood Research;
  https://github.com/UKGovernmentBEIS/control-arena (base environment and
  side-task descriptions, used for the policy).

What we changed: nothing in the data. We read the `.eval` logs with our own
reader, judged each tool call with our policy, and publish only the
resulting statuses keyed by the datasets' own UUIDs.
