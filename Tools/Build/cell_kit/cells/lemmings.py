"""Nine lemmings running round the core on a turntable with snow on it, and a man with a camera.

In the film there were thousands.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "lemmings"
SEED = 1291
NAME = "There Were Only Nine of Us"
DESCRIPTION = "They don't, you know. They never did. There was a film about it once and it won a prize, and everybody has believed it ever since. Some children had sold them to a man for a small coin each. He put snow on a turntable, and he put the lemmings on the turntable, and round and round they went, and if you point the camera very low it looks like all the lemmings in the world. Then he needed an ending. They'd been quite happy where they were, eating moss."
PARTS = {"nucleus": "Somebodysin", "membrane": "Filmstudio", "cytoplasm": ("Downhill", "even"), "sky": "Pencil"}
ORIGIN = {
    "maker": "nine living lemmings, a long way from home",
    "today": "a creature that everybody has got the wrong story about",
    "needs": "a crowd that is only the same few going round",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
MACHINE, SNOW, FUR = W.TEAMS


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


def tilt(p):
    """The table is tipped a little towards you, so that you can see how it's done."""
    a = 0.52; return at(p[0], p[1] * math.cos(a) - p[2] * math.sin(a), p[1] * math.sin(a) + p[2] * math.cos(a))


def lemming(w, a, big, leap):
    o = tilt(np.array([math.cos(a), 0, math.sin(a)])); u = tilt(np.array([0, 1.0, 0])); g = tilt(np.array([-math.sin(a), 0, math.cos(a)])); R = 700; r = 122 * big; c = o * R + u * (-170 + r + 44 + leap); f = g; s = np.cross(u, f); w.part = "fur"
    ball(w, c, (s, u, f), (r * 0.80, r * 0.78, r * 1.22), int(r * r / 128), (33, 24, 33), lambda q, d: W.BLUE if d[1] < -0.45 or q % 10 == 0 else FUR if d[1] < 0.55 or abs(d[0]) > 0.35 else MACHINE)
    h = c + f * r * 1.22 + u * r * 0.16; w.part = "face"
    ball(w, h, (s, u, f), (r * 0.62, r * 0.58, r * 0.64), int(r * r / 205), (27, 23, 27), lambda q, d: W.BLUE if d[1] < -0.3 else FUR)
    w.part = "nose"
    w.plate(hold(h + f * r * 0.76, 474, 1145), f, u, (30, 26, 22), MACHINE)
    for m in (-1, 1):
        n_ = W.unit(s * m * 0.72 + f * 0.60 + u * 0.36); w.part = "eye"
        w.plate(hold(h + n_ * r * 0.74, 474, 1145), n_, u, (29, 27, 29), MACHINE); w.part = "ear"
        w.plate(hold(h + (u * 0.62 + s * m * 0.62 - f * 0.30) * r * 0.86, 474, 1145), W.unit(f + s * m * 0.5), u, (30, 22, 30), FUR)
        for z, k in ((0.62, m), (-0.62, -m)):                              # feet, going like anything
            w.part = "foot"
            w.rod([hold(c + f * r * z + s * m * r * 0.52 - u * (r * 0.72 + 21 * j) + f * k * (8 + 17 * j), 474, 1140) for j in range(3)], 26, 28, 22, lambda j, *_: W.BLUE if j == 2 else FUR)
    w.part = "tail"
    w.plate(hold(c - f * r * 1.34 + u * 8, 474, 1140), u, f, (22, 24, 40), W.BLUE)


