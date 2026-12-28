"""Two indris holding on to two trees, one on each side of the core, in the middle of a song.

It can be heard two miles away.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "indris"
SEED = 1370
NAME = "You Have to Leave Room for Hers"
DESCRIPTION = "It's a lemur as big as a six year old, with a teddy bear's ears and hardly any tail, and at about nine in the morning it opens its mouth and out comes a trumpet. He starts. She comes in underneath. They've worked out who does which bit, it took years, and she sings more notes than he does and he waits for them. Two miles off another two put their heads up, and listen right to the end, and then they start. It goes away over the forest like that, hill after hill. They've got a rhythm. Somebody measured it, and it's the same as ours, it's one and a two. They sit there afterwards, not looking at each other, and eat some leaves."
SUBJECT = "A pair of indri lemurs singing a duet in the rainforest of Madagascar."
PARTS = {"nucleus": "Ark", "membrane": "Fourstrings", "cytoplasm": ("Birdsong", "even"), "sky": "Notfinished"}
ORIGIN = {
    "maker": "living indris, two by two, and some tall trees",
    "today": "two creatures that make one song between them",
    "needs": "a forest with room to hear somebody in",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SONG, TREE, INDRI = W.TEAMS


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


def indri(w, m):
    """Sitting up against its tree, facing in and out at you, head back."""
    P = curve([at(m * 640, -470, 120), at(m * 610, -220, 170), at(m * 620, 60, 190), at(m * 640, 270, 200)], 560, 960, 27); n = len(P); W_ = [(0, 104), (0.3, 156), (0.7, 138), (1, 84)]
    b = B.Body(B.path(P), W_, W_, back=Z); skin(w, b, n, 38, 13, lambda t, f, i, q: ("indri", W.BLUE if (i * 3 + q) % 11 == 0 else SONG if abs(f) < 0.6 and t < 0.6 else INDRI))
    f = W.unit(at(-m * 0.55, 0.42, 0.72)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); c = P[-1] + Y * 130 + f * 20
    w.part = "head"; ball(w, c, (s, u, f), (122, 118, 126), 128, (33, 18, 33), lambda i, d: W.BLUE if i % 11 == 0 else INDRI)
    for i in range(5):                                                     # the trumpet end of it
        r = 40 + 17 * i; k = int(math.tau * r / 31)
        for q in range(k):
            t = q / k * math.tau; o = s * math.cos(t) + u * math.sin(t); w.part = "mouth"; w.plate(hold(c + f * (128 + 23 * i) - u * 26 + o * r, 474, 1140), W.unit(o + f * 0.4), f, (math.tau * r / k * 0.9, 16, 24), W.BLUE if i == 4 else INDRI if i < 2 else SONG)
    for j in (-1, 1):
        e = c + s * j * 58 + u * 62 + f * 108; w.part = "eye"
        for r, z, C in ((0, 26, W.BLUE), (27, 16, SONG)):
            k = max(1, int(math.tau * r / 26))
            for q in range(k):
                t = q / k * math.tau; w.plate(hold(e + (s * math.cos(t) + u * math.sin(t)) * r + W.unit(f + u * 0.5) * z, 474, 1140), W.unit(f + u * 0.5), s, (25, 22, 25), C)
        for r, C in ((34, INDRI), (62, INDRI), (88, W.BLUE)):              # teddy bear's ears
            k = int(math.tau * r / 32)
            for q in range(k):
                t = q / k * math.tau; w.part = "ear"; w.plate(hold(c + s * j * 158 + u * 98 + (s * math.cos(t) + u * math.sin(t)) * r, 474, 1140), f, s, (29, 24, 29), C)
        A = curve([P[-3] + s * j * 110, P[-4] + s * j * 190 + Z * 40, at(m * 850, 60 + 170 * j * m, 160)], 540, 1080, 25); V = [(0, 62), (1, 46)]; a = B.Body(B.path(A), V, V, back=Z); skin(w, a, len(A), 27, 14, lambda t, g, i, q: ("arm", W.BLUE if i % 5 == 4 else INDRI if t < 0.6 else SONG))
        L = curve([P[1] + s * j * 80, P[2] + at(-m * 40 * j, 60, 190), P[1] + at(m * 90, 130, 260) + s * j * 40, at(m * 830, -330 + 110 * j, 170)], 540, 1080, 26); V = [(0, 92), (0.5, 72), (1, 48)]; a = B.Body(B.path(L), V, V, back=Z); skin(w, a, len(L), 32, 14, lambda t, g, i, q: ("leg", W.BLUE if i % 5 == 4 else INDRI if t < 0.7 else SONG))
    for h in range(9):                                                     # and it comes out in rings
        d = c + f * (290 + 74 * h) - u * 26; r = 118 + 26 * h; k = int(math.tau * r / 34)
        for q in range(k):
            t = q / k * math.tau; o = s * math.cos(t) + u * math.sin(t); p = d + o * r; w.part = "song"
            if 500 < np.linalg.norm(p) < 1125 and q % 9:
                w.plate(p, o, np.cross(f, o), (13, 16, math.tau * r / k * 0.82), W.BLUE if h % 3 == 2 else SONG)


def trees(w):
    for m in (-1, 1):
        for x, z, r, y0, y1 in ((870, 40, 86, -640, 640), (430, -560, 62, -800, 800), (800, -520, 54, -560, 560)):
            k = 10; H = int((y1 - y0) / 62)
            for h in range(H):
                for q in range(k):
                    t = (q + 0.5 * (h % 2)) / k * math.tau; o = at(math.cos(t), 0, math.sin(t)); p = at(m * x, y0 + 62 * h, z) + o * r * (1.25 - 0.4 * h / H); w.part = "tree"
                    if 474 < np.linalg.norm(p) < 1120:
                        w.plate(p, o, Y, (math.tau * r / k * 0.85, 10, 56), W.BLUE if (h + q) % 7 == 0 else TREE)
        for q in range(26):                                                # leaves, over their heads
            a = 0.35 + 2.3 * (q / 26); c = at(m * (250 + 640 * abs(math.cos(a)) * ((q * 0.7549) % 1 + 0.3)), 760 + 230 * ((q * 0.5698) % 1), -330 + 520 * ((q * 0.4302) % 1)); d = W.unit(at(m * math.cos(3 * q), -0.6, math.sin(2.1 * q))); w.part = "leaf"
            if 700 < np.linalg.norm(c) < 1060:
                w.rod([hold(c + d * 25 * i, 480, 1120) for i in range(6)], 58, 14, 24, lambda i, *_: W.BLUE if i == 2 else TREE, taper=lambda t: 0.35 + math.sin(math.pi * min(1, t + 0.1)))


def build(w):
    for m in (-1, 1):
        indri(w, m)
    trees(w)
    B.first(w, "eye", "mouth", "ear", "head", "arm", "leg", "indri", "song", "leaf", "tree")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(-160, 560, 1060).tolist(), "target": at(600, 400, 260).tolist(), "fov": 70},
    "song": {"pos": at(0, 900, 700).tolist(), "target": at(0, 420, 300).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hibiscus", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gecko", "Mass"), ("Butterfly", "Time"), ("Beetle", "Charge"), ("Macaw", "Space"))]
HIVES = []
