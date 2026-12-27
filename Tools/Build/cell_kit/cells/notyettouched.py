"""A drop of water dancing in a very hot pan: the core inside a round wobbling skin that has pulled itself into five points and is about to pull itself into the other five, held up off the metal by nothing but its own steam, which rushes out from underneath all round; small drops skating away to the edge, the pan with its long handle, and a ring of flame below.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "notyettouched"
SEED = 2609
NAME = "It Has Not Touched the Pan"
DESCRIPTION = "This is how you tell if the pan is ready. Flick some water at it. If it hisses and it is gone, wait. If it does this, start the pancakes. The pan is so hot that the bottom of the drop turns to steam before it can land, and the drop sits on the steam, and the steam keeps the heat off, so in the hottest pan the water lasts the longest. It has not touched it yet. Go underneath and see, there is just room. And because there is nothing at all to hold on to, it cannot keep still. It is a star with five points, and then it is round, and then it is a star with five points again, but the other five. The small ones are off to look for the edge. Somebody is standing behind you with a jug of batter and would like you to move."
ORIGIN = {
    "maker": "a kitchen, a Tuesday in February, somebody flicking their fingers",
    "today": "four seconds after the flick, and it has another minute in it",
    "needs": "a pan that is far too hot, and nothing to hold on to",
}
WATER, STEAM, HOT = (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2])
UP = np.array([0.0, 1.0, 0.0])
FLOOR = -640.0


def skin(a, b, turn=0.0, swing=1.0):
    """The drop's skin: a round pillow with five points. a goes round, b goes from the bottom (-1) to the top (1)."""
    lat = b * math.pi / 2
    r = 676 + 150 * swing * math.cos(5 * a + turn) * math.cos(lat) ** 1.6
    h = 540 if b > 0 else 505
    return np.array([r * math.cos(a) * math.cos(lat) ** 0.8, h * math.sin(lat), r * math.sin(a) * math.cos(lat) ** 0.8])


def drop(w):
    nb, na = 20, 60
    for j in range(nb):
        b = -0.93 + 1.86 * (j + 0.5) / nb
        for i in range(na):
            a = math.tau * (i + 0.5 * (j % 2)) / na
            point = math.cos(5 * a)
            if abs((a + math.pi / 2 + math.pi) % math.tau - math.pi) < 0.40 and -0.55 < b < 0.62:
                continue                                                     # a way in, at the front
            p = skin(a, b)
            da, db = skin(a + 0.01, b) - skin(a - 0.01, b), skin(a, b + 0.01) - skin(a, b - 0.01)
            wide = np.linalg.norm(da) / 0.02 * math.tau / na
            if wide < 34 and i % 2:
                continue
            if not 450 < np.linalg.norm(p) < 1120:
                continue
            w.part = "skin"
            w.plate(p, np.cross(db, da), db, (wide * (0.93 if wide >= 34 else 1.7), 11, np.linalg.norm(db) / 0.02 * 1.86 / nb * 0.93), W.BLUE if point > 0.86 or (i * 7 + j * 4) % 29 == 0 else WATER)
    for t in range(3):                                                       # where the points were, and will be again
        n = 100
        for i in range(n):
            a = math.tau * i / n
            if (i + t) % 3 == 2:
                continue
            p, q = skin(a, 0.0, math.pi, (0.95, 0.60, 0.25)[t]), skin(a + 0.02, 0.0, math.pi, (0.95, 0.60, 0.25)[t])
            p, q = p * 1.10 + UP * (0, 44, -44)[t], q * 1.10 + UP * (0, 44, -44)[t]
            w.part = "other five"
            w.plate(p, UP, q - p, (17 - 4 * t, 10, 40), W.BLUE)


def cushion(w):
    """The steam: low flat streams going out from under it on every side, and curling up where they are free."""
    for i in range(46):
        a = math.tau * i / 46
        o, s = np.array([math.cos(a), 0, math.sin(a)]), np.array([-math.sin(a), 0, math.cos(a)])
        far = 640 + 190 * ((i * 0.618) % 1)
        pts = []
        for t in np.linspace(0, 1, 15):
            r = 130 + (far - 130) * t
            up = 160 * max(0, t - 0.66) ** 1.4 * 4 + 7 * math.sin(t * 22 + i)
            pts.append(o * r + UP * (FLOOR + 58 + up) + s * 30 * math.sin(t * 5 + i * 1.3) * t)
        pts = [p for p in pts if 455 < np.linalg.norm(p) < 1120]
        w.part = "steam"
        w.rod(pts, 46, 13, 50, STEAM if i % 4 else W.BLUE, normal=UP)
        e = pts[-1]
        curl = [e + o * 44 * math.sin(k * 0.62) * (1 - k * 0.07) + UP * (24 * k * 0.8 + 30 * (1 - math.cos(k * 0.62))) for k in range(1, 7)]
        curl = [p for p in curl if np.linalg.norm(p) < 1130]
        if len(curl) > 2:
            w.rod(curl, 34, 11, 30, STEAM, normal=s)


