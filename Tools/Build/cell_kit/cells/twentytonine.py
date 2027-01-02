"""It is a wedding cake and it is older than you are.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "twentytonine"
SEED = 3300
NAME = "Nobody Has Cut It Yet"
DESCRIPTION = "She was getting dressed. She had got one shoe on. And it was twenty to nine in the morning, and a letter came, and he was not coming. So she stopped all of the clocks. And she shut the curtains. And she did not take the dress off, not ever, and she never put the other shoe on. And there was the breakfast, all laid out on a long table, for everybody. And there was the cake in the middle. And she said, leave it. So they left it. And that was a very long time ago. And it is all over cobwebs, and you can not see what it was, and there are spiders with spotty legs running in and out of it, as if something big had happened in there. And you can hear the mice behind the wall. And there are beetles, and they are a bit deaf. And a boy came to play. And she said, what do you think that is, where those cobwebs are. And he said, I can not guess what it is. And she said, it is a great cake. A bride cake. Mine. And there was a girl there, and she was ever so pretty, and she said that he had thick boots. And she had been told to say that. And round and round the table they went."
SUBJECT = "Miss Havisham in Great Expectations by Charles Dickens: the jilted bride in her yellowed wedding dress and one shoe, the clocks stopped at twenty minutes to nine, the rotting bride cake hung with cobwebs, spiders and mice, Pip and Estella at Satis House"
ORIGIN = {
    "maker": "a baker, for eleven o'clock",
    "today": "it is twenty to nine",
    "needs": "somebody with a knife",
}
CAKE, WEB, CANDLE = W.TEAMS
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
    def tier(y0, n, R, dm, part):                                             # and there was the cake in the middle
        for h in range(n):
            k = round(math.tau * R / 74)
            for i in range(k):
                a = math.tau * (i + 0.5 * (h % 2)) / k; v = P(math.cos(a), 0, math.sin(a)); p = v * R + UP * (y0 + 62 * h)
                if np.linalg.norm(p) < 452 or np.linalg.norm(p) > 1100: continue
                if v[2] < -0.28 and abs(p[0]) < 390 and abs(p[1]) < 410: continue
                fill(w, p, v, UP, (math.tau * R / k * 0.93, 13, 57), W.BLUE if h == n - 1 else CAKE if dm == CANDLE and h % 3 == 0 and i % 2 else dm, part, 446, 1130)
        for r in range(round((R - 40) / 76)):
            rr = R - 40 - 76 * r; k = max(4, round(math.tau * rr / 80)); [fill(w, P(math.cos(a) * rr, y0 + 62 * n - 14, math.sin(a) * rr), UP, P(math.cos(a), 0, math.sin(a)), (72, 13, 70), W.BLUE if r % 3 == 0 else dm, part, 446, 1130) for a in [math.tau * i / k for i in range(k)] if 452 < np.linalg.norm(P(math.cos(a) * rr, y0 + 62 * n - 14, math.sin(a) * rr)) < 1100]
        for i in range(22): a = math.tau * i / 22; v = P(math.cos(a), 0, math.sin(a)); [fill(w, v * (R + 26) + UP * (y0 + 62 * n - 40 - 34 * m * (1 + (i % 3) * 0.4)), v, UP, (44 - 8 * m, 24, 34), W.BLUE if m else dm, "it is all over cobwebs", 446, 1130) for m in range(3) if (v[2] > -0.28 or abs(v[0] * R) > 420 or abs(y0 + 62 * n) > 480) and np.linalg.norm(v * (R + 26) + UP * (y0 + 62 * n)) < 1090]
    tier(-690, 6, 800, CANDLE, "there was the cake in the middle"); tier(-318, 11, 600, CAKE, "there was the cake in the middle"); tier(420, 5, 400, CAKE, "there was the cake in the middle"); tier(740, 3, 220, CAKE, "there was the cake in the middle")
    for g in (-1, 1): man(w, P(52 * g, 935, 0), UP, W.unit(P(-0.2 * g, 0, -1)), (CANDLE, WEB)[g > 0], 0.62, ((0.4, 0.5), (0.4, 0.5)), 0.0, hat=None, part="two little people on the top") if np.linalg.norm(P(52, 1080, 0)) < 1100 else None
    for n in range(17):                                                       # it is all over cobwebs and you can not see what it was
        a = math.tau * n / 17 + 0.2; v = P(math.cos(a), 0, math.sin(a)); t0 = v * 330 + UP * 800; b0 = v * 940 + UP * (-560 + 90 * math.sin(n * 2.3)); 
        if v[2] < -0.75: continue
        for m in range(17): t = (m + 0.5) / 17; p = t0 + (b0 - t0) * t - UP * 260 * math.sin(math.pi * t) * 0.5 + v * 90 * math.sin(math.pi * t); fill(w, p, v, W.unit(b0 - t0 - UP * 130 * math.pi * math.cos(math.pi * t)), (34, 26, 78), W.BLUE if m % 3 == 0 else WEB, "it is all over cobwebs", 446, 1130) if 452 < np.linalg.norm(p) < 1095 else None
        a2 = a + math.tau / 17; v2 = P(math.cos(a2), 0, math.sin(a2))
        for r in range(5):
            t = 0.22 + 0.16 * r; q = [vv * (330 + 610 * t + 90 * math.sin(math.pi * t)) + UP * (800 - 1360 * t - 130 * math.sin(math.pi * t)) for vv in (v, v2)]
            for m in range(3): u = (m + 0.5) / 3; p = q[0] + (q[1] - q[0]) * u - UP * 26 * math.sin(math.pi * u); fill(w, p, v, W.unit(q[1] - q[0]), (24, 22, np.linalg.norm(q[1] - q[0]) / 3 * 0.9), WEB, "it is all over cobwebs", 446, 1130) if 452 < np.linalg.norm(p) < 1095 else None
    def spider(c, u, k):                                                      # and there are spiders with spotty legs
        u = W.unit(u); a, b = W.tangent_pair(u); [fill(w, c + (a * q[0] * 46 + b * q[1] * 60 + u * (40 + q[2] * 36)) * k, a * q[0] + b * q[1] + u * q[2], W.tangent_pair(W.unit(a * q[0] + b * q[1] + u * q[2]))[0], (30 * k, 13, 30 * k), WEB if q[1] < 0.6 else W.BLUE, "spiders with spotty legs", 446, 1130) for q in W.fibonacci(22)]
        for s in (-1, 1):
            for j in range(4): d = W.unit(a * s + b * (0.9 - 0.6 * j)); [fill(w, c + (d * (56 + 36 * m) + u * (52 + 46 * math.sin(m * 0.9) - 9 * m * m)) * k, u, d, (12 * k, 13, 36 * k), CANDLE if m % 2 else WEB, "spiders with spotty legs", 446, 1130) for m in range(4)]
    spider(P(-640, -90, -330), P(-0.8, 0.2, -0.5), 1.5); spider(P(420, 480, -260), P(0.5, 0.5, -0.8), 1.2); spider(P(330, -500, -760), P(0.2, 0.4, -1), 1.3); spider(P(560, -40, 460), P(0.6, 0.2, 0.7), 1.3)
    ck = P(-740, 520, -160)                                                   # and it was twenty to nine
    for i in range(24): a = math.tau * i / 24; [fill(w, ck + P(math.cos(a) * r, math.sin(a) * r, 0), P(0.4, 0, -1), P(-math.sin(a), math.cos(a), 0), (36, 22 + 12 * (r > 140), r * 0.25), CANDLE if r > 140 else W.BLUE, "she stopped all of the clocks", 446, 1130) for r in (50, 96, 142)]
    for d, L in ((P(math.sin(math.radians(240)), math.cos(math.radians(240)), 0), 3), (P(math.sin(math.radians(260)), math.cos(math.radians(260)), 0), 2)): [fill(w, ck + P(-10, 0, -32) + d * 34 * (m + 0.7), P(0.4, 0, -1), d, (15, 14, 32), WEB, "it was twenty to nine", 446, 1130) for m in range(L)]
    c = P(600, -930, -330); f = W.unit(P(-0.5, 0, -0.85)); man(w, c, UP, f, W.BLUE, 1.9, ((0.6, 0.9), (1.5, 0.4)), 0.0, hat=None, part="she did not take the dress off not ever"); hd = c + UP * 390
    for m in range(8): [fill(w, c + UP * (230 - 30 * m) + P(math.cos(b), 0, math.sin(b)) * (40 + 17 * m), P(math.cos(b), 0.5, math.sin(b)), UP - P(math.cos(b), 0, math.sin(b)) * 0.5, (30 + 9 * m, 15, 34), WEB if (j + m) % 5 == 0 else W.BLUE, "she did not take the dress off not ever", 446, 1130) for j, b in enumerate([math.tau * q / 9 for q in range(9)]) if np.linalg.norm(c + UP * (230 - 30 * m) + P(math.cos(b), 0, math.sin(b)) * (40 + 17 * m)) < 1110]
    for m in range(7): [fill(w, hd + P(34 * q, 50 - 42 * m, 56 + 10 * m), Z, UP, (32, 13, 39), WEB if m % 2 else W.BLUE, "she did not take the dress off not ever", 446, 1130) for q in (-1, 0, 1)]
    for n in range(2): c = P(-420 + 150 * n, -900, -480 - 40 * n); man(w, c, UP, W.unit(P(0.5, 0, 0.8)), (CANDLE, CAKE)[n], 1.1, ((0.4, 0.5), (0.7, 0.7)), 0.1, hat=(None, CANDLE)[n], part="and he had thick boots")
    for n in range(9): a = -math.pi / 2 + (n - 4) * 0.42; c = P(math.cos(a) * 880, -640, math.sin(a) * 600); [fill(w, c + UP * 38 * m + P(math.cos(b), 0, math.sin(b)) * 17, P(math.cos(b), 0, math.sin(b)), UP, (22, 13, 36), W.BLUE if m == 0 else CANDLE, "and there was the breakfast all laid out", 446, 1130) for m in range(4) for b in (0, 2.1, 4.2)] if np.linalg.norm(c) < 1080 else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it was twenty to nine", "she stopped all of the clocks", "spiders with spotty legs", "she did not take the dress off not ever", "and he had thick boots", "and there was the breakfast all laid out", "two little people on the top", "limb")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "her": eye([760, -520, -1060], [220, -420, 0], 84),
    "clock": eye([-980, 460, -640], [-120, 220, 0], 84),
    "above": eye([420, 980, -520], [0, 160, 0], 94),
}
PARTS = {"nucleus": "Clocks", "membrane": "Webs", "cytoplasm": ("Fork", "even"), "sky": "Witheverything"}
FLORA = [
    {"species": "Pomegranate", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.58},
    {"species": "GarlicScape", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fig", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Pitaya", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Argusianus", "Space", 4), ("Quetzal", "Time", 4), ("Cassida", "Mass", 3), ("Caprella", "Charge", 4), ("ViolinBeetle", "Mass", 4))]
HIVES = []
