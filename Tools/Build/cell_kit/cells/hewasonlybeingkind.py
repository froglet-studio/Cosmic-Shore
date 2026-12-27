"""He gave it away and now it is not worth anything.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hewasonlybeingkind"
SEED = 3219
NAME = "He Was Only Being Kind"
DESCRIPTION = "He was the richest person that there has ever been. And he went on a trip, and it was across the whole desert, and he took sixty thousand people. And there were a hundred camels, and every one had got a big bag of gold, and there were five hundred people in the front and each one had got a gold stick. And if it was a Friday and there was not a church, then he built one, and then they went on. And when he got to the big city he gave it to everybody. He gave some to the man at the gate, and he gave some to the lady with the oranges, and he just kept on. And then everybody had got gold. And so it was not special. And a loaf of bread was hundreds. And it was like that for twelve years, and he did not mean it. And on the way home he had to borrow some. And somebody drew a map, and all of the bottom of it is just sand, and he is sat there in the middle with a crown on, holding a big gold ball, and he is looking at it."
SUBJECT = "Mansa Musa of Mali crosses the Sahara with a hundred camels loaded with gold and gives away so much in Cairo that it loses its value, the Catalan Atlas"
ORIGIN = {
    "maker": "all of the gold in the world",
    "today": "he is still giving it away",
    "needs": "somebody to say that is enough",
}
GOLD, HIM, SAND = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    N = 27                                                                   # and he went on a trip, and it was across the whole desert
    def way(t): 
        a = -2.0 + 2.25 * math.tau * t; r = 900 - 300 * t; return P(math.cos(a) * r, -640 + 1010 * t ** 1.05, math.sin(a) * r)
    for i in range(150):
        t = i / 149; p = way(t); d = W.unit(way(min(1, t + 0.004)) - way(max(0, t - 0.004))); o = W.unit(P(p[0], 0, p[2]))
        for k in range(-2, 3):
            q = p + o * 58 * k + UP * (12 * math.sin(0.55 * i + k) - 46)
            if 500 < np.linalg.norm(q) < 1112 and i % 1 == 0: fill(w, q, UP + d * 0.35 * math.cos(0.55 * i + k), o, (np.linalg.norm(way(1 / 149) - way(0)) * 0.9, 11.5, 55), W.BLUE if (i + k) % 6 == 0 else SAND, "it was across the whole desert", 446, 1130)
            if abs(k) < 2 and i % 2 == 0:
                q2 = q - UP * (54 + 30 * math.cos(i * 1.7 + k)); fill(w, q2, UP, o, (76, 14, 50), W.BLUE if (i + k) % 7 == 0 else SAND, "it was across the whole desert", 446, 1130)
    for n in range(N):                                                       # there were a hundred camels
        t = 0.015 + 0.955 * n / N; p = way(t); d = W.unit(way(t + 0.004) - way(t - 0.002)); o = W.unit(P(p[0], 0, p[2])); u = W.unit(UP - d * d[1])
        k = 1.05 - 0.25 * t; c = p + u * 60 * k
        if n % 3 == 2:                                                       # and each one had got a gold stick
            man(w, p - UP * 30, UP, W.unit(d * P(1, 0, 1)), HIM, 0.92, ((0.4, 1.2), (0.5, 0.2)), 0.35, hat=W.BLUE, part="there were five hundred people in the front")
            rod(p + o * 34 - UP * 20 + d * 30, p + o * 34 + UP * 190 + d * 30, 14, GOLD, "each one had got a gold stick", 40); continue
        beast(w, c, UP, W.unit(d * P(1, 0.4, 1)), HIM, k, legs=60, neck=(34, 52), ears=9, nose=30, tail=((-14, -8), (-18, -34)), horns=None, trim=W.BLUE, part="there were a hundred camels", head_turn=0.0)
        ball(c + UP * 62 * k, (30 * k, 34 * k, 30 * k), HIM, "there were a hundred camels", 13, 13)
        for g in (-1, 1): ball(c + o * g * 52 * k + UP * 10, (28 * k, 38 * k, 34 * k), GOLD, "every one had got a big bag of gold", 16, 13, lambda q: W.BLUE if q[1] > 0.7 else GOLD)
    tp = P(0, 640, -120)                                                     # he is sat there in the middle with a crown on
    for m in range(4):
        r = 250 - 36 * m; n = round(math.tau * r / 66)
        for i in range(n):
            a = math.tau * (i + 0.5 * (m % 2)) / n; v = P(math.cos(a), 0, math.sin(a)); p = tp + v * r + UP * (-70 + 34 * m)
            if np.linalg.norm(p) > 500: fill(w, p, v + UP * 0.6, UP - v * 0.6, (math.tau * r / n * 0.92, 30, 48), W.BLUE if i % 4 == 0 else GOLD if m % 2 else SAND, "he is sat there in the middle", 446, 1130)
    f = W.unit(P(0.25, 0, -1)); s = np.cross(UP, f)
    for i in range(-2, 3):
        for m in range(6): 
            p = tp - f * 100 + s * 44 * i + UP * (40 + 48 * m)
            if np.linalg.norm(p) < 1112 and not (abs(i) == 2 and m == 5): fill(w, p, f, UP, (42, 22, 46), W.BLUE if abs(i) == 2 else GOLD, "he is sat there in the middle", 446, 1130)
    h = sit(w, tp + UP * 50, f, HIM, 2.0, ((0.9, 0.95), (0.6, 0.3)), "he was the richest person that there has ever been")
    for i in range(9):
        a = math.tau * i / 9; fill(w, h + UP * 72 + P(math.cos(a), 0, math.sin(a)) * 48, P(math.cos(a), 0, math.sin(a)), UP, (32, 14, 66 if i % 2 else 44), GOLD, "with a crown on", 446, 1130)
    for i in range(3):
        for m in range(3): fill(w, tp + UP * (50 - 30 * m) + f * (100 + 12 * m) + s * 60 * (i - 1), f + UP * 0.4, UP, (54, 15, 48), W.BLUE if (i + m) % 2 else HIM, "he was the richest person that there has ever been", 446, 1130)
    gb = tp + f * 220 + UP * 250 - s * 130                                    # holding a big gold ball
    ball(gb, 66, GOLD, "holding a big gold ball, and he is looking at it", 34, 14, lambda q: W.BLUE if abs(q[1]) < 0.12 else GOLD)
    for i in range(150):                                                     # and he just kept on
        a = i * W.GOLDEN; t = (i * 0.7549) % 1; r = 480 + 60 * t + 50 * math.sin(i)
        p = P(math.cos(a) * r, 560 - 1130 * t, math.sin(a) * r)
        if 480 < np.linalg.norm(p) < 1112:
            v = W.unit(P(math.sin(2.1 * i), math.cos(1.7 * i), math.sin(1.3 * i))); x, y = W.tangent_pair(v)
            fill(w, p, v, x, (40, 13, 40), W.BLUE if i % 5 == 0 else GOLD, "he gave it to everybody", 446, 1130); fill(w, p, v, x + y, (40, 13, 40), GOLD, "he gave it to everybody", 446, 1130)
    for m in range(9):                                                       # then everybody had got gold, and so it was not special
        r = 430 - 46 * m; y = -860 + 38 * m
        if r < 40: break
        n = max(5, round(math.tau * r / 54))
        for i in range(n):
            a = math.tau * i / n + m; v = P(math.cos(a), 0, math.sin(a)); p = v * r + UP * (y + 10 * math.sin(3 * i))
            if 470 < np.linalg.norm(p) < 1112: fill(w, p, UP + v * (0.6 + 0.4 * math.sin(2 * i)), UP * 0.6 - v, (50, 15, 50), W.BLUE if (i * 3 + m) % 5 == 0 else GOLD, "it was not special", 446, 1130)
    for (x, z, rr) in ((-560, -560, 1), (560, -590, 0), (-60, -850, 1), (300, -800, 0)):      # he gave some to the lady with the oranges
        c = P(x, -880, z); c = c * min(1, 1050 / np.linalg.norm(c)); man(w, c, UP, W.unit(P(-x, 0, -z)), W.BLUE, 1.25, ((0.3, 1.4), (0.8, 0.9)), 0.2, hat=HIM if rr else SAND, part="he gave some to the lady with the oranges")
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "holding a big gold ball, and he is looking at it", "with a crown on", "he was the richest person that there has ever been", "he is sat there in the middle", "every one had got a big bag of gold", "each one had got a gold stick", "there were a hundred camels", "there were five hundred people in the front", "limb", "he gave some to the lady with the oranges", "it was across the whole desert", "he gave it to everybody", "it was not special")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "him": eye([420, 760, -980], [0, 560, -100], 82),
    "camels": eye([-1020, -120, -780], [-240, -160, -100], 92),
    "gold": eye([260, -420, -1290], [0, -560, -200], 90),
}
PARTS = {"nucleus": "Piggybank", "membrane": "Herds", "cytoplasm": ("Coin", "even"), "sky": "Sundown"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Beetle", "Time", 4), ("Swift", "Space", 4), ("Hare", "Time", 2))]
HIVES = []
