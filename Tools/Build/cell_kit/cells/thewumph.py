"""One flake in the hill has let go, and it has told the one beside it, and there is nobody above it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "thewumph"
SEED = 2738
NAME = "Nobody Heard It Except the Hill"
DESCRIPTION = "The snow that fell in November got cold from above and warm from below, and it stopped holding hands. It turned into little cups, like a layer of sugar. Then it snowed on top of that all the way through January, a good thick slab, and it lay there, and it was quite all right so long as nobody asked it. A hare crossed it. A fox crossed it. Then somebody stepped on a thin bit by a rock, and one cup broke, and the one beside it, faster than you could run, and it went wumph. And there was a line right across the top of the hill."
SUBJECT = "An avalanche starting, a slab of snow on a weak layer of cup crystals, depth hoar, collapsing under a skier."
ORIGIN = {
    "maker": "November",
    "today": "twenty past ten, in the sun",
    "needs": "nobody",
}
SUGAR, SLAB, SOMEBODY = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
TILT = 0.30
RIGHT = W.unit([1.0, -math.tan(TILT), 0.0])                                  # downhill
OUT = W.unit([math.tan(TILT), 1.0, 0.0])                                     # up off the hill
BACK = np.array([0, 0, 1.0])
CRACK = -395.0                                                               # how far up the hill it has parted


def on(x, y, z):
    return RIGHT * x + OUT * y + BACK * z


def ground(w):
    """The hill, and the first snow on it."""
    for i in range(-16, 17):
        for j in range(-13, 14):
            x, z = 68.0 * i, 74.0 * j + 37 * (i % 2)
            rock = math.exp(-((x + 520) ** 2 + (z + 330) ** 2) / 26000.0)
            p = on(x, -560 + 150 * rock + 12 * math.sin(0.01 * x + 0.02 * z), z)
            if fits(p, 470, 1130):
                w.part = "ground"
                w.plate(p, OUT, BACK, (62, 15, 68), SOMEBODY if rock > 0.25 else W.BLUE)


def cup(w, c, up, r, dom):
    """One cup of sugar: six flat sides, wider at the top, with steps on them."""
    u, v = W.tangent_pair(up)
    for m in range(3):
        q = r * (0.55 + 0.24 * m)
        for i in range(6):
            f = math.tau * (i + 0.5) / 6
            o = u * math.cos(f) + v * math.sin(f)
            p = c + o * q * 0.87 + up * (r * 0.62 * (m - 1))
            if fits(p, 446, 1130):
                w.part = "cup"
                w.plate(p, W.unit(o - 0.35 * up), up, (q * 0.93, 8.5, r * 0.56), dom if m else W.BLUE)


def sugar(w):
    """The weak ones. Below the crack they are still standing up; where it has been they are lying down, one after another, and it is still going."""
    k = 0
    for i in range(-9, 10):
        for j in range(-8, 9):
            k += 1
            x, z = 112.0 * i + 15 * math.sin(5.1 * k), 112.0 * j + 56 * (i % 2) + 15 * math.cos(3.7 * k)
            gone = max(0.0, min(1.0, (430 - x) / 330.0))                     # 1: over. 0: has not heard
            r = 50
            up = W.unit(OUT * math.cos(1.45 * gone) + (RIGHT + 0.5 * math.sin(2.3 * k) * BACK) * math.sin(1.45 * gone))
            p = on(x, -478 + 14 * (1 - gone), z)
            if fits(p, 500, 1080):
                cup(w, p, up, r, SUGAR)
                if gone < 0.1 and fits(on(x, -385, z), 500, 1080):
                    cup(w, on(x + 20, -386, z + 20), OUT, r * 0.92, SUGAR)


def slab(w):
    """January, in one piece. It has dropped a hand, and parted along the top."""
    for layer in range(2):
        for i in range(-15, 17):
            for j in range(-5, 13):
                x, z = 70.0 * i + 35 * (layer % 2), 78.0 * j
                line = CRACK + 60 * math.sin(0.012 * z) + 26 * math.sin(0.05 * z)
                above = x < line
                x2 = x if above else x + 74
                drop = 0 if above else -60 * max(0.0, min(1.0, (430 - x) / 330.0))
                p = on(x2, 470 + 48 * layer + drop, z)
                if fits(p, 470, 1130) and not (layer < 2 and abs(x - line) > 180 and abs(z) < 700 and np.linalg.norm(p) < 900 and (i + j) % 2):
                    w.part = "slab" if not above else "stays"
                    w.plate(p, OUT, BACK, (64, 38 if abs(x - line) < 80 else 12, 72), SLAB if abs(x - line) < 80 or j == -5 or (layer and (i + j) % 6 == 0) else W.BLUE)
    for j in range(-7, 8):                                                   # what is holding it up at the edges
        for x in (-900, 860)[:0]:
            for k in range(5):
                p = on(x + 14 * math.sin(3 * j + k), -330 + 160 * k, 118.0 * j)
                if fits(p, 470, 1120):
                    w.part = "stays"
                    w.plate(p, RIGHT, OUT, (54, 16, 146), W.BLUE)


def somebody(w):
    """Somebody on skis, who has stood on the thin bit, and has heard it."""
    c = on(-150, 560, -300)
    f = W.unit(RIGHT * 0.86 - BACK * 0.5)
    s = np.cross(OUT, f)
    T.limb(w, [c + UP * 128, c + UP * 262 + f * 14], 42, SOMEBODY, 29)
    T.ball(w, c + UP * 330 + f * 22, 42, UP, lambda o: SOMEBODY if o[1] < 0.3 else W.BLUE, 22, 11)
    for e in (-1, 1):
        T.limb(w, [c + UP * 128 + s * 22 * e, c + UP * 74 + s * 28 * e + f * 28, c + UP * 14 + s * 28 * e], 20, SOMEBODY, 26)
        T.limb(w, [c + UP * 250 + s * 48 * e, c + UP * 206 + s * 92 * e + f * 20, c + UP * 216 + s * 104 * e + f * 76], 14, SOMEBODY, 25)
        for i in range(-3, 5):
            w.part = "ski"
            w.plate(c - OUT * 4 + s * 28 * e + f * 44 * i + OUT * (14 if i == 4 else 0), OUT, W.unit(f + OUT * (0.6 if i == 4 else 0)), (19, 9, 41), W.BLUE if i % 2 else SOMEBODY)
        for i in range(5):
            w.part = "ski"
            w.plate(c + s * 104 * e + f * 76 + UP * (200 - 42 * i), s, UP, (8, 8, 39), W.BLUE)
    for x, z in ((420, -470), (510, -430), (600, -390), (690, -350)):        # the hare went this way, and it was quite all right
        for a, b in ((0, 0), (0, 34), (42, 10), (66, 22)):
            p = on(x + a, 556, z + b + 110)
            if fits(p, far=1130):
                w.part = "print"
                w.plate(p, OUT, RIGHT, (16, 12, 26 if a else 40), SOMEBODY)


def wumph(w):
    """And the noise, going off through it faster than you could run."""
    for m in range(5):
        r = 330 + 150 * m
        n = int(math.pi * r / 200)
        for i in range(n):
            f = 0.25 + (math.pi / 2 - 0.25) * (i + 0.5) / n
            p = on(-330 + r * math.cos(f), 25, r * math.sin(f))
            for h in range(-3, 4):
                g = p + OUT * 92 * h
                if fits(g, 500, 1080) and abs(f) > 0.10:
                    w.part = "noise"
                    w.plate(g, RIGHT * math.cos(f) + BACK * math.sin(f), OUT, (21, 21, 70), SOMEBODY if h % 2 else W.BLUE)


def build(w):
    somebody(w)
    slab(w)
    sugar(w)
    wumph(w)
    ground(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "ski", "print", "slab", "stays", "cup", "ground", "noise")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([60, 260, -1100], [0, 60, 0], 112),
    "over": eye([330, 960, -560], [-160, 470, -60], 108),
    "sugar": eye([560, -160, -880], [240, -470, -200], 104),
    "standing": eye([-560, 820, -760], [-130, 720, -300], 90),
}
PARTS = {"nucleus": "Shattered", "membrane": "Contours", "cytoplasm": ("Snowflake", "streams"), "sky": "Frost"}
FLORA = [
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Hare", "Time", 4), ("Moth", "Space", 3), ("Kitten", "Mass", 3), ("Lantern", "Charge", 3))]
HIVES = []