def table(w):
    """A turntable with a skirt of machinery, and snow put on it with a shovel."""
    for r in range(11):
        R = 505 + 41 * r; k = int(math.tau * R / 46)
        for q in range(k):
            a = (q + 0.5 * (r % 2)) / k * math.tau; h = 15 * math.sin(7 * a + r) if 1 < r < 9 else 0; p = tilt(np.array([math.cos(a) * R, -175 + h, math.sin(a) * R])); track = abs(R - 700) < 24; w.part = "snow"
            w.plate(p, tilt(np.array([0, 1.0, 0])), tilt(np.array([-math.sin(a), 0, math.cos(a)])), (38, 22, 42), W.BLUE if track or r in (0, 10) else SNOW)
    for q in range(64):                                                    # teeth, all the way round underneath
        a = q / 64 * math.tau; e = np.array([math.cos(a), 0, math.sin(a)]); g = tilt(np.array([-math.sin(a), 0, math.cos(a)]))
        for j in range(3):
            w.part = "gear"
            w.plate(tilt(e * (900 + (34 if q % 2 and j == 1 else 0)) - np.array([0, 222 + 42 * j, 0])), tilt(e), g, (74 if j != 1 else 52, 28, 38), W.BLUE if j == 0 and q % 4 == 0 else MACHINE)
    for q in range(8):                                                     # spokes, and the post
        a = q / 8 * math.tau; e = np.array([math.cos(a), 0, math.sin(a)]); w.part = "spoke"
        w.rod([tilt(e * (180 + 42 * i) - np.array([0, 545 - 0.36 * 42 * i, 0])) for i in range(16)], 40, 34, 40, lambda i, *_: W.BLUE if i % 5 == 4 else MACHINE)
    for j in range(9):
        for q in range(8):
            a = q / 8 * math.tau; e = np.array([math.cos(a), 0, math.sin(a)]); w.part = "post"
            w.plate(tilt(e * 96 - np.array([0, 560 + 50 * j, 0])), tilt(e), tilt(np.array([0, 1.0, 0])), (70, 26, 46), W.BLUE if j % 4 == 0 else MACHINE)


def camera(w):
    """On three legs, pointed very low, with somebody's cap on back to front behind it."""
    c = at(-690, 560, 120); f = W.unit(at(-350, 40, 470) - c); u = W.unit(Y - f * (Y @ f)); s = np.cross(u, f)
    for i in range(-2, 3):
        for j in range(-2, 3):
            for k_ in range(-3, 4):
                if max(abs(i) / 2, abs(j) / 2, abs(k_) / 3) < 1:
                    continue
                n_ = s * np.sign(i) if abs(i) == 2 else u * np.sign(j) if abs(j) == 2 else f * np.sign(k_); g = f if abs(k_) < 3 or abs(i) == 2 or abs(j) == 2 else u; w.part = "camera"
                w.plate(hold(c + s * 38 * i + u * 38 * j + f * 38 * k_, 474, 1140), n_, g, (35, 22, 35), W.BLUE if (i + j + k_) % 7 == 0 else MACHINE)
    for r in range(4):
        for q in range(12):
            a = q / 12 * math.tau; e = s * math.cos(a) + u * math.sin(a); w.part = "lens"
            w.plate(hold(c + f * (146 + 34 * r) + e * (52 + 6 * r), 474, 1140), e, f, (31, 22, 31), W.BLUE if r == 3 else SNOW)
    for m in (-1, 1):                                                      # two reels
        o = c + u * 176 + f * 92 * m
        for r in (38, 78):
            k = int(math.tau * r / 27)
            for q in range(k):
                a = q / k * math.tau; w.part = "reel"
                w.plate(hold(o + (f * math.cos(a) + u * math.sin(a)) * r, 474, 1140), s, f * math.cos(a) + u * math.sin(a), (36, 40, 23), W.BLUE if r == 78 and q % 4 == 0 else MACHINE)
    for q in range(3):
        a = q / 3 * math.tau + 0.4; g = W.unit(at(0.40 * math.cos(a) - 0.25, -1, 0.40 * math.sin(a) - 0.15)); w.part = "leg"
        w.rod([hold(c - u * 110 + g * 34 * i, 600, 1138) for i in range(17)], 26, 26, 34, lambda i, *_: W.BLUE if i % 6 == 5 else SNOW)


def build(w):
    for i in range(9):
        lemming(w, i / 9 * math.tau + 0.12 * math.sin(i * 2.3), 1 + 0.10 * math.sin(i * 1.9), 34 * max(0, math.sin(i * 2.6)))
    camera(w)
    table(w)
    B.first(w, "eye", "nose", "ear", "face", "foot", "tail", "fur", "lens", "reel", "camera", "leg", "snow", "gear", "spoke", "post")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "near": {"pos": at(-240, 260, 1100).tolist(), "target": at(-60, -60, 600).tolist(), "fov": 92},
    "camera": {"pos": at(-300, 980, 560).tolist(), "target": at(-640, 520, 120).tolist(), "fov": 84},
    "below": {"pos": at(420, -760, 760).tolist(), "target": at(0, -300, 0).tolist(), "fov": 108},
}
FLORA = [
    {"species": "ReindeerLichen", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "StarMoss", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Saxifrage", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "CottonGrass", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Midge", "Time"), ("Wisp", "Charge"), ("Tadpole", "Space"))]
HIVES = []
