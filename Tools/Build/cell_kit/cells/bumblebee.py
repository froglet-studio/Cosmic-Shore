"""A bumblebee flying home with the core slung underneath her in all six legs.

It is about four times as heavy as she is. She has not worked that out, and nobody is going to tell her.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "bumblebee"
SEED = 1009
NAME = "Do Not Tell Her It Is Heavy"
DESCRIPTION = "A bumblebee is not a graceful thing, but she gets there. She has found the core, decided it is hers, picked it up in all six legs and set off home with it. She flies by shoving the air about rather than by gliding. Fly in between her legs, round the core, up behind a wing and along the fur of her back."
PARTS = {"nucleus": "Itsaiddonotopen", "membrane": "Idontknowhowitstaysup", "cytoplasm": ("Cleanandjerk", "streams"), "sky": "Mindthebannister"}
ORIGIN = {
    "maker": "a living bumblebee",
    "today": "a creature eats what it finds where it finds it",
    "needs": "a load: a creature that picks up what it has found and carries it home whole, slower for the weight, and can be made to drop it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
DARK, FUR, WING = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b



def coat(w, part, c, ax, r, L, bands, n):
    """Fur: short plates standing out in rows, a different colour to each band."""
    ax = W.unit(ax)
    a, b = W.tangent_pair(ax)
    rows = max(5, int(L * 2 / 46))
    for i in range(rows):
        t = -1 + 2 * (i + 0.5) / rows
        rr = r * math.sqrt(max(0.05, 1 - t * t * 0.94))
        k = max(7, int(math.tau * rr / 50))
        for q in range(k):
            f = math.tau * (q + 0.5 * (i % 2)) / k
            d = a * math.cos(f) + b * math.sin(f)
            n_ = W.unit(d + ax * t * 0.9)
            p = c + ax * t * L + d * rr
            w.part = part
            dom = bands(t)
            w.plate(hold(p, 520, 1130), n_, W.unit(ax - n_ * (ax @ n_)), (math.tau * rr / k * 0.80, 15, 40), W.BLUE if (3 * i + q) % 14 == 0 else dom)
            if (i + q) % 2 == 0:                                           # the hairs
                w.part = "hair"
                h = hold(p + n_ * 33 - ax * 16, 520, 1130)
                w.plate(h, W.unit(ax + n_ * 0.4), W.unit(n_ - ax * 0.9), (22, 13, 38), dom)


THORAX, TAIL, HEAD = at(150, 770, 60), at(-540, 510, 60), at(590, 560, 110)


def bee(w):
    coat(w, "chest", THORAX, at(1, -0.12, 0), 206, 196, lambda t: FUR if t > 0.30 or t < -0.62 else DARK, 0)
    coat(w, "belly", TAIL, at(0.74, 0.62, 0), 262, 330, lambda t: DARK if t > 0.40 or -0.05 > t > -0.55 else FUR, 0)
    g = W.unit(at(0.50, -0.80, 0.30))
    o = W.unit(at(0.85, 0.5, 0.2) - g * (at(0.85, 0.5, 0.2) @ g))
    s_ = np.cross(o, g)
    w.part = "head"
    ball(w, HEAD, (s_, o, g), (140, 112, 150), 120, (42, 20, 42), lambda q, d: FUR if d @ o > 0.72 else DARK)
    for m in (-1, 1):
        w.part = "eye"
        ball(w, HEAD + s_ * m * 120 + g * 8 + o * 24, (s_, o, g), (46, 62, 96), 38, (32, 20, 32), WING)
        P = [HEAD + o * 90 + s_ * m * 42, HEAD + o * 210 + s_ * m * 80 + g * 20, HEAD + o * 250 + s_ * m * 130 + g * 190]
        w.part = "feeler"
        w.rod(W.resample(np.array([hold(p, 500, 1140) for p in B.bezier(P, 16)]), 38), 25, 23, 34, DARK, normal=s_)
    w.part = "tongue"
    w.rod([HEAD + g * L - o * 0.0009 * L * L for L in (150, 186, 222, 258)], 24, 22, 32, W.BLUE, normal=o)
    for m in (-1, 1):                                                      # six legs, right round it
        for i, (x, x1, y1) in enumerate(((230, 330, -230), (110, 40, -430), (-20, -330, -260))):
            r = at(x, 650, 60 + m * 130)
            knee = at(x * 1.5 + (x1 - x) * 0.35, 470, m * 560 + 40)
            foot = hold(at(x1, y1, m * 190), 474, 500)
            low = hold((knee + foot) * 0.5 + Z * m * 190, 520, 640)
            P = W.resample(np.array([hold(p, 470, 1100) for p in B.bezier([r, knee, low, foot], 40)]), 48)
            n = len(P)
            for j in range(n - 1):
                g_ = W.unit(P[j + 1] - P[j])
                out = W.unit(P[j] - g_ * (P[j] @ g_))
                wd = (62 if j < n * 0.4 else 44 if j < n * 0.75 else 30) * (1.5 if i == 2 and 0.4 * n < j < 0.75 * n else 1)
                w.part = "leg"
                w.plate((P[j] + P[j + 1]) / 2, out, g_, (wd * 1.25, wd * 0.4, 42), DARK if j % 5 != 4 else W.BLUE)
            if i == 2:                                                     # a full basket
                w.part = "basket"
                c = P[int(n * 0.55)]
                c = c + W.unit(c) * 66
                ball(w, c, (X, Y, Z), (62, 62, 62), 30, (32, 20, 32), FUR)


def wings(w):
    """Two on a side, hooked together, veins and panes."""
    for m in (-1, 1):
        root = THORAX + at(-40, 170, m * 90)
        for L, wd, d in ((720, 170, at(-0.93, -0.02, m * 0.34 + 0.12)), (430, 120, at(-0.86, -0.30, m * 0.55 + 0.1))):
            d = W.unit(d)
            side = W.unit(at(-0.1, 0.75, 0.55 * m) - d * (at(-0.1, 0.75, 0.55 * m) @ d))
            nn = np.cross(d, side)
            rows = int(L / 56)
            for i in range(rows):
                t = (i + 0.6) / rows
                half = wd * (math.sin(math.pi * min(1, 0.12 + 0.80 * t)) ** 0.6)
                for j in range(-2, 3):
                    p = root + d * L * t + side * half * j / 2.0
                    if not 520 < np.linalg.norm(p) < 1135:
                        continue
                    edge = abs(j) == 2
                    w.part = "vein" if edge or j == 0 else "pane"
                    if w.part == "pane" and i % 2 == 0:
                        continue
                    w.plate(p, nn, d, (26 if w.part == "vein" else half * 0.40, 34 if w.part == "vein" else 9, 51), WING if w.part == "vein" else W.BLUE)


def meadow(w):
    """What she is flying over: clover, a long way down."""
    for i in range(13):
        a = i * 2.39996
        r = 180 + 640 * math.sqrt((i + 0.5) / 13)
        c = at(r * math.cos(a), -900 + 0.00042 * r * r, r * math.sin(a) + 60)
        if not 640 < np.linalg.norm(c) < 1080:
            continue
        w.part = "clover"
        for q, d in enumerate(W.fibonacci(26)):
            if d @ Y > -0.35:
                w.plate(c + d * 52, W.unit(np.cross(d, X) + d * 0.2), d, (19, 14, 48), WING if q % 5 else W.BLUE)


def build(w):
    bee(w)
    wings(w)
    meadow(w)
    B.first(w, "eye", "tongue", "feeler", "head", "leg", "basket", "vein", "chest", "belly", "hair", "pane", "clover")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 80, 1165).tolist(), "target": at(0, 90, 0).tolist(), "fov": 120},
    "face": {"pos": at(860, 260, 760).tolist(), "target": at(260, 620, 60).tolist(), "fov": 92},
    "under": {"pos": at(-240, -480, 900).tolist(), "target": at(0, 240, 0).tolist(), "fov": 106},
    "back": {"pos": at(-880, 660, 420).tolist(), "target": at(40, 420, 40).tolist(), "fov": 104},
}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Lavender", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Foxglove", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Allium", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hummingbird", "Space"), ("Ladybird", "Mass"), ("Butterfly", "Time"), ("Lacewing", "Charge"))]
HIVES = []
