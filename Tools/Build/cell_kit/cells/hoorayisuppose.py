"""A party blower, half way out: a striped paper tube rolled up round the core, straightening from the outside end, with streamers.

There is a wire in the paper. It is only ever pretending to be straight.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "hoorayisuppose"
SEED = 1847
NAME = "Hooray, I Suppose"
DESCRIPTION = "It is somebody's birthday. It might be yours. Somebody has handed these round, and somebody else has said, on three. The core is in the middle of the roll, where the feather goes. When the breath comes the paper fills up from the far end and the whole roll comes undone, round and round, and shoots straight out into the face of a person's aunt. There is a wire down one side that has never agreed with any of this, and the second the breath stops it takes it all back. Fly in along the stripes. Two. Three."
ORIGIN = {
    "maker": "somebody who bought a bag of fifty",
    "today": "it is the third one in a row and nobody has asked them to stop",
    "needs": "a road that rolls up behind you",
}
MOUTH, PAPER, GOLD = W.TEAMS
AX = W.unit([0.42, 0.22, 0.88])
S = W.unit(np.cross([0.0, 1.0, 0.0], AX))
T = np.cross(AX, S)
UP = np.array([0.0, 1.0, 0.0])
HALF = 190.0


def ok(p, lo=452, hi=1128):
    return lo < np.linalg.norm(p) < hi


def way():
    """The middle line of the roll: two and a bit turns, then off in a line that still bends."""
    P = []
    for t in np.linspace(0, 1, 700):
        a = math.tau * 1.72 * t + 1.5
        r = 500 + 260 * t
        P.append(S * math.cos(a) * r + T * math.sin(a) * r)
    g = W.unit(P[-1] - P[-2])
    p = P[-1]
    for i in range(142):                                                     # it unrolls: the bend fades, then turns the other way a little
        k = 1 / 700 * (1 - i / 24) if i < 24 else 0.0
        side = np.cross(AX, g)
        g = W.unit(g + side * k * 6)
        p = p + g * 6
        P.append(p)
    return np.array(P)


def roll(w):
    P = way()
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    n = int(s[-1] / 62)
    stripe = (W.BLUE, PAPER, GOLD, PAPER, PAPER, GOLD, PAPER, W.BLUE)
    for i in range(n):
        k = min(len(P) - 2, max(1, int(np.searchsorted(s, (i + 0.5) / n * s[-1]))))
        g = W.unit(P[k + 1] - P[k - 1])
        o = W.unit(np.cross(g, AX))
        for e in range(8):
            z = (e - 3.5) * 2 * HALF / 8
            for q in (-1, 1):                                                # two skins, blown a little apart in the middle
                gap = 13 + 26 * (1 - (z / HALF) ** 2)
                p = P[k] + AX * z + o * q * gap
                if ok(p):
                    w.part = "paper"
                    w.plate(p, W.unit(o - AX * q * 0.0 + AX * (z / HALF) * 0.25 * q), g, (2 * HALF / 8 * 0.93, 7, 59), stripe[e])
        for f in (-1, 1):                                                    # a frill down both edges
            p = P[k] + AX * f * (HALF + 26)
            if ok(p) and i % 2 == 0:
                w.part = "frill"
                w.plate(p, W.unit(o + g * 0.6), AX, (44, 7, 42), GOLD if f > 0 else W.BLUE)
    return P[-1], W.unit(P[-1] - P[-3])


def mouth(w, c, g):
    """The plastic end, in rings, and a tassel of paper where it joins."""
    o = W.unit(np.cross(g, AX))
    for i in range(3):
        r = 96 - 14 * i
        m = 14 - i
        for j in range(m):
            a = math.tau * j / m
            d = AX * math.cos(a) * 1.25 + o * math.sin(a)
            p = c + g * (26 + 50 * i) + d * r
            if ok(p, 452, 1165):
                w.part = "mouth"
                w.plate(p, W.unit(d), g, (math.tau * r * 1.12 / m * 0.9, 12, 46), MOUTH)


def streamers(w):
    """Curled paper thrown over it all, each one a loose spring, and flat dots of confetti."""
    rng = np.random.default_rng(SEED)
    for k in range(12):
        a = math.tau * k / 12 + 0.3
        c = S * math.cos(a) * 760 + T * math.sin(a) * 760 + AX * (-360 if k % 2 else 330) * (1 + 0.12 * (k % 3))
        if k % 2 == 0 and (float(c @ S) > 250 or float(c @ UP) < -250):      # out of the way of the first view and the one from below
            continue
        g = W.unit(np.cross(AX, W.unit(c)) + UP * -0.35 + AX * rng.uniform(-0.25, 0.1))
        u, v = W.tangent_pair(g)
        last = None
        n = 84
        for i in range(n):
            t = i / n
            f = math.tau * 5.5 * t
            R = 34 + 66 * t
            q = c + g * (t - 0.5) * 760 + (u * math.cos(f) + v * math.sin(f)) * R - UP * 160 * (t - 0.5) ** 2
            if last is not None:
                p, d = (p0 := (q + last) / 2), q - last
                if ok(p, 470):
                    dd = W.unit(d)
                    nn = W.unit(u * math.cos(f) + v * math.sin(f))
                    w.part = "streamer"
                    w.plate(p, W.unit(nn - dd * float(nn @ dd)), dd, (38, 7, np.linalg.norm(d) * 0.94), W.BLUE if k % 3 == 1 else MOUTH)
            last = q
    for k in range(300):
        d = W.unit(rng.normal(size=3))
        r = 960 * rng.uniform(0.40, 1.0) ** 0.5
        p = d * r
        if ok(p, 560, 1115) and float(d @ AX) < 0.25:
            n = W.unit(rng.normal(size=3))
            z = rng.uniform(17, 34)
            w.part = "dot"
            w.plate(p, n, W.tangent_pair(n)[0], (z, 5, z), (GOLD, MOUTH, W.BLUE)[k % 3])


def build(w):
    c, g = roll(w)
    mouth(w, c, g)
    streamers(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "paper", "mouth", "frill", "streamer", "dot")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(S * 960 + AX * 600 + UP * 200, UP * 110, 112),
    "along": eye(S * 1060 + AX * 380 + UP * 260, T * 620, 104),
    "streamers": eye(-AX * 1080 + UP * 200, UP * 0, 112),
    "under": eye(-UP * 1040 + AX * 480, UP * -100, 108, AX),
}
PARTS = {"nucleus": "Somebodysin", "membrane": "Conga", "cytoplasm": ("Birthday", "streams"), "sky": "Balloons"}
FLORA = [
    {"species": "Hibiscus", "element": "Charge", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Mistletoe", "element": "Time", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swallow", "Space", 4), ("Kitten", "Mass", 2), ("Hummingbird", "Time", 3), ("Zebra", "Charge", 2))]
HIVES = []
