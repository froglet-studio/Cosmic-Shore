"""An electric eel lying round the core with the current on, and every line of the field drawn in.

The head is one end of the battery and the tail is the other. The lines go from one to the other the way they really do.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "electriceel"
SEED = 587
NAME = "It Is Not Even Angry"
DESCRIPTION = "An electric eel lies in a ring round the core with the current on. Its head is one end of the battery and its tail is the other, and each line runs from one to the other the way the field really does. Follow one all the way over. This is only how it looks for things. It is not even angry."
PARTS = {"nucleus": "Shehasawarmheart", "membrane": "Stilldrawingit", "cytoplasm": ("Filament", "streams"), "sky": "Pylons"}
ORIGIN = {
    "maker": "a living electric eel, having a look round",
    "today": "a creature sees with its eyes, so darkness hides you from it",
    "needs": "a creature with a field: lines that stand in the space round it, that bend when a pilot flies through them, and that tell it where the pilot is",
}
Y = W.unit(np.array([0.12, 0.97, 0.20]))
Z = W.unit(np.array([-0.70, 0.0, 0.71]) - Y * (np.array([-0.70, 0.0, 0.71]) @ Y))
X = np.cross(Y, Z)
LINE, HIDE, THROAT = W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]
A0, A1 = 1.98, 1.98 + 2 * math.pi * 0.80                                    # head, tail tip


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def way(s, r=640.0):
    a = A0 + (A1 - A0) * s
    r = r + 46 * math.sin(6 * math.pi * s) * s + 30 * math.exp(-(s / 0.1) ** 2)
    return X * math.cos(a) * r + Y * math.sin(a) * r + Z * (60 * math.sin(4 * math.pi * s + 0.4) + 110 * math.exp(-(s / 0.10) ** 2))


def eel(w):
    body = B.Body(way, [(0, 84), (0.03, 128), (0.09, 142), (0.25, 128), (0.6, 100), (0.85, 60), (1, 14)], [(0, 72), (0.03, 104), (0.09, 126), (0.25, 128), (0.6, 112), (0.85, 76), (1, 18)], back=Z)
    n = 104
    for i in range(n):
        s = (i + 0.5) / n
        rnd = math.tau * math.sqrt((body.wide(s) ** 2 + body.tall(s) ** 2) / 2)
        m = max(5, int(rnd / 39))
        L = np.linalg.norm(body.path(min(1, s + 0.5 / n)) - body.path(s - 0.5 / n))
        for q in range(m):
            f = ((q + 0.5) / m * math.tau + math.pi) % math.tau - math.pi
            p, o = body.at(s, f, 0), body.out(s, f)
            g = W.unit(body.path(min(1, s + 0.01)) - body.path(max(0, s - 0.01)))
            wd = np.linalg.norm(body.at(s, f + math.pi / m) - body.at(s, f - math.pi / m))
            outer = o @ W.unit(way(s)) > 0.45
            w.part = "hide"
            w.plate(p, o, g, (wd * 0.90, 15, L * 0.90), THROAT if s < 0.17 and not outer and f * f > 0.5 else W.BLUE if (i * 2 + q * 3) % 13 == 0 else HIDE)
    # the long fin along the belly, rippling: this is all it swims with
    for i in range(96):
        s = 0.17 + 0.80 * i / 95
        c, z, _o, _b = body.frame(s)
        d = W.unit(W.unit(way(s)) + Z * 0.62 * math.sin(i * 0.62))
        r = (body.wide(s) + body.tall(s)) / 2
        w.part = "fin"
        for j in range(2):
            w.plate(c + d * (r + 24 + 38 * j), W.unit(np.cross(d, z)), d, (30, 11, 35), LINE if j else W.BLUE)
    c, z, o, b = body.frame(0.0)
    g = -z
    up = o
    s_ = np.cross(up, g)
    w.part = "lip"
    for m in (1, -1):                                                      # a mouth like a letter box
        for j in range(13):
            u = (j - 6) / 6
            w.plate(c + g * (20 + 48 * (1 - u * u)) + s_ * u * 104 + up * m * (20 + 16 * (1 - u * u)), W.unit(g + up * m * 0.6 + s_ * u * 0.5), s_, (30, 20, 20), THROAT)
    for m in (-1, 1):
        e = W.unit(s_ * m * 0.6 + up * 0.8)
        q = c - g * 40 + s_ * m * 58 + up * 84
        w.part = "eye"                                                     # very small. It does not use them much
        w.plate(q + e * 24, e, g, (22, 13, 22), W.BLUE)
        w.ring(q + e * 16, e, 30, 18, 13, 9, LINE, face="axis")
        w.part = "whisker"
    return body


def field(w):
    """Lines of the field of a head and a tail, followed step by step from the one to the other."""
    north, south = way(0.0) + W.unit(way(0.0) - way(0.02)) * 60, way(0.985)
    def pull(p):
        a, b = p - north, p - south
        return a / np.linalg.norm(a) ** 3 - b / np.linalg.norm(b) ** 3
    core = 470.0
    lines = 0
    for i, d in enumerate(W.fibonacci(66)):
        p = north + d * 74
        P = [p]
        for _ in range(520):
            v = W.unit(pull(p))
            r = np.linalg.norm(p)
            if r < core:                                                   # round the core, not through it
                v = W.unit(v - p / r * min(0, v @ (p / r)) + p / r * 0.25)
            if r > 1085:
                v = W.unit(v - p / r * max(0, v @ (p / r)) - p / r * 0.12)
            p = p + v * 12
            P.append(p)
            if np.linalg.norm(p - south) < 60:
                break
        Q = [q for q in P if 440 < np.linalg.norm(q) < 1130]
        if len(Q) < 12 or any(q @ Z > 380 and math.hypot(q @ X, q @ Y) < 620 for q in Q):
            continue                                                       # nothing hangs in front of the pilot
        Q = W.resample(np.array(Q), 58)
        lines += 1
        w.part = "line"
        for j in range(1, len(Q) - 1):
            g = W.unit(Q[j + 1] - Q[j - 1])
            beat = math.exp(-(((j / len(Q) * 3.0 + i * 0.13) % 1) - 0.5) ** 2 / 0.03)     # three pulses on the way along each
            w.plate(Q[j], W.unit(Q[j]), g, (13 + 17 * beat, 10 + 7 * beat, 50), W.BLUE if beat < 0.12 else THROAT if beat > 0.86 else LINE)
    for c, sg in ((north, 1), (south, -1)):                                # the two ends
        for r in range(3):
            a = W.unit(way(0.0) - way(0.02)) if sg > 0 else W.unit(way(0.985) - way(0.965))
            w.part = "pole"
            w.ring(c + a * (26 + 30 * r), a, 40 + 26 * r, 14, 14, 12 + 5 * r, THROAT if sg > 0 else LINE)


def roots(w):
    """The flooded forest: drowned roots, and the small fish that have just stopped moving."""
    rm = D.Room(w)
    rng = np.random.default_rng(4)
    for k in range(13):
        a = 2 * math.pi * k / 13
        d = W.unit(X * math.cos(a) * 0.9 + Y * math.sin(a) * 0.9 - Z * 0.75)
        P = [d * 1125]
        g = W.unit(-d + rng.normal(0, 0.5, 3))
        for _ in range(11):
            g = W.unit(g + rng.normal(0, 0.30, 3) + P[-1] / 1125 * 0.35)
            P.append(hold(P[-1] + g * 58, 700, 1130))
        for q in W.resample(np.array(P), 50):
            if rm.free(q, 36, 3):
                w.part = "root"
                w.plate(q, W.unit(q), g, (34, 26, 44), HIDE)
        rm.see()
    n = 0
    for i in range(900):
        d = W.unit(rng.normal(0, 1, 3))
        p = d * rng.uniform(760, 1080)
        if p @ Z > 300 and math.hypot(p @ X, p @ Y) < 700:
            continue
        if not rm.free(p, 66, 4):
            continue
        g = W.unit(np.cross(d, Y) + rng.normal(0, 0.25, 3))
        s_ = W.unit(np.cross(Y, g))
        u = np.cross(g, s_)
        w.part = "fish"
        for a, h, wd in ((34, 24, 15), (6, 40, 21), (-22, 28, 15)):
            w.plate(p + g * a, s_, g, (h, wd, 26), W.BLUE if a == 6 else THROAT)
        for m in (-1, 1):
            w.plate(p - g * 52 + u * m * 13, s_, W.unit(-g + u * m * 0.7), (15, 10, 32), THROAT)
        rm.see()
        n += 1
        if n >= 95:
            break


def build(w):
    eel(w)
    field(w)
    roots(w)
    B.first(w, "eye", "lip", "pole", "hide", "fin", "line", "root", "fish")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 60, 1150).tolist(), "target": at(0, 0, 0).tolist(), "fov": 108},
    "head": {"pos": at(-560, 420, 900).tolist(), "target": at(-300, 560, 90).tolist(), "fov": 92},
    "line": {"pos": at(-1010, 100, 380).tolist(), "target": at(0, 240, 0).tolist(), "fov": 104},
    "tail": {"pos": at(640, 700, 560).tolist(), "target": at(300, 480, 0).tolist(), "fov": 100},
}
FLORA = [
    {"species": "WaterHyacinth", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "RootCurtain", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "GiantPad", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "MossBeard", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Eel", "Charge"), ("Eel", "Time"), ("Pike", "Mass"), ("Crayfish", "Space"))]
HIVES = []
