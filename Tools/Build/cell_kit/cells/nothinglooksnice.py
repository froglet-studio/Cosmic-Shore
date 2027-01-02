"""It is a bit of glass and it is in his eye.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "nothinglooksnice"
SEED = 3131
NAME = "He Could Do Sums With Fractions"
DESCRIPTION = "There was a mirror and it was a bad one. If you looked in it then all the nice things went small, and all of the horrible things stuck out. And they were carrying it and they were laughing so much that they dropped it. And it went into millions of bits, and they were as small as sand, and they blew about. And one went in his eye. And he looked at the roses that they had grown and he said, that one has got a worm in it. And he looked at a snowflake with a glass and he said, that is much better, it has not got one single thing wrong with it. And so he went off with her. She was all white and she kissed him, and he stopped being cold because he was cold all of the way in. And he told her that he could do fractions in his head. And she had a big floor of ice and he had to do a puzzle on it. She said that if he could spell the word for ever, he could have the whole world and some skates. And he could not do it. And his friend came. She had walked, she had gone the whole way, and somebody had pinched her boots. And she cried on him. And it was hot, and it went in, and he cried as well, and it came out. That is all that got it out! It was not a spell. And the optician says that is what it is for. If you get a bit in your eye then do not rub it. Just let it water. And the bits of ice got up and they danced, and when they were tired they lay down, and it was the word."
SUBJECT = "The Snow Queen by Hans Christian Andersen, splinter of the troll mirror in Kay's eye, Gerda, ice puzzle of reason, eternity"
ORIGIN = {
    "maker": "a troll, who thought that it was very funny",
    "today": "it has only just gone in",
    "needs": "somebody to come and cry on him",
}
EYE, ICE, ROSE = W.TEAMS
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
    def lid(a, up):                                                          # it is his eye
        x = 860 * math.cos(a)
        return P(x, up * 500 * math.sin(a) ** 1.0 + 20, -330 + 330 * abs(math.cos(a)) ** 1.6)
    N = 34
    for up in (-1, 1):
        for i in range(N):
            a = math.pi * (i + 0.5) / N
            p = lid(a, up); q = lid(a + 0.01, up); d = q - p
            o = W.unit(P(p[0] * 0.35, up * 500, -140))
            for h in range(4 if up > 0 else 3):
                k = 1 + 0.105 * h
                fill(w, P(p[0] * k, p[1] * k + up * 10, p[2] + 58 * h), P(p[0] * 0.2, up * 260 * (h - 0.5), -420), d, (62, 9, 84 * (1 + 0.1 * h) * (0.5 + 0.5 * abs(math.sin(a))) if h == 0 else 84), W.BLUE if h == 0 or i % 6 == 0 else EYE, "his eye", 446, 1130)
        for i in range(17 if up > 0 else 11):
            n = 17 if up > 0 else 11
            a = math.pi * (0.10 + 0.80 * i / (n - 1))
            p = lid(a, up)
            d = W.unit(P(p[0] * 0.55, up * 420, -330))
            L = 5 if up > 0 else 3
            for m in range(L):
                fill(w, p * 1.02 + d * (52 + 44 * m) + UP * up * 5 * m * m, Z, d + UP * up * 0.12 * m, (24 - 3.5 * m, 14, 42), W.BLUE if m >= L - 2 else EYE, "his eyelashes", 446, 1130)
    for i in range(40):
        a = math.tau * i / 40
        o = P(math.cos(a), math.sin(a), 0)
        fill(w, o * 462 - Z * 40, -Z + o * 0.7, o, (52, 16, 62), W.BLUE if i % 5 == 0 else ICE, "it is blue", 446, 1130)
    for (x, y, sc, tw) in ((190, 190, 1.35, 0.5), (-150, 330, 0.7, -0.9), (330, -90, 0.6, 1.4)):    # and that is a bit of glass
        c = P(x, y, -590)
        d = W.unit(P(math.sin(tw), math.cos(tw), -0.45)); s = W.unit(np.cross(d, Z)); n = np.cross(s, d)
        for i in range(-3, 4):
            wd = (3.6 - abs(i)) * 30 * sc
            fill(w, c + d * 46 * sc * i + s * 9 * i * sc, n, d + s * 0.2, (wd, 20, 43 * sc), W.BLUE if i in (0, 3) else ICE, "a bit of glass", 446, 1130)
    for i in range(46):                                                      # it went into millions of bits
        a = i * W.GOLDEN
        t = (i * 0.7549) % 1
        q = P(math.cos(a) * (560 + 380 * t), 380 + 420 * ((i * 0.5698) % 1), math.sin(a) * (500 + 300 * t))
        fill(w, q, P(math.sin(i), 0.5, math.cos(i * 2)), P(math.cos(i), 1, 0.3), (22 + 18 * t, 13, 40 + 20 * t), ICE if i % 3 else W.BLUE, "millions of bits", 446, 1130)
    c = P(-650, -770, -430)                                                  # she was all white
    f = W.unit(P(0.75, 0, -0.55))
    man(w, c, UP, f, ICE, 3.0, ((0.7, 0.25), (0.35, 0.1)), 0.1, part="she was all white")
    s = np.cross(UP, f)
    for m in range(12):
        r = 60 + 14 * m
        n = 14
        for i in range(n):
            g = math.tau * i / n
            if abs(math.atan2(math.sin(g), math.cos(g))) < 0.4 and m < 4:
                continue
            v = f * math.cos(g) + s * math.sin(g)
            fill(w, c + UP * (440 - 38 * m) + v * r, v, UP, (math.tau * r / n * 0.92, 13, 36), W.BLUE if m % 4 == 3 or i % 7 == 0 else ICE, "she was all white", 446, 1130)
    hd = c + UP * 3.0 * 184
    for i in range(12):
        g = math.tau * i / 12
        v = P(math.cos(g), 0, math.sin(g))
        for m in range(3 if i % 2 else 2):
            fill(w, hd + v * (68 + 9 * m) + UP * (60 + 38 * m), v, UP + v * 0.25, (28 - 8 * m, 14, 36), ICE if m % 2 else W.BLUE, "she was all white", 446, 1130)
    c = P(500, -790, -560)                                                   # and she cried on him
    f = W.unit(P(-0.85, 0, -0.1))
    man(w, c, UP, f, ROSE, 2.0, ((0.95, 0.7), (0.95, 0.4)), 0.4, part="she had come the whole way")
    s = np.cross(UP, f)
    hd = c + UP * 2.0 * 184
    for e in (-1, 1):
        for m in range(6):
            fill(w, hd + s * e * (62 + 5 * m) - f * 24 + UP * (10 - 32 * m), s * e, UP, (26 - 2 * m, 20, 30), W.BLUE if m == 4 else ROSE, "she had come the whole way", 446, 1130)
    for m in range(6):
        r = 54 + 15 * m
        for i in range(11):
            g = math.tau * i / 11
            v = f * math.cos(g) + s * math.sin(g)
            fill(w, c + UP * (236 - 32 * m) + v * r, v, UP, (math.tau * r / 11 * 0.92, 12, 30), W.BLUE if m == 5 else ROSE, "she had come the whole way", 446, 1130)
    q0 = P(210, -790, -640)                                                  # he could not do the puzzle
    top = sit(w, q0, W.unit(P(-0.6, 0, -0.75)), EYE, 1.7, ((0.9, -0.2), (0.8, -0.1)), part="he had to do a puzzle")
    for i in range(3):                                                       # and it was hot and it went in
        t = top + UP * (70 + 62 * i) + X * (30 + 26 * i)
        for q in W.fibonacci(12):
            fill(w, t + q * P(20, 26, 20), q, W.tangent_pair(q)[0], (20, 11, 20), ROSE, "and it was hot", 446, 1130)
    for k in range(6):
        a = math.tau * k / 6
        v = P(math.cos(a), 0, math.sin(a))
        for m in range(4):
            fill(w, P(-110, -775, -720) + v * (34 + 40 * m), UP, v, (24, 18, 37), ICE if m % 2 else W.BLUE, "a puzzle", 446, 1130)
        for e in (-1, 1):
            fill(w, P(-110, -775, -720) + v * 118 + np.cross(UP, v) * e * 26 + v * 18, UP, v + np.cross(UP, v) * e, (18, 16, 48), ICE, "a puzzle", 446, 1130)
    for (x, y, z, R) in ((740, -300, -330, 92), (850, -500, -180, 78), (640, -540, -120, 74), (880, -140, -60, 70), (760, -20, 130, 80)):    # that one has got a worm in it
        c = P(x, y, z); n = W.unit(P(-0.25, 0.35, -0.9))
        a, b = W.tangent_pair(n)
        for m in range(4):
            for i in range(3 + 2 * m):
                g = math.tau * i / (3 + 2 * m) + m
                v = a * math.cos(g) + b * math.sin(g)
                fill(w, c + v * R * (0.22 + 0.27 * m) - n * 16 * m, v + n * (1.4 - 0.2 * m), np.cross(n, v), (R * 0.46, 19, R * 0.50), ROSE, "roses", 446, 1130)
        for m in range(5):
            q = c - n * 60 - UP * (56 + 52 * m) + X * 12 * math.sin(m)
            if q[1] > -790:
                fill(w, q, Z, UP, (18, 18, 50), EYE if m % 2 else W.BLUE, "roses", 446, 1130)
    for i in range(-15, 16):                                                 # she had a big floor of ice
        for k in range(-14, 13):
            x, z = 62 * i, 62 * k
            q = P(x, -826, z)
            v = math.sin(x / 190 + 1.3 * math.sin(z / 230)) * math.cos(z / 170 + x / 420)
            if np.linalg.norm(q) < 1100 and abs(v) > 0.12:
                fill(w, q, UP, X + Z * 0.3 * v, (59, 13, 59), W.BLUE if abs(v) < 0.34 else (ICE if v > 0 else EYE), "a floor of ice", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "a bit of glass", "and it was hot", "she was all white", "she had come the whole way", "he had to do a puzzle", "limb", "a puzzle", "his eyelashes", "his eye", "it is blue", "roses", "millions of bits", "a floor of ice")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "queen": eye([-420, -40, -1160], [-520, -260, -420], 88),
    "puzzle": eye([240, -300, -1180], [160, -600, -600], 88),
    "above": eye([360, 980, -520], [0, 0, -40], 104),
}
PARTS = {"nucleus": "Itusedtobecolder", "membrane": "Crazing", "cytoplasm": ("Snowflake", "even"), "sky": "Frost"}
FLORA = [
    {"species": "Holly", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Spruce", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.43},
    {"species": "GlacierMouse", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 1.4},
    {"species": "Poinsettia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Skua", "Space", 3), ("Mammuthus", "Charge", 2), ("Narwhal", "Charge", 2), ("Siskin", "Mass", 4), ("Bear", "Mass", 2))]
HIVES = []
