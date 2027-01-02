"""The sorting office of a living cell: a stack of flat curved sacs bent round the core, with parcels budding off their rims.

Everything a cell makes for somebody else goes through one of these. It comes in at the side by the nucleus, is passed from sac to sac, is trimmed and
has sugars put on it at every one, and leaves at the far side in a bubble with its address on the outside.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "golgi"
SEED = 1201
NAME = "Signed, Sealed"
DESCRIPTION = "The sorting office inside a living cell. Everything the core makes for somebody else comes here first, and is handed along from sac to sac, and has a bit of sugar stuck on it at each. The sugar is the address. Nobody in the building can read. Go in at a rim, between two sacs with one for a floor and one for a ceiling, up through a hole to the next, and leave the way the parcels do, down a road on the far side with something round and important just ahead of you."
ORIGIN = {
    "maker": "a workshop that hands its work along, from the oldest shelf to the newest",
    "today": "matter goes up the food chain one eater at a time, and changes teams with the one who eats it",
    "needs": "couriers: a creature that carries a crystal from one colony to another without eating it",
}
IN, OUT, MID = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
X = np.array([1.0, 0, 0])                                                    # the long way round
Y = np.array([0, 1.0, 0])                                                    # the short way
Z = np.array([0, 0, 1.0])                                                    # the back of the stack; parcels leave the other way too
SACS = ((482, 90, 36, 23, IN), (650, 101, 39, 26, MID), (838, 103, 38, 29, OUT), (1040, 90, 33, 31, OUT))


def way(a, b):
    """A direction: a the long way round from the back of the stack, b to the side."""
    return W.unit((Z * math.cos(a) + X * math.sin(a)) * math.cos(b) + Y * math.sin(b))


def lip(q, t):
    """How far to the side a sac reaches at t (-1 to 1) along it: a leaf, with a wandering edge."""
    return math.radians(SACS[q][2]) * max(0.0, 1 - abs(t) ** 3.4) ** 0.5 * (1 + 0.10 * math.sin(5.3 * t + 1.7 * q) + 0.05 * math.sin(11 * t + q))


def sag(q, t):
    """The whole sac is not quite flat along its length."""
    return 13 * math.sin(4.1 * t + 0.9 * q)


def sac(w, q):
    """One flat hollow sac: a tube pressed almost shut, fat at the rim, with round holes right through."""
    r, long, side, half, dom = SACS[q]
    long = math.radians(long)
    step = 52 + 5 * q
    ts = np.linspace(-0.985, 0.985, int(2 * long * r / step))
    m = int(round(2 * math.radians(side) * r / step)) + 2
    loop = [(s, 1) for s in np.linspace(-0.93, 0.93, m)] + [(1.0, 0.55), (1.0, -0.55)] + [(s, -1) for s in np.linspace(0.93, -0.93, m)] + [(-1.0, -0.55), (-1.0, 0.55)]
    loop.append(loop[0])

    def f(t, v):
        s, z = loop[int(v)]
        fat = half * (0.80 + 0.85 * abs(s) ** 6) * max(0.35, (1 - abs(t) ** 8) ** 0.5)
        return way(t * long, s * lip(q, t)) * max(446, r + sag(q, t) + z * fat)

    holes = []
    for k in range(3 + 3 * q):                                               # doors; the last sac is half net already
        t = -0.78 + 1.56 * (k + 0.5) / (3 + 3 * q)
        holes.append((t * long, 0.42 * math.sin(2.4 * k + q) * math.radians(side), (0.13, 0.115, 0.10, 0.115)[q]))
    for i in range(len(ts) - 1):
        for j in range(len(loop) - 1):
            a, b, c, d = f(ts[i], j), f(ts[i], j + 1), f(ts[i + 1], j), f(ts[i + 1], j + 1)
            p = (a + b + c + d) / 4
            u = W.unit(p)
            ang = [math.acos(max(-1, min(1, u @ way(x, y)))) - z for x, y, z in holes]
            if min(ang) < 0:
                continue
            h, g = (b + d - a - c) / 2, (c + d - a - b) / 2
            if np.linalg.norm(h) < 9 or np.linalg.norm(g) < 9:
                continue
            nrm = W.unit(np.cross(h, g))
            edge = 0.9 < abs(loop[j][0]) or 0.9 < abs(loop[j + 1][0])
            w.part = "rim" if edge else ("sac" if min(ang) > 0.055 else "door")
            h1 = W.unit(h)
            w.plate(p, nrm, h, (np.linalg.norm(g - h1 * (g @ h1)) * 0.92, (16, 10, 6, 5)[q], np.linalg.norm(h) * 0.92), W.BLUE if min(ang) < 0.055 or (edge if q == 3 else i % 7 == 3 and not edge) else dom)
    return ts, long


def parcel(w, c, r, dom, look=None, tags=5, door=0.80):
    """A bubble with a coat of hoops, an open door, something inside, and its address in sugar on the outside."""
    look = W.unit(c if look is None else look)
    n = max(12, int(12.6 * r * r / 760))
    x, y = W.tangent_pair(look)
    w.part = "parcel"
    for d in W.fibonacci(n):
        d = x * d[0] + look * d[1] + y * d[2]
        if d @ look > door:
            continue
        w.plate(c + d * r, d, W.tangent_pair(d)[0], (r * 3.0 / math.sqrt(n), max(6, r * 0.11), r * 3.0 / math.sqrt(n)), dom)
    w.ring(c + look * r * 0.84, look, r * 0.66, r * 0.17, r * 0.15, max(7, int(r / 7)), W.BLUE, face="axis")
    if r > 48:
        w.part = "goods"
        for d in W.fibonacci(6):
            w.plate(c + d * r * 0.34, d, W.tangent_pair(d)[0], (r * 0.26, r * 0.13, r * 0.26), W.BLUE)
    for k in range(tags):                                                    # a stalk and a six-sided sugar
        f = math.tau * k / tags
        d = W.unit(x * math.cos(f) + y * math.sin(f) - look * (0.25 if k % 2 else -0.15))
        w.part = "address"
        w.rod([c + d * r * 1.10, c + d * r * 1.48], r * 0.09, r * 0.09, r * 0.4, dom, normal=look)
        w.ring(c + d * r * 1.74, W.unit(np.cross(d, look)), r * 0.20, r * 0.12, r * 0.12, 6, dom)


def buds(w):
    """Bubbles coming off the rims, some still on a neck, and some already across to the next sac."""
    for q, (r, long, side, half, dom) in enumerate(SACS):
        long = math.radians(long)
        for k in range(5 + q):
            t = -0.80 + 1.60 * (k + 0.5) / (5 + q) + 0.05 * math.sin(3 * k + q)
            m = 1 if (k + q) % 2 else -1
            size = 30 + 4 * q + 7 * ((k * 0.618) % 1)
            b = lip(q, t)
            a, p = way(t * long, m * (b + 0.015)) * (r + sag(q, t)), way(t * long, m * (b + (size + 74) / r)) * (r + sag(q, t) + 24)
            w.part = "neck"
            g = W.unit(p - a)
            for z in (0.24, 0.48):
                w.ring(a + (p - a) * z, g, 17 + 8 * abs(z - 0.42), 15, 7, 6, W.BLUE)
            parcel(w, p, size, dom, look=g, tags=3)


def roads(w):
    """Out of the open side: hollow roads to the wall, with the post on them, each thing with its porter."""
    ends = [W.unit(v) for v in ((0.15, 0.10, -1.0), (0.72, 0.62, -0.62), (-0.70, 0.58, -0.66), (0.62, -0.66, -0.70), (-0.66, -0.70, -0.58))]
    for q, d in enumerate(ends):
        x, y = W.tangent_pair(d)
        P = np.array([d * s + (x * math.sin(s / 260 + q) + y * math.cos(s / 310 + 2 * q)) * 46 for s in np.linspace(462, 1130, 24)])
        P = W.resample(P, 40)
        for i in range(len(P) - 1):
            g = W.unit(P[i + 1] - P[i])
            e, f = W.tangent_pair(g)
            w.part = "road"
            for j in range(7):
                a = math.tau * j / 7 + 0.22 * i
                o = e * math.cos(a) + f * math.sin(a)
                w.plate((P[i] + P[i + 1]) / 2 + o * 27, o, g, (19, 8, 36), MID if (i + j) % 7 else W.BLUE)
        for k, i in enumerate(range(3, len(P) - 3, 5)):
            g = W.unit(P[i + 1] - P[i])
            o = W.unit(np.cross(g, d + 0.6 * W.unit(np.array([math.sin(k + q), math.cos(2 * k), 0.3]))))
            size = 58 + 12 * ((k * 0.618 + 0.3 * q) % 1)
            c = P[i] + o * (size + 78)
            if not 470 + size < np.linalg.norm(c) < 1150 - size * 1.9:
                continue
            w.part = "porter"
            for m in (-1, 1):
                hip = P[i] + o * 64 + g * m * 5
                w.rod([hip, P[i] + o * 48 + g * m * 24, P[i] + o * 36 + g * m * 27], 9, 9, 17, IN, normal=np.cross(o, g))
            w.rod([P[i] + o * 66, P[i] + o * 82], 11, 11, 16, IN, normal=g)
            parcel(w, c, size, (OUT, OUT, MID, OUT)[(k + q) % 4], look=g, tags=5)


def arrivals(w):
    """From the core's side, plain and unaddressed."""
    for k, d in enumerate(W.fibonacci(46)):
        if d @ Z < -0.15 and d @ Z > -0.86:
            parcel(w, d * 492, 27, IN, look=-d, tags=0)


