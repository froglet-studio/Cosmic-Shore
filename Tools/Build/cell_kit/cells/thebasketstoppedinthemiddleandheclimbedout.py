"""He has gone up the rope, he will be back in a minute.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "thebasketstoppedinthemiddleandheclimbedout"
SEED = 3923
NAME = "They Only Had One Bar Across and He Said I Will Go First"
DESCRIPTION = "It is a basket and it is on a bar and it is over the river, it is miles up. And there was going to be a bridge. And there was nothing there yet, there was only an iron bar, and it was a thousand feet long and as thick as your thumb, nearly. And you got in the basket and you slid down it. And somebody had been, and he had bent it. And then he had a go, and it got to the middle and it stuck. And it was two hundred feet to the water. And he climbed out, and he went up the rope, and he let the pulley go. And he got back in. And they charged people to do it after that, it was five shillings. And one couple were stuck all night in the wind. And they did not finish the bridge until he was dead, and his friends did it."
SUBJECT = "Brunel in the basket on the iron bar across the Avon Gorge at Clifton, 1836, suspension bridge, traversing the bar, stuck pulley"
ORIGIN = {
    "maker": "a man with a cigar, he is only going to be a minute",
    "today": "he is all right, he has done it before, no, he has not",
    "needs": "half a pork pie, it was in the basket",
}
CLIFF, BASKET, RIVER = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    # it is a basket, and it is in the middle, and the core is in it, and there is a river, miles down
    for r in range(8):
        y = -470 + 78 * r; R = 485 + 13 * r; k = 34
        for n in range(k):
            a = math.tau * (n + 0.5 * (r % 2)) / k; d = P(math.cos(a), 0, math.sin(a)); q = d * R + UP * y; o = 20 if (n + r) % 2 else -8
            if np.linalg.norm(q) < 480 or (d[2] < -0.5 and r > 2): continue
            fill(w, q + d * o, W.unit(d - UP * 0.16), P(-d[2], 0, d[0]), (70, 17, math.tau * R / k * 0.92), W.BLUE if (2 * n + 3 * r) % 9 == 0 else BASKET, "it is a basket and he was in it", 446, 1130)
    for r in range(5): R = 90 + 88 * r; k = max(6, round(math.tau * R / 90)); [fill(w, P(math.cos(a) * R, -530, math.sin(a) * R), UP, P(-math.sin(a), 0, math.cos(a)), (80, 14, math.tau * R / k * 0.9), W.BLUE if (n + r) % 4 == 0 else BASKET, "it is a basket and he was in it", 446, 1130) for n in range(k) for a in [math.tau * n / k]]
    for e in (-1, 1):
        for g in (-1, 1): rod(P(e * 400, 190 if g > 0 else -150, g * 440), P(e * 60, 730, g * 34), 22, CLIFF, "it was hanging off a pulley", 78)
    for b in [math.tau * n / 14 for n in range(14)]: fill(w, P(math.cos(b) * 74, 810 + math.sin(b) * 74, 0), P(math.cos(b), math.sin(b), 0), Z, (30, 21, 46), CLIFF if int(b * 10) % 3 else W.BLUE, "it was hanging off a pulley", 446, 1130)
    # that is the bar, and it is only one, and he has bent it
    bar = lambda x: 890 - 34 * math.exp(-(x / 300) ** 2) + 0.00006 * x * x
    for i in range(17): x = -640 + 80 * i; fill(w, P(x, bar(x) + 6, 0), UP, W.unit(P(80, bar(x + 40) - bar(x - 40), 0)), (27, 27, 73), W.BLUE if i % 4 == 0 else CLIFF, "there was only the one bar", 446, 1130)
    # there he is, he has got out, he is going up the rope
    c = P(140, 480, -330); f = W.unit(P(-0.5, 0, -0.5)); u = W.unit(P(-0.16, 1, 0.42)); man(w, c, u, f, RIVER, 1.5, ((0.4, 3.0), (0.5, 2.8)), 0.6, part="he climbed out and he went up the rope"); hd(c + u * 294, 44, f, W.BLUE, CLIFF, "he climbed out and he went up the rope", False); [fill(w, c + u * (344 + 34 * m), u, f, (112 if m == 0 else 66, 27, 112 if m == 0 else 66), W.BLUE if m == 1 else RIVER, "he climbed out and he went up the rope", 446, 1130) for m in range(3)]
    # those are the cliffs, and there are people on both of them
    for e in (-1, 1):
        for i in range(9):
            for m in range(17):
                a = math.radians(-58 + 116 * i / 8); y = 660 - 88 * m; R = 860 - 150 * (y / 800) ** 2 + 34 * math.sin(i * 2.2 + m * 0.8); q = P(e * math.cos(a) * R, y, math.sin(a) * R); j1 = math.sin(i * 3.7 + m * 2.3)
                if not 520 < np.linalg.norm(q) < 1095: continue
                fill(w, q, W.unit(P(-e * math.cos(a), 0.25 * j1, -math.sin(a) + 0.3 * math.cos(m * 1.7 + i))), W.unit(P(0.15 * j1, 1, 0)), (180, 24, 82), W.BLUE if (i + 2 * m) % 9 == 0 else BASKET if m % 5 == 2 else CLIFF, "it was two hundred feet down", 446, 1130)
        for i in range(5): a = math.radians(-46 + 23 * i); c = P(e * math.cos(a) * 850, 700, math.sin(a) * 850); f = W.unit(P(-e, 0, -math.sin(a))); C = (BASKET, RIVER)[i % 2]; (man(w, c, UP, f, C, 0.85, ((0.9, 2.6 if i % 2 else 1.4), (0.9, 2.4)), 0.1, part="they were all watching from the top"), hd(c + UP * 167, 27, f, W.BLUE, C, "they were all watching from the top", i % 2 == 1)) if np.linalg.norm(c + UP * 190) < 1140 else None
    # and that is the river and there is a boat on it
    for i in range(12):
        for j_ in range(20): x = (i - 5.5) * 88; z = (j_ - 9.5) * 94; q = P(x + 70 * math.sin(z / 300), -790 + 14 * math.sin(i * 1.4 + j_ * 1.1), z); (fill(w, q, W.unit(P(0.16 * math.sin(i * 1.4 + j_), 1, 0.16 * math.cos(j_ * 1.1))), Z, (82, 15, 88), W.BLUE if (2 * i + 3 * j_) % 7 == 0 else RIVER, "and that is the river", 446, 1130) if np.linalg.norm(q) < 1100 else None)
    c = P(170, -740, -620); [fill(w, c + P(sx * (62 - 0.0008 * z * z * 6), 24 + 40 * v, z), W.unit(P(sx, -0.4, 0)), W.unit(P(-sx * 0.3 * z / 150, 0, 1)), (40, 13, 58), W.BLUE if v else BASKET, "there is a boat and it wants to come past", 446, 1130) for sx in (-1, 1) for z in (-124, -62, 0, 62, 124) for v in range(2)]; rod(c + UP * 20, c + UP * 330, 18, CLIFF, "there is a boat and it wants to come past", 60); [fill(w, c + P(0, 110 + 58 * m, 60 - 9 * m - 0), X, UP, (110 - 20 * m, 12, 53), W.BLUE if m == 1 else BASKET, "there is a boat and it wants to come past", 446, 1130) for m in range(4)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he climbed out and he went up the rope", "there was only the one bar", "they were all watching from the top", "there is a boat and it wants to come past")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "basket": eye([0, 250, -1950], [0, 60, 0], 66),
    "rope": eye([-500, 900, -1650], [80, 640, -200], 44),
    "boat": eye([260, 60, -1850], [120, -640, -560], 44),
}
PARTS = {"nucleus": "Bells", "membrane": "Kites", "cytoplasm": ("Feather", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "WaterNet", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Salvinia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "ScaleTree", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "MonkeyPuzzle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("WaterStrider", "Space", 5), ("Mudskipper", "Time", 4), ("Catfish", "Mass", 4), ("Dytiscus", "Charge", 4), ("Calopteryx", "Space", 4))]
HIVES = []
