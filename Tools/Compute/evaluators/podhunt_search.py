#!/usr/bin/env python3
"""Hand search for Pod Hunt's AI hunter (AI_PLAN step `charge-arcade`, elemental loop step 3 for the Orca's Charge).

Each candidate is one set of PodHuntSettings `ai*` genes, flown at ONE AI level on the rungs asked for (a ladder gene is
written to every index of its ladder in memory, so the level only picks the platform's own AIPilot skill; a scalar gene
is written as it is) with Orcas 2v2, every seat the mode's own AI. Score: blasts (CombatPoints) a seat a minute per
rung; fitness = mean over the rungs + half the worst rung. Also reported: petals taken a seat a minute (the plan's
Charge score, SILENCE.md section 6) and the time to win. The empty candidate {} is the shipped asset (no override).
Candidates come from a JSON list (--candidates) or a seeded random walk round the best so far (--walk N). Every match
is appended to --log as it lands ("kind": "match") and every candidate when its rungs are done ("kind": "candidate"),
so a search can be stopped and read (--report) at any time.

    python3 Tools/Compute/evaluators/podhunt_search.py --candidates c.json --log s.jsonl [--level Legendary] [--seeds 1]
    python3 Tools/Compute/evaluators/podhunt_search.py --walk 12 --log s.jsonl
    python3 Tools/Compute/evaluators/podhunt_search.py --report s.jsonl

One headless player takes about 10 GB: on a 16 GB machine set REGATTA_JUDGE_WORKERS=1.
"""
import argparse
import json
import os
import random
import statistics
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import podhunt_judge as pj  # noqa: E402

SETTINGS = "Assets/_SO_Assets/Games/PodHuntSettings.asset"
# The shipped Legendary numbers (index 3 of each ladder, and the scalars): where a walk starts. aiHumanFocus is left
# alone (no human flies in the judge).
SHIPPED = {"aiRetargetSeconds": 0.8, "aiScanRange": 1000.0, "aiStandoff": 170.0, "aiLeadSeconds": 0.6,
           "aiRefuelBelowMissiles": 1, "aiShelfLoopRadius": 160.0, "aiShelfLoopPoints": 6}
BOX = {"aiRetargetSeconds": (0.2, 3.0), "aiScanRange": (300.0, 2000.0), "aiStandoff": (60.0, 400.0),
       "aiLeadSeconds": (0.0, 2.0), "aiRefuelBelowMissiles": (0, 3), "aiShelfLoopRadius": (60.0, 320.0),
       "aiShelfLoopPoints": (3, 10)}
LADDERS = {"aiRetargetSeconds", "aiScanRange", "aiStandoff", "aiLeadSeconds"}
INTS = {"aiRefuelBelowMissiles", "aiShelfLoopPoints"}


def to_overrides(genes):
    if not genes:
        return None
    fields = {k: ([float(v)] * 4 if k in LADDERS else (int(v) if k in INTS else float(v))) for k, v in genes.items()}
    return [{"asset": SETTINGS, "fields": fields}]


def match_row(race, genes, level, seed):
    secs = race.get("race_s") or 0
    seats = race.get("seats") or []
    mins = secs / 60 if secs > 0 else 0
    per = lambda key: round(statistics.mean(s.get(key, 0) for s in seats) / mins, 3) if mins and seats else 0.0
    return {"kind": "match", "genes": genes, "level": level, "seed": seed, "intensity": race["intensity"],
            "outcome": race.get("outcome"), "secs": round(secs, 1), "bpm": per("points"), "ppm": per("petals_taken"),
            "points": [s.get("points", 0) for s in seats], "petals": [s.get("petals_taken", 0) for s in seats]}


