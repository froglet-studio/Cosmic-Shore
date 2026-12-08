#!/usr/bin/env python3
"""
designed_fauna.py -- the designed-continuous corner of the 2x2: procedural ground fauna (no NCA, no learned net).

Each candidate = body traits + a 9-parameter interpretable steering rule (rule_policy in grazer_lab). MAP-Elites
fills a niche grid  (time underground  x  herd cohesion  x  dominant ecological signature) with the best-scoring
design per niche, so the output is a whole bestiary of distinct burrowers/grazers, each with a procedural name,
a Unity-ready body plan, and its measured effect on the flora field.
"""
import json
import random
import sys
import time

import numpy as np

import grazer_lab as gl

SIGS = ["tunnels", "fertility", "cohesion", "ring", "hotspots", "front", "lattice", "switching", "evenness", "furrows",
        "fidelity"]
TR = dict(speed=(0.4, 1.5), metab=(0.005, 0.02), eat=(0.06, 0.3), dig_cost=(0.004, 0.03), under_diet=(0, 1),
          surface_diet=(0, 1), social=(0, 1), tunnel_speed=(0.6, 1.6), n=(12, 40))
FLAGS = ["seeds", "dung", "home"]


def rand_genome(rng):
    t = {k: rng.uniform(*v) for k, v in TR.items()}
    for f in FLAGS:
        t[f] = float(rng.random() < 0.35)
    return dict(t=t, p=[rng.uniform(-1, 1) for _ in range(9)])


def mutate(g, rng):
    t = dict(g["t"]); p = list(g["p"])
    for k, (lo, hi) in TR.items():
        if rng.random() < 0.3:
            t[k] = min(hi, max(lo, t[k] + rng.gauss(0, 0.15 * (hi - lo))))
    for f in FLAGS:
        if rng.random() < 0.08:
            t[f] = 1.0 - t[f]
    p = [min(1, max(-1, x + rng.gauss(0, 0.2))) if rng.random() < 0.4 else x for x in p]
    return dict(t=t, p=p)


def traits(g):
    t = dict(gl.BASE); t.update(g["t"]); t["n"] = int(round(t["n"])); t["home"] = bool(t["home"])
    return t


def evaluate(g, seeds=(1, 2)):
    ms = [gl.run_episode("designed", ("rule", np.array(g["p"])), s, traits=traits(g))[0] for s in seeds]
    m = {k: float(np.mean([x[k] for x in ms])) for k in ms[0]}
    sig = max(SIGS, key=lambda k: m[k])
    fit = 0.6 * (m["survival"] * 0.5 + m["sustain"] * 0.5) + 0.4 * m[sig]
    cell = (min(4, int(m["depth"] * 5)), min(3, int(m["cohesion"] * 4)), sig)
    return fit, cell, m


SYL_A = ["mor", "glim", "tal", "vesp", "quor", "brin", "sko", "lum", "dra", "fen", "oro", "zir", "pell", "cav", "nub",
         "thra", "kel", "umb", "sil", "gor"]
SYL_B = ["ra", "el", "o", "i", "a", "u", "ae", "y"]
SYL_C = ["vole", "snout", "mole", "back", "hopper", "ox", "grub", "rat", "shrew", "kin", "pod", "worm", "tapir", "chit",
         "drake", "loper"]
ROLE = dict(tunnels="Tunneler", fertility="Aerator", cohesion="Herder", ring="Ringgrazer", hotspots="Dungsower",
            front="Frontsweeper", lattice="Latticewright", switching="Sifter", evenness="Pruner", furrows="Furrower",
            fidelity="Sentinel")


def name_of(g, sig, i):
    r = random.Random(hash(tuple(round(x, 3) for x in g["p"])) & 0xFFFFFFFF)
    return (r.choice(SYL_A) + r.choice(SYL_B) + r.choice(SYL_C)).capitalize() + " " + ROLE[sig]


def body_plan(t, m):
    """Unity-facing body spec derived from traits + measured behaviour."""
    return dict(
        segments=int(2 + round(6 * t["under_diet"] * (1 - t["speed"] / 1.5) + 2 * m["depth"])),
        limbs=int(0 if m["depth"] > 0.7 else (6 if t["speed"] > 1.1 else 4)),
        forelimb="spade claws" if m["depth"] > 0.3 else ("hooves" if t["speed"] > 1.0 else "pads"),
        snout="drill-snout" if t["dig_cost"] < 0.01 else ("wide muzzle" if t["eat"] > 0.2 else "probe"),
        plating="prism scutes" if t["metab"] < 0.009 else ("fur" if t["social"] > 0.5 else "leathery"),
        eyes="vestigial" if m["depth"] > 0.6 else "wide-set",
        size_m=round(0.15 + 1.6 * (1 - t["n"] / 40) * (1.2 - t["speed"] / 1.5), 2),
        group_size=t["n"],
        pouch=bool(t["seeds"]),
    )


def game_hooks(t, m, sig):
    """How it plugs into Cosmic Shore's fauna rules (bonding, prism interaction, ping commands)."""
    verb = {"tunnels": "undermines prism walls from below", "fertility": "thickens flora that feeds crystal growth",
            "cohesion": "moves as a herd that can be pinged as one unit", "ring": "clears rings around the ark cell",
            "hotspots": "plants fertility mines that regrow cover", "front": "sweeps a cell edge clean of flora",
            "lattice": "links flora patches into a defensible root mesh", "switching": "surfaces to ambush, dives to escape",
            "evenness": "keeps meadows uniform so prisms read cleanly", "furrows": "cuts straight lanes vessels can race",
            "fidelity": "guards a burrow mouth inside the bonded cell"}[sig]
    return dict(signature=sig, protect_mode=verb, destroy_mode="tunnels under and topples opposing prisms" if m["depth"] > 0.3
                else "grazes opposing flora cover away", follow_mode="burrows along behind the bonded vessel's trail"
                if m["depth"] > 0.3 else "trots in the vessel's wake")


def run(seed, budget_s, outpath):
    rng = random.Random(seed)
    arch = {}
    t0 = time.time(); evals = 0
    while time.time() - t0 < budget_s:
        if len(arch) < 24 or rng.random() < 0.1:
            g = rand_genome(rng)
        else:
            g = mutate(rng.choice(list(arch.values()))["g"], rng)
        fit, cell, m = evaluate(g)
        evals += 1
        if cell not in arch or fit > arch[cell]["fit"]:
            arch[cell] = dict(g=g, fit=fit, m=m)
    out = [dict(cell=list(k), **v) for k, v in arch.items()]
    json.dump(dict(evals=evals, seed=seed, archive=out), open(outpath, "w"))
    print(seed, evals, len(arch))


if __name__ == "__main__":
    run(int(sys.argv[1]), float(sys.argv[2]), sys.argv[3])
