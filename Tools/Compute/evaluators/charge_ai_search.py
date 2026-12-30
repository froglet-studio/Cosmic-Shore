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
import time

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


# ---- The seeded search (2026-12-27): one match a process, cached a match, a candidate scored on several seeds --------
# A single seed cannot rank candidates (a Jackstraw candidate at twice the shipped score fell below shipped on a fresh
# seed), so `sweep`, `eval` and `confirm3` fly every candidate on several seeds and compare it with the shipped numbers
# ON THE SAME SEEDS. Each match (label, seed, rung) is one row of DIR/matches.jsonl, so a lost machine loses one match.
# A rung's score is POOLED over its seeds: points summed over the matches, over minutes summed. A match that ends early
# on the game's own point target then counts for the minutes it lasted, and a short lucky match cannot outweigh a long
# one, as a mean of per-match rates would let it.

def match_log(out):
    return os.path.join(out, "matches.jsonl")


def fly(a, label, genes, seed, rung, ladders, ints):
    """One match (cached). Flown again once when the player returns no result."""
    rows = read_log(match_log(a.out))
    for r in rows:
        if (r["label"], r["seed"], r["rung"]) == (label, seed, rung):
            return r
    row = None
    for attempt in range(2):
        res = cj.judge(a.game, [a.level], [rung], [seed], a.limit, to_settings(genes, ladders, ints) if genes else None)
        race = res["races"][0] if res["races"] else {}
        m = cj.match_stats(race)
        row = {"game": a.game, "label": label, "genes": genes, "seed": seed, "rung": rung, "level": a.level,
               "limit_s": a.limit, "outcome": race.get("outcome"), "target": race.get("points_total"),
               "secs": m["secs"] if m else None, "ppm": round(m["ppm"], 4) if m else None,
               "petals": round(m["petals"], 4) if m else None, "hits": m["hits"] if m else None,
               "points": [s.get("points", 0) for s in race.get("seats", [])],
               # When the points land (the match's points summed over the seats, every 5 s): a rate means nothing if
               # they all land in the opening run from the spawn, as Bullrush's did.
               "points_every_5s": [sum(v) for v in zip(*[s.get("points_every_5s", []) for s in race.get("seats", [])])],
               "wall_s": res["wall_s"],
               "engine_commit": res["engine_commit"], "notes": res["notes"][:4], "attempt": attempt + 1}
        if m:
            break
    with open(match_log(a.out), "a") as f:
        f.write(json.dumps(row) + "\n")
    print(f"{label:<28} seed {seed:<4} I{rung}  {row['outcome']}  {row['secs']} s  ppm {row['ppm']}  petals {row['petals']}"
          f"  ({row['wall_s']} s wall)", flush=True)
    return row


def summary(rows, label, seeds, rungs=(1, 2, 3, 4)):
    """A candidate over `seeds`: per rung the pooled points and petals a seat a minute, the composite (mean of the
    rungs + half the worst), the composite of each seed alone, and the mean match length. None while a match is missing
    or has no result."""
    mine = {(r["seed"], r["rung"]): r for r in rows if r["label"] == label and r["seed"] in seeds}
    if any((s, g) not in mine or mine[(s, g)]["ppm"] is None for s in seeds for g in rungs):
        return None

    def pooled(cells, key):
        secs = sum(c["secs"] for c in cells)
        return sum(c[key] * c["secs"] for c in cells) / secs if secs > 0 else 0.0

    def comp(per):
        return statistics.mean(per.values()) + 0.5 * min(per.values())

    per = {g: pooled([mine[(s, g)] for s in seeds], "ppm") for g in rungs}
    pet = {g: pooled([mine[(s, g)] for s in seeds], "petals") for g in rungs}
    each = {s: comp({g: mine[(s, g)]["ppm"] for g in rungs}) for s in seeds}
    cells = [mine[(s, g)] for s in seeds for g in rungs]
    return {"label": label, "genes": cells[0]["genes"], "seeds": list(seeds), "per": per, "petals": pet,
            "composite": comp(per), "petal_composite": comp(pet), "each_seed": each,
            "mean_secs": statistics.mean(c["secs"] for c in cells),
            "ended": sum(1 for c in cells if c["outcome"] == "ended"), "matches": len(cells)}


def swing_of(s):
    """The bar a candidate must clear: how far the same numbers move between single seeds (largest minus smallest)."""
    v = list(s["each_seed"].values())
    return max(v) - min(v) if len(v) > 1 else 0.0


