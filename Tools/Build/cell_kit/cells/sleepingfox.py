"""A fox asleep in a ring round the core, with its nose under its own tail, in a nest trodden out of long grass.

Seen from over the pole it is one closed ring: hips, back, shoulders, head, and then the brush, which comes round from the other side
to cover the nose. The core is the warm place in the middle that it curled up round. Round about, the cubs sleep the same way.
"""
import math

import numpy as np

import bodies as B
import detail as D
import land
import room
import world as W

KEY = "sleepingfox"
SEED = 131
NAME = "Fast Asleep"
DESCRIPTION = "A great fox sleeps curled round the core, nose under its tail. Fly the long curve of its back, slip between brush and chin, and drop into the warm middle."
PARTS = {"nucleus": "Hesstillinit", "membrane": "Nightwood", "cytoplasm": ("Afterdark", "even"), "sky": "Moonring"}
ORIGIN = {
    "maker": "a living fox that found the core still warm on a cold night and lay down round it",
    "today": "creatures never rest: they swim or graze until they die",
    "needs": "sleep: a creature that curls up beside something warm, lets others come close, and wakes if it is struck",
}
Y = W.unit(np.array([0.30, 0.88, 0.36]))                 # the pole it is seen from
X, Z = W.tangent_pair(Y)
FUR, SOFT, GRASS = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]


def ring(a, r, h=0.0):
    return (X * math.cos(a) + Z * math.sin(a)) * r + Y * h


def deg(x):
    return math.radians(x)


BODY = B.Body(lambda s: ring(deg(4 + 214 * s), 712 + 22 * math.sin(math.pi * s), 10 * math.sin(2 * math.pi * s)),
              [(0, 95), (0.07, 172), (0.20, 212), (0.45, 184), (0.70, 196), (0.88, 142), (1, 100)],
              [(0, 100), (0.07, 176), (0.20, 212), (0.45, 186), (0.70, 196), (0.88, 160), (1, 116)])
HEAD = B.Body(lambda s: ring(deg(212 + 62 * s), 712 - 40 * s, 30 - 40 * s),
              [(0, 100), (0.14, 168), (0.32, 192), (0.48, 128), (0.60, 74), (0.90, 46), (1, 28)],
              [(0, 112), (0.16, 142), (0.34, 134), (0.50, 92), (0.62, 62), (0.90, 42), (1, 26)], back=Y)
TAIL = B.Body(lambda s: ring(deg(6 - 104 * s), 770 + 55 * math.sin(math.pi * min(1, 1.1 * s)) - 130 * s ** 3, -30 - 60 * math.sin(math.pi * s)),
              [(0, 48), (0.12, 78), (0.40, 142), (0.66, 148), (0.86, 96), (1, 18)])


def fur(w, body, rows, pane, dom, lift, name, skip=None, long=1.3, first=0.0, last=1.0, seed=1):
    """Tufts laid like roof tiles: each stands off a little at its far end and covers the root of the next."""
    w.part = name
    rng = np.random.default_rng(seed)
    for i in range(rows):
        s = first + (last - first) * (i + 0.5) / rows
        n = max(5, int(round(math.tau * (body.wide(s) + body.tall(s)) / 2 / pane)))
        step = body.length(40) * (last - first) / rows
        for k in range(n):
            f = ((k + 0.5 * (i % 2)) / n * math.tau + math.pi) % math.tau - math.pi
            if skip and skip(s, f):
                continue
            o, z = body.out(s, f), body.frame(s)[1]
            g = W.unit(z * lift[0] + o * lift[1])
            wide = math.tau * (body.wide(s) + body.tall(s)) / 2 / n
            w.plate(body.at(s, f, 6 + step * 0.5 * lift[1]), W.unit(o - g * (o @ g)), g, (wide * 0.80, 7.5, step * long * rng.uniform(0.86, 1.04)), dom(s, f, i, k))


