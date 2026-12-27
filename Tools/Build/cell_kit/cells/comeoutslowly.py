"""A virus or a bacterium's spore: a tiny coat of many layers shut round a dried copy of everything it needs, one coat after another cracking open now that somebody has spilt some soup.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "comeoutslowly"
SEED = 2642
NAME = "It Has Been Asleep for Ten Thousand Years"
DESCRIPTION = "It saw it coming. There was not going to be anything to eat. So it wrote everything down, once, small, and dried it, and put it in the middle, and put a coat round that, and another coat, and about seventy sorts of coat, and then the rest of it died. That was before there were any towns. It has been boiled since. It has been to the bottom of the sea. And today somebody has spilt some soup, and it is having a look round the edge of the first coat."
ORIGIN = {
    "maker": "a bacterium that could see what was coming",
    "today": "a Tuesday, ten thousand years later, by a cooker",
    "needs": "some soup, and to be a very good judge of soup",
}
INNER, OUTER, SOUP = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
CRACK = W.unit([-0.38, 0.52, -0.77])
COATS = ((505, 0.70, 26, 1), (625, 0.86, 7, 0), (755, 1.00, 12, 2), (895, 1.13, 6, 0), (1035, 1.27, 7, 3))


def coats(w):
    """The coats, one inside another, each with a ragged way through it that is wider than the one in the coat below."""
    a, b = W.tangent_pair(CRACK)
    for m, (r, hole, thick, kind) in enumerate(COATS):
        step = (62, 84, 92, 112, 120)[m]
        n = int(4 * math.pi * r * r / step ** 2 * 0.92)
        for i, d in enumerate(W.fibonacci(n)):
            ang = math.acos(max(-1, min(1, float(d @ CRACK))))
            f = math.atan2(d @ b, d @ a)
            if ang < hole + 0.13 * math.sin(5 * f + m) + 0.05 * math.sin(11 * f):
                continue
            if kind == 3 and (d[2] < 0.05 or i % 2):
                continue                                                     # the outermost is only rags now
            along = W.tangent_pair(d)[0]
            dom = (W.BLUE, INNER, W.BLUE if i % 3 == 0 else OUTER, INNER if i % 6 else W.BLUE, OUTER)[m]
            w.part = f"coat {m + 1}"
            w.plate(d * r, d, along, (step * 0.90, thick, step * 0.90), dom)
        rim = int(math.tau * r * math.sin(hole) / 66)
        for i in range(rim if m < 4 else 0):                                 # the torn edges, curling outward
            f = math.tau * i / rim
            g = hole + 0.13 * math.sin(5 * f + m) + 0.05 * math.sin(11 * f)
            o = a * math.cos(f) + b * math.sin(f)
            d = CRACK * math.cos(g - 0.02) + o * math.sin(g - 0.02)
            q = CRACK * math.cos(g - 0.10) + o * math.sin(g - 0.10)
            w.part = "edges"
            w.plate((d * r + q * (r + 54)) / 2, np.cross(q * (r + 54) - d * r, np.cross(CRACK, o)), q * (r + 54) - d * r, (58, 8, 66), (OUTER, INNER, OUTER, INNER)[m])


def looking_out(w):
    """What is coming out, very carefully: a soft blunt thing, with everything that was written down still wound up behind it."""
    a, b = W.tangent_pair(CRACK)
    for j in range(13):
        t = j / 12
        c = CRACK * (470 + 380 * t) + a * 90 * math.sin(t * 2.6) + b * 70 * t * t
        r = 150 * math.sqrt(max(0.02, 1 - max(0, (t - 0.55) / 0.46) ** 2)) * (0.86 + 0.14 * math.cos(t * 9))
        n = max(5, int(math.tau * r / 50))
        for i in range(n):
            f = math.tau * (i + 0.5 * (j % 2)) / n
            o = a * math.cos(f) + b * math.sin(f)
            w.part = "looking out"
            w.plate(c + o * r, o + CRACK * max(0, t - 0.5) * 1.6, CRACK - o * max(0, t - 0.5) * 1.6, (math.tau * r / n * 0.90, 30, 32), SOUP if (i + j) % 7 else W.BLUE)


def soup(w):
    """The soup: fat round drops with eyes on them, a pea, a letter or two."""
    for i in range(30):
        d = W.unit(CRACK + W.fibonacci(30)[i] * 0.95)
        c = d * (930 + 190 * ((i * 0.7549) % 1))
        r = 22 + 26 * ((i * 0.5698) % 1)
        if np.linalg.norm(c) + r > 1160 or np.linalg.norm(c - np.array([-560, 660, -790])) < 330 or (d @ CRACK > 0.93 and np.linalg.norm(c) < 990):
            continue
        for q in W.fibonacci(12):
            w.part = "soup"
            w.plate(c + q * r, q, W.tangent_pair(q)[0], (r * 0.88, 13, r * 0.88), SOUP if i % 4 else W.BLUE)
    letters = {"S": ((0, 1, 0), (-0.6, 0.5, 1), (0, 0, 0), (0.6, -0.5, 1), (0, -1, 0)), "O": ((0, 1, 0), (-0.6, 0.5, 1), (0.6, 0.5, 1), (-0.6, -0.5, 1), (0.6, -0.5, 1), (0, -1, 0)), "U": ((-0.6, 0.5, 1), (0.6, 0.5, 1), (-0.6, -0.5, 1), (0.6, -0.5, 1), (0, -1, 0)), "P": ((0, 1, 0), (-0.6, 0.5, 1), (0.6, 0.5, 1), (0, 0, 0), (-0.6, -0.5, 1))}
    for k, name in enumerate("SOUP"):
        c = np.array([-420.0 + 330 * k, -360 + 60 * math.sin(k * 2), -520 + 40 * math.cos(k * 3)])
        c = W.unit(c) * 1070
        n = W.unit(c)
        x = W.unit(np.cross(n, UP))
        y = np.cross(x, n)
        tilt = 0.4 * math.sin(k * 1.7)
        x, y = x * math.cos(tilt) + y * math.sin(tilt), y * math.cos(tilt) - x * math.sin(tilt)
        for u, v, up in letters[name]:
            w.part = "letters"
            w.plate(c + x * u * 52 + y * v * 62, n, y if up else x, (21, 17, 50 if up else 42), SOUP)


def build(w):
    looking_out(w)
    coats(w)
    soup(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "letters", "looking out", "edges", "coat 1", "coat 2", "coat 3", "coat 4", "soup", "coat 5")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-760, 160, -760], [60, 160, -60], 100),
    "coats": eye([240, 700, -860], [-60, 60, 0], 104),
    "down the middle": eye([-560, 660, -790], [40, -40, 20], 108),
    "side": eye([1010, 260, -520], [0, 40, 0], 104),
}
PARTS = {"nucleus": "Sewingmachine", "membrane": "Germs", "cytoplasm": ("Infection", "clumps"), "sky": "Laboratory"}
FLORA = [
    {"species": "Mistletoe", "element": "Time", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Banksia", "element": "Mass", "count": 2, "cap": 3, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Hedgehog", "Mass", 4), ("Gecko", "Time", 3), ("Moth", "Space", 3), ("Crab", "Charge", 3))]
HIVES = []
