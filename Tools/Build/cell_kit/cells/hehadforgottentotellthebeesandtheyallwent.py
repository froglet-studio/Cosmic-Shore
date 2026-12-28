"""It is a very small hat and it stops the bees.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadforgottentotellthebeesandtheyallwent"
SEED = 3892
NAME = "Somebody Had to Go and Tell the Bees That He Had Died"
DESCRIPTION = "It is some bees and somebody has come to tell them something. And if anybody in the house had died you had to go and tell the bees. And you took the key of the front door, and you knocked on the hive with it, three times. And you said it quite quietly. And you said, your master is dead, and you are going to have a new one, and please do not go. And you put a bit of black on it, a ribbon. And you gave them a bit of the cake, and some of the wine. And if there was a wedding you told them that as well, and it was a white one. And if you forgot, they did not make any honey, or they all went off somewhere else. And when the queen died a man went and told hers. And he had to go to two houses."
SUBJECT = "telling the bees, English folk custom, knocking on straw skeps with the house key, black crepe ribbon on the hive, funeral cake, royal beekeeper 2022"
ORIGIN = {
    "maker": "somebody with the front door key",
    "today": "knock three times and say it quietly",
    "needs": "some of the cake, and a drop of the wine",
}
STRAW, BEES, CREPE = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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


def tube(w, pts, radii, dom, part, n=12, step=46.0, bands=None, th=16):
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
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, th, L[-1] / m * 0.88), dom if bands is None else bands(u / (len(P) - 1), e), part, 448.0, 1150.0)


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
    def rows(c, R, s, th, part, col, keep=lambda q: True, ax=UP, sx=X):         # a ball or an egg, laid in rows like bricks
        R = np.array(R, float); sz = np.cross(sx, ax); n = max(4, round(math.pi * R.mean() / s))
        for m in range(n):
            ph = math.pi * (m + 0.5) / n; k = max(4, round(math.tau * R.mean() * math.sin(ph) / s))
            for i in range(k):
                a = math.tau * (i + 0.5 * (m % 2)) / k; l = np.array([math.sin(ph) * math.sin(a), math.cos(ph), -math.sin(ph) * math.cos(a)])
                if not keep(l): continue
                g = lambda v: sx * v[0] + ax * v[1] + sz * v[2]
                e = np.array([math.cos(ph) * math.sin(a), -math.sin(ph), -math.cos(ph) * math.cos(a)]) * R; fill(w, c + g(l * R), W.unit(g(l / R)), W.unit(g(e)), (math.tau * R.mean() * math.sin(ph) / k * 0.95, th, math.pi * np.linalg.norm(e) / n * 0.96), col(l, m, i), part, 446, 1130)
    def hd(c, R, f, skin, hair, part, long=0.0):
        c = np.array(c, float); f = W.unit(np.array(f, float)); s_ = W.unit(np.cross(UP, f)); u_ = np.cross(f, s_)
        ball(c, R, skin, part, max(26, R * 0.36), 12, lambda q: hair if q @ u_ > 0.45 or q @ f < -0.05 else skin)
        [ball(c + f * R * 0.95 + s_ * R * 0.36 * e + u_ * R * 0.14, R * 0.15, W.BLUE, part, 14, 11) for e in (-1, 1)]
        [fill(w, c + f * R * (1.04 - 0.06 * abs(e)) + s_ * R * 0.17 * e - u_ * R * (0.4 - 0.07 * abs(e)), f, s_, (R * 0.12, 12, R * 0.17), W.BLUE, part, 446, 1130) for e in (-1, 0, 1)]
        if long: [tube(w, [c + s_ * e * R * 0.95 + u_ * R * 0.3, c + s_ * e * R * 1.15 - u_ * R * long * 0.5, c + s_ * e * R * (1.0 + 0.3 * long) - u_ * R * long], [R * 0.24, R * 0.28, R * 0.1], hair, part, 7, 40) for e in (-1, 1)]
    # it is the bees' house and it is made of straw, and somebody has cut a bit out so that you can see
    for r in range(15):
        y = -470 + 74 * r; t = r / 14; R = 590 * math.sqrt(max(0.0, 1 - max(0.0, (y + 60) / 660) ** 2.3)); k = max(6, round(math.tau * R / 88))
        if R < 40: continue
        for n in range(k):
            a = math.tau * (n + 0.33 * r) / k; q = P(math.cos(a) * R, y, math.sin(a) * R); 
            if q[2] < 0 and abs(q[0]) < 330 and -330 < y < 330: continue
            rb = abs(((a + math.pi / 2 + math.pi) % math.tau) - math.pi) * R < 52 or abs(math.cos(a)) > 0.985; (fill(w, q * 1.0, W.unit(P(math.cos(a), max(0, y) / 520, math.sin(a))), P(-math.sin(a), -0.12, math.cos(a)), (66, 44, math.tau * R / k * 0.9), CREPE if rb else W.BLUE if (n + r) % 6 == 0 else STRAW, "it is made of straw all the way round", 446, 1130) if 474 < np.linalg.norm(q) < 1095 else None)
    # they put a black ribbon on it
    c = P(0, 420, -500); [tube(w, [c, c + P(e * 130, 110, -40), c + P(e * 250, 20, -30), c + P(e * 130, -40, -30), c + P(e * 20, -10, -20)], [26, 40, 46, 40, 24], CREPE, "they put a black ribbon on it", 6, 44, lambda t, k: W.BLUE if k == 0 else CREPE) for e in (-1, 1)]; ball(c + P(0, 0, -40), P(48, 48, 40), CREPE, "they put a black ribbon on it", 24, 13); [fill(w, c + P(e * (40 + 26 * m), -70 - 52 * m, -30), W.unit(P(0, 0.2, -1)), W.unit(P(e * 0.45, -1, 0)), (57, 12, 52), W.BLUE if m == 3 else CREPE, "they put a black ribbon on it", 446, 1130) for e in (-1, 1) for m in range(5)]
    # that is somebody and they have got the key, and they are knocking
    FY = -760; c = P(-560, FY + 20, -560); f = W.unit(P(0.93, 0, 0.36)); man(w, c, UP, f, CREPE, 2.05, ((1.15, 1.8), (0.4, 0.4)), 0.1, part="you had to knock three times"); hd(c + UP * 402, 60, f, W.BLUE, CREPE, "you had to knock three times", False); [fill(w, c + UP * 462 + P(math.cos(b), 0, math.sin(b)) * R, UP, P(-math.sin(b), 0, math.cos(b)), (36, 14, math.tau * R / k * 0.88), CREPE, "you had to knock three times", 446, 1130) for (R, k) in ((44, 8), (82, 13)) for n in range(k) for b in [math.tau * n / k]]; [fill(w, c + UP * (486 + 36 * m) + P(math.cos(b), 0, math.sin(b)) * 50, P(math.cos(b), 0, math.sin(b)), UP, (33, 12, 33), W.BLUE if m == 0 else CREPE, "you had to knock three times", 446, 1130) for m in range(3) for b in [math.tau * n / 9 for n in range(9)]]
    q = c + UP * 370 + f * 215; [fill(w, q + P(math.cos(b) * 50, math.sin(b) * 50 - 50, -14), -Z, P(-math.sin(b), math.cos(b), 0), (21, 21, 29), BEES, "it was the front door key", 446, 1130) for b in [math.tau * n / 11 for n in range(11)]]; rod(q + P(20, 0, -14), q + P(130, 110, 0), 23, BEES, "it was the front door key", 38); [fill(w, q + P(118 + 24 * m, 60 + 24 * m, 0), -Z, W.unit(P(1, -1, 0)), (21, 19, 44), BEES, "it was the front door key", 446, 1130) for m in range(2)]
    # there is some cake, and it is for the bees
    c = P(430, FY + 40, -620); [fill(w, c + P(math.cos(b) * R, 60 + 0 * R, math.sin(b) * R), UP, P(-math.sin(b), 0, math.cos(b)), (43, 13, math.tau * R / k * 0.9), W.BLUE if n % 3 == 0 else BEES, "they had some of the cake", 446, 1130) for (R, k) in ((26, 4), (76, 11), (126, 18)) for n in range(k) for b in [math.tau * n / k]]; [fill(w, c + UP * (100 + 48 * m) + P(math.cos(b), 0, math.sin(b)) * 78, P(math.cos(b), 0, math.sin(b)), UP, (40, 19, 44), W.BLUE if m == 1 else STRAW, "they had some of the cake", 446, 1130) for m in range(2) for n in range(12) for b in [math.tau * n / 12] if not 7 < n < 10]; [fill(w, c + UP * 176 + P(math.cos(b), 0, math.sin(b)) * R, UP, P(-math.sin(b), 0, math.cos(b)), (40, 13, math.tau * R / k * 0.88), CREPE, "they had some of the cake", 446, 1130) for (R, k) in ((22, 4), (64, 10)) for n in range(k) for b in [math.tau * n / k] if not (R > 50 and 5 < n < 8)]
    # there are the bees, and they have all come out to listen
    for i in range(46):
        a = i * W.GOLDEN; y = -430 + 1230 * ((i * 0.7549) % 1); R = 730 + 170 * ((i * 0.5698) % 1); c = P(math.cos(a) * R, y, math.sin(a) * R); 
        if np.linalg.norm(c) > 1040 or (c[2] < -200 and abs(c[0]) < 520): continue
        f = W.unit(P(-c[0], 0, -c[2])); s_ = W.unit(np.cross(UP, f)); k = 1.0 + 0.5 * ((i * 0.37) % 1); [fill(w, c + f * 28 * k * (m - 2), f, UP, ((38, 52, 56, 48, 34)[m] * k, 24 * k, (38, 52, 56, 48, 34)[m] * k), CREPE if m % 2 else BEES, "the bees all came to listen", 446, 1130) for m in range(5)]; [fill(w, c + UP * 40 * k + s_ * e * 48 * k - f * 14 * m, W.unit(UP + s_ * e * -0.3), W.unit(s_ * e - f * 0.4 * m), (28 * k, 10, 66 * k), W.BLUE, "the bees all came to listen", 446, 1130) for e in (-1, 1) for m in (0, 2)]
    # it is on a stand in the garden
    for r in range(9): R = 60 + 94 * r; k = max(6, round(math.tau * R / 98)); [fill(w, q, UP, P(-math.sin(a), 0, math.cos(a)), (87, 10, math.tau * R / k * 0.9), W.BLUE if (3 * n + r) % 7 == 0 else CREPE if (r + n // 3) % 4 == 0 else STRAW if r < 3 else BEES, "it was at the bottom of the garden", 446, 1130) for n in range(k) for a in [math.tau * n / k] for q in [P(math.cos(a) * R, FY, math.sin(a) * R)] if np.linalg.norm(q) < 1112]
    for i in range(4): a = math.radians(45 + 90 * i); rod(P(math.cos(a) * 470, FY + 20, math.sin(a) * 470), P(math.cos(a) * 470, -530, math.sin(a) * 470), 44, CREPE, "it was at the bottom of the garden", 70)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "you had to knock three times", "it was the front door key", "they put a black ribbon on it", "they had some of the cake", "the bees all came to listen")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "hive": eye([0, 200, -1950], [0, 20, 0], 66),
    "knock": eye([-900, 50, -1650], [-420, -350, -500], 44),
    "side": eye([1700, 400, -900], [0, 0, 0], 60),
}
PARTS = {"nucleus": "Heartbeat", "membrane": "Bunting", "cytoplasm": ("Leaf", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "SolomonsSeal", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Maidenhair", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Fritillary", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "NoddingMoss", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Mouse", "Time", 3), ("Hylobates", "Space", 4), ("Uroplatus", "Charge", 4), ("Axolotl", "Mass", 2), ("Tapirus", "Charge", 2))]
HIVES = []
