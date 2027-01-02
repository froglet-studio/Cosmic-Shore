"""It is under the river and they have got the best plates out.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "therewasabandaswell"
SEED = 3245
NAME = "The Band Had to Play Quite Loud"
DESCRIPTION = "They were digging a tunnel and it was under the river, and nobody had ever done one of those. And they had a big iron thing to do it in, with thirty six little rooms, and there was a man in each one, digging out his own bit of the front. And it was horrible, and it dripped, and it smelt. And one day the river came in. It just came in. And they got a boat and they went out on the top and dropped bags of clay on the hole. And everybody was frightened of it after that. So he said, I know, we will have a dinner in it. And they put up red curtains, all down the arches, and they had candles, and fifty important people came in their best clothes. And there was a band, it was soldiers with trumpets. And all the men who did the digging had a table of their own, round the corner. And there was the river, it was right there on top of them. And in two months it came in again."
SUBJECT = "The banquet in the Thames Tunnel, 10 November 1827: Marc and Isambard Kingdom Brunel's dinner under the river between floods, the brick double arches hung with crimson, the tunnelling shield with its thirty-six cells, the band of the Coldstream Guards"
ORIGIN = {
    "maker": "a man who thought a nice dinner would help",
    "today": "there is some of the river in the soup",
    "needs": "it not to come in again",
}
RIVER, CURTAIN, BRICK = W.TEAMS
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
    def arch(cx, R, z, n, th, dep, col, part, a0=-0.62, a1=math.pi + 0.62):
        for i in range(n):
            a = a0 + (a1 - a0) * i / (n - 1); v = P(math.cos(a), math.sin(a), 0); p = P(cx, 0, z) + v * R
            if 460 < np.linalg.norm(p) < 1112: fill(w, p, v, Z, ((a1 - a0) * R / (n - 1) * 0.94, th, dep), col(i), part, 446, 1130)
    for m in range(13):                                                      # it was arches all the way along
        z = -330 + 78 * m; rib = m % 3 == 0
        arch(0, 520 if rib else 545, z, 27, 26 if rib else 15, 73, lambda i: W.BLUE if (rib and i % 4 == 0) or (i * 3 + m) % 14 == 0 else BRICK, "they were digging a tunnel and it was under the river")
        if m < 9 and m % 2 == 0:
            for e in (-1, 1): arch(e * 0, 760, z + 39, 0 or 2, 13, 13, lambda i: BRICK, "they were digging a tunnel and it was under the river") if False else None
    for i in range(34):                                                      # and the front of it
        a = -0.62 + (math.pi + 1.24) * i / 33; v = P(math.cos(a), math.sin(a), 0)
        for k in range(2): fill(w, v * (580 + 76 * k) - Z * 370, -Z, v, (580 * 4.38 / 33 * (0.92 + 0.12 * k), 40, 72), W.BLUE if k and i % 5 == 0 else BRICK if (i + k) % 3 else CURTAIN, "they were digging a tunnel and it was under the river", 446, 1130)
    for e in (-1, 1):                                                        # they put up red curtains
        for k in range(9):
            for m in range(11):
                t = m / 10; x = e * (470 - 40 * k * (1 - math.sin(math.pi * min(1, t * 0.62)) * 0.75)); y = 400 - 74 * m - 1.1 * k * k; p = P(x, y, -410 - 14 * (k % 2))
                if math.hypot(x, y) < 330 and abs(y) < 330 or np.linalg.norm(p) < 480: continue
                fill(w, p, -Z + X * 0.5 * (-1) ** k, UP, (38, 26, 70), W.BLUE if m == 10 else BRICK if m == 7 else CURTAIN, "they put up red curtains all down the arches", 446, 1130)
    for i in range(17): x = 56 * (i - 8); fill(w, P(x, 455 - 40 * abs(math.sin(i * math.pi / 4)) - 1.0 * (i - 8) ** 2, -440), -Z, UP, (54, 24, 86), W.BLUE if i % 4 == 0 else CURTAIN, "they put up red curtains all down the arches", 446, 1130)
    for k in range(9):                                                       # we will have a dinner in it
        for i in range(-2, 3): fill(w, P(44 * i, -520 - 0 * k, -760 + 62 * k), UP, Z, (42, 26, 60), W.BLUE, "they have got the best plates out", 446, 1130) if np.linalg.norm(P(44 * i, -520, -760 + 62 * k)) > 470 else None
        z = -760 + 62 * k
        for e in (-1, 1):
            fill(w, P(e * 114, -560, z), X * e, Z, (70, 14, 60), CURTAIN if k % 2 else W.BLUE, "they have got the best plates out", 446, 1130)
            if k < 8: sit(w, P(e * 210, -640, z + 10), -X * e, (RIVER, CURTAIN, BRICK)[k % 3], 1.05, ((0.8, 0.8), (0.7, 0.4 + 0.7 * (k % 3 == 0))), "fifty important people came in their best clothes")
            for g in range(5): a = math.tau * g / 5; fill(w, P(e * 58 + math.cos(a) * 14, -498, z + math.sin(a) * 14), UP, P(math.cos(a), 0, math.sin(a)), (15, 13, 18), RIVER, "they have got the best plates out", 446, 1130)
        if k % 2 == 0:
            for m in range(3): fill(w, P(0, -480 + 30 * m, z), -Z, UP, (18, 18, 28), W.BLUE if m < 2 else BRICK, "they had candles", 446, 1130)
            for g in (-1, 1): fill(w, P(34 * g, -440, z), -Z, UP, (13, 13, 34), W.BLUE, "they had candles", 446, 1130); fill(w, P(34 * g, -408, z), -Z, UP, (13, 13, 26), BRICK, "they had candles", 446, 1130)
    for n in range(5):                                                       # and there was a band
        x = -720 + 0 * n; c = P(-560 - 74 * (n % 2), -720 + 50 * (n % 2), -540 + 92 * n); f = W.unit(P(0.75, 0, -0.5)); c = c * min(1, 1040 / np.linalg.norm(c)); man(w, c, UP, f, CURTAIN, 1.15, ((0.9, 1.0), (0.9, 0.9)), 0.0, hat=W.BLUE, part="there was a band and it was soldiers with trumpets")
        for m in range(4): q = c + UP * 208 + f * (70 + 40 * m); [fill(w, q + (np.cross(UP, f) * math.cos(b) + UP * math.sin(b)) * (10 + 5 * m * m), np.cross(UP, f) * math.cos(b) + UP * math.sin(b), f, (14 + 6 * m, 13, 38), W.BLUE if m == 3 else BRICK, "there was a band and it was soldiers with trumpets", 446, 1130) for b in (0.3, 2.4, 4.5)]
    for i in range(6):                                                       # there was a man in each one
        for m in range(4):
            x, y = 150 * (i - 2.5), 170 * (m - 1.5); z = 780
            if math.hypot(x, y) > 520 or np.linalg.norm(P(x, y, z + 40)) > 1040: continue
            for (dx, dy, sx, sy) in ((-72, 0, 16, 160), (0, -80, 136, 16)): fill(w, P(x + dx, y + dy, z), -Z, UP, (sx, 90, sy), W.BLUE if (i + m) % 3 == 0 else RIVER, "it was a big iron thing with thirty six little rooms", 446, 1130)
            man(w, P(x, y - 72, z), UP, Z, (BRICK, CURTAIN)[(i + m) % 2], 0.6, ((0.8, 1.0), (0.8, 0.6)), 0.1, hat=W.BLUE, part="there was a man in each one digging")
    for i in range(-15, 16):                                                 # there was the river right there on top of them
        for k in range(-14, 15):
            x, z = 66 * i, 66 * k; h = 690 + 0.00016 * x * x + 24 * math.sin(0.014 * z + 0.008 * x); p = P(x, h, z)
            if np.linalg.norm(p) < 1112 and (i * 2 + k * 3) % 8: fill(w, p, UP + Z * 0.3 * math.cos(0.014 * z + 0.008 * x), X, (62, 34, 62), W.BLUE if (i + k * 2) % 7 == 0 else RIVER, "the river was right there on top of them", 446, 1130)
    bt = P(230, 800, -480)                                                   # they got a boat and dropped bags of clay on the hole
    for i in range(-4, 5):
        for m in range(2):
            for g in (-1, 1): fill(w, bt + X * 40 * i + UP * (2.0 * i * i + 32 * m) + Z * g * (46 - 1.6 * i * i + 6 * m), Z * g, X, (30, 15, 38), W.BLUE if m else BRICK, "they got a boat and dropped bags of clay on the hole", 446, 1130)
    man(w, bt + P(-40, 20, 0), UP, -Z, CURTAIN, 0.85, ((0.6, 0.4), (0.6, 0.4)), 0.1, hat=W.BLUE, part="they got a boat and dropped bags of clay on the hole")
    for i in range(6): ball(P(330 + 14 * math.sin(2 * i), 740 - 0 * i, -560) + P(60 * (i % 3), -26 * (i // 3) + 30, 0), 26, BRICK, "they got a boat and dropped bags of clay on the hole", 16, 13)
    for n in range(9):                                                       # and it dripped
        x = -330 + 82 * n; y0 = 420 - 0.0011 * x * x
        for m in range(3): q = P(x + 20 * math.sin(3 * n), y0 - 40 - 74 * m - 20 * (n % 3), -520 - 20 * (n % 2)); fill(w, q, -Z, UP, (15 - m, 14, 44), RIVER, "it dripped", 446, 1130) if np.linalg.norm(q) > 540 else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "they had candles", "they have got the best plates out", "fifty important people came in their best clothes", "there was a band and it was soldiers with trumpets", "they got a boat and dropped bags of clay on the hole", "limb", "it dripped", "they put up red curtains all down the arches", "there was a man in each one digging", "it was a big iron thing with thirty six little rooms", "they were digging a tunnel and it was under the river", "the river was right there on top of them")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "table": eye([0, -300, -1310], [0, -460, -300], 78),
    "band": eye([420, -260, -1230], [-240, -360, -200], 84),
    "river": eye([980, 480, -720], [60, 330, 0], 96),
}
PARTS = {"nucleus": "Crockery", "membrane": "Chandeliers", "cytoplasm": ("Ancientgames", "even"), "sky": "Culvert"}
FLORA = [
    {"species": "GiantPad", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Calla", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Grapevine", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Papyrus", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.55},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Catfish", "Charge", 4), ("Crocodile", "Mass", 2), ("WaterBug", "Time", 4), ("Heron", "Space", 4), ("Manatee", "Time", 2))]
HIVES = []
