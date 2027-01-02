"""There are thirty-six barrels and he has got a match.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hesaidhisnamewasjohn"
SEED = 3206
NAME = "He Said His Name Was John Johnson"
DESCRIPTION = "It is a cellar and it was under where the king was going to sit. And they rented it. They just rented it, like a garage. And they put in thirty-six barrels, and they put sticks on the top so it looked like firewood. And he was the one who had to stay with it because he knew about explosions. And he had got a watch so that he would know when, and he had got big boots on and a hat. And somebody sent a letter. It said, do not go to work on Tuesday. And that was meant to be nice, it was only meant for one person, but he showed it to everybody. So they went down with a lamp and they looked. And they went away, and then they came back and they looked again. And he had got the matches in his pocket. And he said, my name is John Johnson. And we do a bonfire and there is one of him on the top with my dad's old trousers on. And I had a sparkler and I wrote my name, but it was gone before I got to the end."
SUBJECT = "Guy Fawkes, Gunpowder Plot 1605, thirty-six barrels under the House of Lords, lantern, slow match, search of the cellar"
ORIGIN = {
    "maker": "some people who rented a cellar",
    "today": "they have come back to look again",
    "needs": "it to be Tuesday",
}
CELLAR, LAMP, KEG = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    for a in np.linspace(0, math.tau, 8, endpoint=False):                    # they went down with a lamp
        v = P(math.cos(a + 0.39), 0, math.sin(a + 0.39))
        for m in range(17): fill(w, v * 468 + UP * (-380 + 47 * m), v, UP, (46, 46, 46), W.BLUE if m % 8 == 0 else LAMP, "they went down with a lamp and they looked", 446, 1130)
    for m, (r, y, s0) in enumerate(((500, -420, 44), (470, -462, 40), (505, 420, 44), (440, 470, 52), (360, 520, 52), (270, 564, 50), (180, 604, 48))):
        n = round(math.tau * r / 70)
        for i in range(n):
            a = math.tau * i / n; v = P(math.cos(a), 0, math.sin(a)); p = v * r + UP * y
            if m in (4, 5) and i % 4 == 1: continue
            fill(w, p, v + UP * (1.2 if m > 2 else 0), UP - v * (1.2 if m > 2 else 0), (math.tau * r / n * 0.92, 30, s0 * 1.25), W.BLUE if i % 4 == 0 else LAMP, "they went down with a lamp and they looked", 446, 1130)
    for i in range(22):
        a = math.tau * i / 22; p = P(math.cos(a) * 170, 800 + math.sin(a) * 170, 0)
        fill(w, p, P(math.cos(a), math.sin(a), 0), P(-math.sin(a), math.cos(a), 0), (40, 34, 52), W.BLUE if i % 5 == 0 else LAMP, "they went down with a lamp and they looked", 446, 1130)
    def keg(c, d, k, n0):                                                    # they put in thirty-six barrels
        d = W.unit(d); x, y = W.tangent_pair(d)
        for m in range(6):
            r = k * (74 + 16 * math.sin(math.pi * (m + 0.5) / 6))
            for i in range(12):
                a = math.tau * i / 12; v = x * math.cos(a) + y * math.sin(a); p = c + d * (m - 2.5) * 40 * k + v * r
                if 480 < np.linalg.norm(p) < 1114: fill(w, p, v, d, (math.tau * r / 12 * 0.93, 13 + 6 * (m in (1, 4)), 37 * k), (W.BLUE if n0 % 2 else LAMP) if m in (1, 4) else KEG, "they put in thirty-six barrels", 446, 1130)
        for e in (-1, 1):
            for i in range(-2, 3):
                hh = math.sqrt(max(0.05, 1 - (i / 2.6) ** 2)) * 66 * k; p = c + d * e * 116 * k + x * i * 27 * k
                if 480 < np.linalg.norm(p) < 1114: fill(w, p, d * e, y, (25 * k, 14, 2 * hh), W.BLUE if i == 0 else KEG, "they put in thirty-six barrels", 446, 1130)
    num = 0
    for ring, (R, y, cnt) in enumerate(((800, -690, 16), (700, -500, 12))):
        for i in range(cnt):
            a = math.tau * (i + 0.5 * ring) / cnt; v = P(math.cos(a), 0, math.sin(a))
            if ring == 1 and v[2] < -0.75: continue
            if ring == 0 and v[2] < -0.9: continue
            keg(v * R + UP * y, v, 1.0, num); num += 1
    for i in range(4): keg(P(-330 + 220 * i, -810, 560), P(0, 0, 1), 0.9, i)
    for i in range(3): keg(P(-600 + 0 * i, -800 + 0 * i, -480 + 0 * i) if i == 0 else P(660, -790, -430) if i == 1 else P(560, -640, -620), (UP, UP, P(-1, 0, 0.5))[i], 0.95, i)
    for i in range(46):                                                      # and they put sticks on the top so it looked like firewood
        a = i * W.GOLDEN; r = 610 + 200 * ((i * 0.7549) % 1); p = P(math.cos(a) * r, -375 - 0.0 * i + 24 * (i % 3), math.sin(a) * r)
        if p[2] < -430 or not 560 < np.linalg.norm(p) < 1112: continue
        fill(w, p, UP, P(math.cos(2.7 * i), 0.1, math.sin(2.7 * i)), (24, 24, 190), W.BLUE if i % 4 == 0 else CELLAR, "it looked like firewood", 446, 1130)
    for b in range(6):                                                       # it is a cellar and it was under where the king was going to sit
        a = math.tau * b / 6; v = P(math.cos(a), 0, math.sin(a))
        for m in range(30):
            t = m / 29
            p = v * (985 - 560 * max(0, t - 0.55) ** 1.4 * 2.2) + UP * (-470 + 1370 * t ** 0.9)
            q = np.linalg.norm(p); p = p * min(1, 1090 / q)
            for g in (-1, 0, 1): 
                pp = p + np.cross(UP, v) * 48 * g
                if np.linalg.norm(pp) < 1114: fill(w, pp, v, UP - v * max(0, t - 0.5) * 1.6, (46, 40 + 16 * (g == 0), 50), W.BLUE if (m + g) % 6 == 0 else CELLAR, "it was under where the king was going to sit", 446, 1130)
    for i in range(-13, 14):
        for k in range(-13, 14):
            p = P(66 * i, -905, 66 * k)
            if np.linalg.norm(p) < 1112 and (i % 2 or k % 4): fill(w, p, UP, Z, (62, 20, 62), W.BLUE if (i + 2 * k) % 7 == 0 else CELLAR, "they just rented it", 446, 1130)
    th = P(0, 985, 60)                                                       # the king's chair
    for i in range(-2, 3):
        fill(w, th + P(38 * i, 0, 0), UP, Z, (36, 22, 130), W.BLUE if i % 2 else CELLAR, "where the king was going to sit", 446, 1130)
        fill(w, th + P(38 * i, 44, 60), Z, UP, (36, 22, 80 - 14 * abs(i)), LAMP if i == 0 else CELLAR, "where the king was going to sit", 446, 1130)
    c = P(-300, -885, -600); f = W.unit(P(0.75, 0, 0.35)); k = 2.05           # he was the one who had to stay with it
    man(w, c, UP, f, CELLAR, k, ((0.75, 0.45), (0.9, 0.65)), 0.35, part="he said his name was John Johnson")
    h = c + UP * 186 * k; s = np.cross(UP, f)
    for m, (r0, r1) in enumerate(((50, 26), (78, 26))):
        n = 12 + 6 * m
        for i in range(n):
            a = math.tau * i / n; v = f * math.cos(a) + s * math.sin(a)
            fill(w, h + UP * 26 * k + v * (r0 + 14), UP, v, (math.tau * (r0 + 14) / n * 0.92, 15, 34), W.BLUE if m and i % 3 == 0 else CELLAR, "he had got big boots on and a hat", 446, 1130)
    for m in range(3):
        for i in range(9):
            a = math.tau * i / 9; v = f * math.cos(a) + s * math.sin(a)
            fill(w, h + UP * (62 + 34 * m) + v * (40 - 6 * m), v, UP, (28 - 4 * m, 14, 32), LAMP if m == 0 else CELLAR, "he had got big boots on and a hat", 446, 1130)
    for m in range(4):
        for i in range(-3, 4):
            v = -f * math.cos(i * 0.35) + s * math.sin(i * 0.35)
            fill(w, c + v * (64 + 16 * m) + UP * (330 - 66 * m), v, UP, (28 + 6 * m, 14, 62), W.BLUE if m == 3 or i % 3 == 0 else CELLAR, "he said his name was John Johnson", 446, 1130)
    mt = c + f * 175 + UP * 250                                              # he had got the matches in his pocket
    rod(mt - f * 60 - UP * 30, mt, 15, W.BLUE, "he had got the matches in his pocket", 36)
    for i in range(8):
        a = math.tau * i / 8; fill(w, mt + UP * 26 + P(math.cos(a), 0, math.sin(a)) * 16, P(math.cos(a), 0, math.sin(a)), UP, (16, 13, 60), LAMP if i % 2 else W.BLUE, "he had got the matches in his pocket", 446, 1130)
    fs = [mt + P(20, -130, 20), P(60, -850, -500), P(240, -860, -640), P(430, -850, -560), P(600, -700, -480)]
    tube(w, fs, [15, 15, 15, 15, 15], W.BLUE, "a bit of string that goes all the way there", 5, 40, lambda t, g: LAMP if int(t * 5) % 2 else W.BLUE)
    for (x, z, ff) in ((300, -760, P(-0.8, 0, 0.3)), (420, -690, P(-0.8, 0, 0.1))):      # and then they came back
        c2 = P(x, -790, z); c2 = c2 * min(1, 1050 / np.linalg.norm(c2)); f2 = W.unit(ff)
        man(w, c2, UP, f2, KEG, 1.35, ((0.8, 0.8), (0.3, 0.3)), 0.2, hat=W.BLUE, part="and then they came back")
    fill(w, P(210, -520, -720), Z, UP, (84, 13, 108), W.BLUE, "somebody sent a letter", 446, 1130)
    for i in range(4): fill(w, P(210, -485 - 22 * i, -734), Z, X, (13, 14, 56 - 16 * (i == 3)), CELLAR, "somebody sent a letter", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "somebody sent a letter", "he had got the matches in his pocket", "he said his name was John Johnson", "he had got big boots on and a hat", "and then they came back", "limb", "a bit of string that goes all the way there", "they went down with a lamp and they looked", "where the king was going to sit", "they put in thirty-six barrels", "it looked like firewood", "it was under where the king was going to sit", "they just rented it")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "him": eye([120, -420, -1300], [-120, -640, -400], 84),
    "up": eye([-840, -300, -920], [0, 60, 0], 96),
    "kegs": eye([1000, 160, -620], [120, -300, 0], 98),
}
PARTS = {"nucleus": "Candles", "membrane": "Masonry", "cytoplasm": ("Skyrocket", "even"), "sky": "Undercroft"}
FLORA = [
    {"species": "PussyWillow", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Peacock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.4},
    {"species": "Frond", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
    {"species": "JadeVine", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.51},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("LaceBug", "Space", 4), ("Wisp", "Charge", 4), ("Skunk", "Mass", 2), ("Lampris", "Time", 4), ("Aphrodita", "Space", 4))]
HIVES = []
