#!/usr/bin/env python3
"""Jackstraw judge: the Thresher's Charge game (JACKSTRAW.md) in the real game, Amoebius headless.

Mirror matches (AI_PLAN step `charge-arcade`): four Threshers 2v2, every seat the mode's own AI hunter
(JackstrawController + JackstrawHunter) at one AI level, on one intensity rung. The race judge runs it through
`"mode": "Jackstraw"` (RaceJudge.cs, the strike-duel combat path): boot, launch on a fixed frame, seat the hulls on two
teams, Ready, and read each seat's CombatPoints (one a strike) and its petals taken (the plan's Charge score,
SILENCE.md section 6). Nothing is modelled. A copy of sentry_judge.py's shape.

The score a search maximises is STRIKES A MINUTE per seat (the game's own points; petals taken are reported beside it).
A match that reaches the strike target ends early ("ended"); "timeout" means nobody did inside --limit.

    python3 Tools/Compute/evaluators/jackstraw_judge.py [--levels Easy,Medium,Hard,Legendary] [--intensities 1,2,3,4]
        [--seeds 1,2] [--limit 300] [--settings '{"aiMissRadius": [5,5,5,5]}'] [--workers 1] [--out r.json]
    python3 Tools/Compute/evaluators/jackstraw_judge.py --report r.json[,r2.json]

--settings overrides JackstrawSettings.asset fields IN MEMORY for the run (nothing is written), so a search scores
candidates side by side. Setup: as regatta_judge.py (.NET 10; the player is built into REGATTA_JUDGE_BIN on first use).
One headless player needs about 10 GB: on a 16 GB machine fly one at a time (REGATTA_JUDGE_WORKERS=1 or --workers 1).
"""
import argparse
import concurrent.futures
import json
import os
import statistics
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import regatta_judge as rj  # noqa: E402  (build, the player runner, the commit)

SETTINGS = "Assets/_SO_Assets/Games/JackstrawSettings.asset"
TEAMS = ("Jade", "Ruby")
LEVELS = ("Easy", "Medium", "Hard", "Legendary")


def judge(levels=LEVELS, intensities=(1, 2, 3, 4), seeds=(1, 2), limit_s=300, settings=None, per_team=2,
          start=None, workers=None, extra_overrides=None):
    rj.build()
    t0 = time.time()
    workdir = tempfile.mkdtemp(prefix="jackstraw-judge-")
    seats = [{"hull": "Thresher", "domain": TEAMS[i % 2]} for i in range(2 * per_team)]
    overrides = list(extra_overrides or [])
    if settings:
        overrides.append({"asset": SETTINGS, "fields": settings})
    jobs = []
    for level in levels:
        for intensity in intensities:
            for seed in seeds:
                spec = {"mode": "Jackstraw", "seats": seats, "seeds": [seed * 1000 + intensity * 100],
                        "limit_s": limit_s, "intensity": intensity, "difficulty": level}
                if start is not None:
                    spec["start"] = start
                if overrides:
                    spec["overrides"] = overrides
                jobs.append((f"{level}_i{intensity}_s{seed}", level, intensity, spec))
    workers = workers or int(os.environ.get("REGATTA_JUDGE_WORKERS", 0)) or 4
    with concurrent.futures.ThreadPoolExecutor(workers) as ex:
        results = list(ex.map(lambda j: rj._run_one(j[3], 900 + 3 * limit_s, workdir, j[0]), jobs))
    out, notes = [], []
    for (tag, level, intensity, _), res in zip(jobs, results):
        notes += res.get("notes", [])
        if not res.get("races"):
            out.append({"match": tag, "level": level, "intensity": intensity, "outcome": "no-result", "seats": []})
        for race in res.get("races", []):
            race["match"], race["level"], race["intensity"] = tag, level, intensity
            out.append(race)
    return {"races": out, "notes": sorted(set(notes)), "wall_s": round(time.time() - t0, 1),
            "engine_commit": rj._commit(), "backend": "amoebius", "limit_s": limit_s, "settings": settings or {},
            "workdir": workdir}


