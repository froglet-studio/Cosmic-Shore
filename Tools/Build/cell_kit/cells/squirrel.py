"""A squirrel sitting up on an oak bough with the core for its acorn.

The core wears an acorn's cup, turned a little to one side, and the squirrel has both hands on it. The tail goes up behind in one long
S and is as big as the rest of it. Oak leaves hang all round, and lesser acorns between them.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "squirrel"
SEED = 173
NAME = "The Acorn"
DESCRIPTION = "A squirrel sits on an oak bough with the core for its acorn. Climb the long curl of its tail, drop between its ears and slide down the cup into its hands."
PARTS = {"nucleus": "Oakchase", "membrane": "Treetown", "cytoplasm": ("Oakfall", "even"), "sky": "Treehouses"}
ORIGIN = {
    "maker": "a living oak that wanted its seed carried, and the living squirrel that will forget where it put it",
    "today": "plants spread only to the ground next to them",
    "needs": "carriers: a creature that takes a seed away, buries it, and does not always come back",
}
Y = W.unit(np.array([0.16, 0.97, 0.18]))
Z = W.unit(np.array([0.30, 0.0, -0.95]) - Y * (np.array([0.30, 0.0, -0.95]) @ Y))      # the way it faces
X = np.cross(Y, Z)
FUR, PALE, OAK = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]


def arc(deg, r, x=0.0):
    """deg from straight ahead, up over the top; 180 is behind it."""
    a = math.radians(deg)
    return (Z * math.cos(a) + Y * math.sin(a)) * r + X * x


BODY = B.Body(lambda s: arc(236 - 124 * s, 690 + 20 * math.sin(math.pi * s)),
              [(0, 120), (0.14, 250), (0.34, 268), (0.60, 220), (0.82, 186), (1, 140)],
              [(0, 80), (0.14, 136), (0.34, 158), (0.60, 150), (0.82, 142), (1, 120)])
TAIL = B.Body(B.path([arc(238, 850), arc(224, 1010), arc(192, 1040), arc(164, 1000), arc(142, 1000), arc(126, 1050), arc(118, 1075)]),
              [(0, 60), (0.12, 130), (0.40, 236), (0.70, 220), (0.90, 140), (1, 40)], [(0, 50), (0.12, 74), (0.40, 92), (0.70, 86), (0.90, 58), (1, 20)])
HC = arc(86, 822)
LOOK = W.unit(Z * 0.90 - Y * 0.22 + X * 0.24)
CROWN = W.unit(Y - LOOK * (Y @ LOOK))
SIDE = np.cross(CROWN, LOOK)
HEAD = B.Body(lambda s: HC + LOOK * (-200 + 480 * s), [(0, 130), (0.22, 232), (0.45, 250), (0.68, 190), (0.86, 122), (0.95, 76), (1, 26)],
              [(0, 124), (0.22, 214), (0.45, 224), (0.68, 166), (0.86, 104), (0.95, 66), (1, 22)], back=CROWN)


def limb(w, pts, sizes, rows, pane, dom):
    b = B.Body(B.path(pts, 50), sizes)
    b.lay(w, rows, pane, dom, thick=10, stagger=0.5)
    return b


def squirrel(w):
    w.part = "fur"
    B.tufts(w, BODY, 34, 56, lambda s, f, i, k: PALE if abs(f) > 1.95 else FUR, seed=1)
    w.part = "tail"                                      # long hair, parted down the middle
    B.tufts(w, TAIL, 40, 62, lambda s, f, i, k: W.BLUE if abs(f) < 0.3 and i % 2 else PALE if abs(abs(f) - math.pi / 2) < 0.62 else FUR, along=1, out=0.42, long=1.9, thick=9, seed=2)
    w.part = "head"
    B.tufts(w, HEAD, 15, 42, lambda s, f, i, k: PALE if abs(f) > 2.0 else FUR, out=0.06, thick=9, skip=lambda s, f, i, k: s > 0.70, seed=3)
    HEAD.lay(w, 6, 36, lambda s, f, i, k: PALE if abs(f) > 1.7 else FUR, thick=12, first=0.68, last=1.0, fill=0.94)
    tip = HEAD.at(1, 0, 0)
    for x, y, a in ((0, 4, 50), (0, -18, 30)):
        w.plate(tip + LOOK * 14 + CROWN * y, LOOK, CROWN, (a, 24, 22), W.BLUE)
    for m in (-1, 1):
        w.part = "eye"
        p, o = HEAD.at(0.62, m * 1.02, 12), HEAD.out(0.62, m * 1.02)
        w.ring(p + o * 10, o, 26, 52, 20, 8, W.BLUE, face="axis")
        w.ring(p + o * 4, o, 66, 22, 14, 16, PALE, face="axis")
        w.plate(p + o * 24 + CROWN * 14 + LOOK * 10, o, LOOK, (17, 10, 17), PALE)
        w.part = "ear"                                   # with a long tuft at the tip
        root = HEAD.at(0.34, m * 0.66, -10)
        g = W.unit(CROWN * 0.95 + SIDE * m * 0.34 - LOOK * 0.18)
        side = W.unit(np.cross(g, LOOK))
        face = np.cross(side, g)
        face = face if face @ LOOK > 0 else -face
        for i in range(5):
            half = (52, 58, 50, 34, 18)[i]
            for q in ((-0.5, 0.5) if i < 4 else (0,)):
                w.plate(root + g * (14 + 32 * i) + side * q * half * 1.05, face + side * q * 0.5, g, (half * 0.95, 12, 31), PALE if i < 2 else FUR)
        w.part = "whisker"
        for k in range(4):
            a = HEAD.at(0.90, m * (1.2 + 0.2 * k), 4)
            q = W.unit(SIDE * m + CROWN * (0.45 - 0.26 * k) + LOOK * 0.12)
            w.rod([a + q * 190 * t - CROWN * 34 * t * t for t in np.linspace(0, 1, 6)], 7, 7, 38, PALE, normal=LOOK)
        w.part = "arm"
        hand = W.unit(arc(12, 1.0, m * 0.62)) * 530
        limb(w, [BODY.at(0.86, m * 1.45, -30), arc(88, 610, m * 440), arc(44, 590, m * 470), hand], [(0, 88), (0.45, 62), (0.85, 42), (1, 38)], 13, 38, FUR)
        up = W.unit(hand)
        go = W.unit(-X * m - Y * 0.30 - up * (up @ (-X * m - Y * 0.30)))
        for k in range(4):
            a = (k - 1.5) * 0.36
            q = go * math.cos(a) + np.cross(up, go) * math.sin(a)
            w.rod([B.over(up, q, t, 487 + 34 * math.sin(math.pi * min(1, t / 0.34))) for t in np.linspace(0.0, 0.32, 6)], 34, 28, 30, PALE, normal=W.unit, taper=lambda t: 1.1 - 0.4 * t)
        w.part = "leg"                                   # a great haunch and a long foot along the bough
        limb(w, [BODY.at(0.20, m * 1.5, -60), arc(206, 690, m * 420), arc(236, 640, m * 470), arc(258, 700, m * 330)], [(0, 150), (0.4, 150), (0.75, 84), (1, 48)], 11, 48, FUR)
        P = [arc(a, 726, m * 300) for a in np.linspace(256, 292, 9)]
        w.rod(P, 84, 40, 52, PALE, normal=W.unit, taper=lambda t: 0.9 + 0.2 * t)
        for k in range(4):
            w.rod([P[-1] + X * (k - 1.5) * 24, P[-1] + X * (k - 1.5) * 34 + W.unit(P[-1] - P[-2]) * 74 - W.unit(P[-1]) * 6], 19, 22, 36, W.BLUE, normal=W.unit(P[-1]))


def acorn(w, c, up, R, cup, dom, inner=0.0, name="acorn"):
    """The cup of an acorn round `up`: overlapping scales and a stalk. The great one leaves the nut to the core."""
    u, v = W.tangent_pair(up)
    big = inner > 0
    w.part = name
    rows = 8 if big else 3
    for i in range(rows):
        th = (0.14 + (1.24 - 0.14) * i / (rows - 1)) if big else 0.35 + 0.42 * i
        n = max(6, int(round(math.tau * math.sin(th) * R / (60 if big else R * 0.62))))
        for k in range(n):
            a = (k + 0.5 * (i % 2)) * math.tau / n
            o = up * math.cos(th) + (u * math.cos(a) + v * math.sin(a)) * math.sin(th)
            g = -up * math.sin(th) + (u * math.cos(a) + v * math.sin(a)) * math.cos(th)
            g = W.unit(g + o * 0.20)
            step = R * 1.10 / rows if big else R * 0.42
            w.plate(c + o * R, W.unit(o - g * (o @ g)), g, (math.tau * math.sin(th) * R / n * 0.86, 15 if big else 9, step * 1.35), W.BLUE if big and i == rows - 1 else cup)
    s = [c + up * R + (up + u * 0.5 * t) * R * (0.36 if big else 0.6) * t for t in np.linspace(0, 1, 5)]
    w.rod(s, R * (0.13 if big else 0.2), R * (0.13 if big else 0.2), R * 0.14 if big else R * 0.3, cup, normal=u)
    if big:
        return
    for i in range(3):                                   # the nut under it
        th = 1.75 + 0.42 * i
        n = (8, 7, 4)[i]
        for k in range(n):
            a = (k + 0.5 * (i % 2)) * math.tau / n
            o = up * math.cos(th) * 1.35 + (u * math.cos(a) + v * math.sin(a)) * math.sin(th)
            g = up * math.sin(th) * -1.35 + (u * math.cos(a) + v * math.sin(a)) * math.cos(th)
            w.plate(c + o * R * 0.88, o, g, (math.tau * R * 0.88 * abs(math.sin(th)) / n * 0.9, 9, R * 0.44), dom)


def leaf(w, root, g, n, L, dom):
    """An oak leaf: a midrib and round lobes in pairs."""
    s = np.cross(g, n)
    P = [root + g * L * t - n * L * 0.22 * t * t for t in np.linspace(0, 1, 8)]
    w.rod(P, 11, 9, 40, W.BLUE, normal=n)
    for i in range(4):
        t = 0.24 + 0.20 * i
        p = root + g * L * t - n * L * 0.22 * t * t
        half = L * (0.24, 0.33, 0.36, 0.25)[i]
        for m in (-1, 1):
            q = W.unit(g * 0.55 + s * m)
            w.plate(p + q * half * 0.36, n + s * m * 0.2, q, (L * 0.19, 14, half * 0.50), dom)
            w.plate(p + q * half * 0.80 - n * half * 0.06, n + s * m * 0.35, q, (L * 0.135, 8, half * 0.34), dom)
    w.plate(P[-1] + g * L * 0.04, n, g, (L * 0.20, 8, L * 0.17), dom)


def oak(w):
    rng = np.random.default_rng(SEED)
    w.part = "bough"                                     # what it sits on, and four lighter ones going up round it
    B1 = B.Body(B.path([arc(262, 800, -840), arc(268, 880, -380), arc(268, 860, 0), arc(272, 880, 380), arc(284, 780, 860)], 60), lambda s: 118 - 50 * abs(2 * s - 1))
    B1.lay(w, 24, 58, lambda s, f, i, k: W.BLUE if (i * 3 + k) % 11 == 0 else OAK, thick=26, stagger=0.5)
    rm = D.Room(w)
    twigs = []
    for a0, x0, turn in ((262, -780, -1), (280, -840, -1), (268, -420, -1)):      # all on the far side: the near side is for looking
        c0 = W.unit(arc(a0, 700, x0))
        P = []
        d = c0
        go = W.unit(X * turn * 0.8 + Y * 0.9 + Z * (0.5 if turn > 0 else -0.35))
        for i in range(46):
            r = 930 + 110 * math.sin(i * 0.16)
            P.append(d * r)
            go = W.unit(go + rng.normal(size=3) * 0.16 + Y * 0.05)
            d = W.unit(d + W.unit(go - d * (go @ d)) * 0.045)
        keep = [p for p in P if rm.free(p, 40, 14)]
        run = [keep[0]] if keep else []
        for p in keep[1:]:
            if np.linalg.norm(p - run[-1]) > 90:
                break
            run.append(p)
        if len(run) > 6:
            w.part = "twig"
            w.rod(run, 34, 30, 50, OAK, normal=lambda p: p, taper=lambda t: 1.2 - 0.8 * t)
            twigs.append(np.array(run))
    rm = D.Room(w)
    n = 0
    w.part = "leaf"
    roots = [(q, W.unit(P[min(len(P) - 1, i + 1)] - P[i - 1])) for P in twigs for i, q in enumerate(P) if i % 2 and i > 1]
    roots += [(d * rng.uniform(700, 1010), None) for d in D.scatter(rng, 150, 0.22)]      # and those already falling
    for j, (p, t) in enumerate(roots):
        o = W.unit(p)
        t = W.unit(np.cross(o, rng.normal(size=3))) if t is None else t
        if W.unit(p) @ W.unit(X + Z * 0.4) > 0.30:
            continue
        L = rng.uniform(150, 230)
        g = W.unit(np.cross(o, t) * (1 if j % 2 else -1) + t * 0.6 + rng.normal(size=3) * 0.25)
        if n >= 70 or not rm.free(p + g * L * 0.62, L * 0.42, 6):
            continue
        nrm = W.unit(-o + rng.normal(size=3) * 0.45)
        nrm = W.unit(nrm - g * (nrm @ g))
        leaf(w, p, g, nrm, L, OAK)
        if n % 8 == 0:
            w.sow(p + g * L * 0.5 + nrm * 14, nrm, W.LEDGE)
        rm.see()
        n += 1
    n = 0
    for d in D.scatter(rng, 200, 0.2):
        R = rng.uniform(44, 66)
        c = d * rng.uniform(640, 1030)
        if n >= 20 or (d @ W.unit(X + Z * 0.4) > 0.25 and d @ Y > -0.55) or not rm.free(c, R * 1.7, 14):
            continue
        acorn(w, c, W.unit(d * 0.7 + rng.normal(size=3) * 0.4), R, OAK, PALE if n % 3 else OAK)
        if n % 4 == 0:
            w.sow(c - d * R * 1.9, -d, W.BASKET)
        rm.see()
        n += 1


def build(w):
    squirrel(w)
    acorn(w, np.zeros(3), W.unit(Y * 0.86 + Z * 0.46 - X * 0.12), 474, PALE, None, inner=1, name="cup")
    oak(w)
    B.first(w, "eye", "ear", "whisker")
    B.plots(w, W.BED, 9, air=(430, 470))
    B.plots(w, W.CLIMB, 9, parts=("bough",), apart=90)
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    B.plots(w, W.WATER, 9, air=(560, 1060))
    B.plots(w, W.LEDGE, 5, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": (X * 1170 + Z * 160 + Y * 120).tolist(), "target": (Y * 150 - Z * 170).tolist(), "fov": 102},
    "face": {"pos": (Z * 960 + X * 560 + Y * 500).tolist(), "target": (HC * 0.85).tolist(), "fov": 84},
    "back": {"pos": (-Z * 420 + X * 1080 + Y * 330).tolist(), "target": (-Z * 420 + Y * 200).tolist(), "fov": 96},
    "under": {"pos": (Z * 960 - Y * 520 - X * 420).tolist(), "target": (Y * 60).tolist(), "fov": 96},
}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.4},
    {"species": "Haircap", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.4},
    {"species": "AirPlant", "element": "Time", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 0.6},
    {"species": "VeilLantern", "element": "Time", "count": 6, "cap": 9, "sites": W.BASKET, "scale": 0.6},
    {"species": "Radiolarian", "element": "Space", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Thistledown", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Ladybird", "Charge"), ("StagBeetle", "Mass"), ("Cicada", "Time"), ("Silkmoth", "Space"), ("Rootvole", "Time"), ("Swallow", "Space"))]
HIVES = []
