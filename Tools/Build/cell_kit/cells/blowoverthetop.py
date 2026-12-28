"""If you blow over it then up it comes, and you would think it would go down.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "blowoverthetop"
SEED = 2889
NAME = "You Would Think It Would Go Down"
DESCRIPTION = "Here is a bit of paper. Hold it by the end, under your mouth, so that it hangs over. Now blow along the top of it. And up it comes. You did not blow underneath. You can do it with a table tennis ball, and a hair dryer, and it sits up there in the wind and it will not fall off, even if you lean it over. It wobbles, and it goes back. You can put a spoon by the tap, with its back to it, and it will jump in. It is what keeps the roof on, and it is what takes the roof off. When there is a lot of wind going by then it is busy, it has not got time to lean on you as well. That is more or less it. So all of the other wind, that was not doing anything, leans in. There was a whole family of them that did this sort of thing, and they were all as clever as one another and could not bear it. The father and the son went in for the same prize, and they both won, and the father threw him out of the house. And then he copied out his son's book, and he put an older date on it. Paper goes up when you blow on it. But some families do not."
SUBJECT = "Bernoulli's principle, Daniel Bernoulli Hydrodynamica 1738, ping pong ball levitating in an air jet, Coanda effect, Johann Bernoulli rivalry, spoon in tap water, lift"
ORIGIN = {
    "maker": "a hair dryer, and a ball that will not come down",
    "today": "somebody has leaned it over, and it still will not",
    "needs": "wind that is too busy to lean on you",
}
WIND, DRYER, HOUSE = W.TEAMS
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

JET = W.unit(np.array([0.16, 1.0, 0.0]))         # the way that it blows. It is not quite straight up
E1 = W.unit(np.cross(JET, Z))
E2 = np.cross(E1, JET)


def build(w):
    lines = 0
    for k, (r0, n) in enumerate(((36.0, 10), (74.0, 18), (112.0, 26))):      # the wind goes up, and it goes round the ball, and it holds on to it
        for i in range(n):
            g = math.tau * (i + 0.5 * (k % 2)) / n
            o = E1 * math.cos(g) + E2 * math.sin(g)
            # flow past a sphere: r^2 (1 - (a/R)^3) stays the same along a line
            a = 455.0
            psi = (r0 * (2.7 + 0.35 * k)) ** 2
            last = None
            for m in range(66):
                h = -760 + 28.5 * m
                r = r0 * 1.5 + 60
                for _ in range(26):
                    R = math.hypot(r, h)
                    want = math.sqrt(psi / max(0.03, 1 - min(0.97, (a / max(R, a * 1.01)) ** 3)))
                    r = 0.5 * r + 0.5 * want
                squeeze = 1.0 if h > -500 else 0.35 + 0.65 * max(0.0, (h + 760) / 260) ** 0.7
                top = 1.0 if h < 520 else max(0.42, 1 - (h - 520) / 700)
                p = JET * h + o * r * squeeze * top + E1 * (0.0 if h < 300 else (h - 300) * 0.05)
                if last is not None:
                    d = p - last
                    L = np.linalg.norm(d)
                    if fits((p + last) / 2, 440, 1165) and L < 90 and (m + i) % 5 and L > 6:
                        w.part = "wind"
                        w.plate((p + last) / 2, o, d, (17 - 3 * k, 9, L * 0.9), WIND if (i + k) % 3 == 0 else W.BLUE)
                last = p
    c = JET * -905 + np.array([10.0, 60, 0])                                 # the dryer
    f = W.unit(np.array([-0.96, 0.10, -0.42]))
    for m in range(5):
        r = 118 + 11 * abs(m - 2) + 12 * (m == 4)
        for i in range(20):
            g = math.tau * i / 20
            o = E1 * math.cos(g) + E2 * math.sin(g)
            p = c + JET * (40 * m - 60) + o * r
            if fits(p, 440, 1174):
                w.part = "dryer"
                w.plate(p, o, JET, (math.tau * r / 20 * 0.92, 17, 37), DRYER if m in (0, 4) or i % 5 == 0 else W.BLUE)
    for m in range(8):
        for i in range(10):
            g = math.tau * i / 10
            a, b = W.tangent_pair(f)
            o = a * math.cos(g) + b * math.sin(g)
            p = c - JET * 10 + f * (150 + 40 * m) + o * (44 - 2 * abs(m - 3))
            if fits(p, 440, 1172):
                w.part = "handle"
                w.plate(p, o, f, (26, 14, 37), DRYER if m % 3 else W.BLUE)
    h = np.array([700.0, -520.0, -330.0])                                    # it is what keeps the roof on, and it is what takes the roof off
    yaw = W.unit(np.array([0.92, 0, 0.38]))
    side = np.cross(UP, yaw)
    for m in range(5):
        for j in range(-3, 4):
            for e in (-1, 1):
                w.part = "wall"
                if not (m in (1, 2) and abs(j) == 1 and e < 0):
                    w.plate(h + UP * (38 * m - 90) + yaw * 44 * j + side * 128 * e, side * e, yaw, (35, 17, 41), HOUSE if m == 4 or abs(j) == 3 else W.BLUE)
                if abs(j) < 3:
                    w.plate(h + UP * (38 * m - 90) + side * 44 * j + yaw * 156 * e, yaw * e, side, (35, 17, 41), HOUSE if m == 4 else W.BLUE)
    tip = W.unit(UP + yaw * 0.55 - side * 0.2)
    along = W.unit(yaw - tip * (yaw @ tip))
    over = np.cross(tip, along)
    rc = h + UP * 330 + yaw * 30
    for e in (-1, 1):
        for m in range(5):
            for j in range(-4, 5):
                p = rc + over * e * (18 + 37 * m) + tip * (96 - 29 * m) + along * 42 * j
                if fits(p, 440, 1168):
                    w.part = "roof"
                    w.plate(p, tip + over * e * 0.8, along, (43, 13, 39), HOUSE if (m + j) % 2 else W.BLUE)
    for x in range(-2, 3):                                                   # here is a bit of paper. Blow along the top of it
        for m in range(17):
            t = m / 16
            p = np.array([-930.0 + 330 * t + 0.0, 150 + 170 * math.sin(2.1 * t) + 24 * math.sin(9 * t), -480 + 40.0 * x])
            q = np.array([-930.0 + 330 * (t + 0.01), 150 + 170 * math.sin(2.1 * (t + 0.01)) + 24 * math.sin(9 * (t + 0.01)), -480 + 40.0 * x])
            if fits(p, 440, 1165):
                w.part = "paper"
                w.plate(p, np.cross(q - p, Z), q - p, (37, 9, 25), DRYER if abs(x) == 2 or m == 16 else W.BLUE)
    for k in range(4):
        for m in range(13):
            t = m / 12
            p = np.array([-990.0 + 440 * t, 215 + 26 * k + 175 * math.sin(2.1 * t), -540 + 40.0 * k])
            if fits(p, 440, 1165) and m % 4:
                w.part = "puff"
                w.plate(p, UP, [1.0, 0.7 * math.cos(2.1 * t), 0], (11, 9, 31), WIND)
    low = -860.0                                                             # the father threw him out of the house
    man(w, np.array([-560.0, low + 40, -470.0]), UP, np.array([-0.9, 0, -0.45]), DRYER, 1.6, ((0.9, 0.5), (0.9, 0.4)), stride=0.7, hat=DRYER, part="man")
    man(w, np.array([-700.0, -540.0, -470.0]), W.unit(np.array([-0.5, 0.86, 0.1])), np.array([-0.86, -0.5, -0.1]), WIND, 1.35, ((0.9, 0.9), (0.9, 0.7)), stride=1.0, part="son")
    for m in range(3):                                                       # and his book after him
        for e in (-1, 1):
            w.part = "book"
            w.plate(np.array([-690.0 - 10 * e, low + 760 + 9 * m, -600.0]) + X * 36 * e, UP + X * e * (0.6 - 0.15 * m), Z, (66, 9, 84), DRYER if m == 0 else W.BLUE)
    for i in range(300):
        g = i * W.GOLDEN
        r = 830 * math.sqrt((i + 0.5) / 300)
        p = np.array([r * math.sin(g), low - 0 + 8 * math.sin(i), -r * math.cos(g)])
        if r > 190 and fits(p, 480, 1165):
            w.part = "floor"
            w.plate(p, UP, [math.cos(g), 0, math.sin(g)], (58, 11, 46), HOUSE if i % 9 == 0 else W.BLUE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "son", "man", "book", "roof", "wall", "paper", "dryer", "handle", "wind", "puff", "floor")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 40, -1175], [0, -60, 0], 122),
    "roof": eye([420, -60, -1090], [640, -330, -300], 88),
    "under": eye([-420, -760, -760], [0, -240, 0], 100),
    "above": eye([360, 1050, -380], [0, 0, 0], 108),
}
PARTS = {"nucleus": "Allofyouacross", "membrane": "Blowintothisend", "cytoplasm": ("Birdsong", "streams"), "sky": "Itwilltakethetuba"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
