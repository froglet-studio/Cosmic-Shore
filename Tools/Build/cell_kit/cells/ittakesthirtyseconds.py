"""It has got a lot of buttons and it sounds like somebody being told off.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "ittakesthirtyseconds"
SEED = 3033
NAME = "He Knocks It on the Side So That It Knows"
DESCRIPTION = "It is a coffee, and it is only that big. And it takes a whole machine as big as a cow. It is all silver, and it has got an eagle on the top. And he puts some brown dust in a little pan with a handle, and he leans on it, with a sort of a stamp, with his whole weight. It has got to be flat. If there is even a tiny crack then the water finds it. Water is lazy, he says, and it goes the easy way, and then you have washed your dust and you have not got a coffee. And he twists it on. And nothing happens. And you wait. And then it comes, and it is like a mouse's tail, two of them, and they are gold. And it is pushing on it as hard as if you were ninety metres down in the sea. And he counts. And at twenty-eight he stops it. And there is a froth on it like a tiger. That is only the bubbles, coming out of hiding. And then he does the milk, and it screams. It really does, and then it goes quiet, all at once, when it is happy. And a man in a coat drinks it, standing up. He was in here for one minute. He says that he will have the same again tomorrow."
SUBJECT = "an espresso machine, portafilter and puck at nine bars, crema, tamper, channelling, steam wand"
ORIGIN = {
    "maker": "a machine as big as a cow, with an eagle on the top",
    "today": "he is counting, and he has got to nineteen",
    "needs": "a man in a coat with one minute",
}
CUP, COFFEE, SILVER = W.TEAMS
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


def tube(w, pts, radii, dom, part, n=12, step=46.0, bands=None):
    """A thick thing with a bend in it. bands says what colour it is, by how far along."""
    P = [np.array(p, float) for p in pts]
    q = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        for t in np.linspace(0, 1, 12, endpoint=False):
            q.append((0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3), i + t))
    q.append((P[-1], len(P) - 1.0))
    L = [0.0]
    for (a, _), (b, _) in zip(q, q[1:]):
        L.append(L[-1] + np.linalg.norm(b - a))
    m = max(1, round(L[-1] / step))
    for k in range(m):
        s = L[-1] * (k + 0.5) / m
        i = min(len(q) - 2, int(np.searchsorted(L, s)) - 1)
        i = max(0, i)
        f = (s - L[i]) / max(1e-6, L[i + 1] - L[i])
        p = q[i][0] * (1 - f) + q[i + 1][0] * f
        u = q[i][1] * (1 - f) + q[i + 1][1] * f
        ax = W.unit(q[i + 1][0] - q[i][0])
        r = float(np.interp(u, range(len(radii)), radii))
        x = W.unit(np.cross(ax, np.array([0.35, 0.1, -0.93])))
        y = np.cross(ax, x)
        for e in range(n):
            g = math.tau * (e + 0.5 * (k % 2)) / n
            o = x * math.cos(g) + y * math.sin(g)
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, 16, L[-1] / m * 0.88), dom if bands is None else bands(u, g), part, 448.0, 1150.0)


def build(w):
    P = lambda a, b, c: np.array([a, b, c], float)
    prof = [(-640, 330), (-600, 420), (-480, 540), (-300, 640), (-100, 706), (60, 740)]
    rad = lambda y: float(np.interp(y, [a for a, _ in prof], [b for _, b in prof]))
    for j in range(13):                                                      # it is only that big
        y = -625 + 53 * j
        r = rad(y)
        sl = (rad(y + 8) - rad(y - 8)) / 16
        n = round(math.tau * r / 54)
        for i in range(n):
            g = math.tau * (i + 0.5 * (j % 2)) / n
            o = P(math.cos(g), 0, math.sin(g))
            if o[2] < -0.42 and j > 3 and abs(o[0]) < 0.80 - 0.05 * (12 - j):         # with a piece out, so that you can look in
                continue
            fill(w, o * r + UP * y, o - UP * sl, UP + o * sl, (math.tau * r / n * 0.92, 15, 51 * math.hypot(1, sl) * 0.93), W.BLUE if j in (12, 9) else CUP, "cup", 424, 1172)
    for i in range(17):                                                      # that is the handle
        g = -1.35 + 2.7 * i / 16
        q = P(700 + 210 * math.cos(g), -200 + 180 * math.sin(g), 120)
        for e in (-1, 0, 1):
            fill(w, q + Z * 42 * e, P(math.cos(g), math.sin(g), 0), P(-math.sin(g), math.cos(g), 0), (38, 34, 33), W.BLUE if e == 0 else CUP, "cup", 424, 1172)
    for k in range(9):                                                       # and a saucer
        r = 360 + 62 * k
        n = round(math.tau * r / 60)
        for i in range(n):
            g = math.tau * i / n
            o = P(math.cos(g), 0, math.sin(g))
            fill(w, o * r + UP * (-712 + 4.6 * max(0, k - 2) ** 1.6), UP - o * 0.05 * k, o, (math.tau * r / n * 0.92, 13, 57), W.BLUE if k in (3, 8) else CUP, "saucer", 424, 1172)
    for k in range(6):                                                       # there is a froth on it like a tiger
        r = 446 + 46 * k
        n = round(math.tau * r / 44)
        for i in range(n):
            g = math.tau * (i + 0.5 * (k % 2)) / n
            o = P(math.cos(g), 0, math.sin(g))
            tiger = math.sin(7 * g + 0.030 * r + 1.3 * math.sin(3 * g)) > 0.45
            fill(w, o * r + UP * (4 + 5 * math.sin(5 * g)), UP, o, (math.tau * r / n * 0.92, 26, 42), SILVER if tiger else COFFEE, "froth", 424, 1172)
    for y in (-110, -230, -350):                                             # and it is dark underneath
        r0 = rad(y) - 50
        for k in range(3):
            r = r0 - 48 * k
            n = round(math.tau * r / 50)
            for i in range(n):
                g = math.tau * i / n
                o = P(math.cos(g), 0, math.sin(g))
                if r * r + y * y < 455 ** 2 or o[2] < -0.42 and (i + k) % 3:
                    continue
                fill(w, o * r + UP * y, UP, o, (math.tau * r / n * 0.8, 15, 42), COFFEE, "coffee", 424, 1172)
    H = 640.0                                                                # he twists it on
    for m in range(4):
        ring(w, P(0, H + 40 * m, 0), UP, 262, 34, (18, 37), W.BLUE if m == 3 else SILVER, "the little pan")
    for r in (40, 100, 160, 220):
        n = round(math.tau * r / 58)
        for i in range(n):
            g = math.tau * i / n
            o = P(math.cos(g), 0, math.sin(g))
            fill(w, o * r + UP * (H + 70), UP, o, (math.tau * r / n * 0.9, 40, 54), COFFEE, "the dust", 424, 1172)         # it has got to be flat
            fill(w, o * r + UP * (H - 24 - 0.10 * (220 - r)), UP, o, (math.tau * r / n * 0.9, 13, 54), SILVER if r > 50 else W.BLUE, "the little pan", 424, 1172)
    d = W.unit(P(-0.72, -0.05, -0.69))
    for i in range(16):
        q = P(0, H + 58, 0) + d * (292 + 34 * i)
        r = 28 if i < 4 else 46 + 9 * math.sin((i - 4) / 11 * math.pi)
        ring(w, q, d, r, 8, (16, 32), W.BLUE if i < 4 or i == 15 else COFFEE, "his handle")
    for e in (-1, 1):                                                        # it is like a mouse's tail, two of them, and they are gold
        a = P(0, H - 50, 0)
        for i in range(8):
            q = a + P(e * 23 * i, -9 * i, -46 * i * 0.5)
            fill(w, q, UP, P(e, -0.3, -1), (44, 40, 36), SILVER, "spouts", 424, 1172)
        top = a + P(e * 184, -80, -186)
        fall = P(e * 236, 20, -430)
        for i in range(34):
            u = (i + 0.5) / 34
            q = top + (fall - top) * P(u, u, u)
            q[0] = top[0] + (fall[0] - top[0]) * u ** 0.6
            q[2] = top[2] + (fall[2] - top[2]) * u ** 0.6
            r = 26 - 13 * u + 3 * math.sin(9 * u)
            for k in range(4):
                g = math.tau * k / 4 + 0.6 * i
                o = P(math.cos(g), 0, math.sin(g))
                fill(w, q + o * r * 0.7, o, UP, (r * 1.1, 11, 17), SILVER if (k + i // 4) % 4 else COFFEE, "two of them", 424, 1172)
    for m in range(5):                                                       # it is all silver
        ring(w, P(0, H + 196 + 43 * m, 0), UP, (330, 338, 330, 296, 226)[m], (42, 43, 42, 38, 29)[m], (20, 41), (SILVER, SILVER, W.BLUE, SILVER, SILVER)[m], "machine", (0, 0, 0.1, 0.5, 1.0)[m])
    for r in (60, 118, 176):
        n = round(math.tau * r / 58)
        for i in range(n):
            g = math.tau * i / n
            o = P(math.cos(g), 0, math.sin(g))
            fill(w, o * r + UP * (H + 412 - 0.0006 * r * r), UP + o * 0.3, o, (math.tau * r / n * 0.9, 16, 54), SILVER, "machine", 424, 1172)
    for e in (-1, 1):                                                        # and it has got an eagle on the top
        for k in range(6):
            for i in range(5):
                q = P(e * (30 + 42 * i), H + 452 + 7 * i + (18 - 3 * i) * (3 - k) * 0.0 - 15 * k * (0.4 + i / 6), 20 + 4 * i)
                if k and np.linalg.norm(q) > 1165:
                    continue
                if k > 2:
                    continue
                fill(w, q, Z, P(e, 0.16, 0), (13, 18, 39), CUP if k % 2 == 0 else W.BLUE, "eagle", 424, 1172)
    for k in range(9):                                                       # and then he does the milk, and it screams
        g0 = math.tau * k / 9 + 0.3
        for i in range(16):
            u = i / 15
            r = 560 + 130 * math.sin(4 * u + k)
            q = P(r * math.cos(g0 + 0.5 * u), 110 + 720 * u, r * math.sin(g0 + 0.5 * u))
            if q[2] < -300 and abs(q[0]) < 420 or np.linalg.norm(q) < 470:
                continue
            fill(w, q, P(math.cos(g0), 0, math.sin(g0)), P(0.4 * math.sin(5 * u + k), 1, 0.3 * math.cos(4 * u)), (32 - 18 * u, 13, 42), W.BLUE if i % 3 else CUP, "steam", 424, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "two of them", "spouts", "froth", "the dust", "the little pan", "his handle", "machine", "eagle", "coffee", "cup", "saucer", "steam")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-60, 160, -1165], [0, 40, 0], 118),
    "pour": eye([380, 420, -1000], [0, 260, -200], 92),
    "down": eye([-420, 960, -480], [0, 0, 0], 104),
    "low": eye([760, -560, -760], [0, 40, 0], 108),
}
PARTS = {"nucleus": "Doingthehall", "membrane": "Bottles", "cytoplasm": ("Teacup", "even"), "sky": "Seamstress"}
FLORA = [
    {"species": "OrganPipe", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
    {"species": "DragonTree", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.8},
    {"species": "CenturyPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "Welwitschia", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Porcupine", "Time", 1), ("Chameleon", "Charge", 2), ("Phrynosoma", "Mass", 4), ("Ailurus", "Space", 4), ("Ostrich", "Time", 2))]
HIVES = []
