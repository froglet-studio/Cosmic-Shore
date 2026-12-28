"""A name written in the air with a sparkler: one bright line that loops round the core and crosses itself, fat where the hand was slow and thin where it was fast, throwing off stars, with a mitten and the last of the wire at the end of it.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "writeitquickly"
SEED = 2473
NAME = "You Only Get as Far as the G"
DESCRIPTION = "It says on the packet that they last a minute. That is not long to write your name. The core is what you are writing round, and the line stays where you put it for just as long as nobody blinks. Follow it. It goes up, and over, and round the back, and it is thick in the corners where the hand had to stop and think, and thin on the straight bits where it did not. There is one crossing that you can fly through. The stars that come off it are cold by the time they get to you. Mittens on, it says on the packet. A long arm, it says. At the end there is a glove, and a bit of wire, and a red hot dot that everybody will want to touch, and there is a bucket for that. Start again with a new one, off the old one. Bigger letters. You only get as far as the G."
ORIGIN = {
    "maker": "a wire that has been dipped in iron filings four times",
    "today": "a back step, one minute long",
    "needs": "a dark night, a long arm, and a short name",
}
LINE, STAR, GLOVE = (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1])
UP = np.array([0.0, 1.0, 0.0])


def ok(p, lo=446, hi=1165):
    return lo < np.linalg.norm(p) < hi


def pen(t):
    """Where the hand was at t, from 0 to 1. A knot that goes five times round one way and twice the other, never level."""
    f = math.tau * t * 0.965 + 0.35
    r = 800 + 215 * math.cos(5 * f)
    a = 2 * f
    y = 330 * math.sin(5 * f) + 170 * math.sin(3 * f + 0.6)
    p = np.array([r * math.cos(a), y, r * math.sin(a)])
    n = np.linalg.norm(p)
    return p * min(1.0, 1075 / n) * max(1.0, 560 / n)


def line(w):
    """The line itself: six flat strips round a bright middle, wide where the hand went slowly."""
    T = np.linspace(0, 1, 2400)
    P = np.array([pen(t) for t in T])
    V = np.linalg.norm(np.gradient(P, axis=0), axis=1)
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    m = int(L[-1] / 50)
    at = np.interp(np.linspace(0, L[-1], m + 1), L, np.arange(len(L)))
    Q = np.array([P[int(k)] for k in at])
    slow = np.array([V[int(k)] for k in at])
    slow = 1 - (slow - slow.min()) / (slow.max() - slow.min())
    o = None
    for i in range(m):
        c, g = (Q[i] + Q[i + 1]) / 2, W.unit(Q[i + 1] - Q[i])
        o = W.tangent_pair(g)[0] if o is None else W.unit(o - g * float(o @ g))
        b = np.cross(g, o)
        r = (17 + 32 * slow[i] ** 1.5) * (0.62 + 0.38 * i / m)               # and the start has begun to fade
        w.part = "line"
        for j in range(5):
            f = math.tau * j / 5 + i * 0.12
            d = o * math.cos(f) + b * math.sin(f)
            w.plate(c + d * r, d, g, (r * 1.32, 9, 47), W.BLUE if j == i // 2 % 5 or i > m - 26 else LINE)
    return Q, slow


def stars(w, Q, slow, rng):
    """What comes off it: a stalk that goes straight, then splits in three or four at the end."""
    n = len(Q)
    for i in range(2, n - 1):
        age = i / n
        if rng.uniform() > 0.30 + 0.62 * age:
            continue
        g = W.unit(Q[i + 1] - Q[i])
        o, b = W.tangent_pair(g)
        f = rng.uniform(0, math.tau)
        d = W.unit(o * math.cos(f) + b * math.sin(f) + g * rng.uniform(-0.2, 0.6))
        far = rng.uniform(70, 135) * (0.7 + 0.5 * age)
        end = Q[i] + d * (58 + far)
        if not ok(end, 500, 1130):
            continue
        w.part = "stalk"
        w.rod([Q[i] + d * 62, Q[i] + d * (60 + far * 0.55), end], 8, 8, 36, W.BLUE if i % 3 == 0 else STAR)
        x, y = W.tangent_pair(d)
        k = int(rng.integers(4, 7))
        for q in range(k):
            a = math.tau * q / k + f
            e = W.unit(d * 0.55 + x * math.cos(a) + y * math.sin(a))
            w.part = "star"
            w.plate(end + e * 30, d - e * 0.5, e, (13, 10, 38), W.BLUE if q % 3 == 0 else STAR)


def tip(w, Q, rng):
    """The end of it, still going: a ball of long needles, the wire that is left, and the mitten."""
    c, g = Q[-1], W.unit(Q[-1] - Q[-4])
    for i, d in enumerate(W.fibonacci(64)):
        a, z = 52, rng.uniform(80, 175)
        if d @ -g > 0.75:
            continue
        w.part = "burst"
        w.rod([c + d * t for t in (a, a + z / 2, a + z)], 13, 10, 44, (W.BLUE, LINE, STAR)[i % 3])
    for d in W.fibonacci(18):
        w.part = "tip"
        w.plate(c + d * 36, d, W.tangent_pair(d)[0], (28, 9, 28), W.BLUE)
    out = W.unit(c * 0.6 + g * 330 - UP * 260)
    hand = c + out * 300
    hand = hand * min(1, 1010 / np.linalg.norm(hand))
    h = W.unit(hand - c)
    w.part = "wire"
    w.rod([c + h * t for t in np.linspace(56, np.linalg.norm(hand - c) + 66, 6)], 12, 12, 50, GLOVE)
    x = W.unit(np.cross(h, UP))
    z = np.cross(x, h)
    for i in range(4):                                                       # a mitten: a round end, a thumb, and a cuff
        for j in range(9):
            f = math.tau * j / 9
            d = x * math.cos(f) + z * math.sin(f)
            r = (48, 72, 78, 66)[i]
            p = hand + h * (-28 + 40 * i) + d * r
            if ok(p):
                w.part = "mitten"
                w.plate(p, d, h, (r * 0.66, 15, 38), W.BLUE if (i + j) % 3 == 0 else GLOVE)
    w.part = "mitten"
    w.rod([p for p in (hand + h * 60 + x * 84, hand + h * 24 + x * 116, hand - h * 20 + x * 104) if ok(p)], 46, 42, 44, GLOVE)
    for i in range(3):
        for j in range(10):
            f = math.tau * j / 10
            d = x * math.cos(f) + z * math.sin(f)
            p = hand + h * (138 + 34 * i) + d * 64
            if ok(p):
                w.part = "cuff"
                w.plate(p, d, h, (38, 18, 31), W.BLUE if i == 1 else GLOVE)


def step(w):
    """The back step, the bucket with three dead ones in it, and the packet."""
    X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])
    for i in range(-4, 5):
        for j in range(-3, 4):
            p = np.array([i * 128.0 + 64 * (j % 2), -985.0 + 3 * i * i, j * 128.0])
            if ok(p):
                w.part = "step"
                w.plate(p, UP, X, (118, 12, 118), W.BLUE if (i + 2 * j) % 5 == 0 else GLOVE)
    c = np.array([180.0, -860, 130])
    for i in range(5):
        r = 78 + 9 * i
        for j in range(14):
            e = X * math.cos(math.tau * j / 14) + Z * math.sin(math.tau * j / 14)
            w.part = "bucket"
            w.plate(c + UP * (-70 + 40 * i) + e * r, e - UP * 0.2, UP, (math.tau * r / 14 * 0.93, 11, 37), W.BLUE if i in (0, 4) else STAR)
    for k in range(3):
        a = c + np.array([-20 + 24 * k, -40, 10 * k])
        b = a + np.array([-90 + 80 * k, 270, 40 - 50 * k])
        w.part = "dead"
        w.rod([a + (b - a) * t for t in np.linspace(0.1, 1, 6)], 11, 11, 50, GLOVE if k else LINE)
    for i in range(3):
        for j in range(5):
            w.part = "packet"
            w.plate(np.array([-240.0 + 44 * i, -940, -90 + 44 * j]), UP + X * 0.12, Z, (41, 24, 41), LINE if (i + j) % 2 else W.BLUE)


def build(w):
    rng = np.random.default_rng(SEED)
    Q, slow = line(w)
    tip(w, Q, rng)
    stars(w, Q, slow, rng)
    step(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "tip", "mitten", "wire", "line", "burst", "cuff", "bucket", "packet", "dead", "step", "stalk", "star")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


_t = pen(1.0)
_u = W.unit(_t * [1, 0, 1])
SHOTS = {
    "whole": eye([300, 700, 820], [0, -40, 0], 114),
    "tip": eye(W.unit(_t + np.cross(UP, _u) * 420 + UP * 160) * 1120, _t * 0.55, 104),
    "above": eye([90, 1130, 60], [0, 0, 0], 112),
    "step": eye([-560, -640, 640], [30, -330, 0], 112),
}
PARTS = {"nucleus": "Typewriter", "membrane": "Starbursts", "cytoplasm": ("Fireworks", "layers"), "sky": "Wizards"}
FLORA = [
    {"species": "Mistletoe", "element": "Time", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Banksia", "element": "Charge", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Firefly", "Charge", 6), ("Moth", "Space", 5), ("Hedgehog", "Mass", 2), ("Gecko", "Time", 3))]
HIVES = []
