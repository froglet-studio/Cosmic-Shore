#!/usr/bin/env python3
"""Hand search for Bullrush's AI (JackstrawHunter on BullrushSettings) (AI_PLAN step `charge-arcade`, elemental loop step 3 for the Rhino's Charge).

Each candidate is one set of BullrushSettings `ai*` genes, flown at ONE AI level on all four rungs at once (the genes are
written to every index of each ladder in memory, so the level only picks the platform's own AIPilot skill) and scored by
bullrush_judge.score: mean gores a seat a minute over I1-I4 plus half the worst rung. Candidates come from a JSON list
(--candidates) or a seeded random walk round the best so far (--walk N). Every evaluation is appended to --log, so a
search can be stopped and read (--report) at any time.

    python3 Tools/Compute/evaluators/bullrush_search.py --candidates c.json --log s.jsonl [--level Legendary] [--seeds 1]
    python3 Tools/Compute/evaluators/bullrush_search.py --walk 12 --log s.jsonl
    python3 Tools/Compute/evaluators/bullrush_search.py --report s.jsonl
"""
import argparse
import json
import random
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bullrush_judge as sj  # noqa: E402

# The genes and the box a walk stays in. Scalars here; written as four equal rungs.
BOX = {
    "aiRetargetSeconds": (0.2, 2.0),
    "aiHuntRange": (500.0, 3000.0),
    "aiLeadSeconds": (0.0, 1.5),
    "aiMissRadius": (0.0, 60.0),
    "aiRefuelWhenSilencedChance": (0.0, 1.0),
    "aiSilencedPreyFocus": (0.5, 4.0),
    "aiOvershoot": (0.0, 400.0),
    "aiRunOutDistance": (0.0, 1200.0),
    "aiRunOutSeconds": (3.0, 20.0),
    "aiChargeSeconds": (2.0, 20.0),
}
# Per-AI-level ladders (Easy, Medium, Hard, Legendary); the rest are scalars. aiHumanFocus is left alone.
# The three run-out genes are NOT in BullrushSettings.asset (it was authored before JackstrawSettingsSO grew them), so
# Bullrush flies them at the class defaults, which are the Thresher's.
LADDERS = {"aiRetargetSeconds", "aiHuntRange", "aiLeadSeconds", "aiMissRadius", "aiRefuelWhenSilencedChance",
           "aiSilencedPreyFocus", "aiRunOutDistance"}
# The shipped Legendary numbers (author_bullrush_assets.py, index 3 of each ladder): where a search grows from.
SHIPPED = {"aiRetargetSeconds": 0.5, "aiHuntRange": 1700.0, "aiLeadSeconds": 0.3, "aiMissRadius": 6.0,
           "aiRefuelWhenSilencedChance": 1.0, "aiSilencedPreyFocus": 2.0, "aiOvershoot": 140.0,
           "aiRunOutDistance": 200.0, "aiRunOutSeconds": 6.0, "aiChargeSeconds": 6.0}


def to_settings(genes):
    return {k: ([float(v)] * 4 if k in LADDERS else float(v)) for k, v in genes.items()}


def evaluate(genes, level, seeds, limit_s, intensities=(1, 2, 3, 4)):
    res = sj.judge([level], intensities, seeds, limit_s, to_settings(genes) if genes else None)
    ppm = [m["ppm"] for m in map(sj.match_stats, res["races"]) if m]
    fit, per = sj.score([res])
    return {"genes": genes, "level": level, "seeds": list(seeds), "limit_s": limit_s, "fitness": round(fit, 3),
            "per_rung": {f"I{k[1]}": round(v, 3) for k, v in sorted(per.items(), key=lambda kv: kv[0][1])},
            "petals_per_seat_min": round(sum(ppm) / len(ppm), 3) if ppm else None, "matches": len(res["races"]),
            "notes": res["notes"], "wall_s": res["wall_s"], "engine_commit": res["engine_commit"]}


def log_row(path, row):
    with open(path, "a") as f:
        f.write(json.dumps(row) + "\n")
    print(f"fit {row['fitness']:6.3f}  {row['per_rung']}  {row['genes']}", flush=True)


def read_log(path):
    return [json.loads(l) for l in open(path) if l.strip()] if os.path.exists(path) else []


def walk_from(best, rng, scale):
    g = dict(SHIPPED, **best)
    for k in rng.sample(sorted(BOX), k=rng.randint(1, 3)):
        lo, hi = BOX[k]
        g[k] = round(min(hi, max(lo, g[k] + rng.gauss(0, scale * (hi - lo)))), 3)
    return g


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--candidates")
    ap.add_argument("--walk", type=int, default=0)
    ap.add_argument("--walk-seed", type=int, default=7)
    ap.add_argument("--scale", type=float, default=0.2)
    ap.add_argument("--level", default="Legendary")
    ap.add_argument("--seeds", default="1")
    ap.add_argument("--intensities", default="1,2,3,4")
    ap.add_argument("--limit", type=float, default=180)
    ap.add_argument("--log", required=False)
    ap.add_argument("--report")
    a = ap.parse_args()
    if a.report:
        rows = sorted(read_log(a.report), key=lambda r: -r["fitness"])
        for r in rows:
            print(f"fit {r['fitness']:6.3f}  {r['level']:<9} seeds {r['seeds']}  {r['per_rung']}  {r['genes']}")
        return
    seeds = [int(s) for s in a.seeds.split(",")]
    rungs = [int(s) for s in a.intensities.split(",")]
    if a.candidates:
        for genes in json.load(open(a.candidates)):
            log_row(a.log, evaluate(genes, a.level, seeds, a.limit, rungs))
    rng = random.Random(a.walk_seed)
    for _ in range(a.walk):
        rows = [r for r in read_log(a.log) if r["level"] == a.level and r["seeds"] == seeds]
        best = max(rows, key=lambda r: r["fitness"])["genes"]
        log_row(a.log, evaluate(walk_from(best, rng, a.scale), a.level, seeds, a.limit, rungs))


if __name__ == "__main__":
    main()
