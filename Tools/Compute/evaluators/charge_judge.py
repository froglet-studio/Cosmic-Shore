#!/usr/bin/env python3
"""Charge judge: ANY hull's Charge arcade game scored on CombatPoints, in the real game (Amoebius headless).

Mirror matches (AI_PLAN step `charge-arcade`, SILENCE.md section 6 stage 1): the game's own hull on every seat, 2v2
(Jade against Ruby), every seat the mode's own AI at one AI level, on one intensity rung. The race judge runs it through
`"combat": true` (RaceJudge.cs, the open combat path: the scene's one MiniGameControllerBase, CombatPoints, the mode's
own point target or --limit). Each seat reports its points, its petals taken (the plan's Charge score) and its hit
counts by class. Nothing is modelled.

The score a search maximises is POINTS A MINUTE per seat (the game's own points; petals taken are reported beside it,
as sentry_judge.py does: at a card start of Charge 0 no hit adds up to a whole petal, so petals cannot score I1).

    python3 Tools/Compute/evaluators/charge_judge.py --game Undertow [--levels Legendary] [--intensities 1,2,3,4]
        [--seeds 1,2] [--limit 180] [--settings '{"aiDashRange": 80}'] [--out r.json]
    python3 Tools/Compute/evaluators/charge_judge.py --report r.json[,r2.json]
    python3 Tools/Compute/evaluators/charge_judge.py --games        (the games this judge knows, and their AI genes)

--settings overrides the game's settings asset fields IN MEMORY for the run (nothing is written). Pod Hunt, Jackstraw,
Riposte and Sentry have their own judge paths (podhunt_judge.py, sentry_judge.py). Setup: as regatta_judge.py (.NET 10;
the player is built into REGATTA_JUDGE_BIN on first use).
"""
import argparse
import concurrent.futures
import json
import os
import re
import statistics
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import regatta_judge as rj  # noqa: E402  (build, the player runner, the commit)

G = "Assets/_SO_Assets/Games/"
TEAMS = ("Jade", "Ruby")
LEVELS = ("Easy", "Medium", "Hard", "Legendary")
# game (its card is ArcadeGame<game>.asset): (the hull that owns it as its Charge game, its settings asset or None)
GAMES = {
    "Shockfront": ("Stoat", G + "ShockfrontSettings.asset"),
    "Undertow": ("Scarab", G + "UndertowSettings.asset"),
    "Corona": ("Manta", G + "CoronaSettings.asset"),
    "Bends": ("Dolphin", G + "BendsSettings.asset"),
    "Kelpwood": ("Angler", G + "KelpwoodSettings.asset"),
    "Flatline": ("BrittleStar", G + "FlatlineSettings.asset"),
    "Standoff": ("Grizzly", G + "StandoffSettings.asset"),
    "Flitstrike": ("Honeyguide", G + "FlitstrikeSettings.asset"),
    "Stingherd": ("Jacks", G + "StingherdSettings.asset"),
    "Marionette": ("JewelWasp", G + "MarionetteSettings.asset"),
    "Larder": ("Shrike", G + "LarderSettings.asset"),
    "CleanerRam": ("Wrasse", G + "CleanerRamSettings.asset"),
    "Snap": ("Goby", None),
    "DogFight": ("Sparrow", None),
    "Railrush": ("Urchin", None),
}
# Never a gene: how much nearer a human counts is a design call about people, and a mirror of AIs cannot score it.
NOT_GENES = {"aiHumanFocus"}


def ai_fields(game):
    """The `ai*` fields of the game's settings asset as shipped: {name: float | [four floats, Easy..Legendary]}."""
    asset = GAMES[game][1]
    if not asset:
        return {}
    out, name = {}, None
    for line in open(os.path.join(rj.ROOT, asset)):
        m = re.match(r"^  (ai\w+):\s*(\S*)\s*$", line)
        if m:
            name = None
            if m.group(2) == "":
                name = m.group(1)
                out[name] = []
            else:
                try:
                    out[m.group(1)] = float(m.group(2))
                except ValueError:
                    pass
            continue
        m = re.match(r"^  - (\S+)\s*$", line)
        if m and name:
            try:
                out[name].append(float(m.group(1)))
            except ValueError:
                out.pop(name, None)
                name = None
            continue
        name = None
    return {k: v for k, v in out.items() if k not in NOT_GENES and (not isinstance(v, list) or len(v) == 4)}


