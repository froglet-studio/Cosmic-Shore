"""It is a man with a gold nose and he is counting.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theelkfelldownstairs"
SEED = 3193
NAME = "He Would Not Have a Telescope"
DESCRIPTION = "He had a fight about a sum. It was in the dark, and it was with swords, and it came off. So he had a metal one and he kept a little pot of glue in his pocket for it. And the king gave him an island. And he built a castle on it and it had not got any beds in it to speak of, it was all for looking. He had big brass circles as high as the house, and he had one that was painted on the wall, and he looked along the edge of it. Because there were not any telescopes yet. And he wrote down where all of them were, every night, for twenty years, and nobody had ever got them so right. And he had a very small man under the table who knew what was going to happen, and he had an elk. It was a pet. And it went to a party, and it drank a lot of beer, and it went down the stairs and it did not go down them very well. And there was one star that had not been there before. And everybody said that it could not be. And he said, well, I counted. And I have got all of the lamp posts on our road written down. There is a new one."
SUBJECT = "Tycho Brahe, brass nose, mural quadrant and great armillary at Uraniborg, tame elk, the new star of 1572"
ORIGIN = {
    "maker": "a fight about a sum, in the dark",
    "today": "it is stuck on with glue",
    "needs": "somebody to hold the other end",
}
FACE, RUFF, BRASS = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    for q in W.fibonacci(760):                                               # it is a man with a gold nose
        p = q * P(620, 760, 560) + P(0, 60, 130)
        if q[2] < -0.42 and math.hypot(p[0] / 430, (p[1] - 0) / 430) < 1:
            continue
        if not 480 < np.linalg.norm(p) < 1112 or q[1] < -0.80:
            continue
        hat = q[1] > 0.52
        hair = (q[2] > -0.15 and not hat)
        fill(w, p, q / P(620, 760, 560), UP - q * q[1] + X * 0.01, (62, 18, 64), (W.BLUE if abs(q[1] - 0.56) < 0.045 else BRASS if hat and (round(q[0] * 9) % 3 == 0) else FACE) if hat else (RUFF if hair and (round(q[0] * 14) % 2) else W.BLUE if hair else FACE), "he had a fight about a sum", 446, 1130)
    for i in range(36):                                                      # he kept a little pot of glue
        a = math.tau * i / 36
        r = 440 + 26 * math.cos(a) - 40 * max(0, math.sin(a))
        fill(w, P(math.cos(a) * r, math.sin(a) * r * 1.02, -330), P(math.cos(a), math.sin(a), -0.9), P(-math.sin(a), math.cos(a), 0), (60, 34, 72), W.BLUE if i % 6 == 0 else BRASS, "it is stuck on with glue", 446, 1130)
    for e in (-1, 1):
        c = P(e * 235, 440, -500)
        for i in range(22):
            a = math.tau * i / 22
            fill(w, c + P(math.cos(a) * 118, math.sin(a) * 72, 14 * abs(math.cos(a))), P(math.cos(a) * 0.4, math.sin(a) * 0.4, -1), P(-math.sin(a), 0.6 * math.cos(a), 0), (28, 30, 30), W.BLUE, "he looked along the edge of it", 446, 1130)
        for q in W.fibonacci(40):
            if q[2] < 0:
                fill(w, c + P(20, 0, 10) + q * 50, q, W.tangent_pair(q)[0], (24, 14, 24), W.BLUE if math.hypot(q[0], q[1]) < 0.35 else RUFF, "he looked along the edge of it", 446, 1130)
        for i in range(8):                                                   # eyebrows
            t = i / 7
            fill(w, c + P(e * (-130 + 280 * t), 120 + 46 * math.sin(math.pi * t) - 20 * t, -20 + 50 * t), -Z, P(1, e * (0.5 - t), 0), (40, 30, 46), RUFF, "he looked along the edge of it", 446, 1130)
        for r in range(4):                                                   # he had got a massive moustache
            for i in range(13):
                t = i / 12
                q = P(e * (40 + 660 * t), -452 - 36 * r * (1 - t) - 90 * math.sin(math.pi * t) + 300 * max(0, t - 0.62) ** 1.2 * 2, -490 + 190 * t * t)
                if 480 < np.linalg.norm(q) < 1112:
                    fill(w, q, P(e * 0.4 * t, 0.2, -1), P(e, -0.5 * math.cos(math.pi * t) * -1 + 1.0 * max(0, t - 0.6), 0), (38 * (1 - 0.5 * t), 26, 60), W.BLUE if (i + r) % 6 == 0 else RUFF, "he had got a massive moustache", 446, 1130)
    for i in range(-2, 3):
        for m in range(4 - abs(i)):
            fill(w, P(46 * i, -640 - 48 * m, -470 + 12 * m), -Z, UP, (40, 26, 46), W.BLUE if (i + m) % 3 == 0 else RUFF, "he had got a massive moustache", 446, 1130)
    for i in range(54):                                                      # a collar like a plate
        a = math.tau * i / 54
        v = P(math.cos(a), 0, math.sin(a))
        for m in range(5):
            r = 470 + 62 * m
            q = v * r + UP * (-770 + 38 * math.sin(3.14159 * i) + 44 * (1 if i % 2 else -1) * (0.3 + 0.17 * m))
            if 480 < np.linalg.norm(q) < 1112:
                fill(w, q, UP + 0.7 * (1 if i % 2 else -1) * P(-v[2], 0, v[0]), v, (math.tau * r / 54 * 0.98, 15, 57), W.BLUE if m == 4 or i % 2 else RUFF, "a collar like a plate", 446, 1130)
    ca = P(0, 0, 0)                                                          # brass circles as high as the house
    for i in range(44):
        a = 0.10 + 1.42 * i / 43
        for m, r in enumerate((950, 1030)):
            q = P(math.cos(a) * r, math.sin(a) * r, -170)
            if np.linalg.norm(q) < 1112:
                fill(w, q, Z, P(-math.sin(a), math.cos(a), 0), (52 if m else 26, 26, r * 1.42 / 43 * 0.9), (W.BLUE if i % 5 == 0 else BRASS) if m else BRASS, "brass circles as high as the house", 446, 1130)
        if i % 5 == 0:
            fill(w, P(math.cos(a), math.sin(a), 0) * 985 - Z * 190, Z, P(math.cos(a), math.sin(a), 0), (16, 16, 62), W.BLUE, "brass circles as high as the house", 446, 1130)
    for a in (0.10, 1.52, 0.86):
        for i in range(5):
            q = P(math.cos(a), math.sin(a), 0) * (660 + 62 * i) - Z * 170
            if np.linalg.norm(q) > 600:
                fill(w, q, Z, P(math.cos(a), math.sin(a), 0), (34, 30, 57), W.BLUE if a == 0.86 else BRASS, "brass circles as high as the house", 446, 1130)
    ns = P(-560, 800, -330)                                                  # there was one star that had not been there before
    ball(ns, 62, BRASS, "one star that had not been there", 30, 14)
    for i in range(12):
        a = math.tau * i / 12
        v = P(math.cos(a), math.sin(a), 0)
        for m in range(3 if i % 3 == 0 else 1):
            q = ns + v * (96 + 46 * m)
            if np.linalg.norm(q) < 1112:
                fill(w, q, Z, v, (24 - 5 * m, 16, 42), W.BLUE if m % 2 else BRASS, "one star that had not been there", 446, 1130)
    for m in range(9):                                                       # it went down the stairs
        for i in range(-2, 3):
            q = P(-470 - 52 * m + 0 * i, -900 + 60 * m, -420 + 60 * i + 22 * m)
            if np.linalg.norm(q) < 1112:
                fill(w, q, UP, Z, (62, 40, 56), W.BLUE if i in (-2, 2) else FACE, "it went down the stairs", 446, 1130)
    ek = P(-430, -640, -520); u = W.unit(P(0.55, -0.75, -0.2)); f = W.unit(P(0.7, 0.45, -0.35))
    beast(w, ek, u, f, BRASS, 1.6, legs=88, neck=(40, 52), ears=22, nose=48, tail=((-14, -8), (-16, -20)), horns=None, trim=W.BLUE, part="it was an elk and it had had a lot of beer", head_turn=0.2)
    hh = ek + u * 1.6 * 178 + f * 1.6 * 95; s = np.cross(u, W.unit(f - u * (f @ u)))
    for e in (-1, 1):
        for i in range(5):
            q = hh + s * e * (44 + 34 * i) + u * (20 + 14 * i)
            fill(w, q, f, s * e + u * 0.3, (40, 18, 38), W.BLUE if i % 2 else BRASS, "it was an elk and it had had a lot of beer", 446, 1130)
            if i > 1:
                fill(w, q + u * 48, f, u, (20, 14, 50), W.BLUE, "it was an elk and it had had a lot of beer", 446, 1130)
    jm = P(330, -900, -600)                                                  # a very small man under the table
    for i in range(-3, 4):
        for k in range(-2, 3):
            fill(w, P(330 + 62 * i, -640, -540 + 58 * k), UP, X, (54, 24, 58), W.BLUE if (i + k) % 3 == 0 else FACE, "a very small man under the table", 446, 1130)
    for x, z in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        rod(P(330 + 180 * x, -900, -540 + 110 * z), P(330 + 180 * x, -665, -540 + 110 * z), 26, FACE, "a very small man under the table", 46)
    man(w, P(330, -890, -540), UP, P(-0.1, 0, -1), BRASS, 0.85, ((0.4, 1.0), (0.5, 0.2)), 0.1, hat=W.BLUE, part="a very small man under the table")
    for i in range(26):                                                      # he wrote down where all of them were
        fill(w, P(200 + 40 * (i % 7), -604, -640 + 52 * (i // 7)), UP, X, (13, 13, 30), RUFF if i % 3 else BRASS, "he wrote it all down", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "a very small man under the table", "he wrote it all down", "it is stuck on with glue", "he looked along the edge of it", "he had got a massive moustache", "it was an elk and it had had a lot of beer", "limb", "one star that had not been there", "brass circles as high as the house", "it went down the stairs", "a collar like a plate", "he had a fight about a sum")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "elk": eye([-640, -440, -1150], [-420, -640, -300], 86),
    "table": eye([420, -560, -1290], [320, -720, -400], 80),
    "above": eye([560, 820, -760], [0, 100, 0], 100),
}
PARTS = {"nucleus": "Bigtelescope", "membrane": "Compasses", "cytoplasm": ("Star", "even"), "sky": "Lanterns"}
FLORA = [
    {"species": "MorningGlory", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.51},
    {"species": "AngelTrumpet", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
    {"species": "BleedingHeart", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.2},
    {"species": "SpiderPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("SeaAngel", "Charge", 4), ("Nightjar", "Space", 3), ("Opabinia", "Time", 4), ("Wisp", "Mass", 4), ("Acherontia", "Charge", 4))]
HIVES = []
