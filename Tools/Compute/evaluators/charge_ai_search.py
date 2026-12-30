#!/usr/bin/env python3
"""Search a hull's Charge AI in its OWN Charge game (never Broadside or another arena game).

Plan step: charge-arcade (Docs/AI_SYSTEM/ai_plan.json; SILENCE.md section 6 stage 1, mirror matches). The judge is
charge_judge.judge (the real game, Amoebius headless). The genome is the `ai*` fields of the game's settings asset
(charge_judge.ai_fields; aiHumanFocus is never a gene). A per-level ladder contributes its Legendary value, written to
every index in memory for the run, so one candidate is one set of numbers flown at one AI level on I1-I4 at once, as
sentry_search.py does. Fitness = mean points a seat a minute over the rungs + half the worst rung.

The first candidate is always the shipped numbers (AI_PLAN rule 3: grow from every genome); a seeded walk then moves
one to three genes of the best so far. Every evaluation is appended to DIR/evals.jsonl, so a search can be stopped,
resumed and read at any time. Nothing is written to the project until `write`.

    charge_ai_search.py run     --game Undertow --out DIR [--walk 8 --seeds 1 --limit 150 --intensities 1,2,3,4]
    charge_ai_search.py confirm --game Undertow --out DIR [--seeds 3,4 --limit 180]   (best against shipped, fresh seeds)
    charge_ai_search.py report  --out DIR
    charge_ai_search.py write   --game Undertow --out DIR    (the confirmed winner into the asset: ladders at Legendary)
"""
import argparse
import json
import math
import os
import random
import re
import statistics
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import charge_judge as cj  # noqa: E402

UNIT = ("Chance", "Choosiness", "Fraction")  # genes that live in 0..1


def int_genes(names):
    """Genes declared `int` in the game's C# (a float written into an int field would not load)."""
    found = set()
    pat = re.compile(r"\bint(\[\])?\s+(%s)\b" % "|".join(map(re.escape, names))) if names else None
    top = os.path.join(cj.rj.ROOT, "Assets", "_Scripts", "Controller", "Arcade")
    for d, _, files in os.walk(top):
        for f in files:
            if f.endswith("SO.cs"):
                for m in pat.finditer(open(os.path.join(d, f), errors="ignore").read()) if pat else ():
                    found.add(m.group(2))
    return found


def shipped_genes(game):
    """{gene: its shipped Legendary value} and the set of genes that are per-level ladders."""
    fields = cj.ai_fields(game)
    return {k: (v[3] if isinstance(v, list) else v) for k, v in fields.items()}, {k for k, v in fields.items()
                                                                                  if isinstance(v, list)}


def box(name, shipped):
    if any(u in name for u in UNIT) and 0 <= shipped <= 1:
        return 0.0, 1.0, False
    if shipped <= 0:
        return 0.0, 1.0, False
    return shipped / 3.0, shipped * 3.0, True


def mutate(best, shipped, ints, rng, scale):
    g = dict(best)
    names = sorted(shipped)
    for k in rng.sample(names, k=min(len(names), rng.randint(1, 3))):
        lo, hi, log = box(k, shipped[k])
        if log:
            v = math.exp(min(math.log(hi), max(math.log(lo), math.log(max(g[k], 1e-6)) + rng.gauss(0, scale * math.log(hi / lo)))))
        else:
            v = min(hi, max(lo, g[k] + rng.gauss(0, scale * (hi - lo))))
        g[k] = float(max(0, round(v))) if k in ints else round(v, 4)
    return g


def to_settings(genes, ladders, ints):
    cast = lambda k, v: int(round(v)) if k in ints else float(v)
    return {k: ([cast(k, v)] * 4 if k in ladders else cast(k, v)) for k, v in genes.items()}


def evaluate(game, genes, ladders, ints, level, seeds, limit_s, intensities, label):
    res = cj.judge(game, [level], intensities, seeds, limit_s, to_settings(genes, ladders, ints) if genes else None)
    fit, per = cj.score([res])
    cells = {}
    for race in res["races"]:
        m = cj.match_stats(race)
        cells.setdefault(race["intensity"], []).append(
            {"seed": race.get("seed"), "outcome": race.get("outcome"), "ppm": round(m["ppm"], 3) if m else None,
             "petals": round(m["petals"], 3) if m else None, "secs": m["secs"] if m else None})
    return {"game": game, "label": label, "genes": genes, "level": level, "seeds": list(seeds), "limit_s": limit_s,
            "fitness": round(fit, 3), "per_rung": {f"I{k[1]}": round(v, 3) for k, v in sorted(per.items(), key=lambda kv: kv[0][1])},
            "matches": cells, "notes": res["notes"][:6], "wall_s": res["wall_s"], "engine_commit": res["engine_commit"]}


def log_row(path, row):
    with open(path, "a") as f:
        f.write(json.dumps(row) + "\n")
    print(f"{row['label']:<10} fit {row['fitness']:7.3f}  {row['per_rung']}  {row['genes']}  ({row['wall_s']} s)", flush=True)


def read_log(path):
    return [json.loads(l) for l in open(path) if l.strip()] if os.path.exists(path) else []


def best_of(rows, kind="search"):
    rows = [r for r in rows if r.get("kind", "search") == kind]
    return max(rows, key=lambda r: r["fitness"]) if rows else None


