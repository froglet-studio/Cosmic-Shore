"""It has got an arm on the side and it is not a real boat until you sit on it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itcangobackwardswithoutturninground"
SEED = 3035
NAME = "It Has Not Got a Back"
DESCRIPTION = "It is a very thin boat. It is so thin that it falls over if you look at it. So it has got another little boat, that is only a log, and it holds it at arm's length with two sticks, like a man with a cross cat. And that is what stops it. If it leans one way then the log is heavy, and if it leans the other way then the log floats. It is always being told off by one side or the other. And the wind has always got to be on the side with the log. Always! So what do you do when you want to go home? You can not turn round. So they do not. They pick up the sail, and they carry it from one end to the other, and they stick it in, and now the front is the back. And off it goes. And somebody has to walk down the middle with the steering. And there was an old man in the front with his eyes shut, and he was not asleep. He was lying down in the bottom of it, so that he could feel. He can feel five different seas, all going through each other, and one of them has bounced off an island. So he knows that there is an island. It is over there. Nobody has seen it yet."
SUBJECT = "a Pacific proa outrigger canoe shunting, sail moved end to end, wayfinding by reflected swell, navigator lying in the hull"
ORIGIN = {
    "maker": "somebody with a very thin tree and a long way to go",
    "today": "there is an island. Nobody has seen it yet",
    "needs": "the wind to stay on the side with the log",
}
BOAT, SEA, SAIL = W.TEAMS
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
    sea = lambda x, z: -640 + 34 * math.sin((x + 0.3 * z) / 105) + 26 * math.sin((z - 0.5 * x) / 74 + 1) + 16 * math.sin((x * 0.8 + z) / 46)
    for i in range(-17, 18):                                                 # he can feel five different seas, all going through each other
        for j in range(-17, 18):
            x, z = 56 * i, 56 * j
            if math.hypot(x, z) > 940:
                continue
            y = sea(x, z)
            nx, nz = (sea(x + 5, z) - sea(x - 5, z)) / 10, (sea(x, z + 5) - sea(x, z - 5)) / 10
            hi = y > -594
            fill(w, P(x, y, z), P(-nx, 1, -nz), X, (53, 13, 53), W.BLUE if hi else SEA, "sea", 424, 1172)
    zc = 250.0                                                               # it is a very thin boat. It has not got a back
    for i in range(46):
        x = -1000 + 44.4 * i
        u = x / 1010
        half = 66 * (1 - abs(u) ** 3)
        top = -470 + 250 * abs(u) ** 3.2
        for e in (-1, 1):
            for m in range(4):
                v = (m + 0.5) / 4
                q = P(x, top - 150 * (1 - 0.35 * u * u) * v, zc + e * (half * (1 - v ** 2.2) + 10))
                fill(w, q, P(0, -0.35 * v, e), X, (42, 15, 36), W.BLUE if m == 0 else BOAT, "the boat", 424, 1172)
    lg = -500.0                                                              # and another little boat, that is only a log
    for i in range(23):
        x = -505 + 46 * i
        r = 47 * math.sqrt(max(0.08, 1 - (x / 545) ** 4))
        for k in range(9):
            g = math.tau * k / 9
            fill(w, P(x, -560 + r * math.sin(g), lg + r * math.cos(g)), P(0, math.sin(g), math.cos(g)), X, (math.tau * r / 9 * 0.92, 15, 43), W.BLUE if i % 11 == 0 else BOAT, "only a log", 424, 1172)
    for x in (-235, 235):                                                    # with two sticks, like a man with a cross cat
        for i in range(17):
            u = (i + 0.5) / 17
            q = P(x, -452 + 62 * math.sin(math.pi * u) - 60 * (1 - u), lg + (zc + 70 - lg) * u)
            t = P(0, 62 * math.pi * math.cos(math.pi * u) + 60, zc + 70 - lg)
            fill(w, q, X, t, (32, 34, (zc + 70 - lg) / 17 * 0.9), W.BLUE if i % 5 == 2 else BOAT, "two sticks", 424, 1172)
    foot = P(-900, -330, zc + 30)                                            # they pick up the sail, and they carry it from one end to the other
    a, b = P(-330, 1010, zc + 150), P(930, 270, zc + 150)
    m = 24
    for i in range(m):
        u = (i + 0.5) / m
        p0, p1 = foot + (a - foot) * u, foot + (b - foot) * u
        L = np.linalg.norm(p1 - p0)
        n = max(1, round(L / 54))
        for j in range(n):
            v = (j + 0.5) / n
            bend = 190 * math.sin(math.pi * v) * u + 60 * u
            claw = 1 - 0.20 * math.sin(math.pi * v) * u
            q = foot + (p0 + (p1 - p0) * v - foot) * claw + Z * bend
            nn = P(0.18 * math.cos(math.pi * v) * u * -2, 0.1, -1)
            fill(w, q, nn, W.unit(p0 + (p1 - p0) * v - foot), (L / n * 0.92, 10, 50), W.BLUE if i % 6 == 5 else SAIL, "the sail", 424, 1172)
    for tip in (a, b):
        L = np.linalg.norm(tip - foot)
        for i in range(round(L / 40)):
            q = foot + (tip - foot) * (i + 0.5) / round(L / 40)
            fill(w, q + P(0, 0, -22), Z, tip - foot, (36, 34, 37), BOAT, "yards", 424, 1172)
    man(w, P(-560, -500, zc), W.unit(P(0.2, 1, 0)), X * -1, SAIL, 1.45, ((0.95, 0.9), (0.95, 0.9)), 0.4, part="the front is the back")
    man(w, P(720, -430, zc), UP, X * -1, SAIL, 1.35, ((0.8, 0.4), (0.8, 0.4)), 0.5, part="the steering")
    for i in range(13):                                                      # and somebody has to walk down the middle with the steering
        q = P(790 + 9 * i, -240 - 38 * i, zc - 60)
        fill(w, q, Z, P(0.23, -1, 0), (26 + (44 if i > 8 else 0), 18, 36), W.BLUE, "the steering", 424, 1172)
    # there was an old man in the front with his eyes shut, and he was not asleep
    man(w, P(-130, -455, zc - 20), W.unit(P(1, 0.10, 0)), UP, SAIL, 1.5, ((0.1, 0.1), (0.1, 0.1)), 0.0, part="he was not asleep")
    for k in range(5):                                                       # and one of them has bounced off an island
        r = 200 + 96 * k
        for i in range(40):
            g = math.pi * (0.62 + 0.9 * i / 39)
            q = P(860 + r * math.cos(g), 0, 560 + r * math.sin(g) * 0.9)
            if math.hypot(q[0], q[2]) > 900:
                continue
            q[1] = sea(q[0], q[2]) + 34
            fill(w, q, UP, P(-math.sin(g), 0, math.cos(g)), (17, 20, r * 0.0706 * 0.8), W.BLUE, "it bounced", 424, 1172)
    c = P(800, -560, 520)                                                    # it is over there
    for k in range(4):
        r = 175 - 42 * k
        n = round(math.tau * r / 46)
        for i in range(n):
            g = math.tau * i / n
            o = P(math.cos(g), 0, math.sin(g))
            fill(w, c + o * r + UP * (34 * k), o + UP * 1.1, UP - o * 0.9, (math.tau * r / n * 0.9, 22, 50), BOAT if k > 1 else W.BLUE, "the island", 424, 1172)
    for t, (dx, dz) in enumerate(((-30, 0), (50, 30))):
        for i in range(9):
            fill(w, c + P(dx + 3.4 * i * i * (-1) ** t * 0.5, 130 + 27 * i, dz), Z, UP, (19, 19, 25), W.BLUE, "the island", 424, 1172)
        h = c + P(dx + 3.4 * 64 * (-1) ** t * 0.5, 382, dz)
        for k in range(7):
            g = math.tau * k / 7
            for i in range(4):
                fill(w, h + P(math.cos(g), 0, math.sin(g)) * (22 + 27 * i) + UP * (14 - 7 * i * i), UP, P(math.cos(g), -0.3 * i, math.sin(g)), (26 - 4 * i, 11, 28), BOAT, "the island", 424, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "the front is the back", "he was not asleep", "the steering", "limb", "two sticks", "only a log", "the boat", "yards", "the sail", "the island", "it bounced", "sea")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-100, 60, -1165], [0, 20, 0], 120),
    "along": eye([-1080, 60, -260], [0, -180, 100], 108),
    "log": eye([260, -260, -1060], [0, -420, 0], 96),
    "behind": eye([420, 420, 1000], [0, 0, 0], 108),
}
PARTS = {"nucleus": "Swanboat", "membrane": "Shipyard", "cytoplasm": ("Drop", "streams"), "sky": "Moonroad"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.7},
    {"species": "WaterHyacinth", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swift", "Space", 5), ("Crab", "Mass", 3), ("Lantern", "Charge", 4))]
HIVES = []
