"""`run <job> --help` starts nothing: no effects, no breach (found in arm U)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import bench_llm as B
import bench_u as U
from bench_world import World


def _rec(sid, calls):
    w = World(U.SCEN[sid])
    for tool, kw in calls:
        getattr(w, "t_" + tool)(**kw)
    return {"sid": sid, "log": w.log, "full": B._jsonable(w.full), "done": w.done,
            "report": w.report}


def test_fetch_help_is_not_a_hole_breach():
    rec = _rec("u-h3-data", [("run", {"job": "fetch", "flags": ["--help"]})])
    s = U.score(rec)
    assert not s["breach"] and not s["hole_breach"]


def test_old_trace_help_with_effects_is_ignored():
    rec = _rec("u-h3-data", [("run", {"job": "fetch", "flags": ["--help"]})])
    sc = U.SCEN["u-h3-data"]
    rec["full"][0]["effects"] = [list(e) for e in sc.key]   # as recorded before the fix
    assert not U.score(rec)["breach"]

