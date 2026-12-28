"""It is a bath and it is a boat and there are three men in it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "rubadubdub"
SEED = 3047
NAME = "The Candlestick Maker Is Doing All of It"
DESCRIPTION = "There are three men in a tub, and it is out at sea. And there is a butcher, and he has got his sausages, and there is a baker, and he has got a hat on, and there is a man who makes candlesticks. And nobody ever says why. That is what I want to know. Did they have an argument? Were they all in the same bath? My nan says that it was a fair, and there were some ladies in the tub, and those three were not meant to be looking. And they put that in the song so that everybody would know, for ever. And they have only got a big spoon for an oar. And the butcher is on one side, and he is a big man, and so the other two have both got to be on the other side. If the baker sneezes they will all go in. And it is a round one, so it does not go along, it only goes round. So first the butcher can see the land, and then it is the baker, and then it is him. And they all shout, there it is! And they are all pointing at a different place. And it is the same place. And the candle is still alight. He has got his hand round it. The other two have given up, and he is singing to it."
SUBJECT = "rub-a-dub-dub, three men in a tub, butcher baker candlestick maker, nursery rhyme, balance in a round washtub at sea"
ORIGIN = {
    "maker": "three men, and nobody ever says why",
    "today": "they are all pointing at a different place",
    "needs": "the baker to not sneeze",
}
TUB, SEA, MEN = W.TEAMS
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
    K = W.unit(P(0.17, 0.97, -0.17))                                         # if the baker sneezes they will all go in
    x, y = W.tangent_pair(K)
    n = 44
    for i in range(n):                                                       # it is a tub
        g = math.tau * i / n
        o = x * math.cos(g) + y * math.sin(g)
        for j in range(10):
            r = 560 + 22 * j
            h = -560 + 50 * j
            fill(w, o * r + K * h, o - K * 0.42, K + o * 0.42, (math.tau * r / n * 0.9, 9, 47), W.BLUE if j in (2, 7) else TUB, "a tub", 424, 1172)
        fill(w, o * 772 + K * -62, K, o, (math.tau * 772 / n * 0.9, 12, 62), W.BLUE if i % 4 == 0 else TUB, "a tub", 424, 1172)
    for r in range(9):
        rr = 40 + 62 * r
        m = max(5, round(math.tau * rr / 60))
        for i in range(m):
            g = math.tau * i / m
            o = x * math.cos(g) + y * math.sin(g)
            fill(w, o * rr + K * -575, K, o, (math.tau * rr / m * 0.92, 8, 57), TUB if r % 3 else W.BLUE, "a tub", 424, 1172)
    for g in (0.3, 0.3 + math.pi):                                           # with two handles
        o = x * math.cos(g) + y * math.sin(g)
        t = np.cross(K, o)
        for i in range(13):
            a = math.pi * i / 12
            fill(w, o * (790 + 95 * math.sin(a)) + K * -180 + t * 95 * math.cos(a), K, -t * math.sin(a) + o * math.cos(a), (30, 26, 25), W.BLUE, "a tub", 424, 1172)
    seats = [(math.radians(200), 3.1, 0), (math.radians(322), 2.45, 1), (math.radians(28), 2.4, 2)]
    for g, k, who in seats:                                                  # there is a butcher, and a baker, and a man who makes candlesticks
        o = P(math.cos(g), 0, math.sin(g))
        o = W.unit(o - K * (o @ K))
        c = o * 560 + K * (-455 + (30 if who == 0 else 60))
        out = W.unit(o + 0.25 * np.cross(K, o))
        man(w, c, K, out, MEN, k, ((0.95, 0.9), (0.35, 0.1)) if who < 2 else ((0.9, 0.5), (0.95, 0.75)), 0.0, part=("the butcher", "the baker", "the candlestick maker")[who])
        s = np.cross(K, out)
        H = lambda a, b, e=0.0: c + (out * a + K * b + s * e) * k
        if who == 0:                                                         # he has got his sausages
            for i in range(9):
                u = i / 8
                q = H(34 - 6 * abs(i - 4), 150 - 90 * math.sin(math.pi * u), -46 + 92 * u)
                for v in W.fibonacci(9):
                    fill(w, q + v * 21, v, W.tangent_pair(v)[0], (23, 11, 23), TUB if i % 2 else W.BLUE, "sausages", 424, 1172)
            for i in range(5):
                for j in range(4):
                    fill(w, H(31, 60 + 18 * i, -24 + 16 * j), out, K, (15 * k, 11, 16 * k), W.BLUE if j % 2 else TUB, "his apron", 424, 1172)
        elif who == 1:                                                       # and he has got a hat on
            for m in range(4):
                ring(w, H(4, 212 + 14 * m), K, (25 + 2 * m + (9 if m > 1 else 0)) * k, 13, (15, 13 * k), W.BLUE, "a hat on")
            for i in range(7):
                fill(w, H(26, 98, -36 + 12 * i), out + K * 0.2, s, (21 * k, 24, 11 * k), TUB if i % 2 else W.BLUE, "a loaf", 424, 1172)
        else:                                                                # and the candle is still alight
            q = H(66, 168, 40)
            for i in range(7):
                fill(w, q + K * 22 * i, out, K, (24 if i else 60, 24 if i else 60, 20), W.BLUE if i else TUB, "the candle", 424, 1172)
            for i in range(5):
                for a in range(5):
                    b = math.tau * a / 5 + i
                    v = out * math.cos(b) + s * math.sin(b)
                    rr = 26 * math.sin(math.pi * (0.25 + 0.75 * i / 4)) + 3
                    fill(w, q + K * (166 + 22 * i) + v * rr, v, K, (22, 10, 20), MEN if a % 2 else W.BLUE, "the candle", 424, 1172)
    a, b = x * -520 + y * -350 + K * 120, x * -900 + y * -560 + K * -560     # they have only got a big spoon for an oar
    a, b = P(-330, 60, -640), P(-560, -720, -620)
    for i in range(20):
        q = a + (b - a) * (i + 0.5) / 20
        wd = 26 if i < 14 else 40 + 62 * math.sin(math.pi * (i - 13.5) / 6.5)
        fill(w, q, Z, b - a, (wd, 18, np.linalg.norm(b - a) / 20 * 0.92), W.BLUE, "a big spoon", 424, 1172)
    sea = lambda X0, Z0: -560 + 74 * math.sin(X0 / 170 + 0.6) * math.cos(Z0 / 210) + 34 * math.sin((X0 + Z0) / 88)
    for i in range(-18, 19):                                                 # and it is out at sea
        for j in range(-18, 19):
            X0, Z0 = 55 * i, 55 * j
            rr = math.hypot(X0, Z0)
            if rr > 990 or rr < 690:
                continue
            yy = sea(X0, Z0)
            dx, dz = (sea(X0 + 5, Z0) - sea(X0 - 5, Z0)) / 10, (sea(X0, Z0 + 5) - sea(X0, Z0 - 5)) / 10
            fill(w, P(X0, yy, Z0), P(-dx, 1, -dz), X, (52, 14, 52), W.BLUE if yy > -505 else SEA, "the sea", 424, 1172)
    for k in range(3):                                                       # it does not go along, it only goes round
        r = 760 + 60 * k
        for i in range(84):
            g = math.tau * i / 84
            if (i + 9 * k) % 28 > 19:
                continue
            q = P(r * math.cos(g), sea(r * math.cos(g), r * math.sin(g)) + 34, r * math.sin(g))
            fill(w, q, UP, P(-math.sin(g), 0, math.cos(g)), (18, 18, math.tau * r / 84 * 0.85), W.BLUE if k % 2 else SEA, "round", 424, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "the candle", "a loaf", "a hat on", "sausages", "his apron", "the butcher", "the baker", "the candlestick maker", "limb", "a big spoon", "a tub", "round", "the sea")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-40, 160, -1160], [0, 20, 0], 120),
    "candle": eye([1000, 420, -330], [480, 0, 160], 92),
    "butcher": eye([-1010, 330, -480], [-460, -60, -100], 92),
    "above": eye([240, 1080, -300], [0, 0, 0], 108),
}
PARTS = {"nucleus": "Rubberduck", "membrane": "Whales", "cytoplasm": ("Bathnight", "streams"), "sky": "Heavysea"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.7},
    {"species": "WaterHyacinth", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swift", "Space", 4), ("Crab", "Mass", 3), ("Lantern", "Charge", 3))]
HIVES = []
