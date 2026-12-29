"""It has gone round the hill three times and there is still some left.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hewentfishingonasunday"
SEED = 3205
NAME = "It Was Only Little When He Threw It Down There"
DESCRIPTION = "He was meant to be in church and he went fishing. And he did not catch a fish. He caught a thing. And it was only as long as your finger and it had got holes down the side of its face, nine of them. And he did not want it so he threw it down the well. And then he went to a war and he forgot. And it did not forget, it just got big. And then it came out. And it went round the hill, and it could go round the hill three times, and you can still see the marks. And it drank all the milk from nine cows every day, out of a big stone trough, and if there was not enough it pulled up the trees. And when he came home he said, oh. And a lady told him to put spikes on his armour, and to stand in the river. And it squeezed him, and the harder that it squeezed the more it got cut, and the bits got washed away so they could not join up. So never throw it down the well. You should put it back where you got it from."
SUBJECT = "The Lambton Worm, County Durham legend, wrapped round the hill, thrown down a well, milk trough, spiked armour in the river Wear"
ORIGIN = {
    "maker": "somebody who was meant to be in church",
    "today": "it has come out of the well",
    "needs": "all the milk",
}
WORM, HILL, TROUGH = W.TEAMS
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
    """A thick thing with a bend in it. bands says what colour it is, by how far along and which plate round."""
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
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, 16, L[-1] / m * 0.88), dom if bands is None else bands(u, e), part, 448.0, 1150.0)


def sit(w, c, f, dom, k, arms, part, face=True):
    """Somebody sitting down, legs over the edge. c is the seat."""
    f = W.unit(np.array(f, float))
    s = np.cross(UP, f)
    w.part = part
    T.limb(w, [c + UP * 12 * k, c + UP * 46 * k, c + UP * 84 * k], 27 * k, dom, 20 * k)
    for j, e in enumerate((-1, 1)):
        T.limb(w, [c + s * 15 * k * e + UP * 12 * k, c + (s * 17 * e + f * 58) * k + UP * 12 * k, c + (s * 18 * e + f * 66) * k - UP * 52 * k], 13 * k, dom, 19 * k)
        x, y = arms[j]
        T.limb(w, [c + (s * 30 * e + UP * 78) * k, c + (s * 44 * e + f * 26 * x + UP * (62 + 34 * y)) * k, c + (s * 44 * e + f * 66 * x + UP * (76 + 66 * y)) * k], 10 * k, dom, 18 * k)
    hd = c + UP * 124 * k + f * 3 * k
    for q in W.fibonacci(34):
        w.plate(hd + q * 29 * k, q, W.tangent_pair(q)[0], (17 * k, 11, 17 * k), W.BLUE if q @ f > 0.2 else dom)
    for e in (-1, 1):
        w.plate(hd + (f * 31 + s * 11 * e + UP * 5) * k + f * 6, f, s, (9 * k, 11, 9 * k), dom)
    return hd


def build(w):
    P = lambda a, b, c: np.array([a, b, c], float)

    def ball(c, R, dom, part, s=42, th=13, col=None, keep=None):
        R = np.array(R if hasattr(R, "__len__") else (R, R, R), float)
        for q in W.fibonacci(max(8, int(12.6 * (R.mean() / s) ** 2))):
            if keep is None or keep(q):
                fill(w, c + q * R, q / R, W.tangent_pair(W.unit(q / R))[0], (s * 0.94, th, s * 0.94), col(q) if col else dom, part, 446, 1130)

    def rod(a, b, size, dom, part, step=44, band=0):
        a, b = np.array(a, float), np.array(b, float)
        L = np.linalg.norm(b - a)
        d = (b - a) / L
        k = max(1, round(L / step))
        n = Z if abs(d[2]) < 0.8 else UP
        for i in range(k):
            fill(w, a + d * L * (i + 0.5) / k, n, d, (size, size, L / k * 0.92), W.BLUE if band and i % band == band - 1 else dom, part, 446, 1130)

    def disc(c, n, R, dom, part, s=46, th=11, col=None):
        n = W.unit(np.array(n, float))
        a, b = W.tangent_pair(n)
        m = max(1, round(R / s))
        for h in range(m + 1):
            rr = R * h / m
            k = max(1, round(math.tau * rr / s))
            for i in range(k):
                v = a * math.cos(math.tau * i / k) + b * math.sin(math.tau * i / k)
                fill(w, c + v * rr, n, np.cross(n, v) if h else a, (s * 0.92, th, math.tau * rr / k * 0.92 if h else s), col(h / m) if col else dom, part, 446, 1130)
    def hy(r): return -905 + 500 * max(0, 1 - r / 800) ** 0.8                 # and it went round the hill
    for m in range(17):
        r = 790 - 45 * m
        if r < 90: break
        n = max(6, round(math.tau * r / 74)); y = hy(r)
        for i in range(n):
            a = math.tau * (i + 0.5 * (m % 2)) / n; v = P(math.cos(a), 0, math.sin(a)); p = v * r + UP * y
            if 500 < np.linalg.norm(p) < 1112:
                fill(w, p, UP + v * 0.75, UP * 0.75 - v, (math.tau * r / n * 0.92, 22, 52), W.BLUE if (3 * i + 5 * m) % 17 == 0 else HILL, "it went round the hill", 446, 1130)
    pts = []; rad = []                                                       # it could go round the hill three times
    for i in range(64):
        t = i / 63; a = 0.9 - math.tau * 2.55 * t
        r = 800 - 330 * t; pts.append(P(math.cos(a) * r, hy(r) + 78, math.sin(a) * r)); rad.append(18 + 44 * min(1, t * 2.2))
    a1 = 0.9 - math.tau * 2.55
    for i in range(1, 45):                                                   # and then it was big and it looked at him
        t = i / 44; a = a1 - 4.7 * t; r = 470 + 120 * math.sin(math.pi * t) + 90 * t * t
        pts.append(P(math.cos(a) * r, hy(470) + 78 + 800 * t ** 1.1, math.sin(a) * r)); rad.append(64 + 14 * t)
    e = pts[-1]; tip = e + P(-70, 10, -190); pts.append((e + tip) / 2 + UP * 60); rad.append(84)
    tube(w, pts, rad, WORM, "it could go round the hill three times", 11, 58, lambda t, g: W.BLUE if g in (3, 4) or int(t) % 3 == 2 else WORM)
    f = W.unit(P(-0.6, -0.4, -0.9)); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); h = tip          # nine holes down the side of its face
    ball(h, (124, 104, 150), WORM, "it had got holes down the side of its face", 54, 15)
    for i in range(6):
        for g in (-1, 1):
            fill(w, h + f * (110 + 40 * i) + u * 34 + s * g * (52 - 5 * i), u + s * g * 0.6, f, (66 - 6 * i, 24, 42), W.BLUE if i == 5 else WORM, "it had got holes down the side of its face", 446, 1130)
            fill(w, h + f * (90 + 40 * i) - u * (66 + 15 * i) + s * g * (46 - 5 * i), -u + s * g * 0.6, f, (60 - 6 * i, 22, 42), W.BLUE if i == 5 else WORM, "it had got holes down the side of its face", 446, 1130)
            fill(w, h + f * (110 + 40 * i) + u * 2 + s * g * (76 - 7 * i), s * g, u, (15, 13, 40), W.BLUE, "it had got holes down the side of its face", 446, 1130)
    for g in (-1, 1):
        ball(h + s * g * 84 + u * 74 + f * 60, 38, TROUGH, "it had got holes down the side of its face", 20, 13, lambda q: W.BLUE if q[1] > 0.6 else TROUGH)
        for i in range(9):
            fill(w, h + s * g * 122 - f * (10 + 34 * i) - u * (10 + 0.8 * i * i), s * g, u, (20, 28, 34), HILL if i % 2 else W.BLUE, "it had got holes down the side of its face", 446, 1130)
    tr = P(-250, -850, -640)                                                 # it drank all the milk out of a big stone trough
    for i in range(-4, 5):
        for g in (-1, 1): fill(w, tr + X * 46 * i + Z * 62 * g + UP * 34, Z * g, UP, (44, 24, 84), W.BLUE if i % 4 == 0 else TROUGH, "it drank all the milk", 446, 1130)
        fill(w, tr + X * 46 * i + UP * 46, UP, X, (92, 14, 42), W.BLUE, "it drank all the milk", 446, 1130)
    for g in (-1, 1): fill(w, tr + X * 212 * g + UP * 34, X * g, UP, (124, 24, 84), TROUGH, "it drank all the milk", 446, 1130)
    for n, (x, z) in enumerate(((-640, -560), (-790, -330), (-520, -770), (640, 330), (-330, 800))):      # from nine cows every day
        c = P(x, -775, z); q = np.linalg.norm(c); c = c * min(1, 1050 / q)
        beast(w, c, UP, W.unit(P(-x * 0.6 - 150, 0, -z - 300)), TROUGH, 1.35, legs=44, neck=(34, 6), ears=12, nose=28, tail=((-14, -16), (-18, -46)), horns=None, trim=W.BLUE, part="nine cows every day", head_turn=0.0)
    c = P(430, -860, -640); fk = W.unit(P(-0.35, 0, 0.75)); k = 2.0           # to put spikes on his armour, and to stand in the river
    man(w, c, UP, fk, TROUGH, k, ((0.4, 1.4), (0.8, 0.6)), 0.4, hat=W.BLUE, part="a lady told him to put spikes on his armour")
    for i in range(34):
        a = i * W.GOLDEN; y = 96 + 80 * ((i * 0.7549) % 1); v = P(math.cos(a), 0.15, math.sin(a))
        fill(w, c + UP * y * k + v * 54 * k, UP, v, (15, 15, 46), W.BLUE, "a lady told him to put spikes on his armour", 446, 1130)
    sd = c + UP * k * 205 + fk * 60 + np.cross(UP, fk) * 90
    for i in range(6): fill(w, sd + UP * (30 + 44 * i), fk, UP, (30 - 3 * i, 14, 42), W.BLUE if i else HILL, "a lady told him to put spikes on his armour", 446, 1130)
    for i in range(44):                                                      # the bits got washed away
        for j in range(-2, 3):
            t = i / 43; x = -330 + 1180 * t; z = -830 + 520 * t * t + 44 * j + 34 * math.sin(6 * t)
            p = P(x, -900 + 12 * math.sin(i * 1.1 + j), z)
            if np.linalg.norm(p) < 1112: fill(w, p, UP, P(1, 0, 0.9 * t), (40, 16, 30), W.BLUE if (i + j) % 3 else WORM, "the bits got washed away", 446, 1130)
    wl = P(730, -800, 60)                                                    # so never throw it down the well
    for m in range(5):
        for i in range(14):
            a = math.tau * (i + 0.5 * (m % 2)) / 14; v = P(math.cos(a), 0, math.sin(a)); p = wl + v * 104 + UP * (44 * m - 40)
            if np.linalg.norm(p) < 1112: fill(w, p, v, UP, (43, 30, 40), W.BLUE if (i + m) % 5 == 0 else TROUGH, "never throw it down the well", 446, 1130)
    for g in (-1, 1): rod(wl + Z * 112 * g + UP * 150, wl + Z * 112 * g + UP * 380, 26, HILL, "never throw it down the well", 46)
    for g in (-1, 1):
        for i in range(-3, 4): fill(w, wl + UP * 392 + X * g * 52 + Z * 44 * i, UP + X * g * 0.8, X - UP * 0.8 * g, (42, 16, 128), HILL if i % 2 else W.BLUE, "never throw it down the well", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it had got holes down the side of its face", "a lady told him to put spikes on his armour", "limb", "it drank all the milk", "nine cows every day", "it could go round the hill three times", "never throw it down the well", "it went round the hill", "the bits got washed away")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "him": eye([200, -480, -1270], [260, -560, -300], 84),
    "head": eye([-980, 560, -620], [-100, 420, -200], 92),
    "well": eye([1060, -300, -520], [400, -480, 0], 94),
}
PARTS = {"nucleus": "Bearfishing", "membrane": "Tussock", "cytoplasm": ("Drop", "even"), "sky": "Thatisabigone"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Hare", "Time", 4), ("Swift", "Space", 4), ("Bee", "Mass", 3))]
HIVES = []
