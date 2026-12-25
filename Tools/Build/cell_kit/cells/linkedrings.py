"""Every ring in this cell passes through every other ring once. No two touch, and none can be taken out.

The rings are the circles of the Hopf fibration: each lies on one of a nest of doughnuts round the core, leaning as it
goes, so that a whole doughnut of them reads as one turning basket. The innermost is a thread with small rings strung on
it; the outermost are too wide for the cell and leave it, so they stand as arcs from the core to the wall.
"""
import math

import numpy as np

import detail as D
import room
import world as W

KEY = "linkedrings"
SEED = 71
NAME = "Linked Rings"
DESCRIPTION = "Dozens of great rings, each one threaded once through all the others. Follow any ring and it carries you round the core and back to where you began, through the middle of every other ring on the way."
PARTS = {"nucleus": "Armillary", "membrane": "Constellation", "cytoplasm": ("Star", "streams"), "sky": "Edge"}
ORIGIN = {
    "maker": "a school of vessels that each flew one lap and closed it, no two crossing",
    "today": "a trail is laid behind a vessel and stays (contrails); nothing yet closes it into a ring",
    "needs": "a trail that joins its own beginning and holds",
}
AXIS = W.unit(np.array([0.30, 0.86, 0.41]))
_U, _V = W.tangent_pair(AXIS)
S = 706.0                                        # every ring stands square to the ball of this radius


def fibre(small, phase, n=240):
    """The ring at `phase` on the doughnut whose tube is `small` thick."""
    big = math.sqrt(S * S + small * small)
    t = np.linspace(0, math.tau, n, endpoint=False)
    # the angle round the tube runs so that the slanting curve is a true circle
    th = 2 * np.arctan2(math.sqrt(big + small) * np.sin(t / 2), math.sqrt(big - small) * np.cos(t / 2))
    r = big + small * np.cos(th)
    ph = phase + t
    return (np.outer(r * np.cos(ph), _U) + np.outer(r * np.sin(ph), _V) + np.outer(small * np.sin(th), AXIS)), big


def outward(big):
    def f(p):
        flat = p - AXIS * (p @ AXIS)
        return W.unit(p - W.unit(flat) * big)
    return f


