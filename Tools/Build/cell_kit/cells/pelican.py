"""A pelican that has scooped up the core, with a good deal of water.

The bill is as long as the world. The pouch hangs from it in strands that have been stretched until they have stood apart, and the core
shines out between them. The water it took in is still running out over the edge.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "pelican"
SEED = 331
NAME = "A Good Mouthful"
DESCRIPTION = "A pelican has the core in its pouch. Fly in under the great bill, run round between the core and the stretched skin, and get out over the edge with the last of the water."
PARTS = {"nucleus": "Gyroid", "membrane": "Shoal", "cytoplasm": ("Drop", "streams"), "sky": "River"}
ORIGIN = {
    "maker": "a living pelican, whose mouth holds more than the rest of it does",
    "today": "whoever reaches the core has it",
    "needs": "a carrier: a creature that scoops up a loose crystal, flies off with it, and drops it if it is startled",
}
Y = W.unit(np.array([-0.08, 0.99, 0.06]))
Z = W.unit(np.array([0.93, 0.0, 0.37]) - Y * (np.array([0.93, 0.0, 0.37]) @ Y))      # the way the bill points
X = np.cross(Y, Z)
PLUME, BILL, WATER = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]


def at(x, y, z):
    return X * x + Y * y + Z * z


def hold(p, lo=462.0, hi=1125.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


EDGE = np.array([(150, 215, -660), (330, 170, -520), (490, 110, -260), (545, 60, 30), (500, 45, 330), (360, 60, 640), (170, 90, 880), (24, 115, 1010)], float)


def edge(t, m=1):
    """The lower half of the bill: two thin bones that have been bowed apart."""
    q = t * (len(EDGE) - 1)
    i = min(len(EDGE) - 2, int(q))
    P = [EDGE[max(0, min(len(EDGE) - 1, j))] for j in (i - 1, i, i + 1, i + 2)]
    f = q - i
    x, y, z = 0.5 * (2 * P[1] + (P[2] - P[0]) * f + (2 * P[0] - 5 * P[1] + 4 * P[2] - P[3]) * f * f + (3 * P[1] - P[0] - 3 * P[2] + P[3]) * f ** 3)
    return at(m * x, y, z)


def skin(t, a):
    """The pouch: t from the throat to the tip, a from one edge (0) under to the other (pi)."""
    r = edge(t)
    x, y, z = r @ X, r @ Y, r @ Z
    deep = 690 * math.sin(math.pi * min(1, 0.10 + 0.90 * t) ** 0.85) ** 0.8
    return hold(at(x * math.cos(a), y - deep * math.sin(a), z - 60 * math.sin(a) * (t - 0.4)), 500, 900)


def pouch(w):
    n = 21
    for k in range(1, n):
        a = math.pi * k / n
        P = W.resample(np.array([skin(t, a) for t in np.linspace(0.02, 0.985, 60)]), 58)
        w.part = "pouch"
        for i in range(len(P) - 1):
            c, g = (P[i] + P[i + 1]) / 2, W.unit(P[i + 1] - P[i])
            t = (i + 0.5) / (len(P) - 1)
            gap = np.linalg.norm(skin(t, a + math.pi / n) - skin(t, a))
            o = W.unit(np.cross(skin(t, a + 0.05) - skin(t, a - 0.05), g))
            if o @ c < 0:
                o = -o
            if gap < 17 and k % 2:
                continue
            w.plate(c, o, g, (min(46, max(11, gap * 0.52)), 12, 52), W.BLUE if k % 5 == 0 else BILL)
    for m in (-1, 1):
        w.part = "edge"
        w.rod([edge(t, m) for t in np.linspace(0, 1, 40)], 34, 40, 58, PLUME, normal=Y)


def upper(w):
    """The upper half: long, flat, grooved, with the hook."""
    P = W.resample(B.bezier([at(0, 470, -640), at(0, 640, -330), at(0, 640, 260), at(0, 470, 760), at(0, 330, 1010)], 80), 54)
    n = len(P) - 1
    for i in range(n):
        c, g = (P[i] + P[i + 1]) / 2, W.unit(P[i + 1] - P[i])
        up = W.unit(np.cross(g, X))
        up = up if up @ Y > 0 else -up
        t = (i + 0.5) / n
        wide = 132 * (1 - 0.42 * math.sin(math.pi * min(1, t * 1.15)) * (t < 0.87))
        w.part = "bill"
        for q in range(5):
            s = q - 2
            w.plate(c + X * s * wide * 0.41 - up * 7 * s * s, W.unit(up + X * s * 0.20), g, (wide * 0.37, 16, 48), W.BLUE if s == 0 else BILL)
        deep = 104 * (1 - 0.72 * t)                                        # the sides, deep at the face and shallow at the tip
        for m in (-1, 1):
            for j in range(2):
                if deep > 40 or j == 0:
                    w.plate(c + X * m * (wide * 1.02 + 8 - 7 * j) - up * (44 + deep * (0.25 + 0.5 * j)), X * m, g, (deep * (0.46 if deep > 40 else 0.8), 15, 48), PLUME if j else BILL)
    w.part = "hook"
    tip = P[-1]
    w.rod([tip + Z * 30 * math.sin(a) - Y * 105 * (1 - math.cos(a)) * 0.62 for a in np.linspace(0.1, 1.7, 6)], 74, 22, 30, PLUME, normal=lambda p: Z, taper=lambda t: 1.1 - 0.6 * t)


NECK = B.Body(B.path(B.bezier([at(0, 440, -720), at(0, 700, -900), at(0, 260, -1090), at(0, -130, -840), at(0, -480, -640), at(0, -760, -520)], 80)),
              [(0, 118), (0.15, 100), (0.45, 84), (0.75, 102), (1, 168)], [(0, 116), (0.15, 98), (0.45, 80), (0.75, 98), (1, 124)])
TRUNK = B.Body(B.path(B.bezier([at(0, -690, -560), at(0, -900, -350), at(0, -960, 60), at(0, -830, 480), at(0, -640, 760)], 60)),
               [(0, 170), (0.25, 262), (0.55, 250), (0.85, 132), (1, 60)], [(0, 120), (0.25, 142), (0.55, 138), (0.85, 86), (1, 44)])


def bird(w):
    look = W.unit(at(0, -0.10, 1))
    up = W.unit(Y - look * (Y @ look))
    c = at(0, 400, -720)
    skull = B.Body(B.path([c - look * 130, c, c + look * 130], 20), [(0, 92), (0.4, 142), (1, 112)], [(0, 100), (0.4, 150), (1, 126)], back=up)
    for m in (-1, 1):
        w.part = "eye"
        p, o = skull.at(0.66, m * 1.12, 8), skull.out(0.66, m * 1.12)
        w.ring(p + o * 9, o, 15, 20, 16, 6, W.BLUE, face="axis")
        w.ring(p, o, 38, 21, 14, 11, BILL, face="axis")
        w.ring(p - o * 3, o, 62, 23, 12, 16, WATER, face="axis")
    w.part = "head"
    skull.lay(w, 8, 34, PLUME, thick=14, stagger=0.5, fill=0.89)
    w.part = "crest"
    for k in range(7):
        q = (k - 3) / 3
        r0 = c - look * 118 + up * 74
        g = W.unit(-look * 0.8 + up * (0.75 - 0.15 * abs(q)) + X * q * 0.7)
        w.rod([hold(r0 + g * L - Y * 0.0016 * L * L) for L in np.linspace(12, 210, 6)], 22, 9, 36, PLUME, normal=up, taper=lambda t: 1.1 - 0.6 * t)
    w.part = "neck"
    B.tufts(w, NECK, 24, 36, lambda s, f, i, k: W.BLUE if (i + 2 * k) % 11 == 0 else PLUME, along=1, out=0.16, long=1.4, thick=12, seed=4)
    w.part = "body"
    B.tufts(w, TRUNK, 17, 54, lambda s, f, i, k: W.BLUE if (i + 2 * k) % 11 == 0 else PLUME, along=1, out=0.16, long=1.4, thick=13, seed=5)
    # wings half open, braced against the weight, drawn up the wall on either side
    for m in (-1, 1):
        n = 17
        for k in range(n):
            q = k / (n - 1)
            root = hold(at(m * (190 + 640 * q), -900 + 560 * q * q, -240 - 60 * q), 640, 1085)
            g = W.unit(Z * (1.0 - 0.95 * q) + X * m * (0.10 + 1.05 * q) + Y * (0.05 + 0.85 * q))
            L = 330 + 130 * math.sin(math.pi * (0.15 + 0.8 * q))
            P = []
            for t in np.linspace(0, 1, 9):
                p = root + g * L * t
                P.append(W.unit(p) * min(1118, np.linalg.norm(root) + 24 * t))
            w.part = "wing"
            w.rod(P, 47, 13, 52, W.BLUE if k > n - 6 else PLUME, normal=W.unit, taper=lambda t: 1.0 - 0.35 * t ** 3)
            w.part = "covert"
            w.rod([p * (np.linalg.norm(p) - 34) / np.linalg.norm(p) for p in P[:5]], 42, 12, 44, BILL if k % 2 else PLUME, normal=W.unit)
    for s in (0.3, 0.55):
        w.sow(TRUNK.at(s, 0, 16), TRUNK.out(s, 0), W.LEDGE)


def spill(w):
    """Water going over both edges and falling to the wall, and the ones that got away with it."""
    rm = D.Room(w)
    for m in (-1, 1):
        for k in range(9):
            t = 0.60 + 0.032 * k
            r0 = edge(t, m) + X * m * 78
            far = 190 + 260 * math.sin(2.3 * k + m) ** 2
            P = [r0 + X * m * (150 * (1 - math.exp(-L / 210))) - Y * (L * L / (L + 170)) for L in np.linspace(20, far + 170, 13)]
            P = [p for p in P if np.linalg.norm(p) < 1100]
            P = P[:next((i for i, p in enumerate(P) if not rm.free(p, 20, 3)), len(P))]
            if len(P) < 4:
                continue
            w.part = "water"
            w.rod(P, 23, 13, 46, W.BLUE if k % 4 == 0 else WATER, normal=X, taper=lambda t: 1.2 - 0.75 * t)
            g = W.unit(P[-1] - P[-2])
            for j in range(2):
                p = P[-1] + g * (48 + 52 * j)
                if np.linalg.norm(p) < 1140 and rm.free(p, 18, 2):
                    w.plate(p, X, g, (20 - 5 * j, 20 - 5 * j, 30 - 6 * j), WATER)
    rm.see()
    w.part = "fish"
    for i in range(34):
        m = 1 if i % 2 else -1
        a = 0.2 + 2.7 * ((i * 0.618) % 1)
        d = W.unit(at(m * (0.62 + 0.45 * ((i * 0.7549) % 1)), 0.62 * math.sin(a), 1.15 * math.cos(a)))
        p = d * (820 + 230 * ((i * 0.5698) % 1))
        if abs(d @ X) > 0.62 or not rm.free(p, 52, 6):
            continue
        g = W.unit(at(0, 0.5 * math.cos(a), -math.sin(a)))
        g = W.unit(g - d * (g @ d))
        s = np.cross(g, d)
        for k, wd in enumerate((20, 38, 44, 32, 15)):
            w.plate(p + g * (44 - 23 * k), d, g, (13, wd, 20), WATER)
        for q in (-1, 1):
            w.plate(p - g * 76 + s * 0 + d * q * 15, s, W.unit(-g + d * q * 0.8), (13, 9, 36), W.BLUE)
        if i % 8 == 0:
            rm.see()
    w.part = "swell"                                                       # the sea it came down on, standing round the wall under it
    c = W.unit(at(0, -1, 0.1))
    u, v = W.tangent_pair(c)
    for ring in range(5):
        a = 1.02 + 0.115 * ring
        n = int(2 * math.pi * 1128 * math.sin(a) / 66)
        for k in range(n):
            q = 2 * math.pi * (k + 0.5 * (ring % 2)) / n
            p = W.unit(c * math.cos(a + 0.03 * math.sin(6 * q + ring)) + (u * math.cos(q) + v * math.sin(q)) * math.sin(a)) * 1126
            if math.sin(4 * q + 1.3 * ring) > 0.72 or not rm.free(p, 34, 5):
                continue
            z = W.unit(np.cross(c, p))
            o = W.unit(p)
            w.plate(p, W.unit(o * 0.86 + np.cross(z, o) * 0.5), z, (60, 11, 59), W.BLUE if ring == 2 else WATER)
            if ring == 1 and k % 12 == 0:
                w.sow(p - o * 24, -o, W.CLIMB)


def build(w):
    upper(w)
    pouch(w)
    bird(w)
    spill(w)
    B.first(w, "eye", "hook", "edge", "bill", "crest", "head")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 3, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(1100, 80, 130).tolist(), "target": at(0, -40, 60).tolist(), "fov": 100},
    "head": {"pos": at(620, 620, -140).tolist(), "target": at(0, 330, -560).tolist(), "fov": 86},
    "front": {"pos": at(420, 200, 1060).tolist(), "target": at(0, 20, 0).tolist(), "fov": 100},
    "under": {"pos": at(760, -560, 560).tolist(), "target": at(0, -60, -60).tolist(), "fov": 96},
}
FLORA = [
    {"species": "GiantKelp", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Clover", "element": "Charge", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.4},
    {"species": "Haircap", "element": "Space", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Thistledown", "element": "Space", "count": 5, "cap": 8, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swallow", "Time"), ("Swallow", "Space"), ("Firefish", "Charge"), ("Tadpole", "Mass"))]
HIVES = []
