"""A doorbell with its cover off: four long brass tubes hanging in a row round the core, two hammers in their coils, one just let go, and the sound going out in rings.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "expectinganybody"
SEED = 2177
NAME = "Are You Expecting Anybody"
DESCRIPTION = "Ding. The dog has gone off like a rocket. The core is the thumb, or what is left of it, one small push with the whole weight of the outside behind it, and it went down a wire no thicker than a hair and woke up a coil, and the coil has thrown a hammer at a tube. That is all that it is. It is a very civilised way of shouting. Fly down the inside of the longest one while it is still humming, you will feel it in your teeth. The rings go out through the hall and up the stairs. In a moment the spring will bring the hammer back and it will hit the other one, on the way home, and that will be the dong. Nobody has moved. Everybody is looking at everybody. Turn the telly down. Are you expecting anybody?"
ORIGIN = {
    "maker": "a man who thought that knocking was rude",
    "today": "ten past nine at night, and it is dark out",
    "needs": "a few long hollow things hung up to hum, and one small one flying at them",
}
TUBE, COIL, HAMMER = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
Y = W.unit([0.05, 0.995, 0.08])
X = W.unit(np.array([0.95, 0.0, 0.30]) - Y * float(np.array([0.95, 0.0, 0.30]) @ Y))
Z = np.cross(X, Y)
TUBES = [(-660, -200, 760, -900, 150), (-250, -640, 800, -620, 138), (270, -640, 780, -400, 126), (680, -200, 740, -200, 114)]


def at(x, y, z):
    return X * x + Y * y + Z * z


def ok(p, lo=446, hi=1155):
    return lo < np.linalg.norm(p) < hi


def tubes(w):
    """The tubes: long, hollow, a hole near the top for the cord, and a slot of light down one side."""
    for k, (x, z, top, low, r) in enumerate(TUBES):
        m = 11
        n = int((top - low) / 76)
        for i in range(n):
            y = top - 76 * (i + 0.5)
            for j in range(m):
                f = math.tau * j / m
                d = X * math.cos(f) + Z * math.sin(f)
                if float(d @ Z) > 0.90 and 1 < i < n - 1:                    # the slot, towards the front
                    continue
                if i == 1 and abs(float(d @ X)) > 0.9:
                    continue
                hum = 1 + 0.05 * math.sin(i * 0.8) * math.cos(2 * f) * (k == 0)
                p = at(x, y, z) + d * r * hum
                if ok(p):
                    w.part = "tube"
                    w.plate(p, d, Y, (math.tau * r / m * 0.93, 8, 71), W.BLUE if i in (0, n - 1) or j % 5 == 0 and i % 2 else TUBE)
        for s in (-1, 1):
            w.part = "cord"
            w.rod([at(x + s * r * (1 - t), top - 110 + 280 * t, z) for t in np.linspace(0, 1, 7) if ok(at(x + s * r * (1 - t), top - 110 + 280 * t, z), 470, 1130)], 20, 20, 52, W.BLUE)


def works(w):
    """Two coils, wound in layers, on a bar; a hammer in each, one in and one thrown."""
    for k, (x, y, z, h, out) in enumerate(((-80, 610, 170, -X, 330), (240, -590, 260, X, 40))):
        c = at(x, y, z)
        a, b = Y, np.cross(h, Y)
        for i in range(-3, 4):
            for j in range(16):
                f = math.tau * j / 16
                d = a * math.cos(f) + b * math.sin(f)
                r = 122 if abs(i) < 3 else 165
                p = c + h * i * 56 + d * r
                if ok(p):
                    w.part = "coil"
                    w.plate(p, d, np.cross(h, d), (50 if abs(i) < 3 else 22, 38, math.tau * r / 16 * 0.92), W.BLUE if abs(i) == 3 else COIL)
        for i in range(9):                                                   # the hammer: a rod with a round soft nose
            p0 = c + h * (out - 260 + 58 * i)
            for j in range(4):
                f = math.tau * j / 4 + 0.78
                d = a * math.cos(f) + b * math.sin(f)
                p = p0 + d * 27
                if ok(p):
                    w.part = "hammer"
                    w.plate(p, d, h, (46, 18, 54), HAMMER)
        for d in W.fibonacci(26):
            p = c + h * (out + 300) + d * 66
            if ok(p):
                w.part = "nose"
                w.plate(p, d, W.tangent_pair(d)[0], (42, 20, 42), HAMMER)
        pts = [c - h * (190 + 17 * i / 3) + (a * math.cos(i * 0.55) + b * math.sin(i * 0.55)) * 74 for i in range(46)]
        w.part = "spring"
        w.rod([p for p in pts if ok(p, 470, 1130)], 24, 22, 46, HAMMER)


def sound(w):
    """The ding: rings leaving the first tube, each wider and thinner than the last."""
    x, z = TUBES[0][0], TUBES[0][1]
    for y in (300, -170, -560):
        for k in range(1, 5):
            r = 175 + 92 * k
            m = int(math.tau * r / 82)
            for j in range(m):
                f = math.tau * (j + 0.5 * (k % 2)) / m
                d = X * math.cos(f) + Z * math.sin(f)
                p = at(x, y, z) + d * r
                if ok(p, 470) and all(math.hypot(float(p @ X) - tx, float(p @ Z) - tz) > tr + 50 for tx, tz, _, _, tr in TUBES[1:]):
                    w.part = "ding"
                    w.plate(p, Y, np.cross(Y, d), (30 - 4 * k, 18, 66), COIL if k % 2 else W.BLUE)


def frame(w):
    """The bar they hang from, and the back of the box with the wires."""
    for i in range(-11, 12):
        for j in (-1, 0, 1):
            x = i * 76.0
            z = -640 + 0.00105 * x * x * (1 if abs(x) > 0 else 0)
            p = at(x, 930 - 0.00018 * x * x, z * 0.62 + j * 72)
            if ok(p):
                w.part = "bar"
                w.plate(p, Y, X, (68, 26, 71), W.BLUE if j else COIL)
    for s, x0 in ((-1, -140), (1, 220)):
        pts = [at(x0 + 60 * math.sin(t * 5) + s * 420 * t * t, 560 - 1240 * t if s > 0 else 760 + 60 * t, 420 + 260 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 40)]
        w.part = "wire"
        w.rod([p for p in pts if ok(p, 480, 1120)], 24, 24, 58, HAMMER if s > 0 else COIL)


def build(w):
    works(w)
    tubes(w)
    frame(w)
    sound(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "nose", "hammer", "coil", "spring", "tube", "cord", "bar", "wire", "ding")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(at(60, 60, 1120), at(0, -20, 0), 114),
    "ding": eye(at(-960, 560, 480), at(-420, 160, -60), 106),
    "inside": eye(at(-660, -1010, -200), at(-640, 200, -190), 100),
    "back": eye(at(330, -160, -1090), at(0, 20, 0), 110),
}
PARTS = {"nucleus": "Nobodybreatheout", "membrane": "Carillon", "cytoplasm": ("Nonet", "knot"), "sky": "Knowsthistune"}
FLORA = [
    {"species": "Hibiscus", "element": "Charge", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Mistletoe", "element": "Mass", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 4), ("Hedgehog", "Mass", 2), ("Firefly", "Charge", 4), ("Gecko", "Time", 3))]
HIVES = []
