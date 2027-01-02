"""It is a cotton mill and there is a weasel in it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "upanddownthecityroad"
SEED = 3079
NAME = "Pop"
DESCRIPTION = "It is a song, and nobody knows what it is about. And my grandad does. He says that it is not an animal. It is a thing on a spinner that counts, and it goes round and round, and when you have done enough then it goes pop. Or it is a coat. Because a weasel and stoat is a coat, if you talk like that, and pop is taking it to the shop where they give you some money for it. And then on Sunday you want your coat. And so you go and buy it back again! And it was half a pound of rice, and half a pound of treacle. And that is what they had for tea, every night. And that is the way the money goes. And I thought that it was a happy one. We do it with a box, and there is a man in it, and he jumps out at you. And you know that he is going to! You know just where it is. And you wait for it, and it gets worse and worse, and then it is on the pop and you still jump. And a baby laughs at it more if it knows. So it is not a surprise at all. It is the waiting. And they went up and down the road and in and out of the pub, and they all knew when it was coming, and it was on Monday."
SUBJECT = "Pop goes the weasel, jack-in-the-box, pawnshop, half a pound of tuppenny rice, anticipation and surprise"
ORIGIN = {
    "maker": "somebody turning a handle",
    "today": "it is on the pop",
    "needs": "you to know that it is coming",
}
BOX, JACK, ROAD = W.TEAMS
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


def beast(w, c, u, f, dom, k=1.0, legs=84, neck=(62, 74), ears=34, nose=40, tail=((-20, -10), (-26, -58)), horns=None, trim=None, part="beast", head_turn=0.0):
    """Something on four legs. c is the ground under its middle; neck is how far on and how far up its head is from its shoulders."""
    u = W.unit(u)
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    h = lambda x, y, z=0.0: c + (f * x + u * y + s * z) * k
    trim = W.BLUE if trim is None else trim
    top = legs + 34
    w.part = part
    T.limb(w, [h(-84, top), h(-30, top - 6), h(26, top - 4), h(72, top + 6)], 36 * k, dom, 23 * k)
    a = (72 + neck[0], top + neck[1])
    T.limb(w, [h(76, top + 14), h((76 + a[0]) / 2 + 4, (top + a[1]) / 2 + 6), h(a[0] - 8, a[1] - 14)], 23 * k, dom, 20 * k)
    g = W.unit(f * math.cos(head_turn) + s * math.sin(head_turn))
    t = np.cross(u, g)
    o = h(*a)
    for q in W.fibonacci(30):
        w.plate(o + (g * (q @ X) * 38 + u * (q @ UP) * 31 + t * (q @ Z) * 28) * k, g * (q @ X) + u * (q @ UP) + t * (q @ Z), W.tangent_pair(g * (q @ X) + u * (q @ UP) + t * (q @ Z))[0], (18 * k, 10 * k, 18 * k), dom)
    T.limb(w, [o + (g * 30 - u * 7) * k, o + (g * (30 + nose * 0.6) - u * 15) * k, o + (g * (30 + nose) - u * 20) * k], 17 * k, trim, 17 * k)
    for e in (-1, 1):
        w.plate(o + (g * 26 + t * 25 * e + u * 10) * k, g * 0.5 + t * e, u, (11 * k, 11 * k, 11 * k), trim)
        m = max(1, round(ears / 22))
        for i in range(m):
            w.plate(o + (-g * 10 + t * (17 + 5 * i) * e + u * (34 + 22 * i)) * k, g, u + 0.25 * t * e, ((19 - 6 * i / m) * k, 10 * k, 21 * k), dom if i < m - 1 or m == 1 else trim)
        if horns is not None:
            for i in range(5):
                b = 0.45 * i
                w.plate(o + (-g * (6 + 44 * math.sin(b)) + t * 12 * e + u * (34 + 40 * (1 - math.cos(b)) + 22 * math.sin(b))) * k, t, u * math.cos(b) - g * math.sin(b), ((14 - 2 * i) * k, 12 * k, 19 * k), horns)
        for x, bend in ((-74, -13), (62, 5)):
            T.limb(w, [h(x, legs + 14, 21 * e), h(x + bend, legs * 0.5, 23 * e), h(x, 5, 23 * e)], 11 * k, dom, 18 * k)
            w.plate(h(x + 4, 1, 23 * e), u, f, (17 * k, 10 * k, 24 * k), trim)
    b = (-96, top + 6)
    p = [h(*b)] + [h(b[0] + x, b[1] + y) for x, y in tail]
    T.limb(w, p, 9 * k, dom, 17 * k)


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
    bc = P(0, -640, 0)                                                       # we do it with a box
    S = 330
    for (n, al) in ((X, Z), (-X, Z), (Z, X), (-Z, X)):
        for i in range(-6, 7):
            for j in range(-3, 3):
                q = bc + n * S + al * 51 * i + UP * (52 * j + 26)
                e = abs(i) == 6 or j in (-3, 2)
                star = abs(i) + abs(j + 0.5) < 3
                fill(w, q, n, UP, (48, 20 if e else 14, 49), ROAD if star else (W.BLUE if e else BOX), "a box", 440, 1130)
    for i in range(-6, 7):                                                   # and the lid
        for j in range(11):
            q = bc + P(51 * i, 170, S + 14) + (UP * 0.62 + Z * 0.78) * (52 * j + 30)
            fill(w, q, UP * 0.78 - Z * 0.62, X, (48, 14, 49), W.BLUE if abs(i) == 6 or j == 10 else (JACK if abs(i) + abs(j - 5) < 4 else BOX), "a box", 440, 1130)
    hd = bc + P(S + 30, 20, -60)                                             # and there is a handle
    for i in range(3):
        fill(w, hd + X * 34 * i, UP, X, (30, 30, 31), W.BLUE, "a handle", 440, 1130)
    for i in range(6):
        fill(w, hd + X * 110 + UP * (36 * i), X, UP, (28, 32, 34), JACK, "a handle", 440, 1130)
    for i in range(5):
        fill(w, hd + X * (140 + 32 * i) + UP * 190, UP, X, (38, 38, 30), W.BLUE if i % 2 else JACK, "a handle", 440, 1130)
    N = 300                                                                  # you know just where it is
    pts = []
    for i in range(N + 1):
        v = i / N
        g = -math.pi / 2 + math.tau * 5.0 * v
        r = 500 + 26 * math.sin(math.pi * v)
        y = -455 + 900 * v
        rr = math.sqrt(max(0, 1)) * r
        pts.append(P(rr * math.cos(g), y, rr * math.sin(g) * 0.98))
    for i in range(N):
        a, b = pts[i], pts[i + 1]
        d = b - a
        o = W.unit(P(a[0], 0, a[2]))
        fill(w, (a + b) / 2, o, d, (46, 16, np.linalg.norm(d) * 0.93), (W.BLUE, JACK, JACK, W.BLUE, ROAD, ROAD)[(i // 5) % 6], "a spring", 440, 1130)
    nk = [pts[-1], P(-60, 560, -620), P(-240, 440, -780), P(-290, 280, -800)]           # and he jumps out at you
    tube(w, nk, [40, 44, 52, 64], JACK, "a spring", 11, 34, lambda t, g: (W.BLUE, JACK, ROAD)[int(t * 5) % 3])
    c = P(-290, 120, -790)
    f = W.unit(P(0.30, -0.05, -0.95))
    s = np.cross(UP, f)
    for q in W.fibonacci(170):
        ck = max(abs(q @ s) - 0.35, 0) > 0.12 and -0.45 < q[1] < -0.02 and q @ f > 0.4
        fill(w, c + q * 138, q, W.tangent_pair(q)[0], (38, 14, 38), ROAD if ck else (W.BLUE if q @ f > 0.05 else JACK), "a man in it", 440, 1130)
    for e in (-1, 1):
        n = W.unit(f + s * e * 0.38 + UP * 0.24)
        for m in range(2):
            fill(w, c + n * (150 + 16 * m), n, UP, ((52, 26)[m], 14, (66, 32)[m]), (BOX, W.BLUE)[m], "a man in it", 440, 1130)
        n = W.unit(f + s * e * 0.40 + UP * 0.62)
        fill(w, c + n * 150, n, s + UP * 0.35 * -e, (18, 14, 62), JACK, "a man in it", 440, 1130)
        for m in range(8):                                                   # and he has got bells on
            v = m / 7
            q = c + UP * (110 + 90 * math.sin(v * 2.4)) + s * e * (46 + 150 * v) - f * 30
            fill(w, q, f, UP * math.cos(v * 2.6) + s * e, (56 - 5 * m, 50 - 5 * m, 30), (JACK, ROAD)[(m + (e > 0)) % 2], "a man in it", 440, 1130)
        for q in W.fibonacci(12):
            fill(w, c + UP * 156 + s * e * 222 - f * 30 + q * 28, q, W.tangent_pair(q)[0], (22, 11, 22), BOX, "a man in it", 440, 1130)
        tube(w, [c + s * e * 60 - UP * 190, c + s * e * 210 - UP * 150 + f * 40, c + s * e * 300 + UP * 10 + f * 90], [34, 30, 26], JACK, "a man in it", 8, 34, lambda t, g: (JACK, ROAD)[int(t * 4) % 2])
        for m in range(-2, 3):
            fill(w, c + s * e * (306 + 14 * m) + UP * (56 - 5 * abs(m)) + f * 100, f, UP + s * e * 0.25 * m, (13, 15, 56), W.BLUE, "a man in it", 440, 1130)
    for i in range(9):
        a = math.pi * (1.12 + 0.76 * i / 8)
        n = W.unit(f + s * 0.52 * math.cos(a) + UP * (0.55 * math.sin(a) + 0.10))
        fill(w, c + n * 152, n, s * -math.sin(a) + UP * math.cos(a), (20, 14, 26), JACK, "a man in it", 440, 1130)
    for q in W.fibonacci(18):
        fill(w, c + f * 158 + q * 26, q, W.tangent_pair(q)[0], (18, 10, 18), ROAD, "a man in it", 440, 1130)
    for i in range(15):                                                      # with a frill
        g = math.tau * i / 15
        o = s * math.cos(g) + f * math.sin(g)
        for m in range(2):
            fill(w, c - UP * (150 + 24 * m) + o * (96 + 36 * m), UP + o * 0.4, o, (40 + 12 * m, 11, 62), (W.BLUE, BOX)[m], "a man in it", 440, 1130)
    for k in range(16):                                                      # and they went up and down the road and in and out of the pub
        g = math.tau * (k + 0.5) / 16
        o = P(math.cos(g), 0, math.sin(g))
        t = P(-o[2], 0, o[0])
        if -2.3 < math.atan2(o[2], o[0]) < -1.75:
            continue
        man(w, o * 800 - UP * 560, UP, t * (1 if k % 2 else -1), (ROAD, BOX)[k % 2], 1.0 + 0.12 * (k % 3), ((0.9, 0.2), (0.7, 0.5)), 1.1, hat=ROAD if k % 3 == 0 else None, part="up and down the road")
    for i in range(64):
        g = math.tau * i / 64
        o = P(math.cos(g), 0, math.sin(g))
        for m in range(4):
            fill(w, o * (696 + 58 * m) - UP * 590, UP, o, (math.tau * (696 + 58 * m) / 64 * 0.92, 11, 54), W.BLUE if (i + m) % 2 else ROAD, "up and down the road", 440, 1130)
    wc = P(470, -545, -690)                                                  # it is not an animal
    beast(w, wc, UP, W.unit(P(-0.8, 0, -0.5)), BOX, 1.5, legs=26, neck=(48, 50), ears=16, nose=26, tail=((-40, 10), (-90, 40)), trim=ROAD, part="a weasel")
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "a man in it", "a handle", "a weasel", "limb", "a spring", "a box", "up and down the road")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -40, 0], 124),
    "him": eye([-140, 160, -1165], [-270, 110, -780], 88),
    "handle": eye([860, -200, -760], [200, -480, 0], 100),
    "above": eye([200, 1060, -400], [0, -60, 0], 108),
}
PARTS = {"nucleus": "Halfway", "membrane": "Throughtheeye", "cytoplasm": ("Ticket", "even"), "sky": "Bigtop"}
FLORA = [
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Maidenhair", "element": "Space", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Trumpet", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 1.2},
    {"species": "PassionFlower", "element": "Mass", "count": 4, "cap": 5, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("PeacockSpider", "Mass", 4), ("Ailurus", "Time", 4), ("Mouse", "Time", 3), ("Paradisaea", "Space", 4), ("ViolinBeetle", "Charge", 4))]
HIVES = []