def fly_candidate(a, label, genes, seeds, ladders, ints, deadline, shipped_label="shipped"):
    """Seed by seed. With --drop, a candidate below the shipped numbers on its first seed is flown no further.
    Returns "done", "dropped" or "out-of-time"."""
    rungs = [int(x) for x in a.intensities.split(",")]
    for n, seed in enumerate(seeds):
        for rung in rungs:
            if deadline and time.time() > deadline:
                return "out-of-time"
            fly(a, label, genes, seed, rung, ladders, ints)
        if n == 0 and a.drop and label != shipped_label:
            rows = read_log(match_log(a.out))
            mine, base = summary(rows, label, [seed], rungs), summary(rows, shipped_label, [seed], rungs)
            if mine and base and mine["composite"] < base["composite"]:
                print(f"{label}: {mine['composite']:.3f} on seed {seed}, below shipped {base['composite']:.3f}: dropped", flush=True)
                return "dropped"
    return "done"


def sweep_candidates(shipped, ints, factors):
    out = []
    for k in sorted(shipped):
        lo, hi, _ = box(k, shipped[k])
        for f in factors:
            v = min(hi, max(lo, shipped[k] * f)) if shipped[k] > 0 else min(hi, f / 4.0)
            v = float(round(v)) if k in ints else round(v, 4)
            if v != shipped[k]:
                out.append((f"{k}={fmt(v)}", dict(shipped, **{k: v})))
    return out


def cmd_sweep(a):
    """The shipped numbers on every seed first, then each gene alone at each --factors multiple of its shipped value."""
    shipped, ladders = shipped_genes(a.game)
    ints = int_genes(sorted(shipped))
    os.makedirs(a.out, exist_ok=True)
    seeds = [int(x) for x in a.seeds.split(",")]
    deadline = time.time() + a.budget_min * 60 if a.budget_min else None
    todo = [("shipped", None)] + sweep_candidates(shipped, ints, [float(x) for x in a.factors.split(",")])
    if a.only:
        todo = [t for t in todo if t[0] in a.only.split(",") or t[0] == "shipped"]
    for label, genes in todo:
        state = fly_candidate(a, label, genes, seeds, ladders, ints, deadline)
        if a.after:
            os.system(a.after)
        if state == "out-of-time":
            print("out of time: run the same command again to carry on")
            sys.exit(3)
    cmd_table(a)


def cmd_eval(a):
    """One named candidate (--label, --genes '{"aiDashRange": 90}' over the shipped numbers) on --seeds."""
    shipped, ladders = shipped_genes(a.game)
    ints = int_genes(sorted(shipped))
    os.makedirs(a.out, exist_ok=True)
    genes = dict(shipped, **json.loads(a.genes)) if a.genes else None
    deadline = time.time() + a.budget_min * 60 if a.budget_min else None
    state = fly_candidate(a, a.label, genes, [int(x) for x in a.seeds.split(",")], ladders, ints, deadline)
    if a.after:
        os.system(a.after)
    if state == "out-of-time":
        sys.exit(3)


def labels_in(rows):
    seen = []
    for r in rows:
        if r["label"] not in seen:
            seen.append(r["label"])
    return seen


def cmd_table(a):
    """A markdown table of every candidate against the shipped numbers on the seeds each was flown on."""
    rows = read_log(match_log(a.out))
    rungs = [int(x) for x in a.intensities.split(",")]
    all_seeds = [int(x) for x in a.seeds.split(",")]
    base = summary(rows, "shipped", all_seeds, rungs)
    print("| Candidate | Seeds | Composite | Shipped, same seeds | I1 | I2 | I3 | I4 | Petals I1-I4 | Mean match s | Ended on target | Result |")
    print("|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|")
    for label in labels_in(rows):
        flown = [s for s in all_seeds if summary(rows, label, [s], rungs)]
        if not flown:
            continue
        s, b = summary(rows, label, flown, rungs), summary(rows, "shipped", flown, rungs)
        if label == "shipped":
            verdict = f"the bar: single seeds {', '.join(f'{v:.2f}' for v in s['each_seed'].values())}, swing {swing_of(s):.2f}"
        elif not b:
            verdict = "shipped not flown on these seeds yet"
        elif len(flown) < len(all_seeds):
            verdict = "dropped after its first seed" if s["composite"] < b["composite"] else "in flight"
        else:
            bar = swing_of(base) if base else 0.0
            lost = [f"I{g}" for g in rungs if s["per"][g] < b["per"][g]]
            verdict = ("beats shipped by more than the swing" if s["composite"] - b["composite"] > bar else
                       "inside the swing" if s["composite"] >= b["composite"] else "below shipped") + \
                      (f"; loses {', '.join(lost)}" if lost else "")
        print(f"| `{label}` | {','.join(map(str, flown))} | {s['composite']:.2f} | {b['composite']:.2f} | " if b else
              f"| `{label}` | {','.join(map(str, flown))} | {s['composite']:.2f} | - | ", end="")
        print(" | ".join(f"{s['per'][g]:.2f}" for g in rungs) + " | " + " / ".join(f"{s['petals'][g]:.2f}" for g in rungs)
              + f" | {s['mean_secs']:.0f} | {s['ended']} of {s['matches']} | {verdict} |")


