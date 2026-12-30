"""A trifle in a glass bowl with one big scoop gone: sponge, fruit, jelly, custard and cream in rings round the core, and a spoon still standing in it.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "justasmallone"
SEED = 2053
NAME = "Just a Small One"
DESCRIPTION = "She only wanted a small one. It is a rule of trifles that you can see everything that happened, in order, through the side. First somebody was careful with the sponge. Then there was sherry, and they were less careful. The core is in the jelly, where the big peach was. Fly in where the spoon went, past the cream, past the custard, and look at the cliff. It is slowly coming down. It makes a noise when it goes, and everybody laughs. There are hundreds and thousands on the top and nobody has ever counted. A cat has been sitting very near the table for some time, looking at the wall. Go on, then. Just to even up the edge."
ORIGIN = {
    "maker": "an aunt, from memory, in the good bowl",
    "today": "there are nine people here and it has been dished up for three",
    "needs": "a cliff of soft layers, every one a different thing to fly through",
}
SPONGE, JELLY, CREAM = W.TEAMS
AX = W.unit([-0.08, 0.90, 0.42])
S = W.unit(np.cross(AX, [0.0, 0.0, 1.0]))
T = np.cross(S, AX)
if T[2] < 0:
    T = -T
UP = np.array([0.0, 1.0, 0.0])
CUT = 0.95


def at(a, r, h=0.0):
    return (S * math.sin(a) + T * math.cos(a)) * r + AX * h


def ok(p, lo=446, hi=1145):
    return lo < np.linalg.norm(p) < hi


def there(a):
    return abs((a + math.pi) % math.tau - math.pi) > CUT


def rim(h):
    return 720 + 0.24 * h


def layers(w):
    """The layers, seen where the spoon went: on the two cut faces and in the round, each of its own stuff."""
    rng = np.random.default_rng(SEED)
    for j in range(40):                                                      # sponge fingers standing round the bottom, like bricks
        a = math.tau * (j + 0.5) / 40
        for i in range(3):
            p = at(a, 640, -560 + 74 * i)
            if there(a) and ok(p):
                w.part = "sponge"
                w.plate(p, at(a, 1.0), AX, (88, 52, 69), W.BLUE if i == 2 else SPONGE)
    for ring in range(5):
        r = 110 + 108 * ring
        n = max(6, int(math.tau * r / 104))
        for j in range(n):
            a = math.tau * (j + 0.5 * (ring % 2)) / n
            p = at(a, r, -610)
            if ok(p) and (there(a) or r < 200):
                w.part = "sponge"
                w.plate(p, AX, at(a, 1.0), (math.tau * r / n * 0.9, 40, 98), SPONGE)
    for j in range(46):                                                      # jelly, in clear upright panes with fruit in it
        a = math.tau * (j + 0.5) / 46
        for i in range(4):
            h = -330 + 74 * i
            p = at(a, 668, h)
            if there(a) and ok(p):
                w.part = "jelly"
                w.plate(p, at(a, 1.0), AX, (80, 14, 69), W.BLUE if (i + j) % 6 == 0 else JELLY)
    for s in (-1, 1):                                                        # the two cut faces
        a = s * (CUT - 0.02)
        n = np.cross(AX, at(a, 1.0))
        for i in range(12):
            h = -560 + 74 * i
            for k in range(6):
                r = 140 + 92 * k + rng.uniform(-8, 8)
                p = at(a, r, h) + n * rng.normal() * 9
                if not ok(p) or r > rim(h) - 60:
                    continue
                colour, part = (SPONGE, "sponge") if i < 3 else (JELLY, "jelly") if i < 7 else (W.BLUE, "custard") if i < 9 else (CREAM, "cream")
                w.part = part
                w.plate(p, n, AX, (87, 20, 69), colour)
    for k in range(17):                                                      # fruit in the jelly: slices, each a fan
        a = math.tau * (k + 0.5) / 17
        if not there(a):
            continue
        c = at(a, 560, -210 + 60 * math.sin(k * 2.4))
        m = W.unit(at(a, 1.0) + AX * rng.normal() * 0.5)
        u, v = W.tangent_pair(m)
        for e in range(7):
            f = math.tau * e / 7
            p = c + (u * math.cos(f) + v * math.sin(f)) * 44
            if ok(p):
                w.part = "fruit"
                w.plate(p, m, u * math.cos(f) + v * math.sin(f), (34, 26, 52), CREAM)


def top(w):
    """Custard, then cream piped in rosettes, then hundreds and thousands and one cherry each."""
    rng = np.random.default_rng(SEED + 1)
    for j in range(44):
        a = math.tau * (j + 0.5) / 44
        for i in range(2):
            p = at(a, 690 + 22 * i, 8 + 74 * i)
            if there(a) and ok(p):
                w.part = "custard"
                w.plate(p, at(a, 1.0), AX, (92, 20, 69), W.BLUE)
    for ring, n in ((660, 11), (400, 7)):
        for k in range(n):
            a = math.tau * (k + 0.5) / n
            if not there(a) and ring > 500:
                continue
            c = at(a, ring, 250 if ring > 500 else 330)
            for i in range(26):                                              # one squeeze of the bag, wound up to a point
                t = i / 25
                f = i * 0.72
                R = 105 * (1 - t) ** 0.8 + 6
                p = c + (S * math.cos(f) + T * math.sin(f)) * R + AX * 150 * t
                g = W.unit(-S * math.sin(f) + T * math.cos(f) + AX * 0.12)
                if ok(p):
                    w.part = "cream"
                    w.plate(p, S * math.cos(f) + T * math.sin(f) + AX * 0.5, g, (44, 26, max(26, 0.68 * R)), CREAM if i % 9 else W.BLUE)
            for d in W.fibonacci(12):
                p = c + AX * 200 + d * 40
                if ok(p):
                    w.part = "cherry"
                    w.plate(p, d, W.tangent_pair(d)[0], (38, 16, 38), JELLY)
    for k in range(150):
        a, r = rng.uniform(0, math.tau), 730 * math.sqrt(rng.random())
        p = at(a, r, rng.uniform(250, 560))
        if (there(a) or rng.random() < 0.3) and ok(p, 520):
            w.part = "sprinkle"
            w.plate(p, rng.normal(size=3), rng.normal(size=3), (15, 15, 48), (SPONGE, JELLY, CREAM)[k % 3])


def bowl(w):
    """The glass: a cut pattern of long diamonds round the outside, a foot, and the rim; and the spoon."""
    for i in range(7):
        h = -520 + 132 * i
        n = 26
        for j in range(n):
            a = math.tau * (j + 0.5 * (i % 2)) / n
            p = at(a, rim(h) + 70, h)
            if ok(p) and (there(a) or i < 3):
                g = np.cross(AX, at(a, 1.0))
                w.part = "glass"
                for s in (-1, 1):
                    w.plate(p + g * s * 46, at(a, 1.0), AX + g * s * 0.75, (18, 12, 140), W.BLUE)
    for j in range(60):
        a = math.tau * (j + 0.5) / 60
        p = at(a, rim(340) + 80, 372)
        if ok(p) and there(a):
            w.part = "rim"
            w.plate(p, at(a, 1.0), np.cross(AX, at(a, 1.0)), (34, 30, 84), W.BLUE)
    a = 0.42
    g = W.unit(AX * 0.86 + at(a, 0.5) + at(a + 1.57, 0.16))
    c = at(0.18, 560, -260)
    side = W.unit(np.cross(g, at(a, 1.0)))
    n = np.cross(side, g)
    for i in range(-3, 4):
        for j in range(-2, 3):
            if (i / 3.4) ** 2 + (j / 2.6) ** 2 > 1:
                continue
            p = c + g * i * 58 + side * j * 54 - n * (46 - 9 * (i * i * 0.5 + j * j))
            if ok(p):
                w.part = "spoon"
                w.plate(p, n + side * -0.22 * j - g * 0.12 * i, g, (51, 16, 55), SPONGE)
    for i in range(12):
        p = c + g * (215 + 68 * i)
        if ok(p):
            w.part = "spoon"
            w.plate(p, n, g, (34 + 3 * i, 20, 64), SPONGE)


def build(w):
    layers(w)
    top(w)
    bowl(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "spoon", "cherry", "cream", "fruit", "sponge", "jelly", "custard", "rim", "glass", "sprinkle")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(at(0.80, 1090, 150), [0, -20, 0], 110, AX),
    "side": eye(at(1.9, 1100, 60), [0, 0, 0], 108, AX),
    "cliff": eye(at(-0.35, 780, 60), at(1.3, 330, -60), 108, AX),
    "top": eye(at(2.6, 560, 900), at(0.4, 160, 0), 108),
}
PARTS = {"nucleus": "Itsaysdrycleanonly", "membrane": "Restaurant", "cytoplasm": ("Strawberries", "even"), "sky": "Teapots"}
FLORA = [
    {"species": "Hibiscus", "element": "Mass", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Mistletoe", "element": "Charge", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Kitten", "Space", 2), ("Ladybird", "Mass", 4), ("Hummingbird", "Time", 3), ("Koi", "Charge", 3))]
HIVES = []
