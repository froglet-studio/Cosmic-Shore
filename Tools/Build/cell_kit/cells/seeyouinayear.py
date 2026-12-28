"""He is holding it by the hair and it is still talking.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "seeyouinayear"
SEED = 3241
NAME = "He Picked It Up and He Said See You in a Year"
DESCRIPTION = "It was New Year and they were having their dinner, and the king would not start until something had happened. And something happened. A man came in on a horse, and he did not get off, and he was green. All of him was green, and so was the horse. He had got a bush in one hand and an axe in the other one. And he said, who wants a go. You can hit me with this, once, as hard as you like, and in a year I get to do it to you. And everybody looked at their dinner. So one of them got up, and he was the king's nephew, and he did it, and he chopped his head right off. And it rolled about and people kicked it. And the man walked over and he picked it up by the hair, and he got back on his horse. And the head opened its eyes and it said, do not be late. And it was a whole year. And he did go. And he only got a little cut, and that was for telling a fib about a belt."
SUBJECT = "Sir Gawain and the Green Knight: the Green Knight on his green horse in King Arthur's hall at New Year holding up his own cut-off head, the axe, the holly branch and the green girdle"
ORIGIN = {
    "maker": "a man who said who wants a go",
    "today": "it is still talking",
    "needs": "to be back here in a year",
}
HALL, FIRE, GREEN = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    for i in range(350):                                                     # he picked it up
        g = i * W.GOLDEN; y = 1 - 2 * (i + 0.5) / 350; r = math.sqrt(1 - y * y); q = P(math.cos(g) * r, y, math.sin(g) * r)
        if q[2] < -0.42 and math.hypot(q[0] / 0.62, (q[1] + 0.12) / 0.66) < 1: continue
        fill(w, q * P(500, 540, 500), q, UP - q * q[1], (70, 19, 72), W.BLUE if i % 12 == 0 else GREEN, "the head opened its eyes and it said do not be late", 446, 1130)
    for e in (-1, 1):                                                        # and the head opened its eyes
        c = P(e * 200, 350, -400); ball(c, (72, 58, 50), W.BLUE, "the head opened its eyes and it said do not be late", 26, 14, lambda q: FIRE if q[2] < -0.75 else W.BLUE)
        for i in range(7): fill(w, c + P(e * (-84 + 30 * i), 84 - 3 * i * i + 13 * i, -40), -Z, X + UP * e * (0.35 - 0.12 * i), (36, 34, 34), FIRE if i % 3 else HALL, "the head opened its eyes and it said do not be late", 446, 1130)
        for m in range(9): fill(w, P(e * (40 + 44 * m), -10 + 40 * math.sin(m * 0.35) - 4 * m * m, -486 + 7 * m), -Z, X + UP * e * 0.4 * math.cos(m * 0.4), (40 - 2 * m, 30, 46), FIRE if m % 3 else W.BLUE, "his beard was like a bush", 446, 1130)
    for m in range(4): fill(w, P(0, 330 - 58 * m, -480 - 22 * m), -Z, UP, (56 + 13 * m, 50, 56), W.BLUE if m == 3 else GREEN, "the head opened its eyes and it said do not be late", 446, 1130) if 330 - 58 * m > 140 else None
    for i in range(64):                                                      # his beard was like a bush
        a = -math.pi / 2 + (i % 16 - 7.5) * 0.165; row = i // 16; R = 470 + 18 * row; y = -260 - 66 * row
        for k in range(3):
            p = P(math.cos(a) * (R - 26 * k + 10 * (i % 3)), y - 56 * k, math.sin(a) * (R - 26 * k)); fill(w, p, P(math.cos(a), 0.25, math.sin(a)), UP + X * 0.4 * math.sin(2.1 * i + k), (56, 24, 60), W.BLUE if k == 2 and i % 3 == 0 else FIRE if (i + k) % 5 else GREEN, "his beard was like a bush", 446, 1130) if np.linalg.norm(p) > 478 else None
    for i in range(34):                                                      # by the hair
        a = math.tau * i / 34 ; r0 = 330
        for m in range(8):
            t = m / 7; r = r0 * (1 - t) ** 0.8 + 34; p = P(math.cos(a) * r + 90 * t, 440 + 470 * t, math.sin(a) * r); fill(w, p, P(math.cos(a), 0.5, math.sin(a)), P(-math.cos(a) * 0.6 + 0.2, 1, -math.sin(a) * 0.6), (max(13, math.tau * r / 34 * 0.92), 16, 72), W.BLUE if (i + m) % 9 == 0 else FIRE, "he picked it up by the hair", 446, 1130) if np.linalg.norm(p) > 500 else None
    fs = P(100, 960, 0); ball(fs, (88, 76, 76), GREEN, "he picked it up by the hair", 32, 15)
    for k in range(4): fill(w, fs + P(-60 + 40 * k, -8, -84), -Z, UP, (36, 34, 104), W.BLUE if k == 1 else GREEN, "he picked it up by the hair", 446, 1130)
    tube(w, [P(170, 950, 20), P(560, 800, 60), P(800, 440, 30), P(780, 170, 0)], [72, 92, 108, 124], GREEN, "he picked it up by the hair", 14, 54, lambda t, g: FIRE if 0.2 < t < 0.4 or 1.4 < t < 1.55 else W.BLUE if g % 5 == 0 else GREEN)
    bd = P(790, -30, -10)                                                    # and there was no head on him
    for q in W.fibonacci(120): 
        p = bd + q * P(170, 230, 150)
        if 560 < np.linalg.norm(p) < 1112: fill(w, p, q, W.unit(UP - q * q[1]), (58, 18, 60), W.BLUE if abs(q[0]) < 0.12 else FIRE if abs(q[1] + 0.45) < 0.09 else GREEN, "he got back on his horse", 446, 1130)
    for i in range(10): a = math.tau * i / 10; fill(w, bd + P(math.cos(a) * 58, 232, math.sin(a) * 58), UP * 0.7 + P(math.cos(a), 0, math.sin(a)), P(-math.sin(a), 0, math.cos(a)), (34, 20, 33), FIRE, "he got back on his horse", 446, 1130)
    hs = P(700, -740, -20); f = W.unit(P(0.25, 0, -0.9)); beast(w, hs, UP, f, GREEN, 1.95, legs=90, neck=(52, 74), ears=14, nose=38, tail=((-18, -10), (-26, -70)), horns=None, trim=FIRE, part="and so was the horse", head_turn=0.0)
    ax = P(-770, -640, -260); at = P(-690, 620, -300); rod(ax, at, 44, HALL, "you can hit me with this", 62, 4)      # and an axe
    for i in range(9):
        b = -0.85 + 1.7 * i / 8
        for k in range(4): p = at + P(0.05, -1, 0) * 70 + P(-math.cos(b), math.sin(b), 0) * (70 + 58 * k); fill(w, p, -Z, P(-math.cos(b), math.sin(b), 0), (18 + 17 * k, 24 - 4 * k, 55), W.BLUE if k == 3 else GREEN if k == 1 else HALL, "you can hit me with this", 446, 1130) if np.linalg.norm(p) < 1112 else None
    for k in range(3): fill(w, at + P(62 + 44 * k, -70, 0), -Z, X, (74 - 20 * k, 26, 42), HALL if k < 2 else W.BLUE, "you can hit me with this", 446, 1130)
    hb = P(-420, -760, -560)                                                 # he had got a bush in one hand
    for n in range(7):
        a = math.pi * (0.12 + 0.76 * n / 6); d = P(math.cos(a), math.sin(a), -0.2 + 0.1 * (n % 3))
        for m in range(4):
            p = hb + d * (40 + 58 * m); fill(w, p, -Z, d, (14, 13, 56), GREEN, "he had got a bush in one hand", 446, 1130)
            for g in (-1, 1): e = W.unit(np.cross(d, Z) * g + d * 0.5); fill(w, p + e * 42, -Z + e * 0.3, e, (32, 13, 52), W.BLUE if m == 3 else GREEN, "he had got a bush in one hand", 446, 1130)
            if m % 2: ball(p + W.unit(np.cross(d, Z)) * 14 - Z * 26, 15, FIRE, "he had got a bush in one hand", 8, 13)
    for i in range(-9, 10):                                                  # they were having their dinner
        for k in range(3): p = P(66 * i, -700 - 1.1 * abs(i) ** 1.4, 480 + 62 * k); fill(w, p, UP, X, (62, 26, 58), W.BLUE if k == 1 else HALL, "they were having their dinner", 446, 1130)
        if i % 3 == 0: man(w, P(58 * i, -740, 620), UP, -Z, FIRE if i == 0 else HALL, 1.05, ((0.7, 0.8), (0.7, 0.8)), 0.0, hat=W.BLUE if i == 0 else GREEN, part="everybody looked at their dinner")
        else: ball(P(66 * i, -664, 520 + 30 * (i % 2)), (24, 17, 24), (FIRE, W.BLUE, GREEN)[i % 3], "they were having their dinner", 13, 13)
    c = P(-140, -880, -640); f = W.unit(P(0.4, 0, 0.7)); man(w, c, UP, f, HALL, 1.45, ((0.5, 0.2), (0.3, 1.2)), 0.2, hat=W.BLUE, part="he was the king's nephew")
    for i in range(12): a = math.tau * i / 12; fill(w, c + UP * 132 + P(math.cos(a) * 56, 6 * math.sin(3 * a), math.sin(a) * 50), P(math.cos(a), 0, math.sin(a)), P(-math.sin(a), 0, math.cos(a)), (20, 13, 27), GREEN, "it was for telling a fib about a belt", 446, 1130)
    for i in range(-14, 15):
        for k in range(-14, 15):
            p = P(66 * i, -960, 66 * k)
            if np.linalg.norm(p) < 1112: fill(w, p, UP, X, (62, 14, 62), W.BLUE if (i + k) % 2 == 0 and (i * k) % 3 == 0 else HALL if (i + k) % 2 else FIRE if i % 4 == 0 else HALL, "it was new year", 446, 1130)
    for n in range(8):                                                       # and holly up
        a = 0.35 + (math.pi - 0.7) * n / 7
        for m in range(13):
            p = P(math.cos(a) * 830, -900 + 100 * m, math.sin(a) * 830)
            if 560 < np.linalg.norm(p) < 1105: fill(w, p, P(math.cos(a), 0, math.sin(a)), UP, (56, 34, 95), W.BLUE if m % 5 == 0 else HALL, "it was new year", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "the head opened its eyes and it said do not be late", "he picked it up by the hair", "he was the king's nephew", "it was for telling a fib about a belt", "he had got a bush in one hand", "you can hit me with this", "everybody looked at their dinner", "they were having their dinner", "he got back on his horse", "and so was the horse", "limb", "his beard was like a bush", "it was new year")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "nephew": eye([-360, -420, -1270], [40, -420, -200], 84),
    "horse": eye([1090, -60, -520], [300, -40, -50], 92),
    "table": eye([-260, 160, 1250], [0, -200, 100], 94),
}
PARTS = {"nucleus": "Candles", "membrane": "Justthefringe", "cytoplasm": ("Snowflake", "even"), "sky": "Nave"}
FLORA = [
    {"species": "Cocoa", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "GarlicScape", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fig", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Pomegranate", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.58},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Koala", "Space", 2), ("Panda", "Time", 2), ("Ailurus", "Charge", 4), ("Myrmecobius", "Mass", 4), ("LaceBug", "Time", 4))]
HIVES = []
