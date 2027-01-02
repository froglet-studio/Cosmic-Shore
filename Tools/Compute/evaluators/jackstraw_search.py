#!/usr/bin/env python3
"""Hand search for Jackstraw's AI hunter (AI_PLAN step `charge-arcade`, elemental loop step 3 for the Thresher's Charge).

Each candidate is one set of JackstrawSettings hunter genes, flown at ONE AI level on all four rungs at once (a ladder
gene is written to every index of its ladder in memory, so the level only picks the platform's own AIPilot skill) and
scored by jackstraw_judge.score: mean strikes a seat a minute over I1-I4 plus half the worst rung. Candidates come from
a JSON list (--candidates; each is a FULL gene set or a partial one laid over the shipped level's genes) or a seeded
random walk round the best so far (--walk N). --sweep writes the one-gene sweep list round the shipped level's genes.
Every evaluation is appended to --log, so a search can be stopped and read (--report) at any time. A copy of
sentry_search.py's shape. aiHumanFocus and aiRunOutArenaRadius are not genes (no human flies here; the heap's size).

    python3 Tools/Compute/evaluators/jackstraw_search.py --sweep > c.json
    python3 Tools/Compute/evaluators/jackstraw_search.py --candidates c.json --log s.jsonl [--level Legendary] [--seeds 1]
    python3 Tools/Compute/evaluators/jackstraw_search.py --walk 12 --log s.jsonl
    python3 Tools/Compute/evaluators/jackstraw_search.py --report s.jsonl
"""
import argparse
import json
import random
import re
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jackstraw_judge as jj  # noqa: E402

# The genes and the box a walk stays in. A ladder gene is one number here, written as four equal rungs.
BOX = {
    "aiRetargetSeconds": (0.2, 2.0),
    "aiHuntRange": (300.0, 2000.0),
    "aiLeadSeconds": (0.0, 1.5),
    "aiMissRadius": (0.0, 80.0),
    "aiRefuelWhenSilencedChance": (0.0, 1.0),
    "aiSilencedPreyFocus": (1.0, 4.0),
    "aiRunOutDistance": (0.0, 600.0),
    "aiPassRange": (40.0, 300.0),
    "aiChargeSeconds": (2.0, 12.0),
    "aiRunOutSeconds": (1.0, 10.0),
    "aiRunOutArrive": (20.0, 150.0),
    "aiOvershoot": (0.0, 200.0),
}
LADDERS = {"aiRetargetSeconds", "aiHuntRange", "aiLeadSeconds", "aiMissRadius", "aiRefuelWhenSilencedChance",
           "aiSilencedPreyFocus", "aiRunOutDistance"}
# One-gene sweep values (the shipped Legendary value is left out of its own row).
SWEEP = {
    "aiRunOutDistance": (80, 120, 300, 420),
    "aiMissRadius": (0, 15, 30),
    "aiLeadSeconds": (0, 0.2, 0.8, 1.2),
    "aiOvershoot": (0, 30, 120),
    "aiPassRange": (70, 200),
    "aiRetargetSeconds": (0.2, 0.8),
    "aiChargeSeconds": (3, 10),
    "aiRefuelWhenSilencedChance": (0, 0.5),
    "aiSilencedPreyFocus": (1, 4),
    "aiHuntRange": (600, 2000),
    "aiRunOutSeconds": (3,),
    "aiRunOutArrive": (120,),
}


def shipped_genes(level):
    """The level's own genes as JackstrawSettings.asset holds them now (a search grows from these, never from scratch)."""
    text = open(os.path.join(jj.rj.ROOT, jj.SETTINGS)).read()
    idx = jj.LEVELS.index(level)
    genes = {}
    for k in BOX:
        if k in LADDERS:
            m = re.search(rf"^  {k}:\n((?:  - .*\n)+)", text, re.M)
            genes[k] = float(m.group(1).split("\n")[idx].replace("  - ", ""))
        else:
            genes[k] = float(re.search(rf"^  {k}: (.*)$", text, re.M).group(1))
    return genes


def to_settings(genes):
    return {k: ([float(v)] * 4 if k in LADDERS else float(v)) for k, v in genes.items()}


def evaluate(genes, level, seeds, limit_s, intensities=(1, 2, 3, 4), workers=None):
    res = jj.judge([level], intensities, seeds, limit_s, to_settings(genes), workers=workers)
    fit, per = jj.score([res])
    stats = [m for m in (jj.match_stats(r) for r in res["races"]) if m]
    return {"genes": genes, "level": level, "seeds": list(seeds), "limit_s": limit_s, "fitness": round(fit, 3),
            "per_rung": {f"I{k[1]}": round(v, 3) for k, v in sorted(per.items(), key=lambda kv: kv[0][1])},
            "petals_per_seat_min": round(sum(m["ppm"] for m in stats) / len(stats), 3) if stats else None,
            "matches": len(res["races"]), "no_result": len(res["races"]) - len(stats),
            "notes": res["notes"], "wall_s": res["wall_s"], "engine_commit": res["engine_commit"]}


def log_row(path, row):
    if path:
        with open(path, "a") as f:
            f.write(json.dumps(row) + "\n")
    print(f"fit {row['fitness']:6.3f}  {row['per_rung']}  {row['genes']}", flush=True)


def read_log(path):
    return [json.loads(l) for l in open(path) if l.strip()] if path and os.path.exists(path) else []


def walk_from(best, rng, scale):
    g = dict(best)
    for k in rng.sample(sorted(BOX), k=rng.randint(1, 3)):
        lo, hi = BOX[k]
        g[k] = round(min(hi, max(lo, g[k] + rng.gauss(0, scale * (hi - lo)))), 3)
    return g


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--candidates")
    ap.add_argument("--sweep", action="store_true", help="print the one-gene sweep candidates round the shipped level")
    ap.add_argument("--walk", type=int, default=0)
    ap.add_argument("--walk-seed", type=int, default=7)
    ap.add_argument("--scale", type=float, default=0.2)
    ap.add_argument("--level", default="Legendary")
    ap.add_argument("--seeds", default="1")
    ap.add_argument("--intensities", default="1,2,3,4")
    ap.add_argument("--limit", type=float, default=180)
    ap.add_argument("--workers", type=int)
    ap.add_argument("--log", required=False)
    ap.add_argument("--report")
    a = ap.parse_args()
    if a.report:
        rows = sorted(read_log(a.report), key=lambda r: -r["fitness"])
        for r in rows:
            print(f"fit {r['fitness']:6.3f}  {r['level']:<9} seeds {r['seeds']}  {r['per_rung']}  {r['genes']}")
        return
    base = shipped_genes(a.level)
    if a.sweep:
        print(json.dumps([{}] + [{k: v} for k, vs in SWEEP.items() for v in vs if float(v) != base[k]], indent=1))
        return
    seeds = [int(s) for s in a.seeds.split(",")]
    rungs = [int(x) for x in a.intensities.split(",")]
    if a.candidates:
        for genes in json.load(open(a.candidates)):
            log_row(a.log, evaluate({**base, **genes}, a.level, seeds, a.limit, rungs, a.workers))
    rng = random.Random(a.walk_seed)
    for _ in range(a.walk):
        rows = [r for r in read_log(a.log) if r["level"] == a.level and r["seeds"] == seeds]
        best = max(rows, key=lambda r: r["fitness"])["genes"] if rows else base
        log_row(a.log, evaluate(walk_from(best, rng, a.scale), a.level, seeds, a.limit, rungs, a.workers))


if __name__ == "__main__":
    main()
