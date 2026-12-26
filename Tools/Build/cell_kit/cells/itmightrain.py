"""A strange attractor: one line, worked out from three small sums about the weather, that goes round one wing and then the other for ever without once crossing itself or doing the same thing twice; the core stands where the two wings meet, and a second line that started a hair's breadth away from the first is somewhere else entirely by the end. A small butterfly sits where they both began.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "itmightrain"
SEED = 2593
NAME = "It Might Rain"
DESCRIPTION = "This is the weather. It is only three sums, and a man in America did them on a machine as big as a wardrobe, over and over, to see what it would be like next month. It goes round this side a few times. Then it goes round that side. Nobody can say when it will change its mind, and it never crosses its own path, and it has never once done the same thing twice. Follow it. It is all one line. Then he went for a coffee and started it again from the middle, and to save time he left off the last three numbers, which could not possibly matter, being about as big as a butterfly breathing out. That is the gold one. Look, they go along together, hand in hand, round and round. And then look. It is dry at the moment. It might stay dry. Take a coat."
ORIGIN = {
    "maker": "three sums, done again and again, by something that does not get bored",
    "today": "a bit of sun, a bit of cloud, a coffee going cold",
    "needs": "a place to start, and one very small mistake",
}
LEFT, RIGHT, OTHER = (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2])
UP = np.array([0.0, 1.0, 0.0])


def run(start, time, dt=0.0025):
    p = np.array(start, float)
    out = []

    def go(q):
        x, y, z = q
        return np.array([10 * (y - x), x * (28 - z) - y, x * y - 8 / 3 * z])
    for _ in range(int(time / dt)):
        a = go(p)
        b = go(p + a * dt / 2)
        c = go(p + b * dt / 2)
        d = go(p + c * dt)
        p = p + (a + 2 * b + 2 * c + d) * dt / 6
        out.append(p.copy())
    return np.array(out)


def place(q):
    """From the sums to the world: the wings face the way in, and everything near the middle is pushed out round the core."""
    x, y, z = q[:, 0], q[:, 1], q[:, 2] - 25.5
    v = np.stack([(x * 0.440 + y * 0.898) * 1.05, z * 0.86, (x * 0.898 + y * -0.440) * 0.9], axis=1)
    r = np.linalg.norm(v, axis=1)[:, None]
    return v / np.maximum(r, 1e-6) * (482 + 610 * np.minimum(1, r / 25.5) ** 1.15)


def even(P, step):
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    at = np.arange(0, L[-1], step)
    return np.stack([np.interp(at, L, P[:, k]) for k in range(3)], axis=1)


def lay(w, line, part, col, wide, thick, step):
    n = len(line)
    for i in range(1, n - 1):
        g = line[i + 1] - line[i - 1]
        bend = line[i + 1] + line[i - 1] - 2 * line[i]
        side = np.cross(g, bend)
        nrm = side if np.linalg.norm(side) > 1e-3 else line[i]
        nrm = W.unit(nrm)
        nrm = nrm if nrm[2] < 0 else -nrm
        c = col(line[i], i)
        w.part = part
        w.plate(line[i], nrm, g, (wide, thick, step * 0.93), c)


def butterfly(w, c):
    n = W.unit([0.25, 0.5, -1])
    y = W.unit(UP - n * n[1])
    x = np.cross(y, n)
    for e in (-1, 1):
        for k, (a, r, s) in enumerate(((0.80, 126, 78), (0.30, 142, 68), (-0.45, 98, 62), (-1.0, 80, 48))):
            d = x * e * math.cos(a) + y * math.sin(a)
            for t in (0.45, 1.0):
                w.part = "butterfly"
                w.plate(c + d * r * t + n * 26 * t, n - x * e * 0.4, d, (s * (0.7 + 0.4 * t), 11, r * 0.52), OTHER if t < 1 or k % 2 else W.BLUE)
        w.part = "butterfly"
        w.rod([c + y * 34, c + y * 74 + x * e * 18, c + y * 104 + x * e * 40], 8, 8, 28, W.BLUE)
    w.rod([c - y * 48 + n * 4, c + n * 8, c + y * 40 + n * 4], 17, 17, 28, W.BLUE)


def build(w):
    whole = run([2.0, 3.0, 20.0], 25.0)
    whole = whole[int(4 / 0.0025):]
    first = even(place(whole), 58)
    begin = whole[0]
    other = place(run(begin + np.array([0.0, 0.0, 0.0006]), 26.0))
    n0 = place(np.array(whole))
    k = min(len(n0), len(other))
    away = np.linalg.norm(n0[:k] - other[:k], axis=1)
    part = int(np.argmax(away > 70))                                         # the moment that the two can be told apart
    lay(w, first, "line", lambda p, i: W.BLUE if i % 26 in (0, 1, 2) else (LEFT if p[0] < 0 else RIGHT), 19, 15, 58)
    gold = even(other[max(0, part - 700):part + 1700], 58)
    lay(w, gold, "other line", lambda p, i: W.BLUE if i % 26 == 0 else OTHER, 25, 25, 58)
    c = n0[max(0, part - 700)]
    butterfly(w, c * min(1.0, 990 / np.linalg.norm(c)) + np.array([0, 0, -40.0]))
    rain(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1000), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "butterfly", "other line", "line", "rain")
    room.open_starts(w)


def rain(w):
    """It might. A few drops, on one side only, a long way out."""
    for i in range(46):
        a = 0.2 + 1.5 * ((i * 0.618) % 1)
        r = 820 + 190 * ((i * 0.5698) % 1)
        p = np.array([r * math.cos(a) * 0.95, 560 - 1050 * ((i * 0.7549) % 1), r * math.sin(a) * 0.95])
        if 700 < np.linalg.norm(p) < 1090:
            w.part = "rain"
            w.rod([p, p + np.array([8, -34, 0]), p + np.array([14, -66, 0])], 10, 10, 34, W.BLUE)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([40, 300, -1090], [30, 30, 0], 104),
    "wing": eye([-560, 330, -900], [-420, 60, 0], 92),
    "other": eye([760, 260, -780], [380, 0, 0], 92),
    "below": eye([330, -930, -430], [0, -60, 0], 104),
}
PARTS = {"nucleus": "Knot", "membrane": "Veins", "cytoplasm": ("Drop", "layers"), "sky": "Abyss"}
FLORA = [
    {"species": "Banksia", "element": "Time", "count": 2, "cap": 3, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Mistletoe", "element": "Space", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 6), ("Starling", "Time", 5), ("Tern", "Charge", 3), ("Koi", "Mass", 3))]
HIVES = []
