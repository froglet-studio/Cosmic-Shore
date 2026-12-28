"""They hit it with a stick that has got a stick on it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "astickonastick"
SEED = 3010
NAME = "The Bit That You Want Is the Bit That Falls Down"
DESCRIPTION = "It is two sticks, and there is a bit of an eel in the middle. It really is, it is eel skin, because it does not wear out. You hold on to the long one and the short one flies round, and it comes down flat. And there are four of them, and they stand round in a ring, and they do it one after the other, one, two, three, four, like bells. And if you do it on the wrong go then it is somebody's head. It took all of the winter. And it is for knocking the wheat out of its coat. And then you have got the wheat and the coat all in a heap together. And so they open both of the doors of the barn, and they wait for a wind, and they throw it all up in the air with a big flat basket. And the coats blow out of the door. And the wheat is too heavy and it comes back to you. So nobody had to pick anything out! And then a man made a machine that did it in a day, and they were so angry that they set fire to it. It was their winter."
SUBJECT = "threshing with flails on a barn floor and winnowing the chaff out with a basket in the wind, Swing riots"
ORIGIN = {
    "maker": "an eel, and two sticks",
    "today": "one, two, three, four, like bells",
    "needs": "a wind, and both of the doors open",
}
BARN, MEN, WHEAT = W.TEAMS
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
    G = -640.0
    for i in range(-15, 16):                                                 # the floor of the barn
        for j in range(-15, 16):
            x, z = 60.0 * i, 60.0 * j
            if math.hypot(x, z) < 940:
                heap = 110 * math.exp(-(x * x + z * z) / 90000)
                fill(w, P(x, G, z), UP, X, (56, 12, 57), W.BLUE if j % 5 == 0 else BARN, "floor", 424, 1172)
    for k in range(300):                                                     # that is all of last summer
        g = k * W.GOLDEN
        r = 480 * math.sqrt(((k * 0.7549) % 1))
        y = G + 34 + 150 * (1 - r / 480) * ((k * 0.5698) % 1)
        d = P(math.cos(2.3 * k), 0.35 * math.sin(3 * k), math.sin(2.3 * k))
        fill(w, P(r * math.cos(g), y, r * math.sin(g)), np.cross(d, P(0.1, 1, 0.2)), d, (22, 15, 84), WHEAT if k % 7 else W.BLUE, "straw", 424, 1172)
    for k in range(4):                                                       # and they stand round in a ring
        g = (-0.16, math.pi + 0.16, math.pi / 2 - 0.62, math.pi / 2 + 0.62)[k]
        o = P(math.cos(g), 0, math.sin(g))
        s = P(-math.sin(g), 0, math.cos(g))
        c = o * (800 if k < 2 else 760) + UP * (G + 10)
        f = -o
        K = 3.1 if k < 2 else 2.3
        h = lambda x, y, z=0.0: c + (f * x + UP * y + s * z) * K
        tube(w, [h(0, 86), h(8, 124), h(18, 160)], [30 * K, 34 * K, 25 * K], MEN, "men", 11, 36, lambda u, a: W.BLUE if 0.35 < u < 0.6 else MEN)
        for q in W.fibonacci(48):
            fill(w, h(26, 206) + q * 29 * K, q, W.tangent_pair(q)[0], (12 * K, 14, 12 * K), W.BLUE if q @ W.unit(f + UP * -0.1) > 0.25 else MEN, "heads", 424, 1172)
        ring(w, h(26, 232), UP, 40 * K, 16, (12, 17 * K), WHEAT, "hats")
        ring(w, h(26, 246), UP, 23 * K, 9, (12, 17 * K), WHEAT, "hats")
        for e in (-1, 1):
            tube(w, [h(0, 84, 14 * e), h(16 * e + 6, 44, 18 * e), h(26 * e - 4, 6, 20 * e)], [18 * K, 15 * K, 12 * K], MEN, "legs", 8, 36, lambda u, a: BARN if u > 1.5 else MEN)
        up_ = (-0.75, 1.15, 0.62, 0.95)[k]                                   # one, two, three, four
        d = f * math.cos(up_) + UP * math.sin(up_)
        grip = h(46, 142)
        for e in (-1, 1):
            tube(w, [h(16, 156, 28 * e), h(30, 132, 36 * e), grip + d * (30 + 70 * (e > 0))], [12 * K, 10 * K, 8 * K], MEN, "arms", 7, 32)
        for i in range(12):                                                  # you hold on to the long one
            fill(w, grip + d * (-90 + 40 * i), s, d, (34, 34, 38), W.BLUE if i % 4 == 0 else WHEAT, "long stick", 424, 1172)
        end = grip + d * 385
        d2 = (W.unit(f - UP * 0.10), W.unit(-f * 0.5 + UP * 1), W.unit(f * 0.7 + UP * 0.9), W.unit(-f * 0.3 + UP))[k]
        side = W.unit(np.cross(d2, s))
        for i in range(6):                                                   # and the short one flies round
            fill(w, end + d2 * (44 + 40 * i), side, d2, (56, 56, 38), WHEAT if i < 5 else W.BLUE, "short stick", 424, 1172)
        for i in range(3):                                                   # that is the bit of eel
            fill(w, end + (d + d2) * 9 * i, s, d + d2, (15, 15, 18), W.BLUE, "eel", 424, 1172)
        for m in range(9):                                                   # there it goes
            a = (m + 1) * 0.20
            v = d2 * math.cos(a) + np.cross(s, d2) * math.sin(a)
            fill(w, end + v * 236, v, np.cross(s, v), (12, 40 - 3 * m, 38), W.BLUE, "swish", 430, 1172)
    for e in (-1, 1):                                                        # the barn is all legs and arms
        for z in (-620, 620):
            for m in range(21):
                y = G + 30 + 46 * m
                fill(w, P(900 * e, y, z), X, UP, (34, 34, 43), BARN, "barn", 424, 1172) if abs(z) < 700 and np.linalg.norm(P(900, y, z)) < 1140 else None
        for i in range(15):
            fill(w, P(840 * e - 56 * e * i, 330 + 38 * i, 0), P(e * 0.56, 0.83, 0), P(-e * 0.83, 0.56, 0), (46, 46, 62), BARN, "barn", 424, 1172)
            for z in (-440, 440):
                fill(w, P(800 * e - 54 * e * i, 330 + 38 * i, z), P(e * 0.56, 0.83, 0), P(-e * 0.83, 0.56, 0), (40, 40, 60), BARN if i % 5 else W.BLUE, "barn", 424, 1172)
    for z in range(-9, 10):
        fill(w, P(0, 868, 56 * z), UP, Z, (46, 46, 52), BARN, "barn", 424, 1172)
    b0 = P(560, G + 8, 40)                                                   # and she throws it all up in the air
    for m in range(4):
        r = 46 + 44 * m
        c = round(math.tau * r / 42)
        for i in range(c):
            g = math.tau * i / c
            fill(w, P(520, -250 + 7 * m * m, -40) + P(math.cos(g), 0, math.sin(g)) * r, UP, P(math.cos(g), 0.1 * m, math.sin(g)), (math.tau * r / c * 0.9, 13, 40), W.BLUE if m == 3 else BARN, "basket", 424, 1172)
    for k in range(210):                                                     # and the coats blow out of the door
        t = (k * 0.7549) % 1
        a = (k * 0.5698) % 1
        q = P(520 - 60 * math.sin(k) + 540 * t, -170 + 560 * t ** 0.6 * (0.4 + 0.6 * a) - 330 * t * t, -40 - 620 * t ** 1.4 + 220 * (a - 0.5))
        d = P(math.sin(1.7 * k), math.cos(2.1 * k), math.sin(k))
        fill(w, q, d, np.cross(d, P(0.3, 1, 0.2)), (19, 8, 32), WHEAT if k % 3 else W.BLUE, "coats", 424, 1172)
    for k in range(5):                                                       # they are waiting for their turn
        g = 0.9 + 0.36 * k
        q = P(850 * math.cos(g), G + 10, 850 * math.sin(g))
        for m in range(7):
            ring(w, q + UP * (24 + 34 * m), UP, 66 - 26 * math.sin(math.pi * m / 6) + (18 if m > 4 else 0), 11, (13, 32), W.BLUE if m == 3 else WHEAT, "sheaves", 0.4)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "eel", "long stick", "short stick", "arms", "heads", "hats", "men", "legs", "swish", "basket", "coats", "barn", "sheaves", "straw", "floor")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-60, 60, -1140], [0, -60, 0], 116),
    "ring": eye([-420, 760, -760], [0, -300, 0], 108),
    "wind": eye([330, 160, -1080], [560, 0, 0], 98),
    "low": eye([-900, -460, -560], [40, -80, 0], 108),
}
PARTS = {"nucleus": "Helikesit", "membrane": "Wheat", "cytoplasm": ("Fetch", "even"), "sky": "Barometer"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swift", "Space", 4), ("Kitten", "Mass", 2), ("Beetle", "Time", 3))]
HIVES = []
