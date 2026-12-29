"""It was going to be for everybody, and it was not going to cost anything.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "whereputthemeter"
SEED = 2901
NAME = "Where Do We Put the Meter"
DESCRIPTION = "It is a tower, and it has got a great round lid on, and it is out in a potato field. And it goes down under the ground as well, nearly as far as it goes up, so that it could get hold of the world. That is what he said. He was going to get hold of it, and shake it. And then you could have a lamp, anywhere at all, and you would stick it in the ground, and it would come on. There would not be any wires. There would be ships with no coal. He had done it once already, up a mountain, and he had set all the grass on fire with blue, and the horses all ran away because it came up through their shoes. So a very rich man had given him the money. And he had got it nearly done, and he needed some more, and he went and told the rich man all about it. And the rich man said, and if anybody can have it, then where do we put the meter. And he did not send any more money. It stood there for a good many years, and people came to look. And then it was knocked down, to pay his hotel. He was very fond of pigeons."
SUBJECT = "Wardenclyffe Tower, Nikola Tesla, wireless power transmission, Shoreham Long Island, J P Morgan, magnifying transmitter"
ORIGIN = {
    "maker": "a man who was very fond of pigeons, and somebody else's money",
    "today": "he has got hold of it, and he is just going to shake it",
    "needs": "a meter",
}
TOWER, SPARK, FIELD = W.TEAMS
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

C = np.array([0.0, 40.0, 0.0])


def bolt(w, a, d, long, seed, thick=15):
    """One of the ones that got away."""
    p, d = a, W.unit(d)
    for m in range(int(long / 52)):
        e1, e2 = W.tangent_pair(d)
        d2 = W.unit(d + e1 * 0.75 * math.sin(2.1 * m + seed) + e2 * 0.75 * math.cos(3.3 * m + 2 * seed) + W.unit(p) * 0.15)
        q = p + d2 * 52
        if not (fits(q, 560, 1165) and fits(p, 520, 1165)):
            break
        w.part = "bolt"
        w.plate((p + q) / 2, e1, d2, (thick * (1 - 0.05 * m) + 4, thick * 0.8, 49), SPARK if m % 4 != 3 else W.BLUE)
        if m in (2, 5):
            r = q
            d3 = W.unit(d2 + e2 * (1 if m == 2 else -1) * 1.1)
            for k in range(3):
                s = r + d3 * 40
                if fits(s, 560, 1165):
                    w.plate((r + s) / 2, e1, d3, (9, 9, 37), SPARK)
                r, d3 = s, W.unit(d3 + e1 * 0.7 * math.sin(k + seed))
        p, d = q, d2


def build(w):
    for i in range(12):                                                      # it has got a great round lid on
        th = 0.13 + 1.52 * i / 11
        R = 590.0
        r = R * math.sin(th) * 1.12
        y = 30 + R * math.cos(th) * 0.98
        n = max(6, round(math.tau * r / 66))
        for j in range(n):
            g = math.tau * (j + 0.5 * (i % 2)) / n
            o = np.array([math.sin(g), 0, -math.cos(g)])
            q = W.unit(o * math.sin(th) / 1.12 + UP * math.cos(th) / 0.98)
            p = o * r + UP * y
            if fits(p, 480, 1168):
                w.part = "lid"
                w.plate(p, q, np.cross(UP, o), (63, 10, math.tau * r / n * 0.92), TOWER if i in (4, 11) or j % 8 == 0 and i > 4 else W.BLUE)
    for k, r in enumerate((640, 566, 500)):                                  # and it turns under
        n = round(math.tau * r / 62)
        for j in range(n):
            g = math.tau * j / n
            o = np.array([math.sin(g), 0, -math.cos(g)])
            if k < 2 or True:
                p = o * r + UP * (-26 - 30 * k)
                if fits(p, 470, 1168):
                    w.part = "lid"
                    w.plate(p, -UP + o * 0.5 * (1 - k), np.cross(UP, o), (62, 11, math.tau * r / n * 0.92), TOWER if k == 0 else W.BLUE)
    legs = 8                                                                 # it is only made of wood
    def leg(i, y):
        g = math.tau * (i + 0.5) / legs
        t = (y + 90) / -790.0
        return np.array([math.sin(g), 0, -math.cos(g)]) * (440 + 45 * t + 95 * t * t) + UP * y
    ys = [-150, -300, -450, -600, -745, -870]
    for i in range(legs):
        for k in range(len(ys) - 1):
            for a, b, wide, dom in ((leg(i, ys[k]), leg(i, ys[k + 1]), 30, TOWER), (leg(i, ys[k]), leg(i + 1, ys[k]), 21, W.BLUE), (leg(i, ys[k]), leg(i + 1, ys[k + 1]), 13, W.BLUE), (leg(i + 1, ys[k]), leg(i, ys[k + 1]), 13, W.BLUE)):
                L = np.linalg.norm(b - a)
                n = max(2, round(L / 52))
                for m in range(n):
                    p = a + (b - a) * (m + 0.5) / n
                    if fits(p, 445, 1168):
                        w.part = "leg" if wide == 30 else "brace"
                        w.plate(p, [p[0], 0, p[2]], b - a, (wide, wide * 0.68, L / n * 0.9), dom)
    for m in range(11):                                                      # it goes down under the ground as well
        for j in range(9):
            g = math.tau * j / 9 + 0.45 * m
            o = np.array([math.sin(g), 0, -math.cos(g)])
            p = UP * (-560 - 49 * m) + o * 70
            if fits(p, 440, 1165):
                w.part = "root"
                w.plate(p, o, np.cross(UP, o) + UP * 0.35, (17, 17, 47), SPARK if m % 2 else W.BLUE)
    for i in range(16):
        g = math.tau * i / 16
        o = np.array([math.sin(g), 0, -math.cos(g)])
        bolt(w, o * 700 + UP * (60 + 40 * math.sin(3 * i)), o + UP * (0.35 + 0.8 * abs(math.sin(2.3 * i))), 560, 1.7 * i)
    for i in range(7):
        g = math.tau * i / 7
        bolt(w, np.array([math.sin(g) * 220, 625.0, math.cos(g) * 220]), np.array([math.sin(g) * 0.7, 1.0, math.cos(g) * 0.7]), 460, 2.9 * i + 1)
    ground = lambda r: -872.0 - 0.00005 * r * r
    for i in range(430):                                                     # it is in a potato field
        g = i * W.GOLDEN
        r = 760 * math.sqrt((i + 0.5) / 430)
        x, z = r * math.sin(g), -r * math.cos(g)
        ridge = math.sin(x / 26.0)
        p = np.array([x, ground(r) + 11 * ridge, z])
        if r > 120 and fits(p, 480, 1168):
            w.part = "field"
            w.plate(p, UP + X * 0.3 * math.cos(x / 26.0), Z, (30, 14, 60), FIELD if ridge > 0.35 else W.BLUE)
    for i in range(26):                                                      # you stick it in the ground, and it comes on
        g = i * W.GOLDEN + 0.5
        r = 560 + 200 * ((i * 0.7549) % 1)
        x, z = r * math.sin(g), -r * math.cos(g)
        p = np.array([x, ground(r) + 62, z])
        if fits(p + UP * 30, 480, 1165):
            w.part = "lamp"
            w.plate(p - UP * 22, Z, UP, (9, 9, 46), FIELD)
            for q in W.fibonacci(10):
                w.plate(p + UP * 22 + q * 19, q, W.tangent_pair(q)[0], (19, 8, 19), SPARK)
    man(w, np.array([-250.0, -858.0, -590.0]), UP, np.array([0.5, 0, -0.8]), FIELD, 1.35, ((0.3, 1.3), (0.6, 0.6)), part="man")
    man(w, np.array([210.0, -858.0, -610.0]), UP, np.array([-0.4, 0, -0.9]), TOWER, 1.35, ((0.5, -0.1), (0.1, -0.5)), hat=TOWER, part="rich man")
    for x in range(3):                                                       # and that is the bag that he is not going to open
        for y in range(2):
            w.part = "bag"
            w.plate(np.array([316.0 + 0 * x, -835.0 + 33 * y, -640.0 + 33 * x]), X, Z, (30, 36, 31), FIELD)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "man", "rich man", "bag", "lid", "leg", "brace", "root", "bolt", "lamp", "field")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, -40, -1175], [0, -60, 0], 122),
    "men": eye([-60, -640, -1010], [0, -740, -560], 88),
    "above": eye([540, 900, -500], [0, 60, 0], 108),
    "under": eye([-680, -640, -640], [0, -100, 0], 112),
}
PARTS = {"nucleus": "Armillary", "membrane": "Filings", "cytoplasm": ("Spark", "streams"), "sky": "Afterglow"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
