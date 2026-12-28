"""It is lower at the top.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itislowerupthere"
SEED = 2922
NAME = "He Sent His Brother-in-Law Up"
DESCRIPTION = "There is a glass tube, with quicksilver in it, and it stands up in a dish, and it stops at as high as this. It will not go any higher and it will not fall down. Somebody had to say why. Most people said, it is because nothing does not like to be nothing. But one man thought, it is the air. There is all that air on top of us, right up to the end of it, and it is sitting on the dish. So then he thought, if you went up a mountain then there would not be so much on top of you. And there are no mountains in Paris. But his sister was married to a man who lived beside a very big one. So he wrote him a letter. And the brother-in-law was busy for ten months. And then one Saturday, early on, he did two of them in the garden of some monks, and they were just the same. He left one of them there, with a monk to look at it, all day, in case it did anything. And he went up the mountain with the other one, and some priests, and a lawyer. And they did it at the top. And it was lower by as much as my finger. They were so pleased that they did it five more times, once in a little chapel, and once in the wind, and once in the fog. And they came down and they asked the monk. And he said that it had not moved at all. He had not gone in for his dinner."
SUBJECT = "Blaise Pascal, Florin Perier, Puy de Dome experiment 1648, mercury barometer, Torricelli, atmospheric pressure, Father Chastin"
ORIGIN = {
    "maker": "a man in Paris, where there are no mountains",
    "today": "it is lower, by as much as my finger",
    "needs": "a monk to look at the other one",
}
GRASS, PEOPLE, SILVER = W.TEAMS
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


def wide(y, g):
    """How far out the side of the mountain is, as high up as this."""
    t = (y + 830) / 1410.0
    r = 800 * max(0.0, 1 - t) ** 0.80 + 80
    r = max(r, math.sqrt(max(0.0, 505.0 ** 2 - y * y)) if y < 500 else 0)
    return r * (1 + 0.07 * math.sin(3 * g + 2.4 * t) + 0.05 * math.sin(7 * g - 3 * t))


def tube(w, c, u, high, level, k, dom):
    """The glass, and the dish, and the quicksilver as far up as it goes."""
    a, b = W.tangent_pair(u)
    n = round(high / 34)
    for m in range(n):
        h = high * (m + 0.5) / n
        for i in range(6):
            g = math.tau * i / 6
            o = a * math.cos(g) + b * math.sin(g)
            if h < level or i % 2 == 0:
                p = c + u * h + o * 20 * k
                if fits(p, 440, 1172):
                    w.part = "tube"
                    w.plate(p, o, u, (19 * k, 9, high / n * 0.92), SILVER if h < level else W.BLUE)
    for j, r in enumerate((44, 58, 66)):
        for i in range(12):
            g = math.tau * i / 12
            o = a * math.cos(g) + b * math.sin(g)
            p = c + u * (-16 + 14 * j) * k + o * r * k
            if fits(p, 440, 1172):
                w.part = "dish"
                w.plate(p, o - u * 0.7, np.cross(u, o), (17 * k, 9, math.tau * r * k / 12 * 0.9), dom)
    for i in range(10):
        r = 48 * math.sqrt((i + 0.5) / 10) * k
        g = i * W.GOLDEN
        w.part = "dish"
        w.plate(c + (a * math.cos(g) + b * math.sin(g)) * r + u * 6 * k, u, a, (26 * k, 8, 26 * k), SILVER)


def build(w):
    top = np.array([0.0, 585.0, 0.0])
    tube(w, top + X * 30, UP, 400, 255, 1.35, PEOPLE)                        # and it was lower
    low = np.array([-330.0, -800.0, -640.0])
    tube(w, low, UP, 430, 385, 1.35, PEOPLE)                                 # and this is the one that has not moved at all
    man(w, low + np.array([165.0, -14, -40]), UP, np.array([-1.0, 0, 0.2]), PEOPLE, 1.45, ((0.2, 0.1), (0.2, 0.1)), part="monk")
    for m in range(8):                                                       # there was a mark on the glass for each of them, with a diamond
        for c, h in ((top + X * 30, 255), (low, 385)):
            g = math.tau * m / 8
            w.part = "mark"
            w.plate(c + UP * h + np.array([math.cos(g), 0, math.sin(g)]) * 38, [math.cos(g), 0, math.sin(g)], UP, (24, 9, 12), PEOPLE)
    man(w, top + np.array([-95.0, -8, 0]), UP, np.array([1.0, 0, -0.2]), PEOPLE, 1.35, ((0.8, 0.9), (0.6, 0.2)), hat=GRASS, part="man")
    man(w, top + np.array([165.0, -20, 10]), UP, np.array([-1.0, 0, -0.4]), GRASS, 1.2, ((0.6, 0.5), (0.2, 0.1)), hat=PEOPLE, part="man")
    N = 27
    for k in range(N):
        y = -815 + 1390.0 * k / (N - 1)
        step = 1390.0 / (N - 1)
        r0 = wide(y, 0)
        n = max(10, round(math.tau * r0 / 60))
        for i in range(n):
            g = math.tau * (i + 0.5 * (k % 2)) / n - math.pi
            r = wide(y, g)
            o = np.array([math.sin(g), 0, -math.cos(g)])
            if abs(g) < 0.78 * (1 - abs(y + 60) / 620.0) ** 0.6 if abs(y + 60) < 620 else False:      # there is a bit out, so that you can see
                continue
            p = o * r + UP * y
            if not fits(p, 470, 1165):
                continue
            dr = (wide(y + 20, g) - wide(y - 20, g)) / 40
            n0 = o - UP * dr
            dom = SILVER if y > 440 else GRASS if k % 6 == 1 else W.BLUE
            w.part = "mountain"
            w.plate(p, n0, UP + o * dr, (math.tau * r / n * 0.9, 16 if dom != GRASS else 14, step * 0.80 * math.hypot(1, dr)), dom)
    for m in range(120):                                                     # it goes round and round, and it is a long way
        t = m / 119
        y = -780 + 1330 * t
        g = 0.95 + 9.6 * t
        a = (g + math.pi) % math.tau - math.pi
        o = np.array([math.sin(g), 0, -math.cos(g)])
        p = o * (wide(y, a) + 34) + UP * y
        if abs(y + 60) < 620 and abs(a) < 0.78 * (1 - abs(y + 60) / 620.0) ** 0.6 or not fits(p, 480, 1165):
            continue
        w.part = "path"
        w.plate(p, o * 0.35 + UP, np.cross(UP, o), (40, 14, 64), PEOPLE if m % 3 == 0 else W.BLUE)
        if m in (38, 41, 44, 47, 50, 82, 85):                                # some priests, and a lawyer
            man(w, p + UP * 10, UP, np.cross(o, UP) * -1, GRASS if m % 2 else PEOPLE, 0.72, ((0.4, 0.1), (0.3, -0.2)), stride=0.6, hat=SILVER if m == 44 else None, part="priest")
    for i in range(7):                                                       # the monks have got a garden, with a wall
        for j in range(3):
            c = np.array([-560 + 100.0 * i, -838.0, -700 + 90.0 * j])
            if fits(c, 480, 1165):
                w.part = "garden"
                w.plate(c, UP, X, (82, 12, 92), GRASS if (i + j) % 2 else W.BLUE)
    for i in range(150):                                                     # and fog, once
        q = W.fibonacci(150)[i]
        p = q * np.array([1000.0, 300, 1000]) + UP * 120
        if abs(q[1]) < 0.5 and q[2] > -0.45 and fits(p, 820, 1165):
            w.part = "fog"
            w.plate(p, UP, np.cross(UP, q), (22, 9, 110), W.BLUE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "tube", "dish", "mark", "monk", "man", "priest", "path", "mountain", "garden", "fog")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 40, -1178], [0, -40, 0], 122),
    "monk": eye([-120, -560, -1080], [-280, -640, -640], 86),
    "top": eye([-380, 900, -640], [20, 720, 0], 92),
    "side": eye([1120, 120, -260], [0, -100, 0], 112),
}
PARTS = {"nucleus": "Suds", "membrane": "Mobiles", "cytoplasm": ("Drop", "even"), "sky": "Loweryet"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
