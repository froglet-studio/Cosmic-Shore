#!/usr/bin/env python3
"""The crowd's choice of colony (Garrett, 2026-12-18, "yes" to recommendation 4 of the transitions study): the form
whose PRISMS fit best, not only the largest recipe the crowd holds. Writes the cases the game's
ShapeshifterRecipes.Choose must answer the same (Tools/Build/shapeshifter_harness/choose_reference.json, bar B25).

The rule is the transition model's merge(rule = dict(merge='garrett', choose='least', recruit=True, prefix=True))
(/mnt/project-files/shapeshifter-transitions/code/trans.py, "Build shapeshifter ecology test" thread), copied here
line for line for the CHOICE only (who is taken and which colony at which count); what is shed or grown is not part
of it. A body is (token, prisms, minted tokens); the crowd is nearest first.

1. Crystal route: every (colony, count) whose recipe is a subset of the crowd's hearts plus minted crystals. Spend the
   recipe nearest first as today, then recruit fillers (non-holders, nearest first, each only if it brings the taken
   prisms nearer the form's). Cost = |form prisms - taken prisms|.
2. Prism route: any (colony, count) where some bodies, nearest first, skipping any that would overshoot, sum exactly
   to the form's prisms. Cost = |crystals the WHOLE crowd holds - count| x (form prisms / count).
3. The lowest cost wins; among crystal-route ties the larger count; a prism route must be strictly cheaper.

    python3 choose_reference.py           # write the reference
    python3 choose_reference.py --check   # fail when the written one is stale
"""
from __future__ import annotations

import argparse
import json
import os
import random
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sslib  # noqa: E402

REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", ".."))
LIB = os.path.join(REPO, "Assets/_SO_Assets/Shapeshifters/ShapeshifterLibrary.bytes")
REC = os.path.join(REPO, "Assets/_SO_Assets/Shapeshifters/ShapeshifterRecipes.bytes")
OUT = os.path.join(REPO, "Tools/Build/shapeshifter_harness/choose_reference.json")


def colonies():
    L = sslib.load(LIB); F = L["forms"]
    tok = {}
    for ln in open(REC).read().split("\n")[1:]:
        t = ln.split()
        if len(t) > 2 and t[1].isdigit(): tok[t[0]] = [(int(x[0]) - 1) * 4 + (int(x[1]) - 1) for x in t[2:]]
    col = []
    for c in L["colonies"]:
        lay = {}
        for k, recs in c["layouts"].items():
            lay[k] = [(c["records"][r]["id"], tok[c["key"]][c["records"][r]["id"]], len(F[c["records"][r]["form"]]["prisms"])) for r in recs]
        col.append(dict(key=c["key"], tier=c["tier"], lo=c["lo"], hi=c["hi"],
                        P={k: sum(s[2] for s in v) for k, v in lay.items()},
                        R={k: np.bincount([s[1] for s in v], minlength=16) for k, v in lay.items()}))
    return col


COL = colonies()
NT = 16


def tokens_of(bodies):
    h = np.zeros(NT, int)
    for b in bodies:
        h[b[0]] += 1
        for m in b[2]: h[m] += 1
    return h


def all_fits(have, tiers=(1, 2, 3)):
    out = []
    n = have.sum()
    for ci, c in enumerate(COL):
        if c["tier"] not in tiers or n < c["lo"]: continue
        for k in range(c["lo"], min(c["hi"], n) + 1):
            if (c["R"][k] <= have).all(): out.append((ci, k))
    return out


def spend(bodies, need):
    need = need.copy(); taken = []
    for b in bodies:
        used_h = need[b[0]] > 0
        if used_h: need[b[0]] -= 1
        used_m = []
        for m in b[2]:
            if need[m] > 0: need[m] -= 1; used_m.append(m)
        if used_h or used_m: taken.append((b, used_h, used_m))
        if need.sum() == 0: break
    return taken, need


def _prefix(bodies, target):
    s = 0; out = []
    for b in bodies:
        if s + b[1] > target: continue
        s += b[1]; out.append(b)
        if s == target: return out
    return None


def _recruit(bodies, taken, target):
    t = list(taken); s = sum(x[0][1] for x in t); ids = {id(x[0]) for x in t}
    for b in bodies:
        if id(b) in ids: continue
        if abs(target - (s + b[1])) < abs(target - s): t.append((b, False, [])); s += b[1]; ids.add(id(b))
    return t


def choose(bodies, tiers=(1, 2, 3)):
    """(route, colony, count, indices of the bodies taken, in the order taken) or None."""
    have = tokens_of(bodies); best = None
    for ci, k in all_fits(have, tiers):
        taken, _ = spend(bodies, COL[ci]["R"][k]); taken = _recruit(bodies, taken, COL[ci]["P"][k])
        cost = abs(COL[ci]["P"][k] - sum(t[0][1] for t in taken))
        if best is None or cost < best[0] or (cost == best[0] and k > best[2]): best = (cost, ci, k, "crystals")
    for ci, c in enumerate(COL):
        if c["tier"] not in tiers: continue
        for k in range(c["lo"], c["hi"] + 1):
            if _prefix(bodies, c["P"][k]) is not None:
                cost = abs(int(have.sum()) - k) * (c["P"][k] / k)
                if best is None or cost < best[0]: best = (cost, ci, k, "prisms")
    if best is None: return None
    _, ci, k, route = best
    idx = {id(b): i for i, b in enumerate(bodies)}
    if route == "crystals":
        taken, _ = spend(bodies, COL[ci]["R"][k]); taken = _recruit(bodies, taken, COL[ci]["P"][k])
        return route, ci, k, [idx[id(t[0])] for t in taken]
    return route, ci, k, [idx[id(b)] for b in _prefix(bodies, COL[ci]["P"][k])]


def crowd(rng, n, minted_hi):
    w = [rng.random() ** 3 for _ in range(NT)]
    out = []
    for _ in range(n):
        p = min(20, max(1, int(round(20 * rng.random() ** 0.6))))      # skewed toward big bodies
        out.append([rng.choices(range(NT), weights=w)[0], p, [rng.choices(range(NT), weights=w)[0] for _ in range(rng.randint(0, minted_hi))]])
    return out


def reference():
    rng = random.Random(20261218)
    cases = []
    for n in (2, 3, 4, 6, 8, 10, 14, 20, 30, 40, 52, 64):
        for minted_hi in (0, 2, 4):
            for _ in range(6):
                bodies = crowd(rng, n, minted_hi)
                got = choose(bodies)
                cases.append({"bodies": bodies, "route": got[0] if got else "", "colony": got[1] if got else -1,
                              "crystals": got[2] if got else 0, "taken": got[3] if got else []})
    return json.dumps({"colonies": [c["key"] for c in COL], "cases": cases}, separators=(",", ":"))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--check", action="store_true"); a = ap.parse_args()
    text = reference()
    if a.check:
        ok = os.path.exists(OUT) and open(OUT).read() == text
        print("choose_reference: OK" if ok else "choose_reference: STALE - run choose_reference.py")
        return 0 if ok else 1
    open(OUT, "w").write(text)
    d = json.loads(text)
    routes = {}
    for c in d["cases"]: routes[c["route"] or "none"] = routes.get(c["route"] or "none", 0) + 1
    print(f"wrote {OUT}: {len(d['cases'])} crowds, routes {routes}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