def fox(w):
    def coat(s, f, i, k):
        belly = body_in(s, f)
        if abs(belly) < 0.95:
            return SOFT
        return W.BLUE if i % 9 == 4 and k % 2 == 0 else FUR

    def body_in(s, f):                                    # angle away from the side that faces the core
        return (f - math.pi + math.pi) % math.tau - math.pi
    fur(w, BODY, 44, 58, coat, (-1, 0.13), "fur", skip=lambda s, f: False)
    fur(w, TAIL, 26, 56, lambda s, f, i, k: SOFT if s > 0.60 else (W.BLUE if i % 7 == 3 and k % 2 else FUR), (1, 0.24), "brush", long=1.5, seed=2)
    fur(w, HEAD, 21, 42, lambda s, f, i, k: W.BLUE if s > 0.955 else (SOFT if abs(f) > 1.05 and s > 0.26 else FUR), (-1, 0.08), "head", seed=3)
    for m in (-1, 1):
        w.part = "ear"
        c, z, o, b = HEAD.frame(0.22)
        root = HEAD.at(0.22, m * 0.80, 4)
        g = W.unit(o * 0.34 + b * m * 0.62 - z * 0.70)
        side = W.unit(np.cross(g, o))
        face = W.unit(np.cross(side, g))
        face = face if face @ o > 0 else -face
        for i in range(7):                                # a tall ear, soft inside and dark at the tip
            t = i / 6
            half = 112 * (1 - t) ** 0.8 + 9
            n = 3 if i < 4 else 2 if i < 6 else 1
            for k in range(n):
                q = ((k + 0.5) / n - 0.5) * 2
                bend = -face * (34 * q * q)
                p = root + g * (24 + 46 * i) + side * q * half * (1 - 0.5 / n) * 1.0 + bend
                w.plate(p, face + side * q * 0.4, g, (2 * half / n * 0.88, 9, 44), W.BLUE if i > 4 else (SOFT if n == 3 and k == 1 else FUR))
        w.part = "eye"                                    # shut: one long lash line, curving down
        P = [HEAD.at(0.36 + 0.17 * q, m * (0.72 + 0.30 * math.sin(math.pi * q)), 10) for q in np.linspace(0, 1, 9)]
        w.rod(P, 21, 14, 22, W.BLUE, normal=lambda p: p)
        w.part = "whisker"
        for k in range(3):
            a = HEAD.at(0.80, m * (1.3 + 0.2 * k), 4)
            go = W.unit(b * m * 1.0 + o * (0.42 - 0.3 * k) - z * 0.35)
            w.rod([a + go * 150 * q - o * 26 * q * q for q in np.linspace(0, 1, 5)], 6, 6, 36, SOFT, normal=o)
    w.part = "leg"                                       # the hind foot and both forepaws, folded in on the near side
    for a0, a1, h, r in ((20, 330, 165, 640), (205, 262, -120, 610), (196, 250, -170, 720)):
        a1 = a1 - 360 if a1 > 300 else a1
        P = [ring(deg(a0 + (a1 - a0) * q), r - 20 * math.sin(math.pi * q), h * (1 - 0.2 * q)) for q in np.linspace(0, 1, 30)]
        n = len(P) - 1
        leg = B.Body(lambda s, P=P, n=n: P[min(n, int(s * n))] + (P[min(n, int(s * n) + 1)] - P[min(n, int(s * n))]) * ((s * n) % 1), [(0, 78), (0.3, 56), (0.75, 40), (0.92, 50), (1, 34)])
        leg.lay(w, 12, 42, lambda s, f, i, k: W.BLUE if s > 0.6 else FUR, thick=9, stagger=0.5)


def nest(w):
    """Long grass bent round and round into a bowl under the fox, and standing up in blades at the rim."""
    rng = np.random.default_rng(SEED)
    w.part = "nest"
    for j in range(17):
        lat = -1.18 + 0.066 * j
        r = 1020 + 40 * math.sin(j * 1.9)
        R = r * math.cos(lat)
        for q in range(2):
            a0 = rng.uniform(0, math.tau)
            span = rng.uniform(3.6, 5.2)
            P = [ring(a0 + span * t, R + 26 * math.sin(5 * t * span + j), r * math.sin(lat) + 34 * math.sin(3 * t * span + 2 * j + 3 * q)) for t in np.linspace(0, 1, 60)]
            w.rod(P, 32, 10, 66, lambda i, n, j=j, q=q: W.BLUE if i % 8 == 7 else (GRASS if (j + q) % 3 else SOFT), normal=lambda p: p, taper=lambda t: 0.35 + 0.75 * math.sin(math.pi * min(1, max(0, t))))
    w.part = "blade"
    for k in range(64):
        a = k * math.tau / 64 + rng.uniform(-0.04, 0.04)
        L = rng.uniform(190, 420)
        lean = rng.uniform(0.15, 0.6)
        P = [ring(a + lean * t * t, 1085 - 60 * t * t, -90 + L * t - 40 * t * t) for t in np.linspace(0, 1, 9)]
        w.rod(P, 34, 13, 50, GRASS if k % 3 else SOFT, normal=ring(a, 1), taper=lambda t: 1.1 - 0.9 * t)
        if k % 5 == 0:
            w.sow(P[-1] + Y * 8, Y, W.LEDGE)


