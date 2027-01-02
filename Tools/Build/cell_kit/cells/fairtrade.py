"""One room in a root, let to a fungus.

Nearly every plant there is keeps lodgers. A thread comes in from the soil, through the wall of the root and through the wall of one cell, and there,
without breaking the last thin skin, it grows into a tree so fine that it is nearly all edge. The fungus brings what it has mined, a grain at a time, from
places no root could reach. The plant pays in sugar. Neither can see the sky from here. It has gone on for four hundred million years without a contract.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "fairtrade"
SEED = 1051
NAME = "A Fair Trade"
DESCRIPTION = "One room inside a root, let to a fungus. It came in through the floor as a single thread and grew into a little tree, forking and forking until it held the core in its branches. Fly in at the open side and up between the boughs. Outside, more thread goes over the walls to find another room."
ORIGIN = {
    "maker": "a plant and a fungus, on terms",
    "today": "a creature eats a plant or leaves it alone",
    "needs": "two living things of different kinds that each grow faster for touching the other",
}
WALL, THREAD, TREE = W.TEAMS
SIDE = 850.0                                                              # how far out the middle of a wall stands


def box(d):
    """The room: a cube with its corners rubbed off by its neighbours."""
    return SIDE / float((abs(d) ** 4).sum()) ** 0.25


def out(d):
    """Which way the wall faces, there."""
    return W.unit(np.sign(d) * abs(d) ** 3)


def way(a, q):
    """A direction: a from straight down, q round."""
    return np.array([math.sin(a) * math.cos(q), math.sin(a) * math.sin(q), -math.cos(a)])


def opened(d):
    """The side that is missing, so that a pilot can see in."""
    p = d * box(d)
    return p[1] < -600 and (abs(p[0]) / 640) ** 4 + (abs(p[2]) / 640) ** 4 < 1


def pit(p):
    """The thin places between one room and the next."""
    a = sorted(abs(p))
    return ((a[0] - 0) / 170) ** 2 + ((a[1] - 330) / 130) ** 2 < 1 and a[2] > 700


def build(w):
    rng = w.rng
    w.part = "wall"                                                       # laid in courses, square, each face on its own grid
    for ax in range(3):
        for sgn in (-1, 1):
            for a in range(-9, 10):
                for b in range(-9, 10):
                    u, v = (a + 0.5 * (b % 2)) * 0.108, b * 0.108
                    if abs(u) > 1.0 or abs(v) > 1.0:
                        continue
                    d = np.zeros(3)
                    d[ax], d[(ax + 1) % 3], d[(ax + 2) % 3] = sgn, math.tan(u * 0.785) , math.tan(v * 0.785)
                    d = W.unit(d)
                    p = d * box(d)
                    if opened(d) or pit(p) or way(0.0, 0) @ d > math.cos(0.17):
                        continue
                    along = np.zeros(3)
                    along[(ax + 2) % 3] = 1.0
                    n = out(d)
                    w.plate(p, n, W.unit(along - n * (n @ along)), (92, 22, 88), W.BLUE if (a * 2 + b * 5 + ax) % 11 == 0 else WALL)
    w.part = "edge"                                                       # the cut
    P = []
    for t in np.linspace(0, math.tau, 90):
        c, s = math.cos(t), math.sin(t)
        r = 655 / (abs(c) ** 4 + abs(s) ** 4) ** 0.25
        x, z = r * c, r * s
        y = -(max(SIDE ** 4 - x ** 4 - z ** 4, 1)) ** 0.25
        P.append((x, y, z))
    w.rod(np.array(P), 46, 40, 74, W.BLUE, fill=0.97)
    w.part = "tree"                                                       # up through the floor, and then forking, and forking
    trunk = np.array([(18 * math.sin(z / 110), 18 * math.cos(z / 130), z) for z in np.linspace(-1130, -545, 14)])
    w.rod(trunk, 104, 104, 66, TREE, fill=0.95)
    for g in range(3):                                                    # with a twist of cord up the outside
        w.part = "cord"
        w.rod(np.array([p + np.array([math.cos(math.tau * g / 3 + i * 0.42), math.sin(math.tau * g / 3 + i * 0.42), 0]) * 82 for i, p in enumerate(trunk)]), 26, 26, 52, W.BLUE, fill=0.95)
    angle = (0.16, 0.72, 1.18, 1.60, 1.98, 2.30)
    reach = (520, 510, 545, 590, 628, 655)
    thick = (74, 58, 43, 32, 24)
    tips = []

    def grow(level, q, wide, off=0.0, back=0.0):                          # off: how far out it has strayed; back: how much shorter it is
        a0, a1 = angle[level], angle[level + 1]
        kids = (-1, 1) if level else (0,)
        for e in kids:
            in_out = e * (1 if (level + int(q * 3)) % 2 else -1)          # of every two, one keeps to the core and one goes out into the room
            off1 = min(max(off + in_out * 46, -20 * (level > 0)), 185) if level else 0.0
            back1 = back + (0.07 * level if in_out > 0 else 0)
            q1 = q + e * wide / 2 + 0.05 * rng.normal()
            P = []
            for s in np.linspace(0, 1, 8):
                h = s * s * (3 - 2 * s)
                a = a0 - back + (a1 - back1 - a0 + back) * s
                P.append(way(a, q + (q1 - q) * h) * (reach[level] + (reach[level + 1] - reach[level]) * s + off + (off1 - off) * h + 30 * math.sin(math.pi * s)))
            w.part = "tree" if level < 3 else "twig"
            w.rod(np.array(P), thick[level], thick[level], 46 - 4 * level, TREE, fill=0.95, taper=lambda s: 1.12 - 0.24 * s)
            if level == 4:
                tips.append((P[-1], W.unit(P[-1] - P[-2]), q1))
            else:
                grow(level + 1, q1, wide / 2 * 1.08, off1, back1)

    for k in range(6):
        grow(0, math.tau * (k + 0.5) / 6, math.tau / 6 * 1.02)
    for n, (p, u, q) in enumerate(tips):                                  # each twig ends in a brush, and in the brush is what it has brought
        x, y = W.tangent_pair(u)
        w.part = "brush"
        for i in range(5):
            g = math.tau * i / 5 + n
            o = x * math.cos(g) + y * math.sin(g)
            w.rod(np.array([p + u * 8 + o * 5, p + u * 40 + o * 22, p + u * 66 + o * 50]), 10, 10, 26, TREE, fill=0.95)
        if n % 2 == 0:
            w.part = "grain"
            for j in range(3):
                w.plate(p + u * (84 + 27 * j) + x * 9 * (-1) ** j, W.unit(u + 0.5 * rng.normal(size=3)), x, (30, 24, 30), W.BLUE if j == 1 else THREAD)
    w.part = "collar"                                                     # the ring where it came in, and was let in
    for m in range(3):
        r = 128 + 34 * m
        n = int(math.tau * r / 50)
        for i in range(n):
            q = math.tau * (i + 0.5 * (m % 2)) / n
            o = np.array([math.cos(q), math.sin(q), 0.0])
            w.plate(o * r + np.array([0, 0, -SIDE + 74 - 34 * m]), W.unit(o + np.array([0, 0, 0.9])), np.cross(o, (0, 0, 1.0)), (46, 15, 44), WALL if m else W.BLUE)
    # the threads outside: over the walls, forking, never crossing one another if they can help it
    def over(d, lift):
        return d * (box(d) + lift)
    w.part = "thread"
    ends = []
    for k in range(9):
        q = math.tau * (k + 0.3) / 9
        d = way(0.22, q)
        P, h = [over(d, 48)], 0.0
        a, b = 0.22, q
        for s in range(46):
            h = 0.86 * h + 0.16 * rng.normal()
            a += 0.056
            b += 0.045 * math.sin(s / 6 + k) / max(math.sin(a), 0.35) + 0.012 * h
            if a > 2.75:
                break
            d = way(a, b)
            if opened(d * 1.0) or opened(W.unit(d + np.array([0, 0, 0.16]))) or opened(W.unit(d + np.array([0.12 * np.sign(d[0]), 0, 0]))):
                break
            P.append(over(d, 48))
            if s % 9 == 6:                                                # a side shoot
                w.part = "shoot"
                e = 1 if (s // 9 + k) % 2 else -1
                Q = [over(way(a + 0.030 * t, b + e * 0.050 * t / max(math.sin(a), 0.35)), 42) for t in range(0, 6)]
                if not any(opened(W.unit(p)) for p in Q):
                    w.rod(np.array(Q), 25, 25, 44, THREAD, fill=0.95)
                w.part = "thread"
        if len(P) > 4:
            w.rod(np.array(P), 46, 46, 62, lambda i, n: W.BLUE if i % 8 == 7 else THREAD, fill=0.95)
            ends.append(P[-1])
    w.part = "spore"                                                      # and its spores, each with a coat of three skins, on the flat of the walls where there is room
    flats = [np.array(v, float) for v in ((1, 0.22, 0.20), (-1, -0.12, 0.28), (0.15, 1, -0.22), (-0.32, 1, 0.34), (0.05, 0.12, 1), (-1, 0.3, -0.36), (1, -0.34, -0.26), (0.36, -0.3, 1), (0.42, 0.40, -1))]
    for n, v in enumerate(flats):
        d = W.unit(v)
        r = 92 + 16 * (n % 3)
        c = over(d, r + 26)
        c *= min(1, (1156 - r) / np.linalg.norm(c))
        for lay, f in enumerate((1.0, 0.68)):
            N = int(4 * math.pi * (r * f) ** 2 / 46 ** 2 * 0.84)
            for i, e in enumerate(W.fibonacci(N)):
                if lay == 0 and e @ W.unit(d + 0.8 * W.tangent_pair(d)[0]) > 0.62:      # a window in each
                    continue
                w.plate(c + e * r * f, e, W.tangent_pair(e)[0], (43, 12, 43), W.BLUE if lay else THREAD)
    k = 0
    for t in range(400):
        d = W.fibonacci(130)[(t * 47) % 130]
        p = d * box(d)
        if opened(d) or pit(p) or d[2] < -0.80 or abs(abs(p) - SIDE).min() > 90:
            continue
        w.sow(d * (box(d) - 16), -out(d), (W.BED, W.LEDGE, W.CLIMB, W.WATER)[k // 2 % 4])
        k += 1
        if k == 24:
            break
    land.first(w, "tree", "twig", "cord", "edge", "collar", "thread", "spore")
    room.open_starts(w)


def eye(p, q, fov=92, up=(0, 0, 1)):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": list(up)}


SHOTS = {
    "whole": eye((60, -1150, 120), (0, 0, -20), 100),
    "under": eye((430, -560, -640), (-60, 60, -120), 104),
    "tips": eye((-560, -420, 620), (80, 120, 120), 104),
    "outside": eye((620, 980, -60), (-420, 900, 160), 100),
}
PARTS = {"nucleus": "Sixgoesforapenny", "membrane": "Undersoil", "cytoplasm": ("Toadwood", "streams"), "sky": "Leafcarriers"}
FLORA = [
    {"species": "GlowThreads", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Tendril", "element": "Space", "count": 4, "cap": 6, "sites": W.WATER, "scale": 0.4},
    {"species": "DevilsFingers", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.45},
    {"species": "MermaidCup", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Rootvole", "Time"), ("VelvetWorm", "Charge"), ("Scutiger", "Mass"), ("MoleCricket", "Space"))]
HIVES = []
