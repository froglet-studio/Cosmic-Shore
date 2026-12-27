#!/usr/bin/env python3
"""The Bullrush AI search as one resumable run (AI_PLAN step `charge-arcade`), sized to what 2026-12-27 measured:
a candidate that doubled shipped on one seed fell below it on the next, so every candidate is flown on three seeds.

Phases, each resumable (every match is appended to --state as it lands; a restart flies only what is missing):

    baseline   shipped, Legendary, I1-I4, seeds 1,2,3. The swing (highest minus lowest per-seed composite) is the bar.
    sweeps     the sweeps, seed 1 first; a candidate not above shipped's mean composite on it is dropped there.
    walk       --walk N seeded steps round the best, only if the best beats shipped's mean by more than the swing.
    confirm    the best and shipped on fresh seeds 101,102,103. A winner beats shipped by more than the swing on the
               composite and loses no rung.

Composite of one seed = mean gores a seat a minute over I1-I4 + half the worst rung. Petals taken a seat a minute are
logged beside it (the plan's Charge score). One match a process, one process at a time (about 10 GB each).

    python3 Tools/Compute/evaluators/bullrush_campaign.py --state DIR/state.jsonl [--phase baseline|sweeps|walk|confirm|all]
        [--doc] [--push]

--doc rewrites the results table in BULLRUSH.md (between the bullrush-search markers) after every candidate; --push
commits and pushes that table. Nothing is written to BullrushSettings.asset: a winner is written by hand through
Tools/Build/author_bullrush_assets.py.
"""
import argparse
import json
import os
import random
import statistics
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, HERE)
import bullrush_judge as bj  # noqa: E402
import bullrush_search as bs  # noqa: E402

DOC = os.path.join(ROOT, "Assets/_Scripts/Controller/Arcade/BULLRUSH.md")
BEGIN, END = "<!-- bullrush-search:begin -->", "<!-- bullrush-search:end -->"
LEVEL, RUNGS, SEEDS, FRESH, LIMIT = "Legendary", (1, 2, 3, 4), (1, 2, 3), (101, 102, 103), 300
# The run-out genes first: the baseline's gores all landed in the first 10 s (the straight run from the spawn) and
# none in the 290 s after, and a gore needs a straight wind-up (BULLRUSH.md), which the run-out is.
SWEEPS = [{"aiRunOutDistance": 500.0}, {"aiRunOutDistance": 900.0, "aiRunOutSeconds": 14.0}, {"aiChargeSeconds": 12.0},
          {"aiRunOutDistance": 0.0}, {"aiChargeSeconds": 3.0},
          {"aiMissRadius": 0.0}, {"aiOvershoot": 60.0}, {"aiOvershoot": 250.0}, {"aiLeadSeconds": 0.0},
          {"aiLeadSeconds": 0.8}, {"aiRetargetSeconds": 0.25}, {"aiRetargetSeconds": 1.0}, {"aiHuntRange": 1000.0},
          {"aiHuntRange": 2500.0}]
TRAILER = ("\n\nPlan step: charge-arcade\n\nCo-authored-by: YsKhan61 <30847550+YsKhan61@users.noreply.github.com>\n"
           "Co-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>\n"
           "Claude-Session: https://claude.ai/code/session_01KfX3PQsFZFnHkb5NDZz1rZ\n")


def name_of(genes):
    return "shipped" if not genes else ", ".join(f"{k} {v:g}" for k, v in sorted(genes.items()))


