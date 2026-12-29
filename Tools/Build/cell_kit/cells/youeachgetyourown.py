"""It goes in white at the top, and turns round at the back, and comes out in the wrong order.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "youeachgetyourown"
SEED = 2784
NAME = "You Each Get Your Own One"
DESCRIPTION = "It is one drop, on its way down, and the sun is behind you. The light goes in at the top of it and bends. It goes across and hits the back, and it doesn't all get out, so some of it comes back again, and it bends once more when it leaves. The red has bent a bit less than the blue has. So there is only one colour in it that is pointing at you. The drop underneath has got the next one. By the time that you have thought about it they have both fallen past, and there are two more doing it instead. The person next to you is looking at different drops. It is not the same rainbow. It moves when you move, and that is why you never do get to the end."
SUBJECT = "A rainbow made in a raindrop, light refracted going in, reflected at the back and split into colours, a spectrum, dispersion."
ORIGIN = {
    "maker": "the sun, and one drop",
    "today": "it is half way down, and it has gone already",
    "needs": "somebody standing in exactly the right place",
}
BLUES, REDS, GOLD = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
R = 800.0


def skin(w):
    """The drop: a bit flat underneath, because of the air, and you can see right through it."""
    for i, d in enumerate(W.fibonacci(520)):
        p = d * R * np.array([1.05, 0.96 if d[1] > 0 else 0.88, 1.05])
        ring_ = abs((d @ W.unit([0.2, 1.0, 0.1])) * 9 % 1 - 0.5) < 0.30
        if d[2] < -0.35 and not (i % 3 == 0 and d[2] > -0.62):
            continue
        if not ring_:
            continue
        w.part = "skin"
        w.plate(p, d, W.tangent_pair(d)[0], (44, 10, 44), W.BLUE)
    for i in range(150):                                                     # its edge, as you see it from in front
        g = math.tau * i / 150
        p = np.array([math.cos(g) * R * 1.05, math.sin(g) * R * (0.96 if math.sin(g) > 0 else 0.88), -60.0])
        w.part = "edge"
        w.plate(p, p, [-math.sin(g), math.cos(g), 0], (58, 26, 32), W.BLUE)
    c = np.array([-330.0, 520.0, -560.0])                                    # the shine on it
    for i in range(-5, 6):
        for j in range(-1, 2):
            d = W.unit(c + np.array([44.0 * i, 26.0 * i - 7 * i * i * 0.6 + 40 * j, -40 * j]))
            w.part = "shine"
            w.plate(d * 850, d, [1, 0.5, 0], (34, 12, 38), W.BLUE)


def beam(w, a, b, side, wide, dom, part, rows=1, step=50):
    a, b, side = np.asarray(a, float), np.asarray(b, float), W.unit(side)
    n = max(1, round(np.linalg.norm(b - a) / step))
    u = W.unit(b - a)
    face = np.cross(u, side)
    for i in range(n):
        p = a + (b - a) * (i + 0.5) / n
        for j in range(rows):
            q = p + side * wide * ((j + 0.5) / rows - 0.5)
            if fits(q, 455, 1165):
                w.part = part
                w.plate(q, face, u, (wide / rows - 2, 16, np.linalg.norm(b - a) / n - 6), dom)


def light(w):
    """In at the top in one piece, across, off the back, and out at the bottom in the wrong order."""
    COLOURS = (REDS, REDS, GOLD, GOLD, BLUES, BLUES)
    for lane, z in enumerate((-430.0, -200.0, 200.0, 430.0)):
        side = np.array([0.0, 0, 1.0])
        k = math.sqrt(max(0.2, 1 - (z / (R * 1.1)) ** 2))
        hit = np.array([-430.0 * k, 640.0 * k, z])
        beam(w, hit + np.array([-520.0, 105.0, 0]), hit, side, 88, W.BLUE, "white", 2)
        beam(w, hit + np.array([-460.0, 155.0, 0]), hit + np.array([0, 62.0, 0]), side, 40, GOLD, "white")
        for i, dom in enumerate(COLOURS):
            f = (i - 2.5) / 2.5
            back = np.array([760.0 * k, (60.0 - 125 * f) * k, z])
            low = np.array([(-300.0 + 130 * f) * k, (-655.0 - 20 * f) * k, z])
            far = low + W.unit(np.array([-1.0, -0.36 - 0.40 * f, 0])) * 760
            wide = 34
            s = np.array([0, 0, 1.0])
            off = s * (i - 2.5) * 5
            for a, b, part in ((hit, back, "in"), (back, low, "back"), (low, far, "out")):
                a, b = a + off, b + off
                n = max(1, round(np.linalg.norm(b - a) / 52))
                u = W.unit(b - a)
                for m in range(n):
                    p = a + (b - a) * (m + 0.5) / n
                    if fits(p, 455, 1165):
                        w.part = part
                        w.plate(p, np.cross(u, s), u, (54, 13, np.linalg.norm(b - a) / n - 4), dom)


def small(w):
    """The next ones, on their way down behind it."""
    rng = np.random.default_rng(42)
    put = []
    for _ in range(5000):
        d = W.unit(rng.normal(size=3))
        p = d * rng.uniform(960, 1090)
        if (p[0] < -200 and abs(p[2]) < 640) or p[2] < 120 or any(np.linalg.norm(p - q) < 250 for q in put):
            continue
        put.append(p)
        r = rng.uniform(26, 44)
        dom = (REDS, GOLD, BLUES)[0 if p[1] > 330 else 1 if p[1] > -200 else 2]
        for q in W.fibonacci(20):
            w.part = "small"
            w.plate(p + q * r, q, W.tangent_pair(q)[0], (r * 0.68, 11, r * 0.68), dom if q[1] < 0.5 else W.BLUE)
        for k in range(3):
            q = p + UP * (r + 34 + 34 * k)
            if fits(q, 460, 1165):
                w.part = "small"
                w.plate(q, d, UP, (9, 8, 26), W.BLUE)


def build(w):
    light(w)
    small(w)
    skin(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "in", "back", "out", "white", "shine", "small", "edge", "skin")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-60, 60, -1165], [0, 0, 0], 114),
    "out": eye([-1060, -420, -420], [-100, -300, 0], 104),
    "side": eye([760, 260, -860], [0, -40, 0], 110),
    "above": eye([-260, 1080, -360], [0, 0, 0], 106),
}
PARTS = {"nucleus": "Barrelorgan", "membrane": "Drizzle", "cytoplasm": ("Snowflake", "layers"), "sky": "Gauze"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
