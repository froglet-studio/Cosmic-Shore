"""A stone in a kidney being broken by sound from outside, waves from a bowl all meeting at one small place.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "notanothersound"
SEED = 2637
NAME = "Tap Tap Tap Tap"
DESCRIPTION = "Nobody is going to cut anything. He is lying on a cushion full of water, and there is a bowl, and the bowl makes a tap. At the bowl it is only a tap. It goes through him from every side at once and nobody on the way feels anything much, and then all of it gets to the same place at the same time, and the place is a small stone. It does this three thousand times. The stone was very sure of itself. Now it is sand."
ORIGIN = {
    "maker": "a kidney that did not drink enough water, over about three years",
    "today": "tap number two thousand one hundred",
    "needs": "a bowl of exactly the right shape, and everybody to arrive together",
}
WAVE, KIDNEY, STONE = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
AIM = W.unit([-0.42, -0.86, -0.28])                                          # where the bowl is


def bowl(w):
    """The bowl, and the taps on their way up from it: each one a piece of a ball, smaller and thicker as it closes in on the stone."""
    a, b = W.tangent_pair(AIM)
    for m, (r, half, thick) in enumerate(((1090, 0.60, 22), (960, 0.57, 9), (850, 0.55, 12), (745, 0.53, 16), (645, 0.51, 20), (555, 0.49, 25))):
        rings = max(4, int(r * half / 62))
        for j in range(rings):
            t = half * (j + 0.6) / rings
            n = max(4, int(math.tau * r * math.sin(t) / 66))
            for i in range(n):
                f = math.tau * (i + 0.5 * (j % 2)) / n
                o = a * math.cos(f) + b * math.sin(f)
                if m and m < 5 and o @ np.array([0.1, 0.5, -1]) > 0.55 and j > 1:
                    continue                                                 # cut, so that they can be counted from the side
                d = AIM * math.cos(t) + o * math.sin(t)
                w.part = "taps" if m else "bowl"
                w.plate(d * r, d, o * math.cos(t) - AIM * math.sin(t), (math.tau * r * math.sin(t) / n * 0.93, thick, r * half / rings * 0.9), WAVE if m and (i + j) % 7 else KIDNEY if m == 0 and j % 3 else W.BLUE)


def stone(w):
    """The stone, which was very sure of itself: a crust of blades all round, whole on the far side and coming to bits where the taps land."""
    for i, d in enumerate(W.fibonacci(260)):
        near = float(d @ AIM)
        a, b = W.tangent_pair(d)
        f = i * 2.4
        if near > 0.30:
            if i % 3:
                continue
            r = 470 + 190 * ((i * 0.7549) % 1) * near
            d2 = W.unit(d + a * 0.5 * math.sin(i) + b * 0.5 * math.cos(1.7 * i))
            w.part = "sand"
            w.plate(d2 * r, a + d * math.sin(f), b * math.cos(f) + d, (23, 23, 40), STONE)
            continue
        w.part = "stone"
        tall = 62 + 46 * ((i * 0.5698) % 1)
        w.plate(d * (440 + tall / 2), a * math.cos(f) + b * math.sin(f), d, (62, 20, tall), STONE if i % 7 else W.BLUE)


def kidney(w):
    """The cup of the kidney that it has been sitting in, and the long pipe that it could not get down, with the first of the sand in it."""
    top = -AIM
    a, b = W.tangent_pair(top)
    for j in range(8):
        t = 0.50 + 0.155 * j
        r = 720 + 60 * math.sin(j * 0.8)
        n = int(math.tau * r * math.sin(t) / 82)
        for i in range(n):
            f = math.tau * (i + 0.5 * (j % 2)) / n
            o = a * math.cos(f) + b * math.sin(f)
            if o[2] < -0.45:
                continue
            fold = 34 * math.cos(f * 8)
            p = (top * math.cos(t) + o * math.sin(t)) * (r + fold)
            w.part = "kidney"
            w.plate(p, p + np.cross(top, o) * 260 * math.sin(f * 8), o * math.cos(t) - top * math.sin(t), (math.tau * r * math.sin(t) / n * 0.90, 16, 98), KIDNEY if (i + j) % 8 else W.BLUE)
    for i in range(7):                                                       # the small fingers that drip into it
        f = math.tau * i / 7
        o = a * math.cos(f) + b * math.sin(f)
        for j in range(5):
            for k in range(7):
                g = math.tau * (k + 0.5 * (j % 2)) / 7
                c = W.unit(top + o * 0.72) * (1085 - 62 * j)
                u, v = W.tangent_pair(W.unit(c))
                q = u * math.cos(g) + v * math.sin(g)
                rr = 66 - 8 * j
                if np.linalg.norm(c) < 1110:
                    w.part = "fingers"
                    w.plate(c + q * rr, q, c, (rr * 0.80, 13, 55), KIDNEY if j % 2 else W.BLUE)
    path = [np.array([620.0, 170, 60]) + np.array([40 * math.sin(t * 7), -1000 * t, 110 * math.sin(t * 4)]) * 1.0 + np.array([150 * t * (1 - t) * 4 * 0.6, 0, 0]) for t in np.linspace(0, 0.92, 15)]
    for m, (p, q) in enumerate(zip(path, path[1:])):
        d = W.unit(q - p)
        u, v = W.tangent_pair(d)
        for i in range(8):
            g = math.tau * (i + 0.5 * (m % 2)) / 8
            o = u * math.cos(g) + v * math.sin(g)
            if o[2] < -0.35:
                continue
            w.part = "pipe"
            w.plate((p + q) / 2 + o * (72 + 40 * math.exp(-m)), o, d, (52, 14, np.linalg.norm(q - p) * 0.9), KIDNEY if m % 4 else W.BLUE)
        w.part = "sand"
        w.plate((p + q) / 2 + u * 22 * math.sin(m * 2.2), u, d + v * math.sin(m), (24, 24, 30), STONE)


def build(w):
    stone(w)
    bowl(w)
    kidney(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "sand", "stone", "taps", "pipe", "fingers", "kidney", "bowl")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-330, 20, -1120], [0, -40, 0], 106),
    "taps": eye([-1010, 60, -420], [-120, -330, -80], 100),
    "pipe": eye([870, -330, -640], [180, -60, 0], 104),
    "from the bowl": eye([330, -960, -470], [-40, -60, 0], 104),
}
PARTS = {"nucleus": "Potterswheel", "membrane": "Laboratory", "cytoplasm": ("Grain", "streams"), "sky": "Smoke"}
FLORA = [
    {"species": "PricklyPear", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "Banksia", "element": "Time", "count": 2, "cap": 3, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Hedgehog", "Charge", 3), ("Crab", "Mass", 3), ("Koi", "Space", 3), ("Moth", "Time", 3))]
HIVES = []