def cmd_confirm3(a):
    """--label (flown in the search) against the untouched asset on FRESH --seeds, the same seeds for both. A winner
    beats shipped on the composite by more than the larger of the two swings (the search's and this control's) and
    loses no rung."""
    shipped, ladders = shipped_genes(a.game)
    ints = int_genes(sorted(shipped))
    rows = read_log(match_log(a.out))
    genes = next((r["genes"] for r in rows if r["label"] == a.label), None)
    if not genes:
        sys.exit(f"no candidate {a.label!r} in {match_log(a.out)}")
    seeds = [int(x) for x in a.seeds.split(",")]
    rungs = [int(x) for x in a.intensities.split(",")]
    deadline = time.time() + a.budget_min * 60 if a.budget_min else None
    a.drop = False
    for label, g in (("shipped", None), (a.label, genes)):
        if fly_candidate(a, label, g, seeds, ladders, ints, deadline) == "out-of-time":
            sys.exit(3)
        if a.after:
            os.system(a.after)
    rows = read_log(match_log(a.out))
    c, w = summary(rows, "shipped", seeds, rungs), summary(rows, a.label, seeds, rungs)
    search_seeds = sorted({r["seed"] for r in rows if r["label"] == "shipped"} - set(seeds))
    prior = summary(rows, "shipped", search_seeds, rungs) if search_seeds else None
    bar = max(swing_of(c), swing_of(prior) if prior else 0.0)
    lost = [f"I{g}" for g in rungs if w["per"][g] < c["per"][g]]
    won = w["composite"] - c["composite"] > bar and not lost
    print(f"control {c['composite']:.3f} (single seeds {[round(v, 2) for v in c['each_seed'].values()]})")
    print(f"winner  {w['composite']:.3f} (single seeds {[round(v, 2) for v in w['each_seed'].values()]})")
    print(f"bar (seed swing) {bar:.3f}; rungs lost: {', '.join(lost) or 'none'}")
    print("CONFIRMED" if won else "NOT CONFIRMED")
    json.dump({"label": a.label, "genes": genes, "confirmed": won, "seeds": seeds, "bar": bar, "control": c, "winner": w,
               "lost": lost}, open(os.path.join(a.out, "confirm.json"), "w"), indent=1)
    sys.exit(0 if won else 4)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["run", "confirm", "report", "write", "sweep", "eval", "table", "confirm3"])
    ap.add_argument("--game", choices=sorted(cj.GAMES))
    ap.add_argument("--out", required=True)
    ap.add_argument("--walk", type=int, default=8)
    ap.add_argument("--walk-seed", type=int, default=7)
    ap.add_argument("--scale", type=float, default=0.25)
    ap.add_argument("--level", default="Legendary")
    ap.add_argument("--seeds", default="1")
    ap.add_argument("--intensities", default="1,2,3,4")
    ap.add_argument("--limit", type=float, default=150)
    ap.add_argument("--factors", default="0.5,2", help="sweep: each gene at these multiples of its shipped value")
    ap.add_argument("--only", help="sweep: only these candidate labels (comma-separated)")
    ap.add_argument("--drop", action="store_true", help="fly a candidate no further when it is below shipped on its first seed")
    ap.add_argument("--label", help="eval, confirm3: the candidate's name")
    ap.add_argument("--genes", help="eval: JSON of the genes that differ from shipped")
    ap.add_argument("--budget-min", type=float, default=0, help="start no new match after this many minutes (exit 3)")
    ap.add_argument("--after", help="a shell command run after every candidate (a results table, a push)")
    a = ap.parse_args()
    if a.cmd not in ("report", "table") and not a.game:
        ap.error("--game is required")
    {"run": cmd_run, "confirm": cmd_confirm, "report": cmd_report, "write": cmd_write, "sweep": cmd_sweep,
     "eval": cmd_eval, "table": cmd_table, "confirm3": cmd_confirm3}[a.cmd](a)


if __name__ == "__main__":
    main()
