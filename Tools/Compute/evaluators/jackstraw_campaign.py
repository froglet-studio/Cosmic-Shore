#!/usr/bin/env python3
"""The long Jackstraw hunter search (AI_PLAN step `charge-arcade`), resumable: one (candidate, seed) unit at a time.

A unit is one set of hunter genes at one AI level on I1-I4, one seed, one match a rung (jackstraw_judge, one player a
process). Units come from a plan: the shipped level on --seeds first, then the one-gene sweep (jackstraw_search.SWEEP)
on the first seed; a candidate below the shipped composite on that seed is dropped, the others fly the remaining
seeds. --extra adds named candidates ('{"name": {"gene": value}}' laid over the shipped genes), --only restricts the
run to those names (a confirm: --only shipped,<winner> --seeds 101,102,103). Every finished unit is appended to --log
and, with --doc, the compact results table between the markers in JACKSTRAW.md is rewritten, committed and pushed, so
a lost machine loses one unit at most. The run stops starting units after --budget-min minutes; run it again to go on.

    python3 Tools/Compute/evaluators/jackstraw_campaign.py --log c.jsonl --doc [--budget-min 80] [--limit 300]
    python3 Tools/Compute/evaluators/jackstraw_campaign.py --log c.jsonl --table
"""
import argparse
import json
import os
import statistics
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jackstraw_judge as jj  # noqa: E402
import jackstraw_search as js  # noqa: E402

DOC = "Assets/_Scripts/Controller/Arcade/JACKSTRAW.md"
BEGIN, END = "<!-- jackstraw-campaign:begin -->", "<!-- jackstraw-campaign:end -->"
TRAILER = ("Plan step: charge-arcade\nAffects: Yash's Jackstraw AI (docs only, no game change)\n\n"
           "Co-authored-by: YsKhan61 <30847550+YsKhan61@users.noreply.github.com>")


def fly(genes, level, seed, limit_s):
    """One unit. A match with no result is flown again once; the row says how many are still missing."""
    cells = {}
    todo = [1, 2, 3, 4]
    for _ in range(2):
        if not todo:
            break
        res = jj.judge([level], todo, (seed,), limit_s, js.to_settings(genes), workers=1)
        for race in res["races"]:
            m = jj.match_stats(race)
            if m:
                cells[race["intensity"]] = m
        todo = [i for i in todo if i not in cells]
    spm = {i: cells[i]["zpm"] if i in cells else 0.0 for i in (1, 2, 3, 4)}
    vals = list(spm.values())
    return {"strikes": {f"I{i}": round(v, 3) for i, v in spm.items()},
            "petals": {f"I{i}": round(cells[i]["ppm"], 3) for i in cells},
            "mean": round(statistics.mean(vals), 3), "composite": round(statistics.mean(vals) + 0.5 * min(vals), 3),
            "ended": sum(1 for m in cells.values() if m["ended"]), "missing": len(todo),
            "engine_commit": jj.rj._commit()}


def read(path):
    return [json.loads(l) for l in open(path) if l.strip()] if os.path.exists(path) else []


def table(rows, limit_s):
    by = {}
    for r in rows:
        by.setdefault(r["name"], []).append(r)
    lines = [f"Legendary, {limit_s:.0f} s matches (or to the target), one match a rung, strikes a seat a minute; "
             "petals = petals taken a seat a minute, mean of the rungs.", "",
             "| Candidate | Seed | I1 | I2 | I3 | I4 | mean | composite | petals | ended | note |",
             "|---|---|---|---|---|---|---|---|---|---|---|"]
    for name, rs in by.items():
        for r in sorted(rs, key=lambda r: r["seed"]):
            s = r["strikes"]
            pet = statistics.mean(r["petals"].values()) if r["petals"] else 0.0
            note = "; ".join(x for x in (f"{r['missing']} no result" if r["missing"] else "", r.get("note", "")) if x)
            lines.append(f"| {name} | {r['seed']} | {s['I1']:.2f} | {s['I2']:.2f} | {s['I3']:.2f} | {s['I4']:.2f} | "
                         f"{r['mean']:.2f} | {r['composite']:.3f} | {pet:.2f} | {r['ended']} of 4 | {note} |")
        if len(rs) > 1:
            comps = [r["composite"] for r in rs]
            lines.append(f"| **{name}, {len(rs)} seeds** | | | | | | {statistics.mean(r['mean'] for r in rs):.2f} | "
                         f"**{statistics.mean(comps):.3f}** | | | swing {max(comps) - min(comps):.3f} |")
    return "\n".join(lines)