def match_stats(race):
    """Strikes and petals a seat a minute, the match length, and whether it ended at the target."""
    secs = race.get("race_s") or 0
    seats = race.get("seats") or []
    if secs <= 0 or not seats:
        return None
    mins = secs / 60
    zpm = [s.get("points", 0) / mins for s in seats]
    ppm = [s.get("petals_taken", 0) / mins for s in seats]
    return {"zpm": statistics.mean(zpm), "ppm": statistics.mean(ppm), "secs": secs,
            "ended": race.get("outcome") == "ended"}


def score(results):
    """Per (level, rung): mean strikes a seat a minute. The loss a search minimises is -(mean + half the worst rung) over
    the rungs of each level (AI_PLAN rule: scored on I1-I4 at once), averaged over the levels flown."""
    cells = {}
    for result in results:
        for race in result["races"]:
            m = match_stats(race)
            cells.setdefault((race["level"], race["intensity"]), []).append(m["zpm"] if m else 0.0)
    per = {k: statistics.mean(v) for k, v in cells.items()}
    by_level = {}
    for (lv, _), v in per.items():
        by_level.setdefault(lv, []).append(v)
    fit = statistics.mean(statistics.mean(v) + 0.5 * min(v) for v in by_level.values()) if by_level else 0.0
    return fit, per


def table(results):
    rows = {}
    for result in results:
        for race in result["races"]:
            m = match_stats(race)
            r = rows.setdefault((race["level"], race["intensity"]), {"zpm": [], "ppm": [], "won_s": [], "n": 0,
                                                                       "timeouts": 0, "bad": 0})
            r["n"] += 1
            if not m:
                r["bad"] += 1
                continue
            r["zpm"].append(m["zpm"])
            r["ppm"].append(m["ppm"])
            if m["ended"]:
                r["won_s"].append(m["secs"])
            else:
                r["timeouts"] += 1
    order = {lv: i for i, lv in enumerate(LEVELS)}
    lines = ["level      rung  matches  ended  median_end_s  strikes/seat/min  petals/seat/min"]
    for (lv, i) in sorted(rows, key=lambda k: (order.get(k[0], 9), k[1])):
        r = rows[(lv, i)]
        med = f"{statistics.median(r['won_s']):12.0f}" if r["won_s"] else "           -"
        f = lambda xs: f"{statistics.mean(xs):6.2f}" if xs else "     -"
        lines.append(f"{lv:<10} I{i}    {r['n']:7d}  {len(r['won_s']):5d}  {med}  {f(r['zpm']):>16}  {f(r['ppm']):>15}"
                     + (f"  ({r['bad']} no result)" if r["bad"] else ""))
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--levels", default=",".join(LEVELS))
    ap.add_argument("--intensities", default="1,2,3,4")
    ap.add_argument("--seeds", default="1,2")
    ap.add_argument("--limit", type=float, default=300)
    ap.add_argument("--per-team", type=int, default=2)
    ap.add_argument("--settings", help="JSON object of JackstrawSettings fields, set in memory for this run")
    ap.add_argument("--start", help='element start levels ("card" default, "rest" = all 0)')
    ap.add_argument("--workers", type=int, help="player processes at once (default REGATTA_JUDGE_WORKERS or 4)")
    ap.add_argument("--out")
    ap.add_argument("--report", help="comma-separated earlier --out files, pooled")
    a = ap.parse_args()
    if a.report:
        res = [json.load(open(p)) for p in a.report.split(",")]
        print(table(res))
        print(f"fitness {score(res)[0]:.3f}")
        return
    res = judge(a.levels.split(","), [int(x) for x in a.intensities.split(",")], [int(x) for x in a.seeds.split(",")],
                a.limit, json.loads(a.settings) if a.settings else None, a.per_team, a.start, a.workers)
    if a.out:
        json.dump(res, open(a.out, "w"), indent=1)
    print(f"{len(res['races'])} matches, {res['wall_s']} s wall, engine {res['engine_commit']}")
    for n in res["notes"][:8]:
        print("note:", n)
    print(table([res]))
    print(f"fitness {score([res])[0]:.3f}")


if __name__ == "__main__":
    main()
