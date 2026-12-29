"""A chameleon has the core between its knees. It holds a bough that goes right round, its tail wound in a flat spiral, and it has
just fired: the tongue runs a third of the way round the cell to a dragonfly that has not noticed yet.

Colour goes by part, so the animal stands out of its tree: the hide is one team with a few broad bands of another, the bough and
its bark are the second team, and everything that grows or flies out is the third.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "chameleon"
SEED = 83
NAME = "The Chameleon"
DESCRIPTION = "It holds the core between its feet and has just fired its tongue. Race the tongue to the fly, loop the great coil of the tail, and cut under the belly between four gripping hands."
PARTS = {"nucleus": "Meander", "membrane": "Nearlyhadit", "cytoplasm": ("Suntrap", "even"), "sky": "Glasshouse"}
ORIGIN = {
    "maker": "a living hunter that wears the colours of whoever holds the core",
    "today": "a prism keeps the colour of the team that laid it until it is stolen",
    "needs": "a creature that changes team, band by band, from its nose to its tail",
}
F = W.unit(np.array([0.72, 0.30, 0.62]))         # over the back's middle, this is the way it looks
TOP = W.unit(np.cross(W.unit(np.array([-0.55, 0.10, 0.75])), F))
S = np.cross(TOP, F)


def arc(a, r, side=0.0):
    """a radians forward of the top of its back, r from the middle."""
    return (TOP * math.cos(a) + F * math.sin(a)) * r + S * side


def _back(s):
    a = -0.78 + 1.42 * s
    return arc(a, 720 + 46 * math.sin(math.pi * s) + 40 * max(0, s - 0.8))


TORSO = B.Body(_back, [(0, 46), (0.12, 74), (0.45, 104), (0.75, 92), (0.92, 62), (1, 58)],
               [(0, 52), (0.12, 96), (0.45, 158), (0.75, 138), (0.92, 82), (1, 76)])


def band(s):
    """0..: which band; the fraction tells how far across it."""
    return s * 8.0


def torso(w):
    w.part = "hide"

    def dom(s, f, i, k):
        x = band(s + 0.030 * math.cos(2 * f)) + 30
        return W.BLUE if x % 2 < 0.2 else W.TEAMS[2 if x % 4 < 1.1 else 0]
    TORSO.lay(w, 34, 40, dom, thick=8, stagger=1.0, skip=lambda s, f, i, k: abs(f) > 2.72 and 0.14 < s < 0.86 and i % 6 < 4)
    w.part = "crest"
    for k in range(44):
        s = (k + 0.5) / 44
        c, z, o, b = TORSO.frame(s)
        h = 26 + 20 * math.sin(math.pi * s)
        w.plate(TORSO.at(s, 0, h * 0.62), b, o - z * 0.5, (19, 7, h), W.TEAMS[2])
    w.part = "rib"
    for k in range(9):                                       # ribs inside, seen through the open belly
        s = 0.18 + 0.075 * k
        for m in (-1, 1):
            w.rod([TORSO.at(s, m * f, -17) for f in np.linspace(0.3, 2.5, 9)], 9, 8, 33, W.TEAMS[1], normal=lambda p: p)


def tail(w):
    """Down off the hips, then a flat coil of three turns standing out to one side."""
    root, z = _back(0.0), W.unit(_back(0.0) - _back(0.02))
    centre = arc(-1.62, 800, 90)
    x, y = W.unit(arc(-0.9, 1) - W.unit(centre) * 0.25), None
    n = W.unit(S + 0.35 * F)
    x = W.unit(x - n * (x @ n))
    y = np.cross(n, x)
    coil = [centre + (x * math.cos(t) + y * math.sin(t)) * (232 * (1 - t / 21.5)) for t in np.linspace(0.35, 17.6, 260)]
    if (coil[3] - coil[0]) @ z < 0:
        y = -y
        coil = [centre + (x * math.cos(t) + y * math.sin(t)) * (232 * (1 - t / 21.5)) for t in np.linspace(0.35, 17.6, 260)]
    lead = B.bezier([root, root + z * 90, coil[0] - W.unit(coil[3] - coil[0]) * 90, coil[0]], 24)
    P = W.resample(np.array(list(lead[:-1]) + coil), 9)
    m = len(P) - 1
    path = lambda s: P[min(m, int(s * m))] + (P[min(m, int(s * m) + 1)] - P[min(m, int(s * m))]) * ((s * m) % 1)
    body = B.Body(path, [(0, 46), (0.15, 38), (0.5, 27), (0.8, 19), (1, 9)], back=n)
    w.part = "tail"
    rows = int(body.length(400) / 27)
    body.lay(w, rows, 24, lambda s, f, i, k: W.BLUE if i % 12 == 11 else W.TEAMS[2 if i % 24 < 5 else 0], thick=6)
    w.sow(centre + n * 70, n, W.BASKET)
    w.sow(centre - n * 70, -n, W.BASKET)


def head(w):
    c = _back(1.0)
    z = W.unit(_back(1.0) - _back(0.97))
    z = W.unit(z + W.unit(c) * 0.22)
    o = W.unit(W.unit(c) - z * (W.unit(c) @ z))
    b = np.cross(z, o)
    g = lambda f, s, u: c + z * f + b * s + o * u
    w.part = "skull"
    rows = [(10, 66, 74, 22), (42, 74, 82, 30), (76, 74, 76, 26), (108, 64, 62, 14), (140, 52, 47, 4), (170, 40, 34, -6), (196, 26, 22, -12)]
    for i, (f, wide, tall, up) in enumerate(rows):
        n = max(7, int(math.pi * (wide + tall) / 30))
        for k in range(n):
            a = (k + 0.5) / n * math.tau
            if math.cos(a) < -0.45 and i > 2:                # the mouth is open
                continue
            if i in (2, 3) and abs(abs((a + math.pi) % math.tau - math.pi) - 1.45) < 0.42:
                continue
            p = g(f, wide * math.sin(a), up + tall * math.cos(a))
            q = b * math.sin(a) / wide + o * math.cos(a) / tall
            w.plate(p, q, z, (math.pi * (wide + tall) / n * 0.84, 8, 29), W.BLUE if i == 4 else W.TEAMS[0])
    w.part = "casque"                                        # the helmet: a tall ridge swept back
    for i in range(7):
        for j in range(4 - abs(i - 2) // 2):
            w.plate(g(80 - 28 * i, 0, 110 + 27 * j - 5 * (i - 2) ** 2 * 0.6), b, o - z * 0.7, (24, 8, 26), W.BLUE if j == 0 else W.TEAMS[2])
    w.part = "jaw"
    for m in (-1, 1):
        w.rod([g(26, 58 * m, -56), g(80, 56 * m, -86), g(140, 36 * m, -104), g(184, 10 * m, -112)], 30, 11, 31, W.TEAMS[0], normal=o)
    w.part = "turret"                                        # each eye a cone of rings, looking its own way
    for m in (-1, 1):
        look = W.unit(b * m + (z * 0.55 if m > 0 else -z * 0.35 + o * 0.5))
        e = g(92, 66 * m, 26)
        for q, r in enumerate((45, 38, 30, 21)):
            w.ring(e + look * (4 + 15 * q), look, r, 13, 9, 15 - 2 * q, W.BLUE if q == 3 else W.TEAMS[1 if q % 2 else 2], face="out")
        w.add(e + look * 62, W.frame(look, o), (17, 17, 11), W.TEAMS[0])
    # the tongue: out of the mouth, round the cell, to the fly
    start = g(120, 0, -34)
    a0 = math.atan2(start @ F, start @ TOP)
    r0 = np.linalg.norm(start)
    P = [arc(a0 + 2.0 * t, r0 + (900 - r0) * math.sin(math.pi / 2 * min(1, 2.2 * t)) + 60 * math.sin(5 * t), 210 * t * t) for t in np.linspace(0, 1, 120)]
    w.part = "tongue"
    for m in range(4):
        Q = []
        for i in range(1, 119):
            zz = W.unit(P[i + 1] - P[i - 1])
            u = W.unit(P[i] - zz * (P[i] @ zz))
            f = m * math.pi / 2 + 0.22 * i
            Q.append(P[i] + (u * math.cos(f) + np.cross(zz, u) * math.sin(f)) * (17 + 5 * math.sin(0.4 * i)))
        w.rod(Q, 17, 9, 31, lambda i, n, m=m: W.TEAMS[1] if m % 2 else (W.BLUE if i % 6 == 5 else W.TEAMS[2]), normal=lambda p: p)
    tip, way = P[-1], W.unit(P[-1] - P[-4])
    for q, r in enumerate((24, 37, 46, 47, 40)):
        w.ring(tip + way * (6 + 17 * q), way, r, 15, 12, 9 + q, W.TEAMS[1] if q < 4 else W.BLUE, face="out")
    fly(w, tip + way * 190, way)
    return P


def fly(w, c, way):
    """A dragonfly, resting on nothing."""
    out = W.unit(c - way * (c @ way))
    b = np.cross(way, out)
    z = W.unit(b * 0.8 + way * 0.5)
    b = np.cross(out, z)
    w.part = "prey"
    for i in range(12):
        w.add(c - z * (22 * i - 40), W.frame(z, out), (26 if i < 4 else 14, 24 if i < 4 else 13, 18), W.BLUE if i % 3 == 2 else W.TEAMS[0])
    for m in (-1, 1):
        w.ring(c + z * 64 + b * 14 * m, W.unit(b * m + z), 11, 9, 9, 7, W.TEAMS[2], face="axis")
        for pair, (f, sweep) in enumerate(((24, 0.18), (-8, -0.22))):
            for i in range(6):
                for j in range(2):
                    w.plate(c + z * (f + sweep * 30 * i - 15 * j) + b * m * (30 + 27 * i) + out * (12 + 3 * i), out, b * m, (13, 4, 24), W.TEAMS[1 + (i // 3 + pair) % 2] if j else W.BLUE)


BOUGH = [arc(0, 1), 0]


def bough_at(t):
    a = t * math.tau
    return arc(a, 505 + 16 * math.sin(3 * a), 34 * math.sin(2 * a + 1))


def bough(w):
    body = B.Body(lambda s: bough_at(s % 1), lambda s: 44 + 7 * math.sin(math.tau * 5 * s))
    w.part = "bough"
    body.lay(w, 74, 36, lambda s, f, i, k: W.BLUE if k % 5 == 0 else W.TEAMS[1], thick=8, stagger=0.5, skip=lambda s, f, i, k: (i * 7 + k * 3) % 23 == 0 or np.linalg.norm(body.at(s, f)) < 441)
    rng = np.random.default_rng(SEED)
    for k in range(30):                                      # leaves on forked stems, in whorls, none where the animal stands
        t = (k + 0.5) / 30
        if (t + 0.17) % 1 < 0.32:
            continue
        c, z, o, b = body.frame(t)
        a = k * 2.4
        out = W.unit(o * math.cos(a) + b * math.sin(a) + 0.35 * o)
        if out @ o < -0.2:
            out = W.unit(out + o * 0.9)
        L = rng.uniform(120, 210)
        P = B.bezier([c + out * 48, c + out * (60 + L * 0.5), c + out * (50 + L * 0.8) + z * 60, c + out * (40 + L) + z * 130], 9)
        w.part = "twig"
        w.rod(P, 10, 9, 28, W.TEAMS[1], normal=z)
        w.part = "leaf"
        for i in range(2, 9, 2):
            for m in (-1, 1):
                g = W.unit(P[i] - P[i - 1])
                n = W.unit(np.cross(g, b) + 0.3 * out)
                s = W.unit(np.cross(n, g) * m + g * 0.7)
                q = P[i] + s * 12
                for e, (wide, at_) in enumerate(((21, 14), (32, 42), (19, 69))):
                    w.plate(q + s * at_ + n * 3 * e, n, s, (wide, 5, 25), W.BLUE if e == 0 else W.TEAMS[2])
        if k % 3 == 0:
            w.sow(c + o * 62 + b * 20, o, W.LEDGE)
    return body


def legs(w):
    w.part = "leg"
    for s, ahead in ((0.20, -0.16), (0.74, 0.20)):
        for m in (-1, 1):
            hip = TORSO.at(s, m * 1.95, 4)
            a = -0.78 + 1.42 * s + ahead + 0.07 * m
            foot = bough_at((a / math.tau) % 1) + S * m * 52 + W.unit(bough_at((a / math.tau) % 1)) * 26
            knee = (hip + foot) / 2 + S * m * 120 + F * (60 if ahead > 0 else -60)
            P = B.bezier([hip, knee, knee, foot], 40)
            path = lambda t, P=P: P[min(39, int(t * 39))] + (P[min(39, int(t * 39) + 1)] - P[min(39, int(t * 39))]) * ((t * 39) % 1)
            leg = B.Body(path, [(0, 36), (0.4, 27), (0.8, 21), (1, 25)])
            leg.lay(w, 11, 24, lambda q, f, i, k: W.BLUE if i % 4 == 3 else W.TEAMS[0], thick=7)
            for t in (-1, 1):                                # two bundles of toes, shut on the bough
                for q in range(3):
                    z = W.unit(bough_at((a / math.tau + 0.004) % 1) - bough_at((a / math.tau) % 1))
                    c = bough_at((a / math.tau) % 1)
                    o = W.unit(c)
                    b = np.cross(z, o) * m
                    P2 = [c + z * t * (24 + 13 * q) + (o * math.cos(f) + b * math.sin(f)) * 62 for f in np.linspace(1.0, 2.3 if t > 0 else -0.6, 5)]
                    w.rod(P2, 11, 11, 24, W.TEAMS[0], normal=lambda p, c=c: p - c)


def ground(w):
    """Bark: long plates that split into diamonds, all running with the bough."""
    field = lambda d: W.unit(np.cross(S, d) + 0.25 * S * math.sin(5 * d[0] + 3 * d[1]) + 1e-6 * F - d * 0)
    w.part = "bark"
    for k, line in enumerate(D.streams(lambda d: W.unit(field(d) - d * (field(d) @ d)), 0.105, step=0.035, longest=20, shortest=5, seed=9)):
        mid = line[len(line) // 2]
        dom = W.TEAMS[1 if k % 4 else 2]
        w.rod(line * 441, 32, 7, 29, lambda i, n: W.BLUE if i == 0 else dom, normal=W.unit, taper=lambda t: 0.35 + 0.8 * math.sin(math.pi * min(1, max(0, t))))
        if k % 2 == 0:
            q = W.unit(line[-1] + (line[-1] - line[-2]) * 0.8)
            w.sow(q * 424, q, (W.BED, W.CLIMB)[k // 2 % 2])


def vines(w):
    """Long vines looping through the open air outside the bough, with pairs of broad leaves, each leaf a fold of four panes."""
    rng = np.random.default_rng(SEED + 7)
    rm = D.Room(w)
    for k in range(13):
        a0, side = k * 2.4, W.unit(rng.normal(size=3))
        x, y = W.tangent_pair(side)
        P = [W.unit(x * math.cos(a0 + 2.3 * t) + y * math.sin(a0 + 2.3 * t) + side * (0.45 * math.sin(4 * t + k))) * (860 + 170 * math.sin(3.1 * t + 1.3 * k)) for t in np.linspace(0, 1, 60)]
        t = W.TEAMS[1 if k % 2 else 2]
        w.part = "vine"
        for i in range(0, 58, 2):
            c, g = (P[i] + P[i + 2]) / 2, P[i + 2] - P[i]
            if rm.free(c, 24):
                w.add(c, W.frame(g, c), (11, 10, np.linalg.norm(g) * 0.86), W.BLUE if i % 12 == 10 else t)
        w.part = "broad leaf"
        for i in range(3, 57, 6):
            z, o = W.unit(P[i + 1] - P[i - 1]), W.unit(P[i])
            for m in (-1, 1):
                s = W.unit(np.cross(z, o) * m + z * 0.55 + o * 0.3 * math.sin(i + k))
                n = W.unit(np.cross(s, np.cross(o, s)))
                b = np.cross(s, n)
                q = P[i] + s * 14
                if not rm.free(q + s * 48, 46, 30):
                    continue
                for e, (wide, at_) in enumerate(((25, 22), (30, 54), (17, 84))):
                    for h in (-1, 1):
                        w.plate(q + s * at_ + b * h * wide * 0.52, W.unit(n - b * h * 0.45), s, (wide * 0.9, 5, 27), W.BLUE if e == 2 and h > 0 else W.TEAMS[(0, 2, 2)[(k + i // 6) % 3]])


def swarm(w):
    """What it has not caught yet."""
    rng = np.random.default_rng(SEED + 1)
    rm = D.Room(w)
    w.part = "gnat"
    n = 0
    for _ in range(5000):
        d = W.unit(rng.normal(size=3))
        p = d * rng.uniform(600, 1120)
        if not rm.free(p, 44):
            continue
        g = W.unit(rng.normal(size=3))
        u, v = W.tangent_pair(g)
        t = W.TEAMS[n % 3]
        for i in range(3):
            w.add(p - g * 13 * i, W.frame(g, u), (11 - 2 * i, 10 - 2 * i, 11), W.BLUE if i == 1 else t)
        for m in (-1, 1):
            w.plate(p + v * m * 20 + u * 7, W.unit(u - v * m * 0.4), v * m - g * 0.4, (11, 4, 25), t)
        rm.see()
        n += 1
        if n >= 110:
            break


def build(w):
    torso(w)
    head(w)
    tail(w)
    legs(w)
    bough(w)
    ground(w)
    vines(w)
    swarm(w)
    B.first(w, "casque")
    B.plots(w, W.BASKET, 7, parts=("tongue", "twig"))
    B.plots(w, W.WATER, 9, air=(700, 1090))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": (S * 1850 + TOP * 500 + F * 150).tolist(), "target": (TOP * 120).tolist(), "fov": 62},
    "face": {"pos": (arc(1.15, 1050, 520)).tolist(), "target": _back(1.0).tolist(), "fov": 66},
    "tongue": {"pos": (arc(0.95, 860, 120)).tolist(), "target": arc(1.7, 890, 60).tolist(), "fov": 88},
    "tail": {"pos": (arc(-1.62, 800, 90) + S * 520 + TOP * 120).tolist(), "target": arc(-1.5, 790, 60).tolist(), "fov": 72},
}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.7},
    {"species": "AirPlant", "element": "Time", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Fiddlehead", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.7},
    {"species": "Wisteria", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "VeilLantern", "element": "Time", "count": 5, "cap": 8, "sites": W.BASKET, "scale": 0.6},
    {"species": "Haircap", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Dragonfly", "Time"), ("Dragonfly", "Space"), ("Beetle", "Charge"), ("Toucan", "Time"), ("Hummingbird", "Time"), ("Bee", "Mass"))]
HIVES = []
