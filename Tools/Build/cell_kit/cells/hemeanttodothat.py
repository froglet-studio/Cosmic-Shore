"""He turned over on the way down.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hemeanttodothat"
SEED = 2788
NAME = "He Meant to Do That"
DESCRIPTION = "He was asleep on top of the wardrobe, and then he was not on top of the wardrobe. He is upside down and there is nothing to push against. Watch what he does. He pulls in his front feet and he sticks out his back ones, and the front half of him goes round quickly and the back half hardly goes at all. Then he changes over. It takes about a third of a second and he does it without spilling anything. Two professors had a row about whether it was allowed, and a man in Paris took pictures of it all the way down, and they had to say sorry to the cat. He lands on all four feet. He has a wash, straight away, as if that was what he came down for. Go down with him, one cat at a time."
SUBJECT = "A falling cat landing on its feet, cat righting reflex, conservation of angular momentum, Marey's chronophotograph of a cat dropped upside down."
ORIGIN = {
    "maker": "a wardrobe, and somebody who turned over in his sleep",
    "today": "there is a good deal of washing to do",
    "needs": "a metre and a half, and nobody laughing",
}
FRONT, BACK, HOUSE = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


def cat(w, at, f, side, front, back, tuck, reach, arch):
    """One cat. The front half has turned by `front`, the back half by `back`: 180 is upside down."""
    f = W.unit(f)
    level = W.unit(np.cross(f, side))

    def frame(deg):
        a = math.radians(deg)
        u = level * math.cos(a) + side * math.sin(a)
        return u, np.cross(f, u)

    def turn(t):
        g = min(1.0, max(0.0, (t + 0.30) / 0.60))
        return frame(back + (front - back) * g)
    spine = []
    for k in range(12):
        t = -1 + 2 * k / 11
        u, s = turn(t)
        c = at + f * 165 * t + u * (arch * (1 - t * t) * 40 - 8)
        spine.append(c)
        r = 66 + 8 * math.cos(2.4 * t)
        for i in range(10):
            g = math.tau * i / 10
            o = u * math.cos(g) + s * math.sin(g)
            w.part = "front" if t > 0 else "back"
            w.plate(c + o * r, o, f, (r * 0.60, 13, 24), W.BLUE if i in (4, 5, 6) else FRONT if t > 0 else BACK)
    u, s = frame(front)
    head = at + f * 226 + u * 42
    for q in W.fibonacci(46):
        w.part = "front"
        w.plate(head + q * 66, q, W.tangent_pair(q)[0], (30, 13, 30), W.BLUE if q @ f > 0.62 and q @ u < 0.1 else FRONT)
    for e in (-1, 1):
        w.part = "ear"
        for m in range(3):
            w.plate(head + u * (72 + 18 * m) + s * e * (34 + 4 * m), f, u, (34 - 11 * m, 13, 16), FRONT)
        w.part = "eye"
        w.plate(head + f * 72 + u * 14 + s * e * 24, f, u, (15, 11, 23), HOUSE)
        for m in (-1, 0, 1):
            w.part = "eye"
            w.plate(head + f * 60 + s * e * 86 - u * (16 - 13 * m), f, s + 0.3 * m * u * e, (6, 6, 58), W.BLUE)
        w.part = "leg"
        long = 62 + 74 * (1 - tuck)
        hip = at + f * 104 + s * e * 34 - u * 40
        T.limb(w, [hip, hip - u * long * 0.5 + f * 22 * tuck, hip - u * long + f * (12 + 40 * tuck)], 18, FRONT, 24)
        ub, sb = frame(back)
        long = 62 + 78 * (1 - reach)
        hip = at - f * 108 + sb * e * 34 - ub * 38
        T.limb(w, [hip, hip - ub * long * 0.55 + f * 34, hip - ub * long - f * 18 * (1 - reach)], 21, BACK, 24)
    ub, sb = frame(back)
    root = at - f * 186 + ub * 14
    w.part = "tail"
    T.limb(w, [root, root - f * 52 + ub * 34, root - f * 90 + ub * 100 + sb * 20, root - f * 74 + ub * 166 + sb * 44], 14, BACK, 24, lambda t: 1 - 0.35 * t)


POSES = ((180, 180, 0.2, 0.2, 0.6), (95, 188, 1.0, 0.0, 1.2), (15, 165, 0.6, 0.4, 1.4), (0, 80, 0.0, 1.0, 1.0), (0, 0, 0.0, 0.1, 0.4), (0, 0, 0.55, 0.6, -0.4))


def down(i):
    """Where the picture number i was taken: over the top and down the right, like the hours on a clock. He is seen from the side."""
    a = math.radians(118 - 45 * i)
    return np.array([math.cos(a) * 800, math.sin(a) * 800 - 20, -250.0]), np.array([1.0, 0, 0]), np.array([0, 0, -1.0])


def cats(w):
    for i, (front, back, tuck, reach, arch) in enumerate(POSES):
        p, f, o = down(i)
        cat(w, p, f, o, front, back, tuck, reach, arch)
    for k in range(120):                                                     # the way that he came, ticked like a ruler
        g = math.radians(128 - 245 * k / 119)
        d = np.array([math.cos(g), math.sin(g), 0])
        w.part = "way"
        w.plate(d * 540 - UP * 10 - np.array([0, 0, 120.0]), [0, 0, 1], d, (9 if k % 5 else 15, 14, 34 if k % 5 else 92), HOUSE)


def wardrobe(w):
    """The wardrobe, which is where he sleeps."""
    f, o = np.array([1.0, 0, 0]), np.array([0, 0, -1.0])
    c = np.array([-790.0, 90.0, -170.0])
    for face, across, (a, b) in ((o, f, (5, 9)), (-o, f, (5, 9)), (f, o, (3, 9)), (-f, o, (3, 9))):
        out = 105 if abs(face @ o) > 0.5 else 160
        for i in range(a + 1):
            for j in range(b):
                q = c + face * out + across * (i - a / 2) * (320 if a == 5 else 200) / (a + 1) * 1.0 + UP * (j - 4) * 54
                door = a == 5 and 0 < j < 8 and i in (1, 4)
                if fits(q, 460, 1165):
                    w.part = "wardrobe"
                    w.plate(q - face * 11 * door, face, UP, ((320 if a == 5 else 200) / (a + 1) - 3, 14, 51), HOUSE if door else W.BLUE)


def rug(w):
    """The rug, where he meant to be."""
    p, f, o = down(5)
    c = p - UP * 185
    for m in range(6):
        r = 28 + 44 * m
        n = max(5, int(math.tau * r / 44))
        for i in range(n):
            g = math.tau * i / n
            d = f * math.cos(g) + o * math.sin(g)
            if fits(c + d * r, 440, 1165):
                w.part = "rug"
                w.plate(c + d * r, UP, np.cross(UP, d), (41, 13, math.tau * r / n - 3), (HOUSE, W.BLUE)[m % 2])


def build(w):
    cats(w)
    wardrobe(w)
    rug(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "eye", "ear", "leg", "tail", "front", "back", "way", "rug", "wardrobe")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 0, -1174], [0, 0, 0], 116),
    "over": eye([-160, 420, -1100], [-60, 560, -260], 84),
    "land": eye([260, -420, -1080], [300, -520, -250], 88),
    "above": eye([200, 1080, -380], [0, -60, 0], 106),
}
PARTS = {"nucleus": "Lookingatyou", "membrane": "Orbits", "cytoplasm": ("Snowflake", "layers"), "sky": "Gauze"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