class Campaign:
    def __init__(self, state, doc, push):
        self.state, self.doc, self.push = state, doc, push
        self.rows = [json.loads(l) for l in open(state) if l.strip()] if os.path.exists(state) else []

    def cell(self, name, seed, rung):
        return next((r for r in self.rows if r["cand"] == name and r["seed"] == seed and r["rung"] == rung), None)

    def fly(self, genes, seed):
        """Fly the rungs of one seed that are not in the state yet. Returns the per-seed composite, or None when a
        match gave no result twice (the seed is then left out, never counted as zero)."""
        name = name_of(genes)
        for rung in RUNGS:
            if self.cell(name, seed, rung):
                continue
            for attempt in (1, 2):
                res = bj.judge([LEVEL], [rung], [seed], LIMIT, bs.to_settings(genes) if genes else None, workers=1)
                race = res["races"][0] if res["races"] else {}
                m = bj.match_stats(race)
                if m:
                    break
                print(f"no result: {name} seed {seed} I{rung} attempt {attempt}: {res['notes'][:2]}", flush=True)
            if not m:
                return None
            row = {"cand": name, "genes": genes, "seed": seed, "rung": rung, "gpm": round(m["gpm"], 3),
                   "ppm": round(m["ppm"], 3), "secs": round(m["secs"], 1), "ended": m["ended"],
                   "gores": [s.get("points", 0) for s in race["seats"]],
                   "petals": [s.get("petals_taken", 0) for s in race["seats"]],
                   "start": race["seats"][0].get("start_levels"), "wall_s": res["wall_s"]}
            self.rows.append(row)
            with open(self.state, "a") as f:
                f.write(json.dumps(row) + "\n")
            print(f"{name:<28} seed {seed} I{rung}: {row['gpm']:.2f} gores, {row['ppm']:.2f} petals a seat a minute, "
                  f"{row['secs']:.0f} s{' (ended)' if row['ended'] else ''}, wall {row['wall_s']:.0f} s", flush=True)
        return self.composite(name, seed)

    def composite(self, name, seed):
        v = [self.cell(name, seed, r) for r in RUNGS]
        if not all(v):
            return None
        g = [c["gpm"] for c in v]
        return statistics.mean(g) + 0.5 * min(g)

    def seeds_done(self, name, seeds):
        return [s for s in seeds if self.composite(name, s) is not None]

    def mean(self, name, seeds):
        c = [self.composite(name, s) for s in self.seeds_done(name, seeds)]
        return statistics.mean(c) if c else None

    def rung_mean(self, name, seeds, rung, key="gpm"):
        v = [self.cell(name, s, rung)[key] for s in self.seeds_done(name, seeds)]
        return statistics.mean(v) if v else None

    def swing(self):
        c = [self.composite("shipped", s) for s in self.seeds_done("shipped", SEEDS)]
        return max(c) - min(c) if len(c) >= 2 else None

    # ---- the table ----
    def table(self):
        def block(seeds, title):
            names = []
            for r in self.rows:
                if r["seed"] in seeds and r["cand"] not in names:
                    names.append(r["cand"])
            if not names:
                return []
            out = [f"**{title}** (gores a seat a minute, petals taken a seat a minute in brackets; mean of the seeds "
                   f"flown on all four rungs):", "",
                   "| Candidate | seeds | I1 | I2 | I3 | I4 | composite, per seed | composite, mean |", "|---|---|---|---|---|---|---|---|"]
            for n in sorted(names, key=lambda n: (n != "shipped", -(self.mean(n, seeds) or 0))):
                done = self.seeds_done(n, seeds)
                if not done:
                    continue
                cells = " | ".join(f"{self.rung_mean(n, seeds, r):.2f} ({self.rung_mean(n, seeds, r, 'ppm'):.2f})"
                                   for r in RUNGS)
                per = " / ".join(f"{self.composite(n, s):.2f}" for s in done)
                out.append(f"| {n} | {', '.join(map(str, done))} | {cells} | {per} | {self.mean(n, seeds):.2f} |")
            return out + [""]
        lines = block(SEEDS, f"Search, {LEVEL}, {LIMIT} s matches or to the gore target")
        sw = self.swing()
        if sw is not None:
            lines += [f"Shipped's seed-to-seed swing on the composite: **{sw:.2f}** "
                      f"({len(self.seeds_done('shipped', SEEDS))} seeds). A candidate flown on one seed only was not "
                      f"above shipped's mean on that seed and was dropped.", ""]
        lines += block(FRESH, "Confirm on fresh seeds, shipped as the control")
        ended = [r for r in self.rows if r["ended"]]
        lines += [f"{len(self.rows)} matches scored; {len(ended)} reached the gore target"
                  + (f" (median {statistics.median(r['secs'] for r in ended):.0f} s)" if ended else "") + "."]
        return "\n".join(lines)

    def publish(self, what):
        if not self.doc:
            return
        s = open(DOC).read()
        if BEGIN not in s:
            return
        a, b = s.index(BEGIN) + len(BEGIN), s.index(END)
        new = s[:a] + "\n" + self.table() + "\n" + s[b:]
        if new == s:
            return
        open(DOC, "w").write(new)
        if self.push:
            git = lambda *a: subprocess.run(["git", "-C", ROOT, *a], capture_output=True, text=True)
            git("add", DOC)
            git("commit", "-m", f"docs(ai): Bullrush search table, {what}{TRAILER}")
            r = git("push", "origin", "HEAD")
            print("pushed" if r.returncode == 0 else "push failed: " + r.stderr[-200:], flush=True)

    # ---- the phases ----
    def baseline(self):
        for s in SEEDS:
            self.fly({}, s)
            self.publish(f"shipped seed {s}")

    def candidate(self, genes):
        """Seed 1 first; the other two only when it is above shipped's mean composite (shipped's own seed 1 can be 0,
        which nothing is below)."""
        name = name_of(genes)
        first = self.fly(genes, SEEDS[0])
        if first is not None and first > self.mean("shipped", SEEDS):
            for s in SEEDS[1:]:
                self.fly(genes, s)
        self.publish(name)

    def best(self):
        """The candidate with the highest mean composite among those flown on every search seed."""
        full = {}
        for r in self.rows:
            n = r["cand"]
            if n != "shipped" and len(self.seeds_done(n, SEEDS)) == len(SEEDS):
                full[n] = r["genes"]
        if not full:
            return None, None
        n = max(full, key=lambda n: self.mean(n, SEEDS))
        return n, full[n]

    def beats(self, name):
        return name and self.mean(name, SEEDS) > self.mean("shipped", SEEDS) + self.swing()

    def sweeps(self):
        for genes in SWEEPS:
            self.candidate(genes)

    def walk(self, n, seed):
        rng = random.Random(seed)
        for _ in range(n):
            name, genes = self.best()
            if not self.beats(name):
                print("walk: nothing beats shipped by more than the swing; not walking", flush=True)
                return
            self.candidate(bs.walk_from(genes, rng, 0.15))

    def confirm(self):
        name, genes = self.best()
        if not self.beats(name):
            print("confirm: nothing beats shipped by more than the swing; nothing to confirm", flush=True)
            return
        for s in FRESH:
            self.fly({}, s)
            self.fly(genes, s)
            self.publish(f"confirm seed {s}")
        d = self.mean(name, FRESH) - self.mean("shipped", FRESH)
        lost = [r for r in RUNGS if self.rung_mean(name, FRESH, r) < self.rung_mean("shipped", FRESH, r)]
        print(f"confirm: {name}: {self.mean(name, FRESH):.2f} against shipped {self.mean('shipped', FRESH):.2f} "
              f"(+{d:.2f}, swing {self.swing():.2f}); rungs lost: {lost or 'none'}; "
              f"{'WINNER' if d > self.swing() and not lost else 'NOT CONFIRMED'}", flush=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--state", required=True)
    ap.add_argument("--phase", default="all", choices=["baseline", "sweeps", "walk", "confirm", "all", "table"])
    ap.add_argument("--walk", type=int, default=6)
    ap.add_argument("--walk-seed", type=int, default=7)
    ap.add_argument("--doc", action="store_true")
    ap.add_argument("--push", action="store_true")
    a = ap.parse_args()
    c = Campaign(a.state, a.doc, a.push)
    if a.phase == "table":
        print(c.table())
        return
    if a.phase in ("baseline", "all"):
        c.baseline()
    if a.phase in ("sweeps", "all"):
        c.sweeps()
    if a.phase in ("walk", "all"):
        c.walk(a.walk, a.walk_seed)
    if a.phase in ("confirm", "all"):
        c.confirm()
    print(c.table())


if __name__ == "__main__":
    main()