def ball(w, c, r, i):
    for d in W.fibonacci(16):
        w.part = "small drop"
        w.plate(c + d * r, d, W.tangent_pair(d)[0], (r * 0.82, 10, r * 0.82), W.BLUE if d @ W.unit([0.2, 1, -0.6]) > 0.6 else WATER)


def pan(w):
    """The pan, glowing in the middle, black at the rim, with its handle going off to the right."""
    for r in range(1, 14):
        rad = 66 * r
        m = int(math.tau * rad / 74)
        for j in range(m):
            a = math.tau * (j + 0.5 * (r % 2)) / m
            y = FLOOR if r < 12 else FLOOR + 52 * (r - 11)
            p = np.array([rad * math.cos(a), y, rad * math.sin(a)])
            if r > 11:
                p[[0, 2]] *= 1 - 0.022 * (r - 11)
            if not 480 < np.linalg.norm(p) < 1120:
                continue
            n = UP if r < 12 else W.unit([-math.cos(a) * 1.4, 1, -math.sin(a) * 1.4])
            w.part = "pan"
            w.plate(p, n, [math.cos(a), 0, math.sin(a)], (math.tau * rad / m * 0.93, 15, 60), HOT if r < 11 else W.BLUE)
    for k in range(4):
        p = np.array([888 + 40 * k, FLOOR + 96 + 16 * k, -130 - 26 * k])
        if np.linalg.norm(p) < 1135:
            w.part = "handle"
            w.plate(p, UP, [1, 0.35, -0.6], (76, 30, 44), STEAM if k % 2 else W.BLUE)
    for i in range(40):                                                      # the flames
        a = math.tau * i / 40
        o = np.array([math.cos(a), 0, math.sin(a)])
        base = o * 300 + UP * (FLOOR - 270)
        long = 130 + 40 * math.sin(i * 2.4)
        w.part = "flame"
        w.rod([base, base + UP * long * 0.5 + o * 34, base + UP * long * 0.86 + o * 92, base + UP * long + o * (150 + 20 * math.sin(i))], 28, 17, 46, HOT if i % 3 else W.BLUE)
    for i in range(34):
        a = math.tau * i / 34
        w.part = "burner"
        w.plate(np.array([288 * math.cos(a), FLOOR - 316, 288 * math.sin(a)]), [math.cos(a), 0, math.sin(a)], UP, (48, 24, 40), STEAM)


def build(w):
    drop(w)
    for i in range(17):
        a = i * W.GOLDEN + 0.4
        r = 23 + 26 * ((i * 0.7549) % 1)
        d = 690 + 130 * ((i * 0.5698) % 1)
        c = np.array([d * math.cos(a), FLOOR + 74 + r, d * math.sin(a)])
        ball(w, c, r, i)
        for k in range(3):                                                   # the way it came
            q = c - np.array([math.cos(a), 0, math.sin(a)]) * (r + 24 + 26 * k)
            if np.linalg.norm(q) > 460:
                w.part = "small drop"
                w.plate(q, UP, [math.cos(a), 0, math.sin(a)], (15 - 4 * k, 9, 17), W.BLUE)
    cushion(w)
    pan(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1000), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "skin", "small drop", "steam", "pan", "handle", "flame", "burner", "other five")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([110, 700, -870], [0, -90, -20], 100),
    "under": eye([-560, -520, -830], [60, -500, 0], 96),
    "above": eye([-240, 1020, -430], [0, 0, 20], 100),
    "flames": eye([540, -870, -420], [0, -620, 0], 104),
}
PARTS = {"nucleus": "Wishingwell", "membrane": "Pondwater", "cytoplasm": ("Fryup", "layers"), "sky": "Geysers"}
FLORA = [
    {"species": "Mistletoe", "element": "Space", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Banksia", "element": "Charge", "count": 2, "cap": 3, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Koi", "Space", 4), ("Firefly", "Charge", 5), ("Penguin", "Time", 3), ("Hippo", "Mass", 2))]
HIVES = []