def cmd_run(a):
    shipped, ladders = shipped_genes(a.game)
    ints = int_genes(sorted(shipped))
    log = os.path.join(a.out, "evals.jsonl")
    os.makedirs(a.out, exist_ok=True)
    seeds = [int(x) for x in a.seeds.split(",")]
    rungs = [int(x) for x in a.intensities.split(",")]
    rows = read_log(log)
    if not any(r["label"] == "shipped" and r.get("kind", "search") == "search" for r in rows):
        # The shipped numbers at the searched level, each ladder flat at its Legendary value (what a candidate is).
        row = evaluate(a.game, shipped, ladders, ints, a.level, seeds, a.limit, rungs, "shipped")
        row["kind"] = "search"
        log_row(log, row)
        rows.append(row)
    if not shipped:
        print(f"{a.game} has no ai* genes in a settings asset: baseline only")
        return
    rng = random.Random(a.walk_seed + len(rows))
    for i in range(a.walk):
        best = best_of(rows)
        cand = mutate(best["genes"], shipped, ints, rng, a.scale)
        if any(r["genes"] == cand for r in rows):
            continue
        row = evaluate(a.game, cand, ladders, ints, a.level, seeds, a.limit, rungs, f"walk{len(rows)}")
        row["kind"] = "search"
        log_row(log, row)
        rows.append(row)
    b = best_of(rows)
    print(f"best so far: {b['label']} fit {b['fitness']}  {b['genes']}")


def cmd_confirm(a):
    shipped, ladders = shipped_genes(a.game)
    ints = int_genes(sorted(shipped))
    log = os.path.join(a.out, "evals.jsonl")
    rows = read_log(log)
    best = best_of(rows)
    if not best:
        sys.exit("no search rows to confirm")
    seeds = [int(x) for x in a.seeds.split(",")]
    rungs = [int(x) for x in a.intensities.split(",")]
    out = []
    # The negative control is the asset exactly as shipped (no override at all), on the same fresh seeds.
    for label, genes in (("control", None), ("winner", best["genes"])):
        if label == "winner" and best["label"] == "shipped":
            print("the search found nothing better than the shipped numbers: nothing to confirm")
            break
        row = evaluate(a.game, genes, ladders, ints, a.level, seeds, a.limit, rungs, label)
        row["kind"] = "confirm"
        log_row(log, row)
        out.append(row)
    if len(out) == 2:
        c, w = out
        swing = statistics.pstdev([m["ppm"] or 0 for r in (c, w) for cell in r["matches"].values() for m in cell]) if seeds else 0
        print(f"control {c['fitness']} -> winner {w['fitness']}  ({(w['fitness'] / c['fitness'] - 1) * 100:+.0f}%)"
              if c["fitness"] > 0 else f"control {c['fitness']} -> winner {w['fitness']}")
        print(f"spread of single matches (all cells): {swing:.2f} points a seat a minute")
        lost = [k for k in c["per_rung"] if w["per_rung"].get(k, 0) < c["per_rung"][k]]
        print("rungs the winner loses: " + (", ".join(lost) or "none"))


def cmd_report(a):
    rows = read_log(os.path.join(a.out, "evals.jsonl"))
    for r in sorted(rows, key=lambda r: (r.get("kind", "search"), -r["fitness"])):
        print(f"{r.get('kind', 'search'):<8} {r['label']:<10} fit {r['fitness']:7.3f}  seeds {r['seeds']}  {r['per_rung']}  {r['genes']}")


def fmt(v):
    return str(int(v)) if float(v).is_integer() else repr(round(float(v), 4))


def cmd_write(a):
    """The winner's genes into the settings asset: a ladder's Legendary entry (its fourth), a scalar whole."""
    shipped, ladders = shipped_genes(a.game)
    rows = read_log(os.path.join(a.out, "evals.jsonl"))
    best = best_of(rows)
    if not best or best["label"] == "shipped":
        sys.exit("no winner to write")
    path = os.path.join(cj.rj.ROOT, cj.GAMES[a.game][1])
    lines = open(path).read().split("\n")
    changed = []
    i = 0
    while i < len(lines):
        m = re.match(r"^  (ai\w+):\s*(\S*)\s*$", lines[i])
        if m and m.group(1) in best["genes"] and best["genes"][m.group(1)] != shipped[m.group(1)]:
            name, new = m.group(1), fmt(best["genes"][m.group(1)])
            if name in ladders:
                assert lines[i + 4].startswith("  - "), f"{name}: not a four-entry ladder"
                lines[i + 4] = "  - " + new
            else:
                lines[i] = f"  {name}: {new}"
            changed.append(f"{name} {fmt(shipped[name])} -> {new}")
        i += 1
    open(path, "w").write("\n".join(lines))
    print(f"{cj.GAMES[a.game][1]}: " + ("; ".join(changed) or "nothing differed"))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["run", "confirm", "report", "write"])
    ap.add_argument("--game", choices=sorted(cj.GAMES))
    ap.add_argument("--out", required=True)
    ap.add_argument("--walk", type=int, default=8)
    ap.add_argument("--walk-seed", type=int, default=7)
    ap.add_argument("--scale", type=float, default=0.25)
    ap.add_argument("--level", default="Legendary")
    ap.add_argument("--seeds", default="1")
    ap.add_argument("--intensities", default="1,2,3,4")
    ap.add_argument("--limit", type=float, default=150)
    a = ap.parse_args()
    if a.cmd != "report" and not a.game:
        ap.error("--game is required")
    {"run": cmd_run, "confirm": cmd_confirm, "report": cmd_report, "write": cmd_write}[a.cmd](a)


if __name__ == "__main__":
    main()
