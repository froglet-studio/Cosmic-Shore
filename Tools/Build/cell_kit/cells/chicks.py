"""Five chicks in a nest, blind and bald, with their mouths wide open at the core.

They have felt the branch move, and that is all they need to know. The smallest one is trying the hardest.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "chicks"
SEED = 401
NAME = "Open Wide"
DESCRIPTION = "Five chicks have felt the nest move and are all mouth. The core is what they think is for dinner. Fly from throat to throat round the ring, down between the thin necks, and out through the weave of the nest."
PARTS = {"nucleus": "Oneofthegirls", "membrane": "Shelaiditherself", "cytoplasm": ("Firstouting", "globes"), "sky": "Hebroughtflowers"}
ORIGIN = {
    "maker": "five living chicks, and a parent that has been back two hundred times today",
    "today": "the young of a creature feed themselves from the moment they appear",
    "needs": "a brood: young that cannot move, that open towards whatever comes near, and that a parent must bring crystals to before they fledge",
}
Y = W.unit(np.array([-0.03, 0.99, 0.08]))
Z = W.unit(np.array([0.87, 0.0, 0.49]) - Y * (np.array([0.87, 0.0, 0.49]) @ Y))        # toward the open side
X = np.cross(Y, Z)
SKIN, GAPE, TWIG = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def chick(w, a, k, seed):
    """At angle `a` round the core from the front. `k` is its size."""
    out = X * math.sin(a) + Z * math.cos(a)
    side = np.cross(Y, out)
    p = lambda r, y, s=0.0: out * r + Y * y + side * s
    f = lambda s, g, i, q: W.BLUE if (3 * i + q) % 11 == 0 else SKIN
    low = -470 - 90 * (1 - k)
    body = B.Body(B.path(np.array([hold(q, 560, 960) for q in B.bezier([p(560, -780), p(840, -760), p(900, low - 60), p(760, low + 90)], 40)])),
                  [(0, 90 * k), (0.35, 218 * k), (0.7, 190 * k), (1, 96 * k)], [(0, 80 * k), (0.35, 170 * k), (0.7, 150 * k), (1, 90 * k)])
    top = 130 + 90 * k - 190 * (1 - k)
    neck = B.Body(B.path(np.array([hold(q, 600, 1010) for q in B.bezier([p(780, low + 60), p(740, low + 260), p(960, top - 330), p(840, top)], 50)])), [(0, 104 * k), (0.4, 66 * k), (1, 82 * k)])
    c = neck.path(1.0)
    g = W.unit(-out * 0.72 + Y * 0.70)                                      # where the mouth points
    up = W.unit(Y - g * (Y @ g))
    c = c + g * 40 * k
    w.part = "throat"
    for i in range(5):
        w.ring(c + g * (96 - 30 * i) * k, g, (104 - 17 * i) * k, 30 * k, 26, 12, W.BLUE if i == 4 else GAPE)
    w.part = "bill"
    # two broad halves of a bill, hinged at the cheeks, with the soft pale lip all round
    for m, open_, far in ((1, 0.78, 330), (-1, 0.66, 300)):
        d = W.unit(g * math.cos(open_) + up * m * math.sin(open_))
        n = W.unit(up * m * math.cos(open_) - g * math.sin(open_))
        root = c + g * 96 * k + up * m * 78 * k
        rows = 9
        for i in range(rows):
            t = (i + 0.5) / rows
            half = (178 * (1 - t ** 1.7) ** 0.8 + 20) * k
            cols = max(3, int(round(2 * half / (37 * max(0.8, k)))))
            for q in range(cols):
                x = ((q + 0.5) / cols * 2 - 1)
                lip = abs(x) > 1 - 2.0 / cols or i == rows - 1
                w.plate(root + d * far * k * t + side * x * half + n * (34 * k * (1 - x * x) * (1 - t) + (0 if abs(x) > 1 - 2.0 / cols or i == rows - 1 else 9)), W.unit(n - side * x * 0.35), d,
                        (2 * half / cols * 0.90, 22 if lip else 40, far * k / rows * 0.90), W.BLUE if lip and (i + q) % 4 == 0 else SKIN if lip else GAPE)
    w.part = "tongue"
    w.rod([c + g * L * k - up * (52 - 0.0009 * L * L) * k for L in np.linspace(110, 290, 6)], 58 * k, 20, 35 * k, W.BLUE, normal=up, taper=lambda t: 1.1 - 0.7 * t)
    skull = B.Body(B.path([c - g * 150 * k, c - g * 30 * k, c + g * 78 * k], 20), [(0, 96 * k), (0.5, 168 * k), (1, 150 * k)], [(0, 90 * k), (0.5, 140 * k), (1, 112 * k)], back=up)
    for m in (-1, 1):                                                      # great shut eyes, still under the skin
        w.part = "eye"
        q, o = skull.at(0.56, m * 1.12, 2), skull.out(0.56, m * 1.12)
        u, v = W.tangent_pair(o)
        for i, r in enumerate((14, 38, 60)):
            n = (4, 9, 13)[i]
            for j in range(n):
                b = 2 * math.pi * j / n
                d = u * math.cos(b) + v * math.sin(b)
                w.plate(q + d * r * k + o * (34 - 0.0085 * r * r) * k, W.unit(o + d * r * 0.012), d, (2 * math.pi * r * k / n * 0.86, 13, 21 * k), W.BLUE if i == 0 else TWIG)
    w.part = "head"
    B.tufts(w, skull, 9, 32 * k, f, along=-1, long=1.35, thick=11, out=0.08, seed=seed)
    w.part = "down"                                                        # a few wisps, standing straight up
    for j in range(15):
        s, b = 0.12 + 0.05 * j, (-0.62, 0.0, 0.62)[j % 3]
        q, o = skull.at(min(0.84, s), b, 6), skull.out(min(0.84, s), b)
        P = [q + o * L * k + side * 0.0016 * L * L * (1 if j % 2 else -1) for L in np.linspace(6, 150 + 40 * math.sin(j * 2.3), 5)]
        if max(np.linalg.norm(x) for x in P) < 1140:
            w.rod(P, 17, 9, 36 * k, W.BLUE if j % 4 == 0 else TWIG, normal=side, taper=lambda t: 1.2 - 0.7 * t)
    w.part = "neck"
    B.tufts(w, neck, 17, 31 * k, f, along=-1, long=1.35, thick=11, out=0.10, seed=seed + 1)
    w.part = "body"
    B.tufts(w, body, 13, 38 * k, f, along=1, long=1.4, thick=11, out=0.10, seed=seed + 2)
    for m in (-1, 1):                                                      # a stub of a wing, with quills like a comb
        w.part = "stub"
        r0 = body.at(0.62, m * 1.5, 4)
        o = body.out(0.62, m * 1.5)
        e = W.unit(o * 0.55 - Y * 0.75)
        w.rod([hold(r0 + e * L * k, 560, 1110) for L in np.linspace(0, 190, 6)], 58 * k, 44 * k, 36 * k, SKIN, normal=o, taper=lambda t: 1.1 - 0.4 * t)
        for j in range(6):
            q = r0 + e * (30 + 30 * j) * k
            h = W.unit(out * 0.6 - Y * 0.7 + e * 0.2)
            w.rod([hold(q + h * L * k, 560, 1118) for L in (26, 60, 94)], 14, 13, 32 * k, TWIG, normal=o)
    w.sow(body.at(0.4, 0, 14), body.out(0.4, 0), W.CLIMB)


def nest(w):
    """Sticks, pushed in from every side and never cut to length: thick ones outside, thin ones within, some still with a leaf."""
    rm = D.Room(w)
    c = -Y
    u, v = W.tangent_pair(c)
    n = 0
    for lay in range(4):
        m = 40 - 3 * lay
        for k in range(m):
            q0 = 2 * math.pi * (k + 0.27 * lay) / m
            turn = (1 if lay % 2 else -1) * (0.95 + 0.12 * lay) * (1 + 0.18 * math.sin(k * 2.7))
            top = 1.34 + 0.10 * math.sin(3 * q0 + lay) + (0.13 if k % 5 == 0 else 0)
            run = []
            P = []
            for t in np.linspace(-0.03, 1, 15):
                a = top - 1.02 * t
                q = q0 + turn * t
                d = c * math.cos(a) + (u * math.cos(q) + v * math.sin(q)) * math.sin(a)
                P.append(W.unit(d) * (1138 - 26 * lay - 30 * math.sin(math.pi * max(0, t))))
            for p in P + [None]:
                if p is not None and rm.free(p, 20, 3):
                    run.append(p)
                    continue
                if len(run) > 3:
                    w.part = "stick"
                    w.rod(run, 30 - 3 * lay, 21, 70, W.BLUE if (k + lay) % 6 == 0 else TWIG, normal=W.unit, taper=lambda t: 1.2 - 0.55 * t)
                    if n % 7 == 0:
                        w.part = "leaf"
                        g, o = W.unit(run[1] - run[0]), W.unit(run[0])
                        for e, wd in ((36, 34), (72, 46), (108, 36), (140, 18)):
                            q = run[0] - g * e - o * e * 0.35
                            if 480 < np.linalg.norm(q) < 1140:
                                w.plate(q, W.unit(o - g * 0.35), g, (wd, 10, 32), TWIG)
                    if n % 16 == 0:
                        w.sow(run[2] * 0.97, -W.unit(run[2]), W.CLIMB)
                    n += 1
                run = []


def build(w):
    for i, (a, k) in enumerate(((0.92, 1.0), (-0.86, 0.94), (2.05, 0.96), (-1.98, 1.0), (3.10, 0.72))):
        chick(w, a, k, 5 + 7 * i)
    nest(w)
    B.first(w, "throat", "bill", "tongue", "eye", "down", "head", "neck")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 5, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 420, 1010).tolist(), "target": at(0, 20, 0).tolist(), "fov": 108},
    "mouth": {"pos": at(-60, 640, 560).tolist(), "target": at(640, 180, 420).tolist(), "fov": 92},
    "above": {"pos": at(60, 1080, 160).tolist(), "target": at(0, 0, -20).tolist(), "fov": 108},
    "under": {"pos": at(0, -260, 1040).tolist(), "target": at(0, -200, 0).tolist(), "fov": 104},
}
FLORA = [
    {"species": "Muguet", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Foxglove", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Mistletoe", "element": "Mass", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("WeaverBird", "Space"), ("Ladybird", "Charge"), ("Midge", "Time"), ("Siskin", "Mass"))]
HIVES = []
