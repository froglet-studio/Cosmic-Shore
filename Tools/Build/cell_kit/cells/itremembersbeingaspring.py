"""You can bend it how you like, and it will only wait.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itremembersbeingaspring"
SEED = 2827
NAME = "It Remembers What It Was"
DESCRIPTION = "It is a bit of wire. You can bend it. You can tie it round your finger, and sit on it, and do it up in a knot, and it will stay just as you left it, and look as if it did not mind. Now drop it in your tea. It jumps. It was a spring, and it is a spring. It has not forgotten for a minute. When they made it they held it like that in a fire, and told it, this is what you are, and all the little rows inside it stood up square. When it is cold they lean over, this way and that way, and you can push them about. But they have all still got hold of the same hands. So when it gets warm they stand up, and there is only one way for everybody to stand. It was found out in a meeting. Somebody had folded a strip up like a fan, and it was going round the table, and a man who smoked a pipe got out his lighter to see. They put it in spectacles. You can sit on those as well."
SUBJECT = "Nitinol, shape memory alloy, nickel titanium wire that returns to its shape when heated, austenite and martensite, William Buehler, David Muzzey pipe lighter, superelastic spectacle frames"
ORIGIN = {
    "maker": "a bit of wire that was held over a fire and told what it was",
    "today": "one end of it has got into the tea",
    "needs": "only to be warm",
}
WIRE, HOT, MEN = W.TEAMS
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
TILT = W.unit(np.array([0.12, 0.62, -0.78]))
A = W.unit(np.cross(TILT, X))
B = np.cross(TILT, A)
TURNS = 13
SPLIT = 0.50                                    # as far as the tea has got


def out(g):
    return A * math.cos(g) + B * math.sin(g)


def path():
    """One wire, all the way round. From here it is a spring, and from there it is what somebody did to it."""
    rng = np.random.default_rng(1961)
    p = []
    n = 640
    for i in range(n):
        t = i / (n - 1)
        g = -2.05 + (math.tau - 0.34) * t
        if t < SPLIT:
            a = math.tau * TURNS * t / SPLIT
            p.append(out(g) * (800 + 118 * math.cos(a)) + TILT * 118 * math.sin(a))
        else:
            p.append(None)
    k = [np.array([800.0, 0, 0])]                                            # knots, bends and a loop
    m = 15
    pts = []
    for j in range(m + 1):
        t = SPLIT + (1 - SPLIT) * j / m
        g = -2.05 + (math.tau - 0.34) * t + (rng.uniform(-0.13, 0.13) if 0 < j < m else 0)
        pts.append(out(g) * (800 + (rng.choice([-1, 1]) * rng.uniform(60, 165) if j else 118)) + TILT * (rng.uniform(-150, 150) if j else 0))
    first = [i for i, q in enumerate(p) if q is None]
    for i in first:
        u = (i - first[0]) / (len(first) - 1) * m
        j = min(int(u), m - 1)
        f = u - j
        q0, q1, q2, q3 = pts[max(j - 1, 0)], pts[j], pts[j + 1], pts[min(j + 2, m)]
        p[i] = 0.5 * (2 * q1 + (q2 - q0) * f + (2 * q0 - 5 * q1 + 4 * q2 - q3) * f * f + (3 * q1 - q0 - 3 * q2 + q3) * f ** 3)
    return p, len(p) - len(first)


def lattice(w, c, lean, dom):
    """The little rows inside it. Warm, they stand up; cold, they lean this way and that."""
    s = np.cross(UP, W.unit(np.array([-c[0], 0, -900.0 - c[2]])))
    f = np.cross(s, UP)
    for y in range(4):
        for x in range(5):
            side = (-1 if y % 2 else 1) * lean
            a = c + s * 62 * (x - 2 + 0.22 * (1 if side > 0 else -1 if side < 0 else 0)) + UP * 62 * (y - 1.5)
            for q in W.fibonacci(8):
                w.part = "row"
                w.plate(a + q * 13, q, W.tangent_pair(q)[0], (13, 8, 13), dom)
            if y < 3:
                b = c + s * 62 * (x - 2 - 0.22 * (1 if side > 0 else -1 if side < 0 else 0)) + UP * 62 * (y - 0.5)
                w.part = "row"
                w.plate((a + b) / 2, f, b - a, (8, 9, 30), W.BLUE)
            if x < 4:
                w.part = "row"
                w.plate(a + s * 31, f, s, (8, 9, 28), W.BLUE)


def build(w):
    p, cut = path()
    walk = np.concatenate([[0], np.cumsum([np.linalg.norm(b - a) for a, b in zip(p, p[1:])])])
    n = int(walk[-1] / 27)
    for k in range(n):
        d = (k + 0.5) * walk[-1] / n
        i = min(int(np.searchsorted(walk, d)) - 1, len(p) - 2)
        c = p[i] + (p[i + 1] - p[i]) * (d - walk[i]) / (walk[i + 1] - walk[i])
        t = W.unit(p[min(i + 2, len(p) - 1)] - p[max(i - 1, 0)])
        a = W.tangent_pair(t)[0]
        b = np.cross(t, a)
        if not fits(c, 480, 1140):
            continue
        for m in range(5):
            g = math.tau * (m + 0.5 * (k % 2)) / 5
            o = a * math.cos(g) + b * math.sin(g)
            w.part = "wire"
            w.plate(c + o * 18, o, t, (20, 10, 25), HOT if i < cut else WIRE)
    c = np.array([-470.0, -770.0, -330.0])                                   # the tea
    for y, r in ((-70, 120), (-34, 150), (2, 172), (38, 186), (74, 194)):
        for k in range(int(r / 6)):
            g = math.tau * (k + 0.5 * (y // 36 % 2)) / int(r / 6)
            o = np.array([math.cos(g), 0, math.sin(g)])
            if fits(c + UP * y + o * r, 455, 1168):
                w.part = "cup"
                w.plate(c + UP * y + o * r, W.unit(o - UP * 0.45), UP + o * 0.45, (math.tau * r / int(r / 6) * 0.92, 12, 34), MEN if y != 38 else W.BLUE)
    for k in range(70):
        g = k * W.GOLDEN
        q = c + UP * 52 + np.array([math.cos(g), 0, math.sin(g)]) * 165 * math.sqrt((k + 0.5) / 70)
        if fits(q, 455, 1168):
            w.part = "tea"
            w.plate(q, UP, [math.cos(g), 0, math.sin(g)], (28, 9, 28), HOT)
    lattice(w, np.array([-640.0, 560.0, -420.0]), 0, HOT)
    lattice(w, np.array([640.0, 560.0, -420.0]), 1, WIRE)
    c = np.array([330.0, -900.0, -430.0])                                    # the man with a pipe, who only wanted to see
    f = W.unit(np.array([-0.25, 0, -1.0]))
    s = np.cross(UP, f)
    man(w, c, UP, f, MEN, 1.5, ((0.9, 0.5), (0.5, -0.2)), part="man")
    m = c + (UP * 172 + f * 40) * 1.5
    for i in range(4):
        w.part = "pipe"
        w.plate(m + f * (14 + 24 * i) - UP * 4 * i, s, f, (12, 12, 22), W.BLUE)
    for k in range(7):
        g = math.tau * k / 7
        o = f * math.cos(g) + s * math.sin(g)
        w.part = "pipe"
        w.plate(m + f * 112 + UP * 4 + o * 17, o, UP, (14, 9, 36), MEN)
    for i in range(16):                                                      # smoke
        q = m + f * 112 + UP * (46 + 24 * i) + s * 27 * math.sin(i * 0.8) * (0.3 + i / 12)
        if fits(q, 460, 1150):
            w.part = "smoke"
            w.plate(q, f, UP + s * 0.6 * math.cos(i * 0.8), (15 + i, 9, 22), W.BLUE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "man", "pipe", "cup", "wire", "row", "tea", "smoke")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 60, -1174], [0, -20, 0], 118),
    "spring": eye([-420, 80, -1080], [-560, -160, -240], 92),
    "bent": eye([430, 120, -1070], [600, 40, -200], 92),
    "above": eye([60, 940, -690], [0, 0, 0], 112),
}
PARTS = {"nucleus": "Shehasawarmheart", "membrane": "Filings", "cytoplasm": ("Star", "even"), "sky": "Coal"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
