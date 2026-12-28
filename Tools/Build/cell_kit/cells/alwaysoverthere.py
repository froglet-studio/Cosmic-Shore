"""There is some water over there under the palm trees, and there was some water over there yesterday.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "alwaysoverthere"
SEED = 2772
NAME = "It Is Always Just Over There"
DESCRIPTION = "It is a lake. You can see the trees in it, upside down. He has walked towards it since breakfast, and the camel has not said anything, but the camel knows. The sand is so hot that the air on top of it is thin, and light would rather go through that, so it comes down from the sky and bends, and it goes up again into your eye. Your eye thinks that light goes straight. So it puts a bit of sky on the ground, and what would a bit of sky be doing on the ground? It must be water. The trees are real. They are just not standing in anything. It is always the same way off, however far you go."
SUBJECT = "A mirage, light bent upwards by hot thin air over desert sand, palm trees with upside-down images, a lake that is not there."
ORIGIN = {
    "maker": "a very hot afternoon",
    "today": "it is still the same way off",
    "needs": "a drink, and somebody to believe the camel",
}
SKY, TREE, SAND = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
G = -170.0                                                                    # where the ground is


def sand(w):
    """The sand, in ripples, all the way to where it turns into something else."""
    for m in range(16):
        r = 440 + 44 * m
        n = int(math.tau * r / 64)
        for i in range(n):
            f = math.tau * (i + 0.5 * (m % 2)) / n
            x, z = math.cos(f) * r, math.sin(f) * r
            lake = 690 + 60 * math.sin(3 * f) + 26 * math.sin(7 * f)
            far = x > -90 + 0.25 * z
            if far and (r > lake - 200 or z < 0):
                continue
            y = G + 15 * math.sin(r / 23 + 2.0 * math.sin(2 * f)) + (0 if far else 26 * math.sin(2.3 * f) ** 2 * (r - 440) / 600)
            p = np.array([x, y, z])
            if fits(p, 455, 1160):
                w.part = "sand"
                o = np.array([math.cos(f), 0, math.sin(f)])
                w.plate(p, W.unit(UP + 0.36 * math.cos(r / 23 + 2.0 * math.sin(2 * f)) * o), np.cross(UP, o), (43, 13, math.tau * r / n - 4), SAND if (m + (i // 5) % 2) % 3 else W.BLUE)


def lake(w):
    """The lake. It is only a bit of sky, in dashes, and you can see through it."""
    rng = np.random.default_rng(3)
    for m in range(15):
        z0 = 450 + 48 * m
        n = int(math.tau * z0 / 118)
        for i in range(n):
            f = math.tau * (i + rng.random() * 0.7) / n
            x, z = math.cos(f) * z0, math.sin(f) * z0
            if not x > -70 + 0.25 * z:
                continue
            p = np.array([x, G, z])
            if fits(p, 460, 1165):
                o = np.array([math.cos(f), 0, math.sin(f)])
                w.part = "lake"
                w.plate(p, UP, np.cross(UP, o), (13, 9, rng.uniform(46, 104)), SKY if rng.random() < 0.6 else W.BLUE)


def palm(w, x, z, high, lean, up, turn):
    """A palm, or the other one, that is hanging under it."""
    foot = np.array([x, G + 14 * up, z])
    s = np.array([math.cos(turn), 0, math.sin(turn)])
    wob = (lambda t: 0.0) if up > 0 else (lambda t: 17 * math.sin(21 * t))   # the one in the water shakes
    last, n = foot, int(high / 27)
    for k in range(1, n + 1):
        t = k / n
        p = foot + UP * up * high * t + s * (lean * t ** 1.8 + wob(t))
        if fits(p, 440, 1160):
            r = 25 - 8 * t
            for e in range(5):
                g = math.tau * e / 5 + 0.6 * k
                o = np.array([math.cos(g), 0.28 * up, math.sin(g)])
                w.part = "palm" if up > 0 else "other palm"
                w.plate((p + last) / 2 + o * r, W.unit(o), p - last, (r * 1.1, 11, 25), (TREE if up > 0 else W.BLUE) if k % 3 else W.BLUE if up > 0 else SKY)
        last = p
    for i in range(11):
        g = math.tau * i / 11 + turn
        o = np.array([math.cos(g), 0, math.sin(g)])
        q, u = last, W.unit(o + 0.75 * UP * up)
        for k in range(9):
            t = k / 8
            v = W.unit(o + UP * up * (0.85 - 1.9 * t))
            p = q + v * 29 + s * (wob(t) * 0.3)
            if fits(p, 440, 1165):
                side = np.cross(v, o if abs(v @ o) < 0.95 else UP)
                side = W.unit(np.cross(UP, o))
                for e in (-1, 1):
                    w.part = "frond" if up > 0 else "other frond"
                    w.plate(p + side * e * (17 + 15 * math.sin(math.pi * (0.15 + 0.8 * t))) - UP * up * 9, W.unit(np.cross(v, side) + 0.35 * side * e), W.unit(side * e + 0.7 * v), (22, 9, 24 + 40 * math.sin(math.pi * (0.12 + 0.82 * t))), TREE if up > 0 else SKY if i % 2 else W.BLUE)
            q = p
    for i in range(5):
        g = math.tau * i / 5
        for d in W.fibonacci(8):
            c = last + np.array([math.cos(g), 0, math.sin(g)]) * 30 - UP * up * 26
            if fits(c, 450, 1150):
                w.part = "nut"
                w.plate(c + d * 14, d, W.tangent_pair(d)[0], (13, 9, 13), SAND if up > 0 else W.BLUE)


def rays(w):
    """How the sky gets on to the ground: down, and round, and up again into his eye."""
    for i, f in enumerate(np.linspace(-0.55, 0.55, 5)):
        a = np.array([560 + 340 * f, 860.0, -300 + 100 * f])
        b = np.array([-400 + 20 * f, G + 235 + 14 * (i - 2), -400.0])
        lo = np.array([260.0 + 90 * f, G - 260 + 40 * f, -560.0 + 26 * i])
        last = None
        for k in range(54):
            t = k / 53
            p = a * (1 - t) ** 2 + 2 * t * (1 - t) * (lo * 1.32) + b * t * t
            if last is not None and fits(p, 460, 1150) and k % 5 != 4:
                w.part = "ray"
                w.plate((p + last) / 2, W.unit(p), p - last, (17, 11, np.linalg.norm(p - last)), SKY)
            last = p


def camel(w):
    """The camel, who knows, and him in front of it with an empty bottle."""
    c = np.array([-800.0, G, -290.0])
    f = W.unit([-0.30, 0, 1.0])
    f = W.unit([0.95, 0, -0.30])
    s = np.cross(UP, f)
    h = lambda x, y, z=0.0: c + f * x + UP * y + s * z
    for q in W.fibonacci(72):
        o = f * q[0] * 128 + UP * q[1] * 62 + s * q[2] * 58
        hump = 66 * math.exp(-((q[0] * 128 - 8) / 46) ** 2) * max(0.0, q[1])
        w.part = "camel"
        w.plate(h(0, 216) + o + UP * hump, W.unit(f * q[0] / 128 + UP * q[1] / 62 + s * q[2] / 58), W.tangent_pair(q)[0] @ np.array([f, UP, s]), (32, 12, 32), W.BLUE if hump > 26 else SAND)
    for x in (-84, 84):
        for e in (-1, 1):
            w.part = "camel"
            T.limb(w, [h(x, 176, 34 * e), h(x + 13 * e, 96, 36 * e), h(x + 2 * e, 16, 36 * e)], 15, SAND, 26)
    T.limb(w, [h(112, 226), h(176, 206), h(214, 262), h(216, 330)], 23, SAND, 26)
    T.limb(w, [h(206, 340), h(250, 336), h(286, 322)], 24, SAND, 22)
    w.part = "eye"
    for e in (-1, 1):
        w.plate(h(236, 352, 25 * e), s * e, f, (13, 9, 17), TREE)
        w.plate(h(200, 372, 17 * e), s * e, UP, (12, 9, 26), W.BLUE)
    w.part = "man"
    m = lambda x, y, z=0.0: h(350 + x, y, z)
    T.limb(w, [m(0, 40), m(0, 112), m(-4, 186)], 37, W.BLUE, 24)
    for e in (-1, 1):
        T.limb(w, [m(0, 162, 26 * e), m(28, 122, 46 * e), m(62, 134 + 30 * e, 36 * e)], 12, TREE, 22)
        w.plate(m(12, 8, 17 * e), UP, f, (17, 12, 40), TREE)
    T.ball(w, m(4, 226), 32, UP, lambda o: TREE if o[1] > 0.1 or o @ f < 0.0 else W.BLUE, 17, 10)


def build(w):
    camel(w)
    for x, z, h, lean, turn in ((760, -60, 500, 90, 0.3), (610, -330, 400, -70, 0.9), (560, 470, 560, 110, -0.4)):
        palm(w, x, z, h, lean, 1, turn)
        palm(w, x, z, h, lean, -1, turn)
    rays(w)
    lake(w)
    sand(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "eye", "man", "camel", "nut", "other frond", "frond", "palm", "other palm", "ray", "lake", "sand")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-60, 90, -1160], [0, -80, 0], 112),
    "palms": eye([260, -60, -1130], [660, -160, -60], 96),
    "camel": eye([-560, 120, -1040], [-640, 0, -300], 84),
    "above": eye([-300, 1000, -480], [0, -120, 120], 108),
}
PARTS = {"nucleus": "Allofyouacross", "membrane": "Whereistherestofme", "cytoplasm": ("Desertisland", "fountain"), "sky": "Cameltrain"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