def publish(rows, limit_s, what):
    path = os.path.join(jj.rj.ROOT, DOC)
    text = open(path).read()
    a, b = text.index(BEGIN) + len(BEGIN), text.index(END)
    open(path, "w").write(text[:a] + "\n" + table(rows, limit_s) + "\n" + text[b:])
    run = lambda *c: subprocess.run(["git", "-C", jj.rj.ROOT, *c], capture_output=True, text=True)
    run("add", DOC)
    run("commit", "-m", f"docs(ai): Jackstraw search results, {what}\n\n{TRAILER}")
    for wait in (0, 5, 20):
        time.sleep(wait)
        if run("push", "-u", "origin", "HEAD").returncode == 0:
            break


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--log", required=True)
    ap.add_argument("--level", default="Legendary")
    ap.add_argument("--seeds", default="1,2,3")
    ap.add_argument("--limit", type=float, default=300)
    ap.add_argument("--budget-min", type=float, default=80)
    ap.add_argument("--extra", help="JSON object name -> partial genes, flown after the sweep")
    ap.add_argument("--only", help="comma-separated candidate names; the rest of the plan is skipped")
    ap.add_argument("--no-sweep", action="store_true")
    ap.add_argument("--doc", action="store_true", help="rewrite the table in JACKSTRAW.md, commit and push per unit")
    ap.add_argument("--table", action="store_true")
    a = ap.parse_args()
    if a.table:
        print(table(read(a.log), a.limit))
        return
    seeds = [int(s) for s in a.seeds.split(",")]
    base = js.shipped_genes(a.level)
    plan = [("shipped", {})]
    if not a.no_sweep:
        plan += [(f"{k} {v:g}", {k: float(v)}) for k, vs in js.SWEEP.items() for v in vs if float(v) != base[k]]
    plan += list(json.loads(a.extra).items()) if a.extra else []
    if a.only:
        plan = [p for p in plan if p[0] in a.only.split(",")]
    t0 = time.time()
    # The shipped level on every seed first (its swing is the bar), then every candidate's first seed, then the rest.
    for pass_plan, pass_seeds in ((plan[:1], seeds), (plan, seeds[:1]), (plan, seeds[1:])):
        for name, genes in pass_plan:
            for seed in pass_seeds:
                rows = read(a.log)
                have = {(r["name"], r["seed"]): r for r in rows}
                if (name, seed) in have:
                    continue
                first, ship = have.get((name, seeds[0])), have.get(("shipped", seeds[0]))
                if name != "shipped" and seed != seeds[0] and (not first or not ship
                                                               or first["composite"] < ship["composite"]):
                    continue  # dropped: below the shipped level on the first seed
                if (time.time() - t0) / 60 > a.budget_min:
                    print("budget spent; run again to go on", flush=True)
                    return
                row = {"name": name, "seed": seed, "genes": genes, "limit_s": a.limit, **fly({**base, **genes},
                                                                                             a.level, seed, a.limit)}
                if name != "shipped" and seed == seeds[0] and ship and row["composite"] < ship["composite"]:
                    row["note"] = "dropped: below shipped on this seed"
                with open(a.log, "a") as f:
                    f.write(json.dumps(row) + "\n")
                print(f"{name} seed {seed}: {row['strikes']} composite {row['composite']}", flush=True)
                if a.doc:
                    publish(read(a.log), a.limit, f"{name} seed {seed}")
    print("plan complete", flush=True)


if __name__ == "__main__":
    main()