def sugars(w):
    """Loose sugars, singly and in short chains, waiting to be somebody's address."""
    e = setting.Empty(w, EYE, 300)
    for k, p in enumerate(e.places(44, 74, 190)):
        n = W.unit(np.array([math.sin(3 * k), math.cos(5 * k), math.sin(7 * k + 1)]))
        g, y = W.tangent_pair(n)
        w.part = "sugar"
        for i in range(1 + k % 3):
            c = p + g * (i - (k % 3) / 2) * 62 + y * 12 * (-1) ** i
            w.ring(c, n, 23, 13, 12, 6, (IN, OUT, MID)[k % 3])


EYE = W.unit([0.30, 1.0, -0.42])


def build(w):
    for q in range(len(SACS)):
        sac(w, q)
    buds(w)
    arrivals(w)
    roads(w)
    sugars(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (430 if i % 2 else 940), d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "sac", "rim", "door", "parcel", "neck", "address", "porter", "road")
    room.open_starts(w)


def eye(p, q, fov=92, up=Z):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(EYE * 1130, Z * 60, 112),
    "sent": eye(np.array([420, 250, -1010]), Z * 200, 104, Y),
    "between": eye(way(1.62, 0.30) * 752, way(0.80, 0.0) * 740, 104, way(1.45, 0.05)),
    "rims": eye(way(0.50, 1.02) * 1120, way(0.05, 0.35) * 640, 98),
}
PARTS = {"nucleus": "Twicealongthetop", "membrane": "Chromosomes", "cytoplasm": ("Rod", "layers"), "sky": "Pencil"}
FLORA = [
    {"species": "GlowThreads", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Bromeliad", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Honesty", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.3},
    {"species": "Diatom", "element": "Charge", "count": 3, "cap": 5, "sites": W.WATER, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Ant", "Mass"), ("Siphon", "Space"), ("Rotifer", "Time"), ("Tripos", "Charge"))]
HIVES = []
