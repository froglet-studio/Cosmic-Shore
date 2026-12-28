"""A crocheted hat being made, with the core for the head: round after round of stitches in clusters with holes between, the hook through the last loop, the bobble on top and the wool coming up from its ball.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "growintoit"
SEED = 2237
NAME = "There Is Room to Grow"
DESCRIPTION = "Three into the same hole, miss one, three into the next. She does not look, she is watching the television. The core is about the size of a head, that is what they said on the telephone, anyway. It began as one loop, at the top, and it goes round and round and it is all still only one piece of wool, if you pulled the end you could have the whole thing back as a heap in about a minute. Fly along the edge and find the hook. It goes through, it catches, it comes back with a loop in its mouth, that is all that it knows how to do, and look what it has done. There are stripes, because there was not enough of the teal. It is much too big. Of course it is. They get bigger so quickly, and there is room to grow."
ORIGIN = {
    "maker": "a grandmother four hundred miles away who has never been told not to",
    "today": "she is on the ninth round and the adverts have come on",
    "needs": "one line that can hold on to itself, and something hooked to pull it through",
}
SEA, PLUM, HOOK = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
T = W.unit([-0.22, 0.95, 0.24])                                              # the top of the head, worn a bit to one side
U, V = W.tangent_pair(T)


def ok(p, lo=446, hi=1155):
    return lo < np.linalg.norm(p) < hi


def on(a, f, lift=0.0):
    """A place on the hat: a down from the top, f round it. It flares and waves a little at the brim."""
    r = 640 + 105 * max(0.0, a - 1.15) + 26 * max(0.0, a - 1.3) * math.sin(f * 6) + lift
    return (T * math.cos(a) + (U * math.cos(f) + V * math.sin(f)) * math.sin(a)) * r


ROUNDS = 11


def hat(w):
    for k in range(ROUNDS):
        a0 = 0.17 + 0.186 * k
        a1 = a0 + 0.186
        n = max(5, int(round(math.tau * math.sin(a0 + 0.1) * 640 / 200)))
        colour = SEA if k in (0, 1, 2, 5, 6, 9) else PLUM
        for c in range(n):
            if k == ROUNDS - 1 and c > n * 0.62:                             # the last round is not finished
                continue
            f0 = math.tau * (c + 0.5 * (k % 2)) / n
            for s in (-1, 0, 1):                                             # three posts out of one hole, spreading, each with its twist
                fa = f0 + s * 0.05 * math.tau / n
                fb = f0 + s * 0.27 * math.tau / n
                m = 4
                for i in range(m):
                    t = (i + 0.5) / m
                    p = on(a0 + (a1 - a0) * 0.90 * t, fa + (fb - fa) * t, 14 * math.sin(math.pi * t))
                    q = on(a0 + (a1 - a0) * 0.90 * (t + 0.1), fa + (fb - fa) * (t + 0.1), 14 * math.sin(math.pi * (t + 0.1)))
                    g = q - p
                    o = W.unit(p)
                    if ok(p):
                        w.part = "stitch"
                        w.plate(p, o, W.unit(g) + np.cross(o, W.unit(g)) * (0.5 if i % 2 else -0.5), (27, 24, 34), colour)
        m = max(8, int(math.tau * math.sin(a1) * 660 / 46))                  # the chain along the top of the round, small leaning links
        for j in range(m):
            f = math.tau * (j + 0.5) / m
            if k == ROUNDS - 1 and f > math.tau * 0.62:
                continue
            p = on(a1 - 0.01, f, 20)
            q = on(a1 - 0.01, f + 0.02, 20)
            o = W.unit(p)
            g = W.unit(q - p)
            if ok(p):
                w.part = "chain"
                w.plate(p, o, g + np.cross(o, g) * (0.55 if j % 2 else -0.55), (20, 22, 47), W.BLUE)


def bobble(w):
    c = T * 850
    for i, d in enumerate(W.fibonacci(150)):
        r = 150 + 22 * math.sin(i * 2.4)
        p = c + d * r
        if ok(p):
            w.part = "bobble"
            w.plate(p, W.tangent_pair(d)[0], d, (20, 20, 88), W.BLUE if i % 6 == 0 else HOOK)


def hook(w):
    """The hook, with its throat and its flat for the thumb, holding the last loop; and the wool going down to the ball."""
    a = 0.17 + 0.186 * ROUNDS
    f = math.tau * 0.62
    tip = on(a - 0.10, f, 60)
    out = W.unit(tip)
    side = W.unit(np.cross(T, out))
    g = W.unit(side * 0.86 + out * 0.10 - T * 0.50)
    a1, b1 = W.tangent_pair(g)
    for i in range(12):
        c = tip + g * (52 * i - 40)
        r = 27 if i in (1, 2) else 38 if i < 6 else 46 if i < 9 else 36
        for j in range(6):
            h = math.tau * j / 6
            d = a1 * math.cos(h) + b1 * math.sin(h)
            p = c + d * r
            if ok(p) and not (i == 1 and j < 3):
                w.part = "hook"
                w.plate(p, d, g, (r * 0.96, 16, 48), W.BLUE if i in (6, 9) else HOOK)
    for i in range(2):                                                       # the beak that catches
        p = tip - g * (70 - 40 * i) + out * (-34 + 26 * i)
        if ok(p):
            w.part = "hook"
            w.plate(p, side, g + out * 0.8, (44, 30, 44), HOOK)
    loop = [tip + g * 60 + (out * math.cos(t) + np.cross(g, out) * math.sin(t)) * 86 for t in np.linspace(0, math.tau * 0.93, 22)]
    w.part = "loop"
    w.rod([p for p in loop if ok(p, 470, 1130)], 22, 22, 25, PLUM)
    ball = -T * 860 + side * 190 + out * 90
    run = []
    for t in np.linspace(0, 1, 40):
        p = loop[-1] * (1 - t) + (ball + side * 170) * t + side * 190 * math.sin(math.pi * t) + out * 60 * math.sin(math.tau * t)
        m = np.linalg.norm(p)
        run.append(p * (640 / m) if m < 640 else p)
    w.part = "wool"
    w.rod([p for p in run if ok(p, 470, 1130)], 22, 22, 42, PLUM)
    for k in range(9):                                                       # the ball: hoops of wool wound every way
        n = W.unit(np.array([math.cos(k * 1.9), math.sin(k * 2.7), math.cos(k * 3.3 + 1)]))
        u, v = W.tangent_pair(n)
        for e in (-1, 0, 1):
            r = 172 + 5 * k
            q = math.sqrt(max(1, r * r - (e * 44) ** 2))
            m = int(math.tau * q / 62)
            for j in range(m):
                h = math.tau * j / m
                d = u * math.cos(h) + v * math.sin(h)
                p = ball + d * q + n * e * 44
                if ok(p):
                    w.part = "ball"
                    w.plate(p, d, np.cross(n, d), (27, 20, math.tau * q / m * 0.9), PLUM if k % 3 else SEA)


def build(w):
    bobble(w)
    hook(w)
    hat(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "hook", "loop", "wool", "bobble", "chain", "stitch", "ball")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


_f = math.tau * 0.62
_o = W.unit(U * math.cos(_f) + V * math.sin(_f))
SHOTS = {
    "whole": eye(_o * 1090 + T * -60, T * 90, 114),
    "hook": eye(_o * 1000 - T * 560 + W.unit(np.cross(T, _o)) * 330, _o * 560 - T * 160, 100),
    "above": eye(T * 940 + _o * 640, T * 300, 106),
    "under": eye(-T * 1010 - _o * 420, [0, 0, 0], 112),
}
PARTS = {"nucleus": "Itisdeceptivelyspacious", "membrane": "Workbasket", "cytoplasm": ("Angling", "knot"), "sky": "Yarnballs"}
FLORA = [
    {"species": "Hibiscus", "element": "Charge", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Mistletoe", "element": "Mass", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Hedgehog", "Mass", 2), ("Moth", "Charge", 4), ("Hare", "Time", 3), ("Koi", "Space", 3))]
HIVES = []
