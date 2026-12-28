"""One whale singing, with the core for its voice and the song going out from it in rings.

It sings higher than all of the others do. So far nobody has sung back.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "lonelywhale"
SEED = 1294
NAME = "Nobody Has Sung Back Yet"
DESCRIPTION = "Somebody was listening for submarines and heard a whale. All the others sing down at the bottom, where you feel it more than hear it. This one sings a good bit higher, like the lowest note on a tuba. It has been round and round the same ocean for thirty years and more, and they've heard it every winter, and nobody has ever seen it. They don't know if the others can hear it and don't know what to say. But it's getting lower, a little bit every year. It's nearly there."
PARTS = {"nucleus": "Shewonitatthefair", "membrane": "Whaleinside", "cytoplasm": ("Glide", "even"), "sky": "Tallships"}
ORIGIN = {
    "maker": "a living whale, and a long way off some others",
    "today": "a creature that calls and waits",
    "needs": "a sound that you can fly through",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SONG, SEA, WHALE = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b



def curve(P, lo=500, hi=1090, step=40):
    """A smooth line through all of these, kept off the core and inside the wall."""
    C = []
    Q = [P[0]] + P + [P[-1]]
    for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:]):
        for t in np.linspace(0, 1, 16, endpoint=False):
            C.append(0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return W.resample(np.array([hold(p, lo, hi) for p in C]), step)


def whale(w):
    P = curve([at(900, -260, -300), at(820, 160, -260), at(560, 540, -180), at(160, 780, -60), at(-240, 740, 90), at(-520, 560, 220)], 640, 1010, 30); n = len(P)
    b = B.Body(B.path(P), [(0, 40), (0.12, 62), (0.40, 170), (0.68, 206), (0.88, 160), (1, 70)], [(0, 34), (0.12, 56), (0.40, 172), (0.68, 216), (0.88, 176), (1, 90)], back=W.unit(at(0.3, 1, 0.1)))
    skin(w, b, n, 43, 19, lambda s, f, i, q: ("body", (W.BLUE if q % 2 else SEA) if abs(f) > 1.95 and s > 0.45 else W.BLUE if (2 * i + 5 * q) % 19 == 0 else WHALE))      # pleats, under the chin
    g = W.unit(P[-1] - P[-3]); s = W.unit(np.cross(Y, g)); w.part = "snout"
    ball(w, P[-1] - g * 6, (s, np.cross(g, s), g), (94, 78, 92), 90, (38, 22, 38), lambda q, d: SEA if d[1] < -0.15 else WHALE)
    for m in (-1, 1):
        for i in range(17):                                                # the line of its mouth, going down to the corner
            s_ = 0.985 - 0.017 * i; f_ = m * (1.45 + 0.018 * i * (i > 10) * (i - 10)); w.part = "lip"
            w.plate(hold(b.at(s_, f_, 22), 474, 1140), b.out(s_, f_), W.unit(b.path(s_ - 0.02) - b.path(s_)), (22, 26, 30), W.BLUE)
        p, o = b.at(0.70, m * 1.62, 16), b.out(0.70, m * 1.62); g = W.unit(b.path(0.72) - b.path(0.68)); w.part = "eye"
        ball(w, hold(p, 474, 1140), (g, W.unit(np.cross(o, g)), o), (36, 32, 26), 16, (24, 20, 24), SONG)
        for q in range(10):
            t = q / 10 * math.tau; w.part = "lid"
            w.plate(hold(p + g * math.cos(t) * 56 + W.unit(np.cross(o, g)) * math.sin(t) * 48, 474, 1140), o, W.unit(g * math.cos(t) + np.cross(o, g) * math.sin(t)), (31, 24, 20), W.BLUE)
        F = curve([b.at(0.58, m * 1.9, 0), b.at(0.55, m * 1.9, 0) + at(60, -110, 190 * m), b.at(0.55, m * 1.9, 0) + at(170, -210, 330 * m)], 520, 1090, 30)
        for i, p_ in enumerate(F):
            for j in (-1, 0, 1):
                w.part = "fin"
                w.plate(hold(p_ + X * 34 * j * (1 - 0.6 * i / len(F)), 474, 1130), W.unit(at(0, 0.8, -0.6 * m)), X, (36 * (1.1 - 0.6 * i / len(F)), 22, 32), W.BLUE if i == len(F) - 1 else WHALE)
        for d in range(4):                                                 # flukes
            w.part = "fluke"; g = W.unit(at(0.34 + 0.12 * d, -0.60 + 0.10 * d, m * (0.35 + 0.22 * d)))
            w.rod([hold(P[0] + g * (20 + 31 * i), 560, 1135) for i in range(8 - d)], 34, 18, 31, lambda i, *_, d=d: W.BLUE if i == 7 - d else WHALE, normal=W.unit(at(0.6, 0.6, 0)))
    w.part = "back"
    for i in range(4):
        w.plate(hold(b.at(0.26 - 0.022 * i, 0, 20 + 24 * i), 474, 1130), Z, W.unit(at(0.6, 0.8, 0)), (62 - 12 * i, 22, 24), W.BLUE if i == 3 else WHALE)


def song(w):
    """The note, going out from the core in rings, each one farther from the last and thinner."""
    for r in range(6):
        R = 478 + 92 * r + 9 * r * r; z = 150 - 0.40 * (R - 478); k = int(math.tau * R / 44)
        for q in range(k):
            t = q / k * math.tau; o = at(math.cos(t), math.sin(t), 0)
            if (t / math.tau * 6 + 0.27 * r) % 1 > 0.80:                   # with gaps, for flying through
                continue
            for h in range(3 if r < 3 else 2):
                p = o * (R + 4 * h) + Z * (z - 44 * h)
                if not 474 < np.linalg.norm(p) < 1125:
                    continue
                w.part = "song"
                w.plate(p, W.unit(o + Z * 0.35), at(-math.sin(t), math.cos(t), 0), (40, 24, 40), W.BLUE if h == 0 and q % 2 else SONG)


def others(w):
    """Four more, a long way down, going the other way."""
    for q, (x, y, z, g, L) in enumerate(((-620, -760, 60, (-1, 0.1, 0.1), 9), (-20, -990, 180, (-1, 0, 0.2), 10), (520, -800, 380, (-1, 0.05, -0.1), 8), (760, -700, -60, (-1, 0.1, 0.2), 9))):
        g = W.unit(at(*g)); s = W.unit(np.cross(Y, g)); u = np.cross(g, s)
        for i in range(-L, L + 1):
            t = i / L; r = 58 * (1 - t * t) ** 0.6 * (1.15 if t > 0 else 0.85) + 6; o = at(x, y, z) + g * 27 * i + u * 26 * math.sin(2.4 * t)
            for j in range(6):
                a = j / 6 * math.tau; e = s * math.cos(a) + u * math.sin(a); w.part = "other"
                w.plate(hold(o + e * r, 560, 1140), e, g, (r * 1.0, 18, 25), W.BLUE if j in (4, 5) else SEA)
        for m in (-1, 1):
            w.part = "otherfin"
            w.rod([hold(at(x, y, z) - g * 27 * (L + 1) + W.unit(-g + s * m * 0.9) * (12 + 25 * i), 560, 1140) for i in range(4)], 25, 17, 25, SEA, normal=u)
            w.rod([hold(at(x, y, z) + g * 90 + W.unit(-g * 0.6 + s * m) * (58 + 25 * i), 560, 1140) for i in range(4)], 25, 17, 25, SEA, normal=u)


def deep(w):
    for q, d in enumerate(W.fibonacci(900)):                               # light, coming down from a very long way up
        if d @ Y < 0.80 or q % 2:
            continue
        w.part = "surface"
        w.plate(d * 1130, -d, W.unit(np.cross(d, X)), (64, 16, 40), W.BLUE if q % 6 == 0 else SEA)


def build(w):
    whale(w)
    song(w)
    others(w)
    deep(w)
    B.first(w, "eye", "lid", "lip", "snout", "fluke", "fin", "back", "body", "other", "otherfin", "song", "surface")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(-860, 420, 820).tolist(), "target": at(-380, 600, 160).tolist(), "fov": 92},
    "song": {"pos": at(-900, -420, 640).tolist(), "target": at(0, 0, 100).tolist(), "fov": 108},
    "others": {"pos": at(160, -420, 1080).tolist(), "target": at(0, -820, 160).tolist(), "fov": 96},
}
FLORA = [
    {"species": "GiantKelp", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 1.0},
    {"species": "Sargassum", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaLily", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaPen", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Krill", "Charge"), ("Minnow", "Time"), ("Whale", "Mass"), ("Tadpole", "Space"))]
HIVES = []