def cub(w, d, G, team, turn):
    """A small one, curled the same way."""
    u, v = W.tangent_pair(d)
    c = d * 1000
    p = lambda a, r, h=0.0: c + (u * math.cos(a + turn) + v * math.sin(a + turn)) * r * G - d * h * G
    w.part = "cub"
    t = W.TEAMS[team]
    for i in range(19):                                   # body, head and brush are one run of rings round a ring
        a = deg(-88 + 19.5 * i)
        size = float(np.interp(i, [0, 2, 4, 5, 8, 12, 14, 15, 17, 18], [10, 26, 22, 34, 40, 36, 28, 31, 16, 8]))
        soft = i < 2 or i == 18
        o, z = W.unit(p(a, 1) - c), W.unit(p(a + 0.05, 1) - p(a - 0.05, 1))
        n = 7 if size > 20 else 4
        for k in range(n):
            f = k * math.tau / n
            g = o * math.cos(f) - d * math.sin(f)
            w.plate(p(a, 68) + g * size * G, g, z, (math.tau * size / n * 0.9 * G, 6, 25 * G), W.BLUE if soft else t)
    for m in (-1, 1):
        e = p(deg(-88 + 19.5 * 14.6), 68 + 15 * m, 28)
        w.plate(e - d * 16 * G, W.unit(p(0.3, 1) - c), -d, (17 * G, 5, 34 * G), t)
    w.sow(c - d * 12, -d, W.BASKET)


def build(w):
    fox(w)
    nest(w)
    rng = np.random.default_rng(SEED + 1)
    rm = D.Room(w)
    n = 0
    for d in D.scatter(rng, 90, 0.28):
        G = rng.uniform(1.05, 1.5)
        if d @ Y < 0.05 or d @ Y > 0.80 or not rm.free(d * 1000, 112 * G, 24):
            continue
        cub(w, d, G, (1, 0, 1, 2)[n % 4], rng.uniform(0, math.tau))
        rm.see()
        n += 1
        if n >= 13:
            break
    B.plots(w, W.BED, 9, air=(430, 470))
    B.plots(w, W.CLIMB, 9, parts=("nest",))
    B.plots(w, W.BASKET, 6, air=(700, 1050))
    B.plots(w, W.WATER, 9, air=(620, 1060))
    room.open_starts(w)
    land.first(w, "eye")


SHOTS = {
    "whole": {"pos": (Y * 1235 + ring(deg(250), 60)).tolist(), "target": (Y * 10 + X * 20).tolist(), "fov": 92},
    "nose": {"pos": (ring(deg(300), 860, 860)).tolist(), "target": ring(deg(246), 690, 40).tolist(), "fov": 74},
    "back": {"pos": (ring(deg(120), 1130, 420)).tolist(), "target": ring(deg(100), 420, 0).tolist(), "fov": 84},
    "under": {"pos": (ring(deg(300), 640, 330)).tolist(), "target": ring(deg(215), 740, 60).tolist(), "fov": 92},
}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.5},
    {"species": "Haircap", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Horsetail", "element": "Time", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 0.4},
    {"species": "VeilLantern", "element": "Time", "count": 6, "cap": 9, "sites": W.BASKET, "scale": 0.6},
    {"species": "Radiolarian", "element": "Space", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Thistledown", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Fennec", "Time"), ("Fennec", "Space"), ("Silkmoth", "Time"), ("Beetle", "Mass"), ("Wisp", "Charge"), ("Rootvole", "Time"))]
HIVES = []
