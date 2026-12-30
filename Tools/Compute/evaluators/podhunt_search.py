#!/usr/bin/env python3
"""Hand search for Pod Hunt's AI hunter (AI_PLAN step `charge-arcade`, elemental loop step 3 for the Orca's Charge).

Each candidate is one set of PodHuntSettings `ai*` genes, flown at ONE AI level on the rungs asked for (a ladder gene is
written to every index of its ladder in memory, so the level only picks the platform's own AIPilot skill; a scalar gene
is written as it is) with Orcas 2v2, every seat the mode's own AI. Score: blasts (CombatPoints) a seat a minute per
rung; fitness = mean over the rungs + half the worst rung. Also reported: petals taken a seat a minute (the plan's
Charge score, SILENCE.md section 6) and the time to win. The empty candidate {} is the shipped asset (no override).
Candidates come from a JSON list (--candidates) or a seeded random walk round the best so far (--walk N). Every match
is appended to --log as it lands ("kind": "match") and every candidate when its rungs are done ("kind": "candidate"),
so a search can be stopped and read (--report, --markdown) at any time, and started again with the same command: a
match or a candidate already in the log is not flown twice. --drop stops a candidate after its first seed when it is
under the shipped asset's score on that seed.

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
           "aiRefuelBelowMissiles": 2.0, "aiShelfLoopRadius": 160.0, "aiShelfLoopPoints": 6}
BOX = {"aiRetargetSeconds": (0.2, 3.0), "aiScanRange": (300.0, 2000.0), "aiStandoff": (60.0, 400.0),
       "aiLeadSeconds": (0.0, 2.0), "aiRefuelBelowMissiles": (0.0, 3.0), "aiShelfLoopRadius": (60.0, 320.0),
       "aiShelfLoopPoints": (3, 10)}
LADDERS = {"aiRetargetSeconds", "aiScanRange", "aiStandoff", "aiLeadSeconds", "aiRefuelBelowMissiles"}
INTS = {"aiShelfLoopPoints"}


def to_overrides(genes):
    if not genes:
        return None
    fields = {k: ([float(v)] * 4 if k in LADDERS else (int(v) if k in INTS else float(v))) for k, v in genes.items()}
    return [{"asset": SETTINGS, "fields": fields}]


def match_row(race, genes, level, seed, limit_s):
    secs = race.get("race_s") or 0
    seats = race.get("seats") or []
    mins = secs / 60 if secs > 0 else 0
    per = lambda key: round(statistics.mean(s.get(key, 0) for s in seats) / mins, 3) if mins and seats else 0.0
    return {"kind": "match", "genes": genes, "level": level, "seed": seed, "intensity": race["intensity"],
            "limit_s": limit_s, "outcome": race.get("outcome"), "secs": round(secs, 1), "bpm": per("points"),
            "ppm": per("petals_taken"), "points": [s.get("points", 0) for s in seats],
            "petals": [s.get("petals_taken", 0) for s in seats]}


def key(genes):
    return json.dumps(genes, sort_keys=True)


def fly(genes, level, seed, intensity, limit_s, log):
    """One match, one process. A match already in the log (same genes, level, seed, rung, limit) is reused, so a
    stopped search carries on where it was. A match with no result is flown once more before it counts as zero."""
    for m in read_log(log, "match"):
        if (key(m["genes"]), m["level"], m["seed"], m["intensity"], m.get("limit_s")) == \
                (key(genes), level, seed, intensity, limit_s) and m["outcome"] in ("ended", "timeout"):
            return m
    for attempt in (1, 2):
        res = pj.judge(2, 1, [intensity], limit_s, seed, to_overrides(genes), difficulty=level, workers=1)
        row = (match_row(res["races"][0], genes, level, seed, limit_s) if res["races"] else
               {"kind": "match", "genes": genes, "level": level, "seed": seed, "intensity": intensity,
                "limit_s": limit_s, "outcome": "no-result", "secs": 0, "bpm": 0.0, "ppm": 0.0})
        row["wall_s"], row["engine_commit"] = res["wall_s"], res["engine_commit"]
        append(log, row)
        print(f"  I{intensity} seed {seed}: {row['outcome']} {row['secs']} s, blasts/seat/min {row['bpm']}, "
              f"petals/seat/min {row['ppm']}, wall {res['wall_s']} s", flush=True)
        if row["outcome"] in ("ended", "timeout"):
            break
    return row


def composite(per_rung):
    return statistics.mean(per_rung) + 0.5 * min(per_rung)


def summarise(genes, level, limit_s, intensities, matches, dropped=False):
    seeds = sorted({m["seed"] for m in matches})
    rung = lambda i, f: statistics.mean(m[f] for m in matches if m["intensity"] == i)
    by_seed = {s: composite([m["bpm"] for m in matches if m["seed"] == s]) for s in seeds}
    return {"kind": "candidate", "genes": genes, "level": level, "seeds": seeds, "limit_s": limit_s,
            "fitness": round(composite([rung(i, "bpm") for i in intensities]), 3),
            "fitness_by_seed": {str(s): round(v, 3) for s, v in by_seed.items()},
            "per_rung": {f"I{i}": round(rung(i, "bpm"), 3) for i in intensities},
            "petals_per_rung": {f"I{i}": round(rung(i, "ppm"), 3) for i in intensities},
            "win_s": {f"I{i}": [m["secs"] for m in matches if m["intensity"] == i and m["outcome"] == "ended"]
                      for i in intensities},
            "dropped": dropped}


def evaluate(genes, level, seeds, limit_s, intensities, log, drop_below=None):
    """Seeds outside, rungs inside. With drop_below, a candidate whose first seed scores under it on the rungs flown is
    dropped there: its other seeds are not flown."""
    matches = []
    for n, seed in enumerate(seeds):
        matches += [fly(genes, level, seed, i, limit_s, log) for i in intensities]
        if n == 0 and drop_below is not None and len(seeds) > 1 and \
                composite([m["bpm"] for m in matches]) < drop_below:
            return summarise(genes, level, limit_s, intensities, matches, dropped=True)
    return summarise(genes, level, limit_s, intensities, matches)


def shipped_first_seed(log, level, seed, limit_s, intensities):
    rows = [m for m in read_log(log, "match") if not m["genes"] and m["level"] == level and m["seed"] == seed
            and m.get("limit_s") == limit_s and m["outcome"] in ("ended", "timeout")]
    got = {m["intensity"]: m["bpm"] for m in rows}
    return composite([got[i] for i in intensities]) if all(i in got for i in intensities) else None


def markdown(log):
    """The compact table for PODHUNT.md: the latest row of each candidate at each (level, seeds, limit)."""
    latest = {}
    for r in read_log(log):
        latest[(key(r["genes"]), r["level"], tuple(r["seeds"]), r["limit_s"])] = r
    out = ["| Candidate | Seeds | Match | Composite (by seed) | Blasts a seat a minute I1 / I2 / I3 / I4 | "
           "Petals a seat a minute I1 / I2 / I3 / I4 | Won (s) |", "|---|---|---|---|---|---|---|"]
    for r in latest.values():
        name = ", ".join(f"`{k}` {v}" for k, v in sorted(r["genes"].items())) or "shipped"
        wins = "; ".join(f"{k} {', '.join(str(round(x)) for x in v)}" for k, v in r["win_s"].items() if v) or "none"
        by = ", ".join(f"{v}" for v in r.get("fitness_by_seed", {}).values())
        out.append(f"| {name}{' (dropped after its first seed)' if r.get('dropped') else ''} | "
                   f"{', '.join(map(str, r['seeds']))} | {r['limit_s']:.0f} s | **{r['fitness']}** ({by}) | "
                   f"{' / '.join(str(v) for v in r['per_rung'].values())} | "
                   f"{' / '.join(str(v) for v in r['petals_per_rung'].values())} | {wins} |")
    return "\n".join(out)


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
    ap.add_argument("--markdown", help="print the compact table of a log, for PODHUNT.md")
    ap.add_argument("--drop", action="store_true", help="drop a candidate under shipped's first-seed score after "
                    "its own first seed (shipped must be in the log on the same seed and limit)")
    a = ap.parse_args()
    if a.markdown:
        print(markdown(a.markdown))
        return
    if a.report:
        for r in sorted(read_log(a.report), key=lambda r: -r["fitness"]):
            print(f"fit {r['fitness']:6.3f}  {r['level']:<9} seeds {r['seeds']}  blasts {r['per_rung']}  "
                  f"petals {r['petals_per_rung']}  win_s {r['win_s']}  {r['genes'] or 'SHIPPED'}")
        return
    seeds = [int(s) for s in a.seeds.split(",")]
    rungs = [int(x) for x in a.intensities.split(",")]

    def run(genes):
        print(f"candidate {genes or 'SHIPPED'}", flush=True)
        done = [r for r in read_log(a.log) if key(r["genes"]) == key(genes) and r["level"] == a.level
                and r["limit_s"] == a.limit and (r["seeds"] == seeds or r.get("dropped"))]
        if done:
            return
        bar = shipped_first_seed(a.log, a.level, seeds[0], a.limit, rungs) if a.drop and genes else None
        row = evaluate(genes, a.level, seeds, a.limit, rungs, a.log, bar)
        append(a.log, row)
        print(f"fit {row['fitness']:6.3f}  {row['per_rung']}{'  DROPPED' if row['dropped'] else ''}", flush=True)

    if a.candidates:
        for genes in json.load(open(a.candidates)):
            run(genes)
    rng = random.Random(a.walk_seed)
    for _ in range(a.walk):
        rows = [r for r in read_log(a.log) if r["level"] == a.level and r["seeds"] == seeds and r["limit_s"] == a.limit]
        best = max(rows, key=lambda r: r["fitness"])["genes"] if rows else {}
        run(walk_from(best, rng, a.scale))


if __name__ == "__main__":
    main()
