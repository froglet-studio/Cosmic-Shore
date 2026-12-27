"""It is a pie, and it is singing, and that is not what he ordered.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "fourandtwentyofthem"
SEED = 3050
NAME = "They Did It on Purpose So That They Would Get Out"
DESCRIPTION = "It is a pie, and it was for the king. And they cut it, and they all began to sing! And there are twenty-four of them, and they are black, and they have all got pastry on. And you would think that they were cross. And you would think that they were cooked. But they never were! It is real, my grandad told me, they really did it. They made the pie first, with flour in it, so that it would stand up. And when it was cold they cut a hole in the bottom, and they let the flour out, and they put the birds in. And they only did it just before. And then everybody would be sitting there, being very bored, with their collars on, and there was a knife, and then whoosh. And they all went for the candles, and it was dark, and everybody screamed, and that was a very good party. And sometimes it was frogs. And once there was a man in it, and he was in a suit of armour, and he was only as big as that, and he walked up and down the table. And there was a real little pie, as well, inside of it. That was so that you got something. And one of them went out in the garden, and there was a lady there with some pegs. And he remembered what they had said about gravy."
SUBJECT = "sing a song of sixpence, four and twenty blackbirds flying out of a live bird pie, medieval entremets"
ORIGIN = {
    "maker": "a cook with some flour, and a sense of humour",
    "today": "they have all gone for the candles",
    "needs": "the real little pie, so that you get something",
}
PIE, BIRDS, CRUST = W.TEAMS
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
    for j in range(8):                                                       # it is a pie, and it was for the king
        r = 610 + 24 * j
        n = 60
        for i in range(n):
            g = math.tau * i / n
            o = P(math.cos(g), 0, math.sin(g))
            rr = r + (18 if i % 3 == 0 else 0)
            fill(w, o * rr + UP * (-690 + 47 * j), o - UP * 0.45, UP + o * 0.45, (math.tau * r / n * 0.88, 20, 49), W.BLUE if j == 7 else PIE, "the dish", 424, 1172)
    for r in range(11):
        rr = 30 + 56 * r
        n = max(4, round(math.tau * rr / 58))
        for i in range(n):
            g = math.tau * i / n
            fill(w, P(rr * math.cos(g), -712, rr * math.sin(g)), UP, P(math.cos(g), 0, math.sin(g)), (math.tau * rr / n * 0.92, 14, 53), PIE if r % 4 else W.BLUE, "the dish", 424, 1172)
    for i in range(44):                                                      # they have all got pastry on
        g = math.tau * i / 44
        o = P(math.cos(g), 0, math.sin(g))
        t = P(-o[2], 0, o[0])
        for m in range(4):
            a = math.pi * m / 3.0
            fill(w, o * (800 + 46 * math.cos(a)) + UP * (-318 + 46 * math.sin(a)), o * math.cos(a) + UP * math.sin(a), t + o * 0.25, (46, 22, math.tau * 800 / 44 * 0.9), CRUST if i % 4 else W.BLUE, "the edge", 424, 1172)
    for k in range(9):                                                       # and they cut it. And they all began to sing
        g0 = math.tau * k / 9 + 0.2
        o = P(math.cos(g0), 0, math.sin(g0))
        t = P(-o[2], 0, o[0])
        lift = (0.95, 0.72, 1.05, 0.8, 0.9, 0.7, 1.0, 0.85, 0.75)[k]
        if o[2] < -0.75:
            lift = 0.25
        d = -o * math.cos(lift * 1.35) + UP * math.sin(lift * 1.35)
        n0 = np.cross(t, d)
        for i in range(9):
            wd = 520 * (1 - i / 9.0) * 0.98
            m = max(1, round(wd / 54))
            for j in range(m):
                q = o * 760 + UP * -290 + d * (28 + 52 * i) + t * ((j + 0.5) / m - 0.5) * wd + n0 * 30 * math.sin(math.pi * i / 9)
                slit = i in (3, 4) and j == m // 2
                fill(w, q, n0, d, (wd / m * 0.92, 22, 49), W.BLUE if slit or j in (0, m - 1) and i % 2 else CRUST, "the lid", 424, 1172)
    def bird(c, f, u, k, flap, dom):                                         # and there are twenty-four of them
        f = W.unit(f)
        u = W.unit(u - f * (u @ f))
        s = np.cross(u, f)
        h = lambda a, b, e=0.0: c + (f * a + u * b + s * e) * k
        for a0, r in ((-34, 17), (-10, 25), (16, 24), (38, 16)):
            for i in range(7):
                g = math.tau * i / 7
                v = s * math.cos(g) + u * math.sin(g)
                fill(w, h(a0, 0) + v * r * k, v, f, (math.tau * r / 7 * 0.92 * k, 9 * k, 25 * k), dom, "four and twenty", 424, 1172)
        for q in W.fibonacci(14):
            fill(w, h(58, 14) + q * 17 * k, q, W.tangent_pair(q)[0], (15 * k, 7 * k, 15 * k), dom, "four and twenty", 424, 1172)
        for e in (-1, 1):
            fill(w, h(84, 14 + 6 * e), u, f, (11 * k, 6 * k, 24 * k), CRUST, "singing", 424, 1172)
            fill(w, h(66, 19, 14 * e), s * e, u, (7 * k, 7 * k, 7 * k), W.BLUE, "singing", 424, 1172)
            for m in range(5):
                y0 = 10 + 26 * m * math.sin(flap) - (5 * m * m * 0.4)
                for j in range(3):
                    fill(w, h(14 - 25 * j - 5 * m, y0, e * (24 + 24 * m * math.cos(flap))), u, s * e * math.cos(flap) + u * math.sin(flap), (23 * k, 7 * k, 23 * k), W.BLUE if m == 4 else dom, "four and twenty", 424, 1172)
        for j in range(3):
            for m in (-1, 0, 1):
                fill(w, h(-56 - 24 * j, 3, m * (10 + 6 * j)), u, f, (12 * k, 7 * k, 23 * k), dom, "four and twenty", 424, 1172)
    for i in range(24):
        g = math.tau * i * 0.382
        v = ((i * 0.7549) % 1)
        y = -170 + 1120 * i / 23
        r = 600 + 170 * math.sin(math.pi * i / 23) + 60 * (v - 0.5)
        r = min(r, math.sqrt(max(1, 1060 ** 2 - y * y)))
        q = P(r * math.cos(g), y, r * math.sin(g))
        t = P(-math.sin(g), 0.55, math.cos(g))
        bird(q, t, UP + 0.3 * P(-math.cos(g), 0, -math.sin(g)), 1.3 + 0.35 * v, 0.9 * math.sin(i * 2.1), BIRDS)
    for k, g in enumerate((-0.35, -2.8, 0.7, 2.4)):                          # and they all went for the candles
        c = P(900 * math.cos(g), -760, 900 * math.sin(g)) * 0.98
        for i in range(9):
            fill(w, c + UP * (30 + 44 * i), Z, UP, (40 if i % 4 else 68, 40 if i % 4 else 68, 41), W.BLUE if i > 4 else PIE, "the candles", 424, 1172)
        for i in range(4):
            fill(w, c + UP * (440 + 25 * i) + X * 7 * i * (-1) ** k, Z, UP + X * 0.3 * (-1) ** k, (30 - 6 * i, 20 - 4 * i, 24), CRUST, "the candles", 424, 1172)
    man(w, P(610, -760, 640) * 0.98, UP, W.unit(P(-0.6, 0, -0.7)), PIE, 1.9, ((0.7, 1.0), (0.7, 1.0)), 0.1, part="the king")         # everybody screamed
    cr = P(610, -760, 640) * 0.98 + UP * 225 * 1.9
    for i in range(12):
        g = math.tau * i / 12
        o = P(math.cos(g), 0, math.sin(g))
        for m in range(1 + 2 * (i % 2)):
            fill(w, cr + o * 52 + UP * 26 * m, o, UP, (25 - 6 * m, 13, 25), CRUST, "the king", 424, 1172)
    for r in range(3):
        rr = 690 + 54 * r
        n = round(math.tau * rr / 58)
        for i in range(n):
            g = math.tau * i / n
            fill(w, P(rr * math.cos(g), -770 + 0.0 * r, rr * math.sin(g)) , UP, P(math.cos(g), 0, math.sin(g)), (54, 12, 53), BIRDS if (i // 2 + r) % 2 else W.BLUE, "the table", 424, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "singing", "four and twenty", "the king", "limb", "the candles", "the lid", "the edge", "the dish", "the table")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-40, 160, -1160], [0, 60, 0], 122),
    "birds": eye([-560, 760, -780], [0, 420, 0], 104),
    "lid": eye([260, -60, -980], [0, -260, 0], 104),
    "king": eye([-420, 60, -620], [480, -200, 520], 104),
}
PARTS = {"nucleus": "Storybook", "membrane": "Tracery", "cytoplasm": ("Feather", "even"), "sky": "Undercroft"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swift", "Space", 5), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2))]
HIVES = []