def nest(w):
    w.part = "ring"
    for small, count, wide, thick, step in ((62, 5, 20, 10, 38), (168, 12, 26, 9, 41), (276, 18, 30, 9, 44)):
        for k in range(count):
            P, big = fibre(small, k * math.tau / count + small)
            team = W.TEAMS[(k * 3 // count + (small > 100) + (small > 200)) % 3]
            w.rod(P, wide, thick, step, lambda i, n, team=team: W.BLUE if i % 18 == 17 else team, normal=outward(big), closed=True)
    w.part = "arc"                                           # rings too wide for the cell: from the core's edge to the wall
    for small, count in ((420, 21), (640, 15)):
        for k in range(count):
            P, big = fibre(small, k * math.tau / count, 400)
            r = np.linalg.norm(P, axis=1)
            keep = (r > 446) & (r < 1148)
            first = int(np.argmax(keep & ~np.roll(keep, 1)))
            P, keep = np.roll(P, -first, 0), np.roll(keep, -first)
            cut = np.flatnonzero(np.diff(keep.astype(int))) + 1
            for run in np.split(np.arange(len(P)), cut):
                if keep[run[0]] and len(run) > 4:
                    team = W.TEAMS[(k * 3 // count + (small > 500)) % 3]
                    w.rod(P[run], 34 if small < 500 else 24, 9, 46, lambda i, n, team=team: W.BLUE if i % 9 == 8 else team, normal=outward(big))


def strung(w):
    """Small rings on the innermost thread, turning as they go, and a bead ring on every fourth arc."""
    w.part = "small"
    for k in range(30):
        a = k * math.tau / 30
        c = (_U * math.cos(a) + _V * math.sin(a)) * S
        t = -_U * math.sin(a) + _V * math.cos(a)
        if k % 5 == 4:
            continue
        w.ring(c, W.unit(t + 0.35 * AXIS * math.cos(3 * a)), 27, 12, 8, 9, W.TEAMS[(k // 5) % 3], face="axis")
    rng = np.random.default_rng(SEED)
    rm = D.Room(w)
    n = 0
    for d in W.fibonacci(1100):                               # link pairs adrift wherever there is room for one
        p = d * float(rng.uniform(520, 1120))
        if not rm.free(p, 46):
            continue
        a = W.unit(rng.normal(size=3))
        u, v = W.tangent_pair(a)
        w.ring(p + u * 13, a, 25, 8, 7, 9, W.TEAMS[n % 3], face="axis")
        w.ring(p - u * 13, v, 25, 8, 7, 9, W.TEAMS[(n + 1) % 3], face="axis")
        rm.see()
        n += 1
        if n >= 60:
            break


def ground(w):
    """The core is wound with short lengths of the same slant, each doubled, like the lay of a rope."""
    w.part = "ground"
    turn = lambda d: W.unit(np.cross(AXIS, d) + (AXIS - d * (AXIS @ d)) * 0.95 + 1e-6 * _U)
    for k, line in enumerate(D.streams(turn, 0.125, step=0.035, longest=30, shortest=7, seed=5)):
        team = W.TEAMS[int((math.atan2(line[len(line) // 2] @ _V, line[len(line) // 2] @ _U) / math.tau + 0.5) * 6) % 3]
        side = W.unit(np.cross(line[0], line[-1]))
        for m in (-1, 1):
            w.rod(line * 431 + side * m * 9, 13, 8, 24, W.BLUE if m < 0 and k % 3 == 0 else team, normal=W.unit)
        mid = line[len(line) // 2]
        if k % 2 == 0:
            w.sow(W.unit(mid + side * 0.055) * 424, mid, (W.BED, W.CLIMB)[k // 2 % 2])


def build(w):
    nest(w)
    strung(w)
    ground(w)
    a, b, c = W.TEAMS
    # each doughnut of rings is one colour, so the nest reads as one inside another
    axle = math.sqrt(S * S)

    def layer(at, _i):
        flat = at - AXIS * float(at @ AXIS)
        r, h = float(np.linalg.norm(flat)), float(at @ AXIS)
        # which doughnut a point lies on: its small radius, from the two circles every one of them shares
        small = math.sqrt(max(0.0, ((r * r + h * h + axle * axle) / max(2 * r, 1e-6)) ** 2 - axle * axle))
        return a if small < 115 else c if small < 222 else b if small < 348 else a if small < 530 else c
    D.paint(w, ring=layer, arc=layer, ground=a, small=b)
    import bodies as B
    B.plots(w, W.LEDGE, 10, parts=("arc", "ring"))
    B.plots(w, W.BASKET, 9, parts=("ring",))
    B.plots(w, W.WATER, 8, air=(900, 1080))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": (AXIS * 1500 + _U * 1650).tolist(), "target": [0, 0, 0], "fov": 56},
    "down": {"pos": (AXIS * 1420 + _V * 120).tolist(), "target": (AXIS * 100).tolist(), "fov": 74},
    "thread": {"pos": (_U * 640 + _V * 120 + AXIS * 70).tolist(), "target": (_U * 380 + _V * 640 + AXIS * 40).tolist(), "fov": 92},
    "arcs": {"pos": (AXIS * 760 + _U * 380).tolist(), "target": (AXIS * 420 - _U * 300 + _V * 500).tolist(), "fov": 90},
}
FLORA = [
    {"species": "GlowThreads", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.8},
    {"species": "Clover", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.7},
    {"species": "AirPlant", "element": "Time", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Radiolarian", "element": "Space", "count": 5, "cap": 8, "sites": W.BASKET, "scale": 0.6},
    {"species": "VeilLantern", "element": "Time", "count": 5, "cap": 8, "sites": W.BASKET, "scale": 0.6},
    {"species": "Snowflake", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swift", "Time"), ("Swift", "Space"), ("Wisp", "Charge"), ("Dragonfly", "Time"), ("Tadpole", "Mass"), ("Spore", "Time"))]
HIVES = []
