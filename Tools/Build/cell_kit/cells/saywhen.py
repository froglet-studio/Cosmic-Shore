"""A pepper mill from inside: the core is a peppercorn on its way down between two sets of teeth, with the others leaning on it.

The top teeth are wide apart and only crack. The lower ones are fine and close and make dust. A spring underneath decides how fine.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "saywhen"
SEED = 1789
NAME = "Say When"
DESCRIPTION = "A person you have never met is standing very close to you with something the size of a table leg. They have asked if you would like some. You have said yes. Now it is up to you to stop them. The core is a peppercorn. There are two hundred others above it, all leaning, and below it there is an iron cone with teeth going one way inside an iron ring with teeth going the other. Go down with it, round between the teeth, and out at the bottom as dust. You could say when at any time. You are waiting for a polite moment. There has not been one."
ORIGIN = {
    "maker": "a waiter with a very long arm",
    "today": "nobody has said it yet",
    "needs": "a road that starts wide enough for a boulder and ends wide enough for dust",
}
IRON, CORN, DUST = W.TEAMS
AX = W.unit([0.24, 0.96, -0.14])
S = W.unit(np.cross(AX, [0.0, 0.0, 1.0]))
T = np.cross(S, AX)
if T[2] < 0:
    T = -T
UP = np.array([0.0, 1.0, 0.0])


def at(a, r, h=0.0):
    return (S * math.sin(a) + T * math.cos(a)) * r + AX * h


def ok(p, lo=452, hi=1128):
    return lo < np.linalg.norm(p) < hi


def shut(a, h):
    """Whether the outside is there: the near third has been cut away, more at the top."""
    c = abs((a + math.pi) % math.tau - math.pi)
    return c > 1.02 + 0.10 * math.sin(h / 80)


def ring(w):
    """The outer ring: a wall that closes in, and slanting teeth standing out of its inside, big above and small below."""
    for i in range(15):
        h = 700 - 92 * i
        r = 960 - 0.0 * i if h > 420 else 960 - 330 * ((420 - h) / 1000)
        m = int(math.tau * r / 92)
        for j in range(m):
            a = math.tau * (j + 0.5 * (i % 2)) / m
            p = at(a, r, h)
            if shut(a, h) and ok(p):
                w.part = "wall"
                w.plate(p, at(a, 1.0), AX, (math.tau * r / m * 0.93, 6, 86), W.BLUE if i % 3 == 2 or j % 13 == 0 else IRON)
    for tier, (n, h0, h1, tall, slant) in enumerate(((13, 330, -170, 120, 0.42), (30, -190, -620, 62, 0.30))):
        for k in range(n):
            for i in range(9 if tier == 0 else 8):
                t = (i + 0.5) / (9 if tier == 0 else 8)
                h = h0 + (h1 - h0) * t
                a = math.tau * k / n + slant * t
                if not shut(a, h):
                    continue
                r = 960 - 330 * max(0.0, (420 - h) / 1000) - tall / 2 - 10
                g = W.unit(at(a + 0.01 * slant, r, h + 0.01 * (h1 - h0)) - at(a, r, h))
                p = at(a, r, h)
                if ok(p):
                    w.part = "tooth"
                    w.plate(p, np.cross(g, at(a, 1.0)), g, (tall, 16 if tier == 0 else 11, abs(h1 - h0) / 8.4), W.BLUE if i % 3 == 2 else IRON)


def cone(w):
    """The cone that turns: under the core, its teeth slanting the other way, on a square rod with a spring round it."""
    for i in range(7):
        h = -480 - 78 * i
        r = 190 + 44 * i
        m = max(8, int(math.tau * r / 78))
        for j in range(m):
            a = math.tau * (j + 0.5 * (i % 2)) / m
            n = W.unit(at(a, 1.0) + AX * 0.55)
            p = at(a, r, h)
            if ok(p):
                w.part = "cone"
                w.plate(p, n, np.cross(AX, at(a, 1.0)), (84, 9, math.tau * r / m * 0.92), W.BLUE if i % 3 == 2 else IRON)
                if j % 2 == 0:
                    w.part = "tooth"
                    w.plate(p + n * 40, np.cross(n, AX), W.unit(AX - n * float(AX @ n) + np.cross(AX, n) * 0.5), (46, 12, 74), IRON)
    for i in range(10):
        p = AX * (470 + 62 * i)
        if ok(p, 455, 1110):
            w.part = "rod"
            for q in range(4):
                a = math.tau * q / 4 + 0.4
                w.plate(p + at(a, 40), at(a, 1.0), AX, (74, 14, 57), W.BLUE if i % 3 == 2 else IRON)


def corns(w):
    """Peppercorns: wrinkled balls in a heap above, cracked shells in the first teeth, and dust below."""
    rng = np.random.default_rng(SEED)
    put = []
    for k in range(6000):
        R = rng.uniform(84, 118)
        a, r, h = rng.uniform(0, math.tau), 850 * math.sqrt(rng.random()), rng.uniform(130, 860)
        c = abs((a + math.pi) % math.tau - math.pi)
        p = at(a, r, h)
        if r > 940 - R or not 462 + R < np.linalg.norm(p) < 1105 - R or r < 62 + R or (c < 0.8 and h < 380):
            continue
        if any(np.linalg.norm(p - q) < R + s + 2 for q, s in put):
            continue
        put.append((p, R))
        if len(put) > 30:
            break
    for k, (c, R) in enumerate(put):
        ax = W.unit(rng.normal(size=3))
        u, v = W.tangent_pair(ax)
        for i in range(5):
            t = math.pi * (i + 0.5) / 5
            m = max(5, int(math.tau * math.sin(t) * R / (R * 0.60)))
            for j in range(m):
                f = math.tau * (j + 0.5 * (i % 2)) / m
                d = ax * math.cos(t) + (u * math.cos(f) + v * math.sin(f)) * math.sin(t)
                tilt = W.unit(d + W.unit(rng.normal(size=3)) * 0.30)           # wrinkles
                w.part = "corn"
                w.plate(c + d * (R - 8), tilt, np.cross(ax, d), (R * 0.58, 15, math.tau * math.sin(t) * R / m * 0.90), W.BLUE if (i + j + k) % 9 == 0 else CORN)
    for k in range(60):                                                      # broken bits, half shells
        t = rng.random()
        a = rng.uniform(0, math.tau)
        h = 160 - 480 * t
        r = 960 - 330 * max(0.0, (420 - h) / 1000) - 150 - rng.uniform(0, 120)
        p = at(a, r, h)
        if ok(p, 470):
            s = 46 - 22 * t
            n = W.unit(rng.normal(size=3))
            u = W.tangent_pair(n)[0]
            w.part = "bit"
            w.plate(p, n, u, (s, s * 0.4, s * 1.2), CORN)
            w.plate(p + u * s * 0.9, W.unit(n + u), W.unit(u - n), (s, s * 0.4, s * 0.8), CORN if k % 3 else W.BLUE)
    for k in range(420):                                                     # what comes out: a falling skirt of dust
        a = rng.uniform(0, math.tau)
        h = -620 - 440 * rng.random()
        r = 470 + (-620 - h) * 0.42 + rng.normal() * 60
        p = at(a, r, h)
        if ok(p, 480):
            n = W.unit(rng.normal(size=3))
            s = rng.uniform(22, 41)
            w.part = "dust"
            w.plate(p, n, W.tangent_pair(n)[0], (s, s * 0.8, s * 1.1), DUST if k % 6 else W.BLUE)


def build(w):
    corns(w)
    cone(w)
    ring(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "rod", "corn", "cone", "wall", "tooth", "bit", "dust")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(T * 1150 + UP * 120, UP * 20, 116),
    "teeth": eye(T * 760 + S * 460 - AX * 260, at(2.6, 560, -260), 104),
    "heap": eye(T * 760 - S * 420 + AX * 620, AX * 420, 104),
    "under": eye(-AX * 1060 + T * 420, AX * -300, 108, T),
}
PARTS = {"nucleus": "Anyminutenow", "membrane": "Bottles", "cytoplasm": ("Bakery", "funnel"), "sky": "Bringingalamp"}
FLORA = [
    {"species": "PricklyPear", "element": "Charge", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Banksia", "element": "Mass", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Giraffe", "Mass", 1), ("Scarab", "Charge", 4), ("Midge", "Time", 5), ("Swallow", "Space", 3))]
HIVES = []
