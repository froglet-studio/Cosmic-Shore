"""A vulture hunched behind the core with its shoulders up round its ears, leaning over to see how it is.

The core is perfectly well. The vulture has said that it can wait.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "vulture"
SEED = 571
NAME = "No Hurry on My Account"
DESCRIPTION = "A vulture has settled in a dead tree right behind the core, and is leaning over to see how it is getting on. The core is perfectly well. The vulture has said that it can wait. Fly up inside the cloak of its wings, out over the collar, and along the bare neck to the end of its bill."
PARTS = {"nucleus": "Gargoyle", "membrane": "Baobab", "cytoplasm": ("Offthecliff", "even"), "sky": "Onlyresting"}
ORIGIN = {
    "maker": "a living vulture, and a tree that ran out of water",
    "today": "a creature that eats the dead comes when something has died",
    "needs": "a creature that settles beside whoever is weakest and only waits, so that a pilot in trouble can tell how much trouble by how near it is sitting",
}
Y = W.unit(np.array([0.05, 0.99, 0.12]))
Z = W.unit(np.array([0.52, 0.0, 0.85]) - Y * (np.array([0.52, 0.0, 0.85]) @ Y))
X = np.cross(Y, Z)
BARE, TREE, COAT = W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, part, P, r0, r1, dom, pane=40, every=5):
    P = W.resample(np.array([hold(p, 480, 1130) for p in P]), pane)
    for i in range(1, len(P) - 1):
        r = r0 + (r1 - r0) * i / len(P)
        w.part = part
        w.ring(P[i], W.unit(P[i + 1] - P[i - 1]), r, pane * 0.88, 15, max(5, int(2 * math.pi * r / 38)), W.BLUE if i % every == 0 else dom)
    return P


def edge(m, u):
    """The line of the shoulder, from the collar out and down to the wrist."""
    return at(m * (130 + 590 * u ** 0.85), 800 - 90 * u - 330 * u ** 3.2, -400 + 190 * u * u)


def cloak(w):
    for m in (-1, 1):
        w.part = "shoulder"                                                # up round its ears
        for j in range(17):
            u = (j + 0.5) / 17
            p, g = edge(m, u), W.unit(edge(m, min(1, u + 0.03)) - edge(m, max(0, u - 0.03)))
            n = np.cross(g, Z)
            n = W.unit(n if n @ Y > 0 else -n)
            for q in range(4):
                f = -0.5 + 0.55 * q
                o = W.unit(n * math.cos(f) + Z * math.sin(f))
                w.plate(p + o * 64 - Z * 24, o, g, (42, 17, 40), W.BLUE if (j + 2 * q) % 9 == 0 else COAT)
        for lay, (cnt, L0, L1, part) in enumerate(((13, 1120, 760, "long feather"), (12, 560, 430, "covert"), (11, 260, 220, "small feather"))):
            for j in range(cnt):                                           # and hanging from it, the wings, shut like a coat
                u = 0.20 + 0.80 * j / (cnt - 1)
                root = edge(m, u) - Y * (26 + 8 * lay) + Z * (18 + 21 * lay)
                L = L1 + (L0 - L1) * u
                P = []
                for e in np.linspace(0, L, max(4, int(L / 52))):
                    t = e / 1000
                    p = root - Y * e + X * m * (90 * math.sin(math.pi * min(1, t * 1.1)) - 170 * t * t) + Z * (70 * t + 20 * math.sin(j * 1.7) * t)
                    r = np.linalg.norm(p)
                    if r > 1125:
                        break
                    P.append(p if r > 486 else p * 486 / r)
                if len(P) < 3:
                    continue
                w.part = part
                w.rod(P, 46, 14, 50, W.BLUE if (j + lay) % 4 == 1 else COAT, normal=W.unit(X * m * 0.6 + Z * 0.8), taper=lambda t: 1.06 - 0.30 * t * t)
    body = B.Body(B.path([at(0, -560, -470), at(0, -260, -600), at(0, 160, -640), at(0, 560, -520)], 30), [(0, 150), (0.3, 330), (0.7, 380), (1, 250)], [(0, 90), (0.4, 110), (1, 100)], back=-Z)
    w.part = "chest"
    B.tufts(w, body, 26, 46, lambda s, f, i, q: W.BLUE if (3 * i + 2 * q) % 19 == 0 else COAT, along=-1, out=0.10, long=1.5, thick=16, seed=3)


def collar(w):
    c, a = at(0, 690, -330), W.unit(Y * 0.62 + Z * 0.78)
    x, y = X, np.cross(a, X)
    w.part = "collar"
    for r, (n, R, L, lift) in enumerate(((34, 172, 150, 0.60), (30, 146, 118, 0.05), (26, 122, 84, -0.5))):
        for j in range(n):
            f = 2 * math.pi * (j + 0.5 * (r % 2)) / n
            d = x * math.cos(f) + y * math.sin(f)
            g = W.unit(d - a * lift)
            nn = W.unit(np.cross(np.cross(d, a), g))
            k = 1 + 0.12 * math.sin(j * 2.4)
            for h in (0, 1):
                p = c + a * 26 * r + d * R + g * L * k * (0.25 + 0.5 * h)
                if 480 < np.linalg.norm(p) < 1140:
                    w.plate(p, nn, g, ((29, 21)[h] * (1 - 0.1 * r), 14, L * k * 0.46), BARE if (j + h) % 5 else W.BLUE)


def head(w):
    P = tube(w, "neck", B.bezier([at(0, 690, -330), at(0, 900, -270), at(-40, 1000, 20), at(-110, 950, 280), at(-110, 780, 400)], 60), 78, 60, BARE, 36, 3)
    c = at(-90, 670, 455)
    look = W.unit(X * 0.80 - Y * 0.58 + Z * 0.22)                          # its head on one side
    up = W.unit(Y + Z * 0.35 - look * ((Y + Z * 0.35) @ look))
    s_ = np.cross(up, look)
    for m in (-1, 1):
        o = W.unit(s_ * m * 0.86 + up * 0.50 + look * 0.1)
        w.part = "eye"
        w.plate(c + o * 136 + look * 20, o, look, (34, 15, 34), W.BLUE)
        for i, r in enumerate((44, 66)):
            w.ring(c + o * (124 - 14 * i) + look * 20, o, r, 23, 16, (10, 15)[i], (COAT, TREE)[i], face="axis")
        w.part = "brow"                                                    # concerned
        w.rod([c + o * 142 + look * 20 + (up * 0.75 - look * 0.66) * 78 + W.unit(look + s_ * m * 0.55) * e for e in (-62, -20, 22, 64)], 24, 22, 38, TREE, normal=o)
    w.part = "head"
    for d in W.fibonacci(150):
        if d @ look < 0.80:
            w.plate(c + s_ * (d @ s_) * 104 + up * (d @ up) * 100 + look * (d @ look) * 132, d, W.unit(look - d * (d @ look) + up * 1e-3), (32, 14, 32), BARE)
    w.part = "bill"
    for j in range(9):
        t = j / 8
        q = c + look * (128 + 178 * t - 34 * t ** 4) + up * (26 - 74 * t ** 3.2)
        g = W.unit(look * (1 - 0.72 * t ** 3) - up * 1.1 * t ** 2.4)
        k = 62 * (1 - 0.62 * t ** 1.6)
        for m in (-1, 1):
            w.plate(q + s_ * m * 0.52 * k + up * 0.30 * k, W.unit(s_ * m + up * 0.55), g, (1.15 * k, 15, 24), W.BLUE if j > 6 else TREE)
            if t < 0.75:
                w.plate(q + s_ * m * 0.40 * k - up * 0.72 * k, W.unit(s_ * m - up * 0.9), g, (0.62 * k, 14, 24), W.BLUE)
    for m in (-1, 1):
        w.part = "nostril"
        w.plate(c + look * 176 + up * 62 + s_ * m * 40, W.unit(up * 0.6 + s_ * m), look, (13, 13, 36), COAT)


def tree(w):
    P = tube(w, "bough", B.bezier([at(-1080, -330, -60), at(-620, -700, -330), at(0, -640, -470), at(560, -640, -330), at(1010, -430, 60)], 80), 62, 46, TREE)
    tube(w, "trunk", B.bezier([at(120, -1110, -200), at(40, -900, -330), at(60, -700, -430)], 30), 116, 92, TREE)
    for m in (-1, 1):                                                      # its feet
        c = at(m * 190, -575, -395)
        w.part = "foot"
        w.rod([c + Y * e for e in (6, 44, 82, 118)], 44, 40, 36, BARE, normal=Z)
        for j in range(4):
            g = W.unit(Z * 0.9 + X * (j - 1.5) * 0.42)
            Q = [c + g * 20, c + g * 60 + Y * 6, c + g * 100 - Y * 12, c + g * 128 - Y * 52]
            w.rod(Q, 27, 26, 36, BARE, normal=Y)
            w.part = "claw"
            w.rod([c + g * 134 - Y * 80, c + g * 124 - Y * 122], 17, 17, 40, W.BLUE, normal=g)
            w.part = "foot"
    rng = np.random.default_rng(3)
    for i in range(3, len(P) - 2, 2):
        g = W.unit(P[i + 1] - P[i - 1])
        d = W.unit(P[i] / np.linalg.norm(P[i]) * 0.6 - Y * 0.5 + Z * rng.uniform(-0.2, 0.9) + g * rng.uniform(-0.9, 0.9))
        Q = [P[i] + d * 72]
        for j in range(7):
            d = W.unit(d + rng.normal(0, 0.30, 3))
            Q.append(Q[-1] + d * 42)
        Q = [q for q in Q if 480 < np.linalg.norm(q) < 1135]
        if len(Q) > 2:
            w.part = "twig"
            w.rod(Q, 21, 21, 42, TREE if i % 4 else W.BLUE, normal=g, taper=lambda u: 1.25 - 0.8 * u)
    w.sow(P[len(P) // 4] + Y * 70, Y, W.LEDGE)


def ground(w):
    """Mud that was a pond, dried into tiles that curl up at the edges."""
    rng = np.random.default_rng(9)
    pts = []
    for i in range(5000):
        a, r = rng.uniform(0, 2 * math.pi), 800 * math.sqrt(rng.uniform(0, 1))
        q = np.array([r * math.cos(a), r * math.sin(a)])
        if all((q - t) @ (q - t) > 150 ** 2 for t in pts):
            pts.append(q)
    for n, q in enumerate(pts):
        R = min(min(np.linalg.norm(q - t) for t in pts if t is not q) * 0.5, 96) - 5
        for j in range(6):
            f = 2 * math.pi * (j + 0.3 * (n % 3)) / 6
            d = X * math.cos(f) + Z * math.sin(f)
            p = at(q[0], -850 + 0.00016 * (q @ q), q[1]) + d * R * 0.56 + Y * 7
            if 560 < np.linalg.norm(p) < 1130:
                w.part = "mud"
                w.plate(p, W.unit(Y - d * 0.30), d, (R * 0.52, 15, R * 0.66), W.BLUE if n % 3 == 0 else BARE)


def build(w):
    head(w)
    collar(w)
    cloak(w)
    tree(w)
    ground(w)
    B.first(w, "eye", "brow", "nostril", "bill", "head", "neck", "collar", "claw", "foot", "shoulder", "small feather", "covert", "long feather", "chest", "trunk", "bough", "twig", "mud")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 100, 1150).tolist(), "target": at(0, 120, 0).tolist(), "fov": 108},
    "bill": {"pos": at(160, 520, 1020).tolist(), "target": at(20, 640, 300).tolist(), "fov": 92},
    "cloak": {"pos": at(-760, -470, 660).tolist(), "target": at(80, 200, -300).tolist(), "fov": 104},
    "collar": {"pos": at(620, 860, 160).tolist(), "target": at(-60, 640, -200).tolist(), "fov": 98},
}
FLORA = [
    {"species": "Lithops", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "PricklyPear", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Welwitschia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "CenturyPlant", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Vulture", "Mass"), ("Vulture", "Time"), ("Scarab", "Charge"), ("Jerboa", "Space"))]
HIVES = []
