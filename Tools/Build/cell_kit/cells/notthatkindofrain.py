"""Inside of Neptune: diamonds forming under huge weight and falling as rain through a hot thick sea, down to a small hard middle, with bands of blue wind over the top.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "notthatkindofrain"
SEED = 2668
NAME = "It Is Raining Diamonds and Nobody Is Out in It"
DESCRIPTION = "It is a very long way down. First there is wind, and it is the fastest wind there is, and there is nothing for it to blow on. Then it gets thick. It is not exactly a sea and it is not exactly not. It is hot, and it weighs more than you could think of, and in all that pressing the black gets squeezed out of things, and squeezed, and goes clear. So it rains. It rains diamonds, some of them as big as a door, very slowly, all night, and it is always night. They pile up at the bottom. Nobody has ever been to get one."
ORIGIN = {
    "maker": "a very great deal of weight, on a little bit of soot",
    "today": "night, as it always is, with rain",
    "needs": "to be squeezed, and squeezed, and go clear",
}
WIND, THICK, STONES = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
OPEN = W.unit([-0.22, 0.24, -0.95])


def gem(w, c, s, tilt, part):
    """One diamond: a flat top, a belt, and a point, and the point goes first."""
    c = np.asarray(c, float)
    down = -W.unit(W.unit(c) + tilt)
    a, b = W.tangent_pair(down)
    n = 6
    w.part = part
    w.plate(c - down * s * 0.62, down, a, (s * 1.05, s * 0.16, s * 1.05), W.BLUE)
    for i in range(n):
        f = math.tau * i / n
        o = a * math.cos(f) + b * math.sin(f)
        w.plate(c + o * s * 0.86 - down * s * 0.32, o - down * 0.75, np.cross(down, o), (s * 0.56, s * 0.15, s * 0.80), STONES)
        w.plate(c + o * s * 0.52 + down * s * 0.40, o + down * 0.62, W.unit(down - o * 0.62), (s * 0.60, s * 0.15, s * 1.02), STONES)


def heap(w):
    """At the bottom, where they have piled up, on the small hard middle."""
    for i, d in enumerate(W.fibonacci(92)):
        s = 34 + 17 * ((i * 0.7549) % 1)
        gem(w, d * (486 + 22 * ((i * 0.5698) % 1)), s, W.fibonacci(92)[(i * 37) % 92] * 0.9, "heap")


def rain(w):
    """The rain, falling in from every side, very slowly, the big ones first."""
    for i, d in enumerate(W.fibonacci(74)):
        r = 610 + 330 * ((i * 0.7549 + 0.2) % 1)
        s = 26 + 46 * ((i * 0.5698) % 1) ** 2 + 8 * (r > 800)
        if d @ OPEN > 0.90:
            continue
        gem(w, d * r, s, W.tangent_pair(d)[0] * 0.18 * math.sin(i), "rain")
        for k in range(3):                                                   # where it has just been
            w.part = "wake"
            q = d * (r + s * 1.5 + 34 * k)
            if np.linalg.norm(q) < 1000:
                w.plate(q, W.tangent_pair(d)[0], d, (8, 6, 24), W.BLUE)


def sea(w):
    """The thick part, which is not exactly a sea: slow folds of it, lying one on another, all the way round."""
    for m, (r0, n) in enumerate(((735, 24), (900, 26))):
        axis = W.unit([0.3 + 0.5 * m, 1, 0.4 - 0.6 * m])
        a, b = W.tangent_pair(axis)
        for k in range(6):
            h = -0.75 + 0.30 * k
            for i in range(2 * n):
                f = math.tau * i / (2 * n)
                if math.sin(f * 2 + k * 1.3 + m) < -0.25:
                    continue
                hh = h + 0.07 * math.sin(3 * f + k * 1.7)
                q = math.sqrt(max(0.05, 1 - hh * hh))
                d = W.unit((a * math.cos(f) + b * math.sin(f)) * q + axis * hh)
                if d @ OPEN > 0.55 + 0.2 * (1 - m):
                    continue
                w.part = "sea"
                along = -a * math.sin(f) + b * math.cos(f)
                w.plate(d * (r0 + 24 * math.sin(5 * f + k)), d + axis * 0.5 * math.cos(3 * f + k), along, (54, 12, math.tau * r0 * q / (2 * n) * 0.9), THICK if (i + k) % 6 else W.BLUE)


def wind(w):
    """The wind on the outside, in bands, with nothing to blow on, and one great dark storm in it going round the wrong way."""
    eye_at = W.unit([0.74, -0.22, -0.62])
    e1, e2 = W.tangent_pair(eye_at)
    for k in range(17):
        h = -0.92 + 0.115 * k
        q = math.sqrt(1 - h * h)
        n = max(8, int(46 * q))
        for i in range(n):
            f = math.tau * (i + 0.37 * k) / n
            d = np.array([q * math.cos(f), h + 0.02 * math.sin(4 * f + k), q * math.sin(f)])
            d = W.unit(d)
            if d @ OPEN > 0.42 or d @ eye_at > 0.93 or (i * 3 + k * 5) % 11 < 2:
                continue
            w.part = "wind"
            w.plate(d * (1040 + 16 * math.sin(k * 2.0)), d, [-math.sin(f), 0, math.cos(f)], (34 + 22 * (k % 3), 13, math.tau * 1040 * q / n * 0.92), WIND if k % 4 else W.BLUE)
    for j in range(5):
        r = 58 + 56 * j
        n = max(6, int(math.tau * r / 76))
        for i in range(n):
            f = math.tau * i / n + 0.5 * j
            o = e1 * math.cos(f) * 1.25 + e2 * math.sin(f) * 0.8
            d = W.unit(eye_at * 1040 + o * r)
            w.part = "storm"
            w.plate(d * (1010 + 9 * j), d + o * 0.25, np.cross(d, o) + o * 0.35, (30, 15, 66), THICK)


def build(w):
    heap(w)
    rain(w)
    sea(w)
    wind(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "heap", "rain", "storm", "wake", "sea", "wind")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-270, 280, -1100], [0, 0, 0], 112),
    "rain": eye([330, 160, -860], [-60, 60, 120], 104),
    "heap": eye([-160, 560, -640], [0, 60, 0], 96),
    "storm": eye([1040, -240, -1060], [420, -80, -200], 100),
}
PARTS = {"nucleus": "Itkeepstherainoff", "membrane": "Mantas", "cytoplasm": ("Solution", "layers"), "sky": "Comingdown"}
FLORA = [
    {"species": "PricklyPear", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "Banksia", "element": "Space", "count": 2, "cap": 3, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Koi", "Space", 4), ("Firefly", "Charge", 5), ("Crab", "Mass", 3), ("Gecko", "Time", 3))]
HIVES = []
