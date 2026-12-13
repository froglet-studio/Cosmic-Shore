#!/usr/bin/env python3
"""The fauna ladder: one body for every prism count, and the sizes above it (Garrett, 2026-12-11).

    python3 Tools/Build/fauna_kit/ladder/ladder.py check      # which counts have a body, and which body leads each rung

A crystal holds at most 20 prisms, so crystals = ceil(prisms / 20). Small fauna have one crystal and 1 to 20 prisms, one
species a count (a RUNG); a body that loses a prism becomes the body one rung down, until it is a tadpole. Big, Giant
and Kaiju are colonies of one-crystal members (colony.py). This file is a READER of the kit's specs: it writes nothing.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.dirname(HERE)
sys.path.insert(0, KIT)
import celestial as C  # noqa: E402
import curation as CUR  # noqa: E402

CELL = 2400.0            # a cell is 2,400 u across (membrane radius 1,200: ThreatGroveDefaults.MembraneRadius)
PER_CRYSTAL = 20         # "small fauna should have 1 crystal ... from 1 to 20 prisms. that 1 to 20 ratio is held"
TIERS = [                # name, crystals it spawns with, the crystal count it is hurt down to before it changes kind
    {"name": "Small", "crystals": [1, 1], "hurt_to": 1},
    {"name": "Big", "crystals": [3, 10], "hurt_to": 1},
    {"name": "Giant", "crystals": [20, 30], "hurt_to": 10},
    {"name": "Kaiju", "crystals": [50, 100], "hurt_to": 30},
]
SHIPPED = ("tadpole", "clawfish", "quadfish", "shark", "brittlestar")      # specs/shipped/<key>.py
# The body that leads each rung. A key whose spec does not load, or whose prism count is not the rung's, is skipped,
# so a new species takes its rung the moment its spec is right. Others with the same count are the rung's alternates.
FLAGSHIP = {1: "tadpole", 2: "phage", 3: "tripos", 4: "clawfish", 5: "copepod", 6: "vorticella", 7: "bee", 8: "flyingfish",
            9: "ray", 10: "shark", 11: "eurypterid", 12: "seahorse", 13: "rhamphorhynchus", 14: "mola", 15: "squid", 16: "nettle",
            17: "manta", 18: "turtle", 19: "dandelion", 20: "plume"}
LARVAE = ("phage", "tripos")   # the 2- and 3-prism rungs; in specs/ since L4 counts every prism as a health prism (Garrett 2026-12-13)
SKIP = ("whale", "worm")       # the Whale is Big (a colony); the worm colony is members, never one body
# bodies made for the ladder (not in the game yet): the page marks their rungs "new". Add a key here when a new body lands.
NEW = ("phage", "tripos", "samara", "mola", "squid", "turtle", "dandelion", "vorticella", "seahorse", "rhamphorhynchus", "tardigrade",
       "anglerfish", "axolotl", "radiolarian", "octopus", "crab", "hammerhead", "narwhal", "eurypterid", "umbrel")


def crystals(prisms):
    return int(math.ceil(prisms / float(PER_CRYSTAL)))


def load(key):
    """(spec, shipped?) or (None, why)."""
    try:
        if key in SHIPPED:
            return C.load("shipped/" + key), True
        return C.load(key), False
    except Exception as e:      # another worker's half-written spec must not stop the ladder
        return None, repr(e)[:160]


def keys():
    out = list(SHIPPED) + list(LARVAE)   # the larvae keep their place after the shipped bodies (the library's form order)
    for f in sorted(os.listdir(C.SPECS)):
        if f.endswith(".py") and not f.startswith("_") and f[:-3] not in SKIP and f[:-3] not in LARVAE:
            out.append(f[:-3])
    return out


def rungs():
    """{count: [keys]}, the flagship first, then kept alternates; shelved look-alikes only where nothing else stands."""
    by, shelved = {n: [] for n in range(1, PER_CRYSTAL + 1)}, {n: [] for n in range(1, PER_CRYSTAL + 1)}
    for k in keys():
        spec, _ = load(k)
        if not spec or not spec.get("prisms"):
            continue
        n = len(spec["prisms"])
        if 1 <= n <= PER_CRYSTAL:
            (shelved if k in getattr(CUR, "SHELVED", ()) else by)[n].append(k)
    out = {}
    for n in range(1, PER_CRYSTAL + 1):
        lst = by[n] or shelved[n]
        f = FLAGSHIP.get(n)
        if f in lst:
            lst = [f] + [k for k in lst if k != f]
        elif f in shelved[n]:
            lst = [f] + lst
        out[n] = lst
    return out


def chain():
    """The flagship of every rung that has one, top down: the bodies a dying fauna passes through."""
    r = rungs()
    return [(n, r[n][0]) for n in range(PER_CRYSTAL, 0, -1) if r[n]]


def main(argv):
    r = rungs()
    have = [n for n in r if r[n]]
    for n in range(1, PER_CRYSTAL + 1):
        lead = r[n][0] if r[n] else "-- no body --"
        mark = "" if not r[n] or FLAGSHIP.get(n) == lead else "   (stand-in: the rung's own body is " + str(FLAGSHIP.get(n)) + ")"
        print(f"{n:3d}  {lead:14s} {', '.join(r[n][1:6])}{mark}")
    miss = [n for n in r if not r[n]]
    print(f"== {len(have)} of {PER_CRYSTAL} counts have a body" + (f"; none for {miss}" if miss else ""))
    return 0 if not miss or "--report" in argv else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
