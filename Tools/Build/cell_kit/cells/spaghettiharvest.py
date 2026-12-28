"""It has been a very good year for it, because of the mild winter.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "spaghettiharvest"
SEED = 2940
NAME = "They Dry It in the Sun, Laid Out Nicely"
DESCRIPTION = "It was on the television, on the news, and the man had a very serious voice. There was a family, and they had got some trees, and it was the harvest, and they were picking the spaghetti. It hung down. They put it in baskets and they laid it in the sun to dry. And he said that it always comes out the same length because people have worked at it for years and years. And then everybody rang up. They did not ring up to say it was silly. They wanted to know how you got a tree. They were told to put a bit of spaghetti in a tin of tomato sauce, and hope for the best. It was the first of April."
SUBJECT = "The BBC Panorama spaghetti tree hoax, April Fools Day 1957: a Swiss family harvesting spaghetti from trees"
ORIGIN = {
    "maker": "a family in Switzerland, and a man with a very serious voice",
    "today": "it is the last week of the harvest, and there has not been a frost",
    "needs": "a tin of tomato sauce, and hope",
}
LEAVES, BASKETS, SUPPER = W.TEAMS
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


def fill(w, p, n, al, size, dom, part, near=455.0, far=1155.0):
    if fits(p, near, far):
        w.part = part
        w.plate(p, n, al, size, dom)


def ring(w, c, ax, r, n, size, dom, part, tilt=0.0, skip=None):
    """A ring of plates that look outwards. size is (how thick, how tall)."""
    x, y = W.tangent_pair(ax)
    for i in range(n):
        g = math.tau * (i + 0.5) / n
        if skip is not None and skip(g):
            continue
        o = x * math.cos(g) + y * math.sin(g)
        fill(w, c + o * r, o + ax * tilt, ax - o * tilt, (math.tau * r / n * 0.88, size[0], size[1]), dom[i % len(dom)] if isinstance(dom, tuple) else dom, part)


def strand(w, a, long, k, part, sway=16.0, step=54.0):
    """One bit of spaghetti, hanging down. It has a curl in the end of it."""
    n = int(long / step)
    for i in range(n):
        y = -step * (i + 0.5)
        s = sway * math.sin(0.9 * i + k)
        d = np.array([sway * 0.9 * math.cos(0.9 * i + k) / step, -1.0, 0.0])
        c = math.cos(k * 2.1), math.sin(k * 2.1)
        p = a + UP * y + np.array([s * c[0], 0, s * c[1]])
        fill(w, p, np.array([c[1], 0, -c[0]]), np.array([d[0] * c[0], -1.0, d[0] * c[1]]), (17, 17, step * 0.9), SUPPER, part)


def tree(w, foot, top, reach, k, n=7):
    T.limb(w, [foot, foot * 0.55 + top * 0.45 + X * 24 * math.sin(k), top], 38, BASKETS, 52, lambda t: 1.25 - 0.6 * t)
    for i in range(n):
        g = math.tau * i / n + k
        o = np.array([math.cos(g), 0, math.sin(g)])
        long = reach * (0.75 + 0.25 * math.sin(3.7 * i + k))
        b = [top - UP * 10, top + o * long * 0.45 + UP * 95, top + o * long + UP * 45]
        T.limb(w, b, 15, BASKETS, 48, lambda t: 1.2 - 0.7 * t)
        for j in range(7):
            t = 0.22 + 0.13 * j
            p = b[0] * (1 - t) ** 2 + 2 * b[1] * t * (1 - t) + b[2] * t * t
            strand(w, p - UP * 16, 240 + 130 * math.sin(1.9 * i + j + k) ** 2, i * 3 + j + k, "spaghetti")
        for j in range(16):
            t = 0.2 + 0.85 * j / 15
            e = math.tau * 0.38 * j
            p = top + o * long * t + UP * (100 + 38 * math.sin(e)) + np.cross(o, UP) * 78 * math.cos(e)
            fill(w, p, UP + o * 0.5 * math.cos(e) + X * 0.4 * math.sin(e), o, (48, 11, 64), LEAVES if j % 8 else W.BLUE, "leaf")


def build(w):
    for k in range(40):                                                      # somebody has got hold of the middle one, and has had it all put on them
        g = k * W.GOLDEN
        la = math.asin(1 - 0.95 * (k + 0.5) / 40)
        for i in range(13):
            a = la - 0.115 * i
            h = g + 0.10 * math.sin(0.8 * i + k)
            if a < -0.75:
                break
            o = np.array([math.cos(a) * math.cos(h), math.sin(a), math.cos(a) * math.sin(h)])
            d = np.array([math.sin(a) * math.cos(h), -math.cos(a), math.sin(a) * math.sin(h)])
            fill(w, o * (447 + 13 * (k % 3)), o, d, (19, 15, 47), SUPPER, "wig", 430)
    tree(w, np.array([-690.0, -730, -330]), np.array([-640.0, 180, -300]), 330, 0.4)
    tree(w, np.array([720.0, -700, -270]), np.array([660.0, 260, -260]), 330, 1.3)
    tree(w, np.array([-420.0, -760, 640]), np.array([-400.0, 330, 600]), 350, 2.2)
    tree(w, np.array([470.0, -740, 640]), np.array([430.0, 210, 640]), 340, 3.0)
    for i in range(-15, 16):                                                 # grass, going up at the back, because it is Switzerland
        for j in range(-16, 17):
            x, z = 60.0 * i, 60.0 * j
            y = -790 + 0.00012 * x * x + (0.0002 * z * z if z > 0 else 0) + 14 * math.sin(i * 0.9) * math.cos(j * 0.7)
            fill(w, np.array([x, y, z]), UP + 0.14 * X * math.sin(i) - Z * (0.0004 * z if z > 0 else 0), Z, (55, 15, 55), LEAVES if (i * 5 + j * 3) % 13 else W.BLUE, "grass", 600)
    for k, (x, z) in enumerate(((-300, -760), (40, -800), (370, -720))):       # it has got to dry
        for i in range(-2, 3):
            fill(w, np.array([x + 50.0 * i, -655, z]), UP, X, (120, 13, 47), BASKETS, "rack")
        for i in range(11):
            p = np.array([x - 115 + 23.0 * i, -630, z])
            for s in (-1, 1):
                fill(w, p + Z * 34 * s, UP, Z, (14, 14, 60), SUPPER, "drying")
                fill(w, p + Z * 72 * s - UP * 34, Z * s, UP, (14, 14, 54), SUPPER, "drying")
        for s in (-1, 1):
            for t in (-1, 1):
                fill(w, np.array([x + 104.0 * s, -712, z + 48.0 * t]), X, UP, (15, 15, 100), BASKETS, "rack")
    man(w, np.array([-470.0, -735, -650]), UP, np.array([-0.5, 0, 0.6]), LEAVES, 1.15, ((0.4, 1.0), (0.5, 0.8)), part="lady")
    man(w, np.array([500.0, -730, -640]), UP, np.array([0.6, 0, 0.5]), LEAVES, 1.15, ((0.5, 0.9), (0.3, 1.0)), part="lady")
    for x, z in ((-590, -720), (600, -700), (-130, -880)):
        c = np.array([float(x), -700, float(z)])
        for m in range(3):
            ring(w, c + UP * (30 * m - 20), UP, 54 + 7 * m, 11, (12, 27), BASKETS, "basket")
        for i in range(8):
            g = i * W.GOLDEN
            fill(w, c + UP * (64 + 17 * i) + np.array([math.cos(g), 0, math.sin(g)]) * (22 - 2 * i), UP, np.array([math.cos(3 * g), 0, math.sin(3 * g)]), (13, 13, 50), SUPPER, "basketful")
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "lady", "basketful", "basket", "drying", "rack", "wig", "limb", "spaghetti", "leaf", "grass")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, -60, -1172], [0, -30, 0], 116),
    "picking": eye([-300, -480, -1040], [-600, -300, -420], 92),
    "drying": eye([330, -400, -1060], [0, -680, -700], 88),
    "through": eye([160, -260, 1100], [-60, -60, 400], 104),
}
PARTS = {"nucleus": "Highstriker", "membrane": "Insidethefridge", "cytoplasm": ("Spoon", "even"), "sky": "Foothills"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.7},
    {"species": "Lotus", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.55},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Butterfly", "Time", 4), ("Ladybird", "Mass", 3), ("Swallow", "Time", 3), ("Beetle", "Time", 3))]
HIVES = []