def judge(game, levels=("Legendary",), intensities=(1, 2, 3, 4), seeds=(1, 2), limit_s=180, settings=None, per_team=2,
          start=None, workers=None, extra_overrides=None):
    hull, asset = GAMES[game]
    rj.build()
    t0 = time.time()
    workdir = tempfile.mkdtemp(prefix=f"charge-judge-{game}-")
    seats = [{"hull": hull, "domain": TEAMS[i % 2]} for i in range(2 * per_team)]
    overrides = list(extra_overrides or [])
    if settings:
        if not asset:
            raise ValueError(f"{game} has no settings asset to override")
        overrides.append({"asset": asset, "fields": settings})
    jobs = []
    for level in levels:
        for intensity in intensities:
            for seed in seeds:
                spec = {"mode": game, "combat": True, "seats": seats, "seeds": [seed * 1000 + intensity * 100],
                        "limit_s": limit_s, "intensity": intensity, "difficulty": level}
                if start is not None:
                    spec["start"] = start
                if overrides:
                    spec["overrides"] = overrides
                jobs.append((f"{game}_{level}_i{intensity}_s{seed}", level, intensity, spec))
    workers = workers or int(os.environ.get("REGATTA_JUDGE_WORKERS", 0)) or rj._memory_workers() or 4
    with concurrent.futures.ThreadPoolExecutor(workers) as ex:
        results = list(ex.map(lambda j: rj._run_one(j[3], 600 + 2 * limit_s, workdir, j[0]), jobs))
    out, notes = [], []
    for (tag, level, intensity, _), res in zip(jobs, results):
        notes += res.get("notes", [])
        if not res.get("races"):
            out.append({"match": tag, "level": level, "intensity": intensity, "outcome": "no-result", "seats": []})
        for race in res.get("races", []):
            race["match"], race["level"], race["intensity"] = tag, level, intensity
            out.append(race)
    return {"game": game, "hull": hull, "races": out, "notes": sorted(set(notes)), "wall_s": round(time.time() - t0, 1),
            "engine_commit": rj._commit(), "backend": "amoebius", "limit_s": limit_s, "settings": settings or {},
            "workdir": workdir}


def match_stats(race):
    """Points and petals a seat a minute, the match length, and whether it ended by itself."""
    secs = race.get("race_s") or 0
    seats = race.get("seats") or []
    if secs <= 0 or not seats or race.get("outcome") not in ("ended", "timeout", "finished"):
        return None
    mins = secs / 60
    return {"ppm": statistics.mean(s.get("points", 0) / mins for s in seats),
            "petals": statistics.mean(s.get("petals_taken", 0) / mins for s in seats), "secs": secs,
            "ended": race.get("outcome") == "ended",
            "hits": {k: sum(s.get(k, 0) for s in seats) for k in ("bullet_hits", "strike_hits", "debuff_hits",
                                                                   "missile_hits")}}


def score(results):
    """Per (level, rung): mean points a seat a minute. Fitness = mean over the rungs + half the worst rung (AI_PLAN rule
    2: scored on I1-I4 at once), averaged over the levels flown. A match with no result scores 0."""
    cells = {}
    for result in results:
        for race in result["races"]:
            m = match_stats(race)
            cells.setdefault((race["level"], race["intensity"]), []).append(m["ppm"] if m else 0.0)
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
            r = rows.setdefault((race["level"], race["intensity"]), {"ppm": [], "petals": [], "won_s": [], "n": 0,
                                                                       "bad": 0, "why": set()})
            r["n"] += 1
            if not m:
                r["bad"] += 1
                r["why"].add(str(race.get("outcome")))
                continue
            r["ppm"].append(m["ppm"])
            r["petals"].append(m["petals"])
            if m["ended"]:
                r["won_s"].append(m["secs"])
    order = {lv: i for i, lv in enumerate(LEVELS)}
    lines = ["level      rung  matches  ended  median_end_s  points/seat/min  petals/seat/min"]
    for (lv, i) in sorted(rows, key=lambda k: (order.get(k[0], 9), k[1])):
        r = rows[(lv, i)]
        med = f"{statistics.median(r['won_s']):12.0f}" if r["won_s"] else "           -"
        f = lambda xs: f"{statistics.mean(xs):6.2f}" if xs else "     -"
        lines.append(f"{lv:<10} I{i}    {r['n']:7d}  {len(r['won_s']):5d}  {med}  {f(r['ppm']):>15}  {f(r['petals']):>15}"
                     + (f"  ({r['bad']} no result: {', '.join(sorted(r['why']))})" if r["bad"] else ""))
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--game", choices=sorted(GAMES))
    ap.add_argument("--games", action="store_true")
    ap.add_argument("--levels", default="Legendary")
    ap.add_argument("--intensities", default="1,2,3,4")
    ap.add_argument("--seeds", default="1,2")
    ap.add_argument("--limit", type=float, default=180)
    ap.add_argument("--per-team", type=int, default=2)
    ap.add_argument("--settings", help="JSON object of the game's settings fields, set in memory for this run")
    ap.add_argument("--start", help='element start levels ("card" default, "rest" = all 0)')
    ap.add_argument("--out")
    ap.add_argument("--report", help="comma-separated earlier --out files, pooled")
    a = ap.parse_args()
    if a.games:
        for g in sorted(GAMES):
            print(f"{g:<11} {GAMES[g][0]:<11} {json.dumps(ai_fields(g))}")
        return
    if a.report:
        res = [json.load(open(p)) for p in a.report.split(",")]
        print(table(res))
        print(f"fitness {score(res)[0]:.3f}")
        return
    if not a.game:
        ap.error("--game is required")
    res = judge(a.game, a.levels.split(","), [int(x) for x in a.intensities.split(",")],
                [int(x) for x in a.seeds.split(",")], a.limit, json.loads(a.settings) if a.settings else None,
                a.per_team, a.start)
    if a.out:
        json.dump(res, open(a.out, "w"), indent=1)
    print(f"{a.game}: {len(res['races'])} matches, {res['wall_s']} s wall, engine {res['engine_commit']}")
    for n in res["notes"][:8]:
        print("note:", n)
    print(table([res]))
    print(f"fitness {score([res])[0]:.3f}")


if __name__ == "__main__":
    main()
