"""The core is a nerve cell in the middle of a thought. Seven rooted arms fork out from it to the wall, thorned all along; three
great cables leave it, each threaded through a string of hollow barrels, and wind round it to touch its neighbours.

Where a cable ends it swells into knuckles that almost touch another cell's arm, and in the gap hang the grains that carry the
message over. The barrels are open at both ends with a clear length of cable between: a chain of short tunnels.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "nerves"
SEED = 78
NAME = "Nerves"
DESCRIPTION = "Fly the way a thought does, in at one barrel and out at the next, faster and faster down the cable, then jump the gap where it ends and pick up the next one."
PARTS = {"nucleus": "Threeofus", "membrane": "Livingcell", "cytoplasm": ("Tenfold", "streams"), "sky": "Laboratory"}
ORIGIN = {
    "maker": "the core, while a cell was still small: it grew towards whatever it could feel",
    "today": "crystals and prisms do not know of one another; nothing in a cell passes a signal on",
    "needs": "a pulse that runs from prism to prism when one is struck, and lights the way it goes",
}
AX = W.unit(np.array([0.15, 0.93, -0.33]))
_U, _V = W.tangent_pair(AX)


def around(a, lat=0.0):
    return (_U * math.cos(a) + _V * math.sin(a)) * math.cos(lat) + AX * math.sin(lat)


def cable(k):
    """s in 0..1 along cable k: off the core at a slant, one and a quarter times round, then out."""
    def path(s):
        a = k * math.tau / 3 + 7.6 * s
        lat = 0.62 * math.sin(math.tau * s * 0.95 + k * 2.1)
        return around(a, lat) * (430 + 560 * (1 - (1 - min(1, s * 2.4)) ** 2) + 60 * math.sin(9 * s + k * 1.3) * min(1, s * 3))
    return path


def cables(w):
    ends = []
    for k in range(3):
        body = B.Body(cable(k), 82)
        long = body.length(160)
        team = W.TEAMS[k]
        for m in range(4):                                   # the cable: four strands with a slow twist
            P = []
            for s in np.linspace(0.0, 1, 240):
                f = m * math.pi / 2 + 14 * s
                c, _z, o, b = body.frame(s)
                P.append(c + (o * math.cos(f) + b * math.sin(f)) * (13 + 60 * max(0, 0.10 - s) * 6))
            w.part = "cable"
            w.rod(P, 11, 9, 37, W.BLUE if m == 0 else W.TEAMS[(k + 1 + m % 2) % 3], normal=lambda p: p)
        x, i = 0.105 * long, 0
        while x + 215 < long * 0.955:                        # the barrels
            a, b_ = x / long, (x + 200) / long
            rows = 6
            tube = B.Body(cable(k), lambda s, a=a, b_=b_: 80 - 24 * abs(2 * (s - a) / (b_ - a) - 1) ** 5)
            w.part = "barrel"
            tube.lay(w, rows, 52, lambda s, f, r, q, i=i: W.BLUE if r in (0, 5) else W.TEAMS[1 + (i + k) % 2], thick=8, first=a, last=b_,
                     skip=lambda s, f, r, q: abs(abs(f) - 1.2) < 0.26 and r in (2, 3))
            mid = body.frame((a + b_) / 2)
            if i % 2 == 0:
                w.sow(mid[0] + mid[2] * 96, mid[2], W.LEDGE)
            else:
                w.sow(mid[0] - mid[2] * 96, -mid[2], W.BASKET)
            x += 262
            i += 1
        ends.append((body.frame(1.0), team))
    return ends


def knuckles(w, ends):
    """The cable's end divides, and each finger ends in a hollow bulb with grains in the gap before it."""
    for k, ((c, z, o, b), team) in enumerate(ends):
        for m in range(6):
            a = m * math.tau / 6
            tip = c + z * (105 + 22 * (m % 2)) + (o * math.cos(a) * 0.62 + b * math.sin(a)) * 118
            if np.linalg.norm(tip) > 1090:
                tip = tip * 1090 / np.linalg.norm(tip)
            w.part = "finger"
            w.rod(B.bezier([c, c + z * 60, tip - z * 70, tip - z * 34], 12), 13, 11, 27, W.TEAMS[(k + 1) % 3], normal=o)
            w.part = "bulb"
            for d in W.fibonacci(26):
                w.plate(tip + d * 33, d, np.cross(d, z) + 1e-6 * o, (17, 6, 19), W.BLUE if d @ z > 0.86 else team)
            w.part = "message"
            for q in range(9):
                p = tip + z * (48 + 13 * (q // 3)) + (o * math.cos(q * 2.4) + b * math.sin(q * 2.4)) * (10 + 8 * (q % 3))
                w.add(p, W.frame(z + 0.3 * o * math.cos(q), o), (8, 8, 10), W.TEAMS[(k + 2) % 3])


def tree(w, d, team, length, r0, seed, thick=30.0):
    """An arm that forks, each fork thinner, thorned all along with little stalked buds."""
    rng = np.random.default_rng(seed)
    todo = [(d * r0, d, thick, length, 0)]
    while todo:
        p, g, t, long, depth = todo.pop()
        u, v = W.tangent_pair(g)
        a = rng.uniform(0, math.tau)
        bend = u * math.cos(a) + v * math.sin(a)
        n = max(3, int(long / 24))
        P = [p + g * long * s + bend * long * 0.20 * math.sin(math.pi * 0.9 * s) for s in np.linspace(0, 1, n)]
        P = [q for q in P if np.linalg.norm(q) < 1160]
        if len(P) < 3:
            continue
        w.part = "arm"
        sides = 4 if depth < 2 else 1
        go = W.unit(P[-1] - P[-2])
        if sides > 1:
            for m in range(sides):
                f = lambda i, m=m: m * math.pi / 2 + 0.25 * i
                Q = [P[i] + (u * math.cos(f(i)) + v * math.sin(f(i))) * t * 0.62 * (1 - 0.35 * i / len(P)) for i in range(len(P))]
                w.rod(Q, t * 0.72, 8, 30, team if m % 2 else W.TEAMS[(W.TEAMS.index(team) + (depth == 1)) % 3], normal=g)
        else:
            w.rod(P, t * 0.62, t * 0.5, 27, team, normal=bend, taper=lambda s: 1.1 - 0.4 * s)
        w.part = "thorn"
        for i in range(1, len(P) - 1):
            for m in (0, 1):
                a = 2.4 * (2 * i + m)
                o = u * math.cos(a) + v * math.sin(a)
                q = P[i] + o * t * (0.98 if sides > 1 else 0.45)
                w.add(q + o * 11, W.frame(o, g), (5, 5, 15), team)
                w.add(q + o * 25, W.frame(o, g), (12, 12, 10), W.BLUE if (i + m) % 5 == 0 else W.TEAMS[(W.TEAMS.index(team) + 1) % 3])
        if depth < 3:
            kids = 3 if depth == 0 else 2
            for c in range(kids):
                a = c * math.tau / kids + rng.uniform(0, 1)
                out = W.unit(go + (u * math.cos(a) + v * math.sin(a)) * rng.uniform(0.55, 0.85))
                out = W.unit(out + 0.25 * W.unit(P[-1]))
                todo.append((P[-1] + out * t * 0.9, out, t * 0.64, long * 0.76, depth + 1))


def arms(w):
    dirs = [d for d in W.fibonacci(13)]
    paths = np.array([cable(k)(s) for k in range(3) for s in np.linspace(0, 1, 80)])
    dirs.sort(key=lambda d: -min(np.linalg.norm(paths - d * r, axis=1).min() for r in (600, 750, 900)))
    for i, d in enumerate(dirs[:7]):
        tree(w, d, W.TEAMS[i % 3], 245, 440, 40 + i, 46)
        u, _v = W.tangent_pair(d)
        w.sow(W.unit(d + u * 0.17) * 424, d, W.CLIMB)


def helpers(w):
    """The star-shaped cells that hold the rest in place: thin arms from a knot, each arm ending flat against what it feeds."""
    rng = np.random.default_rng(SEED + 9)
    rm = D.Room(w)
    n = 0
    for _ in range(3000):
        d = W.unit(rng.normal(size=3))
        p = d * rng.uniform(560, 1060)
        if not rm.free(p, 70):
            continue
        t = W.TEAMS[n % 3]
        w.part = "star"
        for s in W.fibonacci(8):
            w.plate(p + s * 15, s, np.cross(s, d) + 1e-6 * d, (15, 7, 15), W.BLUE)
        for s in W.fibonacci(9):
            u, _v = W.tangent_pair(s)
            long = rng.uniform(70, 125)
            Q = [p + s * (26 + long * q) + u * 26 * math.sin(3 * q) for q in np.linspace(0, 1, 6)]
            if np.linalg.norm(Q[-1]) < 1140 and np.linalg.norm(Q[-1]) > 470:
                w.rod(Q, 8, 7, 34, t, normal=u, taper=lambda q: 1.2 - 0.5 * q)
                w.plate(Q[-1] + s * 8, s, u, (21, 5, 21), t)
        rm.see()
        n += 1
        if n >= 15:
            break


def ground(w):
    """The cell's own skin: flat many-sided tiles in patches, and between them short grooves that lead to each root."""
    w.part = "skin"
    three = np.array([AX, _U, _V])
    rm = D.Room(w)
    for k, d in enumerate(W.fibonacci(560)):
        u, v = W.tangent_pair(d)
        a = 3 * d[0] + 2 * d[1]
        p = d * 447
        if not rm.free(p, 12, 0):
            continue
        s = 40 if k % 4 else 27
        w.plate(p, d, u * math.cos(a) + v * math.sin(a), (s, 6, s), W.BLUE if k % 4 == 0 else W.TEAMS[int(np.argmax(np.abs(three @ d)))])
        if k % 16 == 3:
            w.sow(d * 437, d, (W.BED, W.CLIMB)[k // 16 % 2])


def build(w):
    ends = cables(w)
    knuckles(w, ends)
    arms(w)
    ground(w)
    helpers(w)
    a, b, c = W.TEAMS
    D.paint(w, skin=a, arm=a, thorn=a, cable=a, star=c, finger=b, bulb=c, message=b)      # the cell is one colour, what it sends out two
    B.plots(w, W.WATER, 9, air=(700, 1090))
    room.open_starts(w)


_c0 = cable(0)
SHOTS = {
    "whole": {"pos": (AX * 1200 + _U * 1500).tolist(), "target": [0, 0, 0], "fov": 58},
    "barrels": {"pos": (_c0(0.42) + W.unit(_c0(0.42)) * 40).tolist(), "target": _c0(0.50).tolist(), "fov": 92},
    "end": {"pos": (_c0(0.93) + W.unit(_c0(0.93)) * 150 + AX * 60).tolist(), "target": _c0(1.0).tolist(), "fov": 84},
    "low": {"pos": (around(1.0, 0.5) * 590).tolist(), "target": (around(1.9, 0.1) * 620).tolist(), "fov": 92},
}
FLORA = [
    {"species": "GlowThreads", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.7},
    {"species": "Coral", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.6},
    {"species": "AirPlant", "element": "Time", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 0.6},
    {"species": "VeilLantern", "element": "Time", "count": 6, "cap": 9, "sites": W.BASKET, "scale": 0.6},
    {"species": "Radiolarian", "element": "Mass", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Horsetail", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Wisp", "Charge"), ("Wisp", "Time"), ("Spore", "Time"), ("Tadpole", "Charge"), ("Swift", "Charge"), ("Weaver", "Space"))]
HIVES = []
