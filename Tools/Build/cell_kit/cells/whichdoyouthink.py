"""A feather and a hammer, and which one do you think.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "whichdoyouthink"
SEED = 2896
NAME = "He Let Go of Them Both Together"
DESCRIPTION = "Everybody knows that a hammer falls faster than a feather. You can do it now, if you have got a feather. And there was an old man, hundreds of years ago, and he said, no. He said that it is only because the air gets in the way. If you took all the air away, then they would come down just the same. And they all said, well, we can not take the air away, can we. And he had to leave it there. So then some people went to the Moon. And they had a lot to do, and there was a car, and at the very end, when they had packed, one of them said, wait a minute. He had got a hammer in this hand. And he had got a feather in that one. It was off a falcon, and he had brought it all that way in his pocket. And he held them out, and he let go. It was slow. Everything is slow there. And they came down side by side, the hammer and the feather, and they landed at the same time, and there was not any noise. How about that, he said. The old man was right. There was somebody watching it at home on the television, and they said, well, I should hope so, that is how they got there. And then one of the others trod on the feather by mistake. So it is still there, but it is under some dust."
SUBJECT = "Apollo 15 hammer and feather drop, David Scott 1971, Galileo falling bodies, equal acceleration in a vacuum, the Moon"
ORIGIN = {
    "maker": "an old man who said so, and somebody who had got a feather in his pocket",
    "today": "he has let go",
    "needs": "there not to be any air",
}
TOOL, PLUME, MOON = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


def man(w, c, u, f, dom, k=1.0, arms=((0.3, 0.2), (0.3, 0.2)), stride=0.0, hat=None, part="man"):
    """Somebody. c is where the feet are, u is up, f is the way they face; k is how big. An arm is (forward, up)."""
    u = W.unit(u)
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    h = lambda x, y, z=0.0: c + (f * x + u * y + s * z) * k
    w.part = part
    T.limb(w, [h(0, 68), h(2, 102), h(0, 142)], 27 * k, dom, 20 * k)
    for q in W.fibonacci(18):
        w.plate(h(4, 182) + q * 28 * k, q, W.tangent_pair(q)[0], (20 * k, 10 * k, 20 * k), W.BLUE if q @ f > 0.15 else dom)
    for i, e in enumerate((-1, 1)):
        go = stride * e
        T.limb(w, [h(0, 58, 11 * e), h(16 * go + 6 * abs(go), 32, 12 * e), h(34 * go, 5 + 16 * max(0.0, -go), 12 * e)], 12 * k, W.BLUE, 18 * k)
        x, y = arms[i]
        T.limb(w, [h(0, 134, 30 * e), h(26 * x, 134 + 34 * y - 16, 42 * e), h(66 * x, 134 + 66 * y, 44 * e)], 10 * k, dom, 18 * k)
    if hat is not None:
        for m in range(3):
            w.plate(h(-2, 222 + 19 * m), f, u, ((34 - 11 * m) * k, (34 - 11 * m) * k, 17 * k), hat if m != 1 else W.BLUE)


X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])

LOW = -745.0


def hammer(w, c, k, part, full=True):
    for m in range(9):
        p = c + UP * k * (-150 + 30 * m)
        if fits(p, 440, 1168):
            w.part = part
            w.plate(p, Z, UP, (30 * k, 26 * k, 28 * k), W.BLUE if m % 3 else TOOL)
    for x in range(-3, 4):
        for y in (-1, 0, 1):
            p = c + UP * k * (138 + 30 * y) + X * k * 31 * x
            tall = 1 if x < 2 else 0.55
            if fits(p, 440, 1168) and not (x == 3 and y):
                w.part = part
                w.plate(p, Z, X, (28 * k * tall, 66 * k, 29 * k), TOOL)


def feather(w, c, k, part):
    """It was off a falcon."""
    for m in range(15):
        t = m / 14
        p = c + UP * k * (-165 + 330 * t) + X * k * 26 * math.sin(2.2 * t)
        if fits(p, 440, 1168):
            w.part = part
            w.plate(p, Z, UP + X * 0.17 * math.cos(2.2 * t), (11 * k, 13 * k, 22 * k), PLUME)
        if t < 0.20:
            continue
        for e in (-1, 1):
            wide = (78 if e > 0 else 52) * math.sin(math.pi * min(1, 0.16 + 0.84 * (t - 0.2) / 0.8)) ** 0.6
            if m == 6 and e > 0:
                continue                                                     # there is a bit gone
            for j in range(2):
                q = p + X * e * k * (10 + wide * (0.27 + 0.5 * j)) + UP * k * 13 * (j + 0.6)
                if fits(q, 440, 1168):
                    w.part = part
                    w.plate(q, Z + X * 0.12 * e, X * e + UP * 0.5, (20 * k, 9 * k, wide * 0.5 * k), PLUME if (m + j) % 3 else W.BLUE)


def build(w):
    for i, t in enumerate((0.0, 0.33, 0.56, 0.76, 0.93)):                    # they came down side by side
        y = 700 - 1160 * t * t
        k = 1.0
        for e, what in ((-1, hammer), (1, feather)):
            x = 640.0 + 40 * math.sin(math.pi * t)
            z = -330.0 - 60 * math.sin(math.pi * t)
            c = np.array([e * x * (0.93 if i == 0 else 1), y, z])
            if i in (0, 2, 4):
                what(w, c, 1.12, "hammer" if e < 0 else "feather")
            for m in range(5):                                               # it was slow
                g = np.array([e * (x + 120), y + 210 - 26 * m, z])
                if i and fits(g, 440, 1168):
                    w.part = "going"
                    w.plate(g, Z, UP, (12, 10, 21), (TOOL if e < 0 else PLUME) if m % 2 else W.BLUE)
    c = np.array([0.0, 640.0, -90.0])                                        # a hammer in this hand, and a feather in that one
    for i, q in enumerate(W.fibonacci(130)):
        p = c + UP * 190 + q * 138
        w.part = "glass" if q[2] < -0.45 and abs(q[1]) < 0.62 else "helmet"
        if fits(p, 440, 1172):
            w.plate(p, q, W.tangent_pair(q)[0], (43, 17, 43), MOON if w.part == "glass" else W.BLUE)
    for e in (-1, 1):
        a, b, h = c + X * e * 120 + UP * 30, c + X * e * 330 + UP * -10 - Z * 40, c + X * e * 545 + UP * 40 - Z * 210
        for u, v, r in ((a, b, 62), (b, h, 50)):
            L = np.linalg.norm(v - u)
            d = (v - u) / L
            e1, e2 = W.tangent_pair(d)
            for m in range(int(L / 36)):
                for i in range(9):
                    g = math.tau * i / 9
                    o = e1 * math.cos(g) + e2 * math.sin(g)
                    p = u + d * 36 * (m + 0.5) + o * (r + 6 * (m % 2))
                    if fits(p, 440, 1172):
                        w.part = "sleeve"
                        w.plate(p, o, d, (math.tau * r / 9 * 0.9, 15, 32), MOON if m % 4 == 3 else W.BLUE)
        for i in range(4):
            w.part = "glove"
            w.plate(h + X * e * 26 + UP * (30 - 22 * i), Z, X * e, (19, 34, 52), MOON)
    for i in range(16):
        for j in range(3):
            g = math.tau * i / 16
            o = np.array([math.cos(g), 0, math.sin(g) * 0.7])
            p = c + o * (150 + 14 * j) + UP * (30 - 48 * j)
            if fits(p, 470, 1172):
                w.part = "suit"
                w.plate(p, o, UP, (56, 18, 44), MOON if i % 4 == 0 else W.BLUE)
    dents = [(-330.0, -420.0, 150.0), (300.0, -560.0, 110.0), (90.0, 240.0, 210.0), (-560.0, 130.0, 130.0), (560.0, 60.0, 170.0), (-90.0, -760.0, 90.0), (-200.0, 640.0, 160.0)]
    for i in range(900):                                                     # and there is only some dust
        g = i * W.GOLDEN
        r = 960 * math.sqrt((i + 0.5) / 900)
        x, z = r * math.sin(g), -r * math.cos(g)
        y, n, rim = LOW - 0.00016 * r * r, np.array([0.0, 1, 0]), False
        for cx, cz, cr in dents:
            q = math.hypot(x - cx, z - cz) / cr
            if q < 1.35:
                y += 34 * (q * q - 0.8) if q < 1.1 else 14
                n = n + np.array([cx - x, 0, cz - z]) / cr * (0.7 if q < 1.05 else -0.5)
                rim = rim or 0.9 < q < 1.25
        p = np.array([x, y, z])
        if fits(p, 470, 1168):
            w.part = "dust"
            w.plate(p, n, [math.cos(g), 0, math.sin(g)], (50, 15, 45), MOON if rim else W.BLUE)
    c = np.array([-560.0, LOW + 30, 330.0])                                  # it was called after the bird
    for i in range(8):
        g = math.tau * i / 8
        o = np.array([math.cos(g), 0, math.sin(g)])
        for y in range(6):
            p = c + UP * (120 + 38 * y) + o * (108 if y < 3 else 80)
            if fits(p, 440, 1165):
                w.part = "lander"
                w.plate(p, o, UP, ((76 if y < 3 else 56), 18, 35), TOOL if y < 3 and i % 2 else W.BLUE)
        if i % 2 == 0:
            for m in range(5):
                p = c + UP * (128 - 30 * m) + o * (125 + 26 * m)
                if fits(p, 440, 1168):
                    w.part = "lander"
                    w.plate(p, W.tangent_pair(o)[0], o - UP, (17, 17, 36), TOOL)
    c = np.array([430.0, LOW + 40, 420.0])                                   # and there was a car
    for i in range(-2, 3):
        for j in (-1, 0, 1):
            w.part = "car"
            w.plate(c + X * 52 * i + Z * 50 * j + UP * 52, UP, X, (47, 13, 49), PLUME if j == 0 else W.BLUE)
    for x in (-1, 1):
        for z in (-1, 1):
            for i in range(10):
                g = math.tau * i / 10
                o = np.array([math.cos(g), math.sin(g), 0])
                w.part = "wheel"
                w.plate(c + np.array([x * 105.0, 42, z * 100.0]) + o * 43, o, np.cross(Z, o), (31, 9, 26), PLUME if i % 2 else W.BLUE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "hammer", "feather", "glove", "glass", "helmet", "sleeve", "suit", "lander", "car", "wheel", "going", "dust")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 0, -1175], [0, -20, 0], 124),
    "hammer": eye([-300, 300, -1080], [-620, 340, -300], 96),
    "feather": eye([420, -40, -1080], [650, 180, -330], 90),
    "above": eye([-420, 1000, -420], [0, -200, 0], 110),
}
PARTS = {"nucleus": "Weighingscales", "membrane": "Vikinghall", "cytoplasm": ("Carpentry", "even"), "sky": "Owlposts"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