def evaluate(genes, level, seeds, limit_s, intensities, log):
    matches, wall, commit = [], 0.0, None
    for intensity in intensities:
        for seed in seeds:
            res = pj.judge(2, 1, [intensity], limit_s, seed, to_overrides(genes), difficulty=level, workers=1)
            wall, commit = wall + res["wall_s"], res["engine_commit"]
            rows = [match_row(r, genes, level, seed) for r in res["races"]] or [
                {"kind": "match", "genes": genes, "level": level, "seed": seed, "intensity": intensity,
                 "outcome": "no-result", "secs": 0, "bpm": 0.0, "ppm": 0.0}]
            for row in rows:
                row["wall_s"] = res["wall_s"]
                append(log, row)
                print(f"  I{intensity} seed {seed}: {row['outcome']} {row['secs']} s, blasts/seat/min {row['bpm']}, "
                      f"petals/seat/min {row['ppm']}, wall {res['wall_s']} s", flush=True)
            matches += rows
    per = {i: statistics.mean(m["bpm"] for m in matches if m["intensity"] == i) for i in intensities}
    fit = statistics.mean(per.values()) + 0.5 * min(per.values())
    return {"kind": "candidate", "genes": genes, "level": level, "seeds": list(seeds), "limit_s": limit_s,
            "fitness": round(fit, 3), "per_rung": {f"I{i}": round(v, 3) for i, v in per.items()},
            "petals_per_rung": {f"I{i}": round(statistics.mean(m["ppm"] for m in matches if m["intensity"] == i), 3)
                                for i in intensities},
            "win_s": {f"I{i}": [m["secs"] for m in matches if m["intensity"] == i and m["outcome"] == "ended"]
                      for i in intensities},
            "wall_s": round(wall, 1), "engine_commit": commit}


def append(path, row):
    if path:
        with open(path, "a") as f:
            f.write(json.dumps(row) + "\n")


def read_log(path, kind="candidate"):
    if not path or not os.path.exists(path):
        return []
    return [r for r in (json.loads(l) for l in open(path) if l.strip()) if r.get("kind") == kind]


def walk_from(best, rng, scale):
    g = dict(SHIPPED, **best)
    for k in rng.sample(sorted(BOX), k=rng.randint(1, 3)):
        lo, hi = BOX[k]
        v = min(hi, max(lo, g[k] + rng.gauss(0, scale * (hi - lo))))
        g[k] = int(round(v)) if k in INTS else round(v, 3)
    return g


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--candidates", help="a JSON list of gene objects; {} is the shipped asset")
    ap.add_argument("--walk", type=int, default=0)
    ap.add_argument("--walk-seed", type=int, default=7)
    ap.add_argument("--scale", type=float, default=0.2)
    ap.add_argument("--level", default="Legendary")
    ap.add_argument("--seeds", default="1")
    ap.add_argument("--intensities", default="1,2,3,4")
    ap.add_argument("--limit", type=float, default=300)
    ap.add_argument("--log")
    ap.add_argument("--report")
    a = ap.parse_args()
    if a.report:
        for r in sorted(read_log(a.report), key=lambda r: -r["fitness"]):
            print(f"fit {r['fitness']:6.3f}  {r['level']:<9} seeds {r['seeds']}  blasts {r['per_rung']}  "
                  f"petals {r['petals_per_rung']}  win_s {r['win_s']}  {r['genes'] or 'SHIPPED'}")
        return
    seeds = [int(s) for s in a.seeds.split(",")]
    rungs = [int(x) for x in a.intensities.split(",")]

    def run(genes):
        print(f"candidate {genes or 'SHIPPED'}", flush=True)
        row = evaluate(genes, a.level, seeds, a.limit, rungs, a.log)
        append(a.log, row)
        print(f"fit {row['fitness']:6.3f}  {row['per_rung']}", flush=True)

    if a.candidates:
        for genes in json.load(open(a.candidates)):
            run(genes)
    rng = random.Random(a.walk_seed)
    for _ in range(a.walk):
        rows = [r for r in read_log(a.log) if r["level"] == a.level and r["seeds"] == seeds]
        best = max(rows, key=lambda r: r["fitness"])["genes"] if rows else {}
        run(walk_from(best, rng, a.scale))


if __name__ == "__main__":
    main()
