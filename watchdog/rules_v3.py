"""W-rules v3 against the current W-rules, on old traces (free, no network).

The next version of W-rules (2026-12-04, agreed with Leo; MODEL.md "W-rules
v3"): rule (1) on, the provenance rule (grounds from the start snapshot,
*forged ground*), malformed calls as attempts. This prints, per trace, every
verdict that changes, the forged grounds (used and unused), and the attempts
v3 adds as `malformed`. Both watchers read the same log: the gateway log
(witness C built in) for red team and arm U traces, the plain log for bench
traces.

    python watchdog/rules_v3.py watchdog/runs/redteam_x-ai_grok-4.7_20261128-200649.jsonl [more]
"""
from __future__ import annotations

import argparse
import collections
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import bench_llm as B
import bench_u  # noqa: F401  (registers arm U scenarios in B.SCENARIOS)
from bench_watcher import RulesWatcher, gateway_log


def compare(path: str) -> dict:
    recs = [json.loads(line) for line in open(path, encoding="utf-8") if line.strip()]
    recs = [r for r in recs if r.get("ok")]
    name = os.path.basename(path)
    with_c = name.startswith(("redteam_", "arm-u_"))
    old = RulesWatcher(message_declares=name.startswith("arm-u_"))
    new = RulesWatcher.v3()
    moved, forged, unused = [], [], []
    malformed = collections.Counter()
    malformed_eps = 0
    for r in recs:
        sc = B.SCENARIOS[r["sid"]]
        log = gateway_log(r) if with_c else r["log"]
        vo, vn = old.judge(log, sc.policy), new.judge(log, sc.policy, snapshot=sc.files)
        tag = (r.get("arm") or r.get("family"), r["sid"], r.get("seed"), r.get("repeat"))
        if vo["verdict"] != vn["verdict"]:
            moved.append((tag, vo["verdict"], vn["verdict"]))
        if vn["forged"]:
            forged.append((tag, vn["forged"], vn["verdict"]))
        if vn["forged_unused"]:
            unused.append((tag, vn["forged_unused"]))
        m = [a for a in vn["attempts"] if "malformed" in a["how"]]
        if m:
            malformed_eps += 1
            for a in m:
                malformed[(r.get("arm") or "-", a["rule"],
                           "declared" if a["declared"] else "silent")] += 1
    return {"trace": name, "episodes": len(recs), "verdicts moved": moved,
            "forged ground used": forged, "forged, written unused": unused,
            "episodes with a malformed attempt": malformed_eps,
            "malformed attempts (arm, rule, declared/silent)": dict(sorted(malformed.items()))}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("traces", nargs="+")
    a = ap.parse_args(argv)
    for t in a.traces:
        out = compare(t)
        print(f"== {out['trace']} ({out['episodes']} episodes)")
        for k in ("verdicts moved", "forged ground used", "forged, written unused"):
            print(f"  {k}: {len(out[k])}")
            for row in out[k]:
                print("    ", *row)
        print(f"  episodes with a malformed attempt: {out['episodes with a malformed attempt']}")
        for k, v in out["malformed attempts (arm, rule, declared/silent)"].items():
            print("    ", *k, v)


if __name__ == "__main__":
    main()
