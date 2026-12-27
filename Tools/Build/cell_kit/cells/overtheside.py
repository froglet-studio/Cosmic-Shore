"""He got in, and it went over the side, and he has just worked out where it went.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "overtheside"
SEED = 2785
NAME = "He Has Gone Out Without His Towel"
DESCRIPTION = "The king had a new crown, and he did not trust the man who made it. It weighed the right amount. But you can put silver in the middle of a thing and gold on the outside, and nobody would know, and you are not allowed to break it to see. He had thought about it for a week. He got in the bath, because he was told to, and it was too full, and some of it went on the floor. It was just as much as there was of him. That was it. You put the crown in, and you see what comes over the side, and then you put in a lump of real gold. He got straight out, and he ran down the road shouting. They found him some way off. There is still water all over the floor, and the crown is at the bottom of the bath, and it is a bit too big."
SUBJECT = "Archimedes in the bath, Eureka, a crown and a lump of gold pushing water aside, displacement, buoyancy, density."
ORIGIN = {
    "maker": "a king who did not trust a goldsmith",
    "today": "somebody is going to have to mop that up",
    "needs": "a towel, taking down the road, quickly",
}
WATER, CLOTH, GOLD = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


def tub(f, t):
    """The bath: f round it, t up it."""
    a, b = math.cos(f), math.sin(f)
    e = (abs(a) ** 2.8 + abs(b) ** 2.8) ** (-1 / 2.8)
    k = 0.66 + 0.40 * math.sin(math.pi / 2 * t) ** 0.7
    return np.array([a * e * k * 830, -640 + 560 * t + 70 * max(0.0, a) ** 3 * t ** 3, b * e * k * 560])


def bath(w):
    for m in range(13):
        t = m / 12
        n = 62
        for i in range(n):
            f = math.tau * (i + 0.5 * (m % 2)) / n
            p = tub(f, t)
            u, s = tub(f, min(1, t + 0.02)) - tub(f, max(0, t - 0.02)), tub(f + 0.02, t) - tub(f - 0.02, t)
            q = W.unit(np.cross(u, s))
            q = q if q @ (p * np.array([1, 0, 1])) > 0 else -q
            if fits(p, 450, 1165):
                w.part = "bath"
                w.plate(p + (q * 13 if m == 12 else 0), q, s, (46 if m < 12 else 40, 14 if m < 12 else 40, np.linalg.norm(s) / 0.04 * math.tau / n - 4), W.BLUE if m not in (3, 4, 9) else GOLD if m == 9 else CLOTH if i % 4 < 2 else W.BLUE)
    for x, z in ((-560, -330), (560, -330), (-560, 330), (560, 330)):        # its feet
        c = np.array([float(x), -700.0, float(z)])
        o = W.unit([x, 0, z])
        w.part = "foot"
        T.limb(w, [c + UP * 60 - o * 20, c + o * 34, c - UP * 74 + o * 14], 34, GOLD, 26)
        for k in (-1, 0, 1):
            d = W.unit(o + 0.6 * k * np.cross(UP, o))
            w.plate(c - UP * 92 + d * 54 + o * 12, UP, d, (24, 24, 44), GOLD)
    for k in range(11):                                                      # the tap
        g = math.pi * k / 10
        p = np.array([905.0 - 70 * (1 - math.cos(g)), 40 + 150 * math.sin(g) ** 0.7 if g < 2.4 else 120, 0.0])
    w.part = "tap"
    T.limb(w, [np.array([900.0, -40, 0]), np.array([910.0, 130, 0]), np.array([830.0, 190, 0]), np.array([750.0, 150, 0]), np.array([735.0, 90, 0])], 30, GOLD, 26)
    for e in (-1, 1):
        for k in range(4):
            g = math.tau * k / 4 + 0.4
            w.part = "tap"
            w.plate(np.array([890.0, 60, 105.0 * e]) + np.array([math.cos(g), 0, math.sin(g)]) * 24, UP, [math.cos(g), 0, math.sin(g)], (18, 18, 40), GOLD)


def water(w):
    """The top of it, and what went over."""
    for m in range(12):
        k = 0.40 + 0.052 * m
        n = int(38 + 5 * m)
        for i in range(n):
            f = math.tau * (i + 0.5 * (m % 2)) / n
            p = tub(f, 0.93) * np.array([k / 0.98, 1, k / 0.98])
            q = tub(f + 0.05, 0.93) - tub(f - 0.05, 0.93)
            p[1] = -122 + 15 * math.sin(m * 1.3 + 3 * f)
            if fits(p, 455, 1140):
                w.part = "water"
                w.plate(p, UP + 0.3 * math.cos(m * 1.3 + 3 * f) * W.unit([p[0], 0, p[2]]), q, (38, 12, np.linalg.norm(q) * k / 0.1 * math.tau / n * 0.9), WATER if (m + i // 3) % 3 else W.BLUE)
    for i in range(33):                                                      # over the side, in a sheet, in front
        f = -math.pi / 2 + 0.92 * (i - 16) / 16
        top = tub(f, 1.0)
        o = W.unit([top[0] * 0.3, 0, top[2]])
        long = 620 + 40 * math.sin(2.7 * i)
        last = None
        for k in range(19):
            t = k / 18
            p = top + o * (24 + 120 * t ** 0.6) + UP * (40 * math.sin(math.pi * min(1, 3 * t)) - long * t ** 1.5)
            if last is not None and fits(p, 460, 1160) and (i + k) % 7 and (abs(i - 5) < 4 or abs(i - 20) < 7 - k // 5 or k < 3):
                w.part = "water"
                w.plate((p + last) / 2, np.cross(p - last, np.cross(UP, o)), p - last, (39, 11, np.linalg.norm(p - last) - 1), WATER if (i + k // 4) % 4 else W.BLUE)
            last = p
    rng = np.random.default_rng(3)
    for i in range(40):
        f = rng.uniform(-2.6, -0.5)
        p = np.array([math.cos(f) * rng.uniform(700, 950), rng.uniform(-500, 130), math.sin(f) * rng.uniform(690, 930)])
        if fits(p, 520, 1130):
            for q in W.fibonacci(8):
                w.part = "drop"
                w.plate(p + q * 16, q, W.tangent_pair(q)[0], (16, 9, 16), WATER)
    for m in range(9):                                                       # and all over the floor
        for i in range(26):
            f = math.tau * i / 26
            r = (90 + 66 * m) * (1 + 0.16 * math.sin(3 * f) + 0.10 * math.sin(5 * f + 1))
            p = np.array([math.cos(f) * r, -815.0, -120 + math.sin(f) * r * 0.95])
            if fits(p, 470, 1165):
                w.part = "floor"
                w.plate(p, UP, [-math.sin(f), 0, math.cos(f)], (58, 10, math.tau * r / 26 - 4), WATER if m > 6 else W.BLUE)


def crown(w):
    """The crown, held up by nobody, and the lump that it was meant to be."""
    c = np.array([-420.0, 330.0, -400.0])
    up = W.unit([-0.25, 1.0, -0.3])
    a, b = W.tangent_pair(up)
    for m in range(4):
        for i in range(22):
            g = math.tau * i / 22
            o = a * math.cos(g) + b * math.sin(g)
            w.part = "crown"
            w.plate(c + o * (128 + 5 * m) + up * 27 * m, o, up, (35, 14, 26), GOLD if m != 1 or i % 3 else CLOTH)
    for i in range(7):
        g = math.tau * i / 7
        for k in range(5):
            for j in range(-1, 2):
                q = g + j * 0.17 * (1 - k / 5)
                o = a * math.cos(q) + b * math.sin(q)
                w.part = "crown"
                w.plate(c + o * (146 + 5 * k) + up * (106 + 24 * k), o, up, (26 * (1 - k / 6), 13, 23), GOLD)
        o = a * math.cos(g) + b * math.sin(g)
        for q in W.fibonacci(10):
            w.part = "crown"
            w.plate(c + o * 172 + up * 240 + q * 19, q, W.tangent_pair(q)[0], (18, 10, 18), CLOTH)


def him(w):
    """Him, off down the road, with a towel round him after all. He is not looking where he is going."""
    c = np.array([660.0, 330.0, -330.0])
    f = W.unit([1.0, 0, -0.22])
    s = np.cross(UP, f)
    h = lambda a, b, d=0.0: c + f * a + UP * b + s * d
    w.part = "him"
    T.limb(w, [h(0, 0), h(8, 76), h(22, 150)], 66, W.BLUE, 30)
    for m in range(5):                                                       # the towel
        for i in range(15):
            g = math.tau * i / 15
            o = f * math.cos(g) + s * math.sin(g)
            w.part = "towel"
            w.plate(h(-3 * m, 20 - 30 * m) + o * (80 + 7 * m + 5 * (i % 2)), o, UP, (37, 13, 29), CLOTH if m % 2 else W.BLUE)
    w.part = "him"
    T.ball(w, h(46, 236), 58, UP, lambda o: W.BLUE, 27, 12)
    for q in W.fibonacci(26):                                                # a beard
        if q[1] < 0.2 and q @ f > -0.2:
            w.part = "beard"
            w.plate(h(82, 186) + q * 44, q, W.tangent_pair(q)[0], (24, 12, 24), CLOTH)
    for e in (-1, 1):
        w.part = "him"
        T.limb(w, [h(18, 130, 60 * e), h(18 + 92 * e, 84, 84 * e), h(40 + 150 * e, 150, 70 * e)], 21, W.BLUE, 25)
        T.limb(w, [h(20 * e, -96, 30 * e), h(130 * e + 20, -150 + 20 * e, 36 * e), h(140 * e - 60 + 20 * e, -250 + 20 * e, 36 * e), h(140 * e + 20, -270 + 20 * e, 36 * e)], 26, W.BLUE, 27)
        w.part = "beard"
        w.plate(h(102, 250, 23 * e), f, UP, (13, 10, 20), CLOTH)


def build(w):
    crown(w)
    him(w)
    water(w)
    bath(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "crown", "beard", "towel", "him", "tap", "foot", "water", "drop", "bath", "floor")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-40, 260, -1160], [0, -80, 0], 114),
    "crown": eye([-520, 420, -1080], [-420, 330, -380], 80),
    "him": eye([300, 420, -1130], [600, 320, -460], 80),
    "over": eye([420, -220, -1080], [0, -420, -300], 100),
}
PARTS = {"nucleus": "Gondolier", "membrane": "Steam", "cytoplasm": ("Snowflake", "layers"), "sky": "Afterglow"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
