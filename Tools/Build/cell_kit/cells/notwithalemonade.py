"""It is going round, and the bit that you are on is going round.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "notwithalemonade"
SEED = 2961
NAME = "Do Not Go On It Just After Your Dinner"
DESCRIPTION = "You sit in the cup. There is a wheel in the middle where the spoon would go, and if you turn it then your cup goes round. But the saucer is going round as well, with four other cups on it, and the whole table is going round, and it is going the other way. So sometimes you are going twice as fast as anybody and sometimes you are stopped. You are really stopped, for a tiny bit, and you can see your mum. And then you are not. My cousin does not turn the wheel. My cousin says that it is quite enough already. If you were to draw where you have been then it would be a flower. There is a teapot in the middle, and it is the only one that is having a nice time."
SUBJECT = "Teacup ride at a fairground: spinning cups on turntables on a turntable, epicycles, hypotrochoid path, teapot in the middle"
ORIGIN = {
    "maker": "somebody who had not just had their dinner",
    "today": "it is going round, on something that is going round, on something that is going round",
    "needs": "you to stop turning the wheel in the middle",
}
TABLE, POT, CUPS = W.TEAMS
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

FLOOR = -520.0


def cup(w, c, turn, dom, rim):
    for m in range(5):
        r = 62 + 15.0 * m ** 0.8 * 1.35
        n = round(math.tau * r / 38)
        for i in range(n):
            g = math.tau * (i + 0.5 * (m % 2)) / n + turn
            o = np.array([math.cos(g), 0, math.sin(g)])
            fill(w, c + o * r + UP * (22 + 32.0 * m), o - UP * 0.42, np.cross(o, UP), (29, 15, math.tau * r / n * 0.9), dom if m < 4 else rim, "cup", 440, 1168)
    o = np.array([math.cos(turn), 0, math.sin(turn)])                         # the handle
    for i in range(7):
        a = -1.25 + 2.5 * i / 6
        fill(w, c + o * (112 + 46 * math.cos(a)) + UP * (92 + 50 * math.sin(a)), o * math.cos(a) + UP * math.sin(a), UP * math.cos(a) - o * math.sin(a), (24, 14, 24), rim, "handle", 440, 1168)
    ring(w, c + UP * 8, UP, 142, 22, (14, 44), W.BLUE, "saucer", tilt=2.0)
    for e in (0.7, 2.6, 4.6):                                                # who is in it
        h = c + np.array([54 * math.cos(turn + e), 158, 54 * math.sin(turn + e)])
        for q in W.fibonacci(15):
            fill(w, h + UP * 34 + q * 25, q, W.tangent_pair(q)[0], (18, 10, 18), W.BLUE if q @ (c - h) > 0 else TABLE, "head", 440, 1168)
        T.limb(w, [h - UP * 34, h + UP * 8], 15, TABLE, 20)
        s = W.unit(np.array([math.cos(turn + e), 0, math.sin(turn + e)]))
        T.limb(w, [h + UP * 2, h + UP * 46 + np.cross(s, UP) * 34 + s * 26, h + UP * 100 + np.cross(s, UP) * 40 + s * 40], 8, TABLE, 17)


def build(w):
    spots = []
    for k in range(3):
        a = math.tau * k / 3 - math.pi / 2 + 0.55
        hub = np.array([735 * math.cos(a), FLOOR, 735 * math.sin(a)])
        spots.append(hub)
        for j in range(4):
            b = math.tau * j / 4 + 0.5 * k + 0.3
            cup(w, hub + np.array([205 * math.cos(b), 22, 205 * math.sin(b)]), b * 2 + k, CUPS if j % 2 == 0 else POT, W.BLUE if j % 2 == 0 else CUPS)
        for m in range(7):                                                   # the thing that they are standing on
            r = 26 + 48.0 * m
            n = max(5, round(math.tau * r / 52))
            for i in range(n):
                g = math.tau * (i + 0.5 * (m % 2)) / n
                o = np.array([math.cos(g), 0, math.sin(g)])
                fill(w, hub + o * r + UP * 6, UP, o, (math.tau * r / n * 0.9, 17, 43), POT if (int(g / math.tau * 8)) % 2 else W.BLUE, "turntable", 440, 1168)
    for m in range(18):                                                      # and the thing that THAT is standing on
        r = 40 + 57.0 * m
        n = max(6, round(math.tau * r / 62))
        for i in range(n):
            g = math.tau * (i + 0.5 * (m % 2)) / n
            o = np.array([math.cos(g), 0, math.sin(g)])
            fill(w, o * r + UP * (FLOOR - 30), UP, o, (math.tau * r / n * 0.9, 18, 51), TABLE if int(g / math.tau * 24 + m * 0.35) % 2 else W.BLUE if m % 6 == 0 else TABLE, "table", 440, 1160)
    # the teapot. It is the middle of everything, so it does not go anywhere
    for m in range(6):
        r = (330, 300, 268, 250, 262, 300)[m]
        ring(w, UP * (-366 - 27.0 * m), UP, r, round(math.tau * r / 50), (20, 24), POT if m != 3 else CUPS, "foot")
    for m in range(5):
        r = 262 - 50.0 * m
        ring(w, UP * (392 + 36.0 * m ** 0.85), UP, r, max(6, round(math.tau * r / 46)), (18, 44), POT if m else CUPS, "lid", tilt=1.4)
    for q in W.fibonacci(30):
        fill(w, UP * 580 + q * 48, q, W.tangent_pair(q)[0], (28, 13, 28), CUPS, "knob")
    tube(w, [(-440, -150, -110), (-610, -110, -150), (-700, 90, -170), (-830, 260, -200)], (118, 92, 62, 50), POT, "spout", 14, 40.0, lambda u, g: CUPS if u > 2.72 else POT)
    tube(w, [(420, 220, 100), (640, 300, 150), (800, 130, 190), (740, -90, 175), (470, -200, 115)], (44, 48, 48, 46, 40), POT, "grip", 10, 40.0, lambda u, g: CUPS if abs(u - 2) < 0.14 else POT)
    for i in range(4):
        for k in range(12):                                                  # there is some tea coming
            g = 0.5 * k + 1.57 * i
            fill(w, np.array([-880.0 - 6 * k, 330 + 34.0 * k, -210]) + np.array([math.cos(g), 0, math.sin(g)]) * (14 + 3.4 * k), UP * 0.2 + np.array([math.cos(g), 0, math.sin(g)]), UP, (15, 9, 28), W.BLUE, "steam", 440, 1165)
    was = None                                                               # where one of them has been. It is a flower
    for i in range(420):
        t = math.tau * i / 420
        p = np.array([590 * math.cos(t) + 215 * math.cos(-6 * t), 700 + 40 * math.cos(7 * t), 590 * math.sin(t) + 215 * math.sin(-6 * t)])
        if was is not None:
            fill(w, (p + was) / 2, UP, p - was, (22, 14, np.linalg.norm(p - was) * 0.86), CUPS, "path", 440, 1165)
        was = p
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "head", "limb", "cup", "handle", "saucer", "turntable", "spout", "grip", "knob", "lid", "foot", "steam", "path", "table")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 120, -1165], [0, -40, 0], 114),
    "cup": eye([140, -110, -1080], [330, -450, -500], 92),
    "path": eye([300, 200, -1080], [0, 560, 0], 104),
    "over": eye([-820, 330, -760], [100, -300, 60], 100),
}
PARTS = {"nucleus": "Pancakeday", "membrane": "Funfair", "cytoplasm": ("Teacup", "even"), "sky": "Harbour"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.7},
    {"species": "WaterHyacinth", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Butterfly", "Time", 4), ("Swift", "Space", 3), ("Bee", "Mass", 3))]
HIVES = []
