"""It is a man and he is being a bridge.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "thenyouhadbetterbethebridge"
SEED = 3441
NAME = "They All Went Over Him and One of Them Had a Cart"
DESCRIPTION = "He was so big that he had never been in a house. And his sister had got married over the water, and they were not being nice to her, they had put her in the kitchen. And she had taught a bird to talk, and it came and told him. So he went. And there were not any boats that would do, so he walked. And the people on the other side saw him coming, and they told the king that there was a wood in the sea, and a hill, and it was moving. And there was a lake on each side of the hill. And she said, that is my brother, and he is cross, and that is his nose. So they all ran away over the river and they took the bridge with them. And his men said, what do we do now, you are in charge. And he said, well, if you are in charge then you had better be the bridge. And he lay down. And he had got his feet on one side and his hands on the other. And they put some boards on his back. And they all went over him, and one of them had a cart. And he did not say anything about it. And afterwards it was only his head that came home, and it was very good company."
SUBJECT = "Bran the Blessed, Bendigeidfran, from the second branch of the Mabinogi: the giant king wades to Ireland for his sister Branwen and lies down across the river Shannon, he who is chief let him be a bridge, the starling."
ORIGIN = {
    "maker": "his mum, and she needed a very long bed",
    "today": "one of them has got a cart",
    "needs": "somebody to get off his neck",
}
GIANT, MEN, WATER = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    bp = [P(-900, -560, 60), P(-800, -160, 40), P(-690, 170, 30), P(-450, 480, 20), P(-60, 650, 0), P(330, 640, 0), P(620, 470, 0)]      # he lay down
    tube(w, bp, [120, 150, 176, 210, 226, 216, 170], GIANT, "he had better be the bridge", 22, 66, lambda t, k: W.BLUE if 0.50 < t < 0.545 else WATER if 0.545 <= t < 0.58 else MEN if t < 0.36 and k % 6 == 5 else GIANT, 19)
    for z in (-170, 190): tube(w, [P(600, 440, z), P(760, 120, z * 1.3), P(790, -240, z * 1.4), P(810, -560, z * 1.4)], [112, 92, 78, 64], GIANT, "his hands on the other", 13, 58, lambda t, k: W.BLUE if k == 10 else GIANT, 17); [tube(w, [P(800, -590, z * 1.4), P(760 + 70 * v, -660, z * 1.4 - 80), P(740 + 90 * v, -720, z * 1.4 - 130)], [34, 30, 22], GIANT, "his hands on the other", 7, 40) for v in (-1, 0, 1)]
    for z in (-190, 200): ball(P(-880, -650, z * 0.9), (150, 80, 100), MEN, "his feet on one side", 48, 16, lambda q: W.BLUE if q[1] < -0.6 else MEN); tube(w, [P(-880, -590, z * 0.9), P(-830, -330, z * 0.8), P(-760, -90, z * 0.6)], [96, 98, 104], GIANT, "his feet on one side", 13, 60, lambda t, k: W.BLUE if k == 1 else GIANT)
    hd = P(690, 560, -330); rows(hd, (190, 220, 190), 56, 17, "that is his nose", lambda q, m, i: MEN if q[1] > 0.45 or (q[1] < -0.35 and q[2] < 0.2) else GIANT, lambda q: np.linalg.norm(hd + q * P(190, 220, 190)) < 1100); ns = hd + P(-30, -10, -190); [fill(w, ns + P(0, 30 - 34 * m, -24 - 16 * m), P(0, 0.4, -1), X, (32, 40, 40 + 14 * m), GIANT, "that is his nose", 446, 1130) for m in range(3)]
    for g in (-1, 1): ball(hd + P(-30 + 78 * g, 56, -176), (44, 34, 20), W.BLUE, "a lake on each side of the hill", 20, 12, lambda q: WATER if math.hypot(q[0], q[1]) < 0.5 and q[2] < 0 else W.BLUE); [fill(w, hd + P(-30 + 78 * g + 30 * v, 104 - 8 * g * v, -180), P(0, 0.2, -1), X, (20, 20, 29), MEN, "that is his nose", 446, 1130) for v in (-1, 0, 1)]
    [tube(w, [hd + P(-120 + 40 * n, -130, -130), hd + P(-140 + 46 * n, -230, -140), hd + P(-130 + 42 * n + 20 * math.sin(n), -330 - 20 * (n % 3), -120)], [34, 30, 11], MEN, "he did not say anything about it", 6, 42, lambda t, k, n=n: W.BLUE if (k + n) % 4 == 0 else MEN) for n in range(7)]
    for m in range(33):                                                       # they put some boards on his back
        t = m / 32; x = -760 + 1330 * t; y = 250 + 640 * math.sin(math.pi * min(1, 0.10 + 0.80 * t)) ** 0.9 - 6 ; y = min(y, 905 - 0.0002 * x * x); [fill(w, P(x, y, 74 * z), UP + P(-0.8 * (1 - 2 * t) if t < 0.3 or t > 0.8 else 0, 0, 0), Z, (37, 18, 72), W.BLUE if m % 4 == 0 else WATER, "they put some boards on his back", 446, 1130) for z in range(-1, 2) if np.linalg.norm(P(x, y, 74 * z)) < 1090]
    for n in range(8): x = -430 + 118 * n; y = min(250 + 640 * math.sin(math.pi * min(1, 0.10 + 0.80 * (x + 760) / 1330)) ** 0.9, 905 - 0.0002 * x * x) + 14; (man(w, P(x, y, -40), UP, W.unit(P(1, 0, 0)), (MEN, WATER)[n % 2], 0.95, ((0.8, 1.1), (0.8, 1.2)), 0.8, hat=W.BLUE, part="they all went over him") if n != 3 else None)
    ct = P(-74, 930, -30); [fill(w, ct + P(40 * x, 14, 34 * z), UP, X, (32, 15, 38), MEN, "one of them had a cart", 446, 1130) for x in (-1, 0, 1) for z in (-1, 0, 1)]; [[fill(w, ct + P(math.cos(q) * 34, -2 + math.sin(q) * 34, 60 * g), P(math.cos(q), math.sin(q), 0), P(-math.sin(q), math.cos(q), 0), (15, 13, 24), W.BLUE, "one of them had a cart", 446, 1130) for q in [math.tau * z / 9 for z in range(9)]] for g in (-1, 1)]
    for x in range(-12, 13):                                                  # the river
        for z in range(-12, 13):
            h_ = math.sin(z * 0.55 + 0.8 * math.sin(x * 0.4)); bank = abs(x) > 7; p = P(x * 84, (-800 + 30 * math.sin(x * 2.1 + z)) if bank else -930 + 26 * h_, z * 84)
            if np.linalg.norm(p) < 1105: fill(w, p, UP + P(0, 0, -0.26 * math.cos(z * 0.55)) * (not bank), Z, (81, 40 if bank else 20, 81), (W.BLUE if (x * 3 + z) % 7 == 0 else MEN) if bank else W.BLUE if h_ > 0.8 else WATER, "they ran away over the river" if bank else "there was the river", 446, 1130)
    for n in range(5): s_ = P(-330 + 165 * n, -900, -560 + 90 * (n % 2)); [fill(w, s_ + P(46 * x, 10 + 14 * abs(x), 24 * g), P(0, 0.3, g), X, (44, 12, 45), MEN if n % 2 else GIANT, "there were not any boats that would do", 446, 1130) for x in (-1, 0, 1) for g in (-1, 1)]; rod(s_ + UP * 30, s_ + UP * 170, 11, MEN, "there were not any boats that would do", 42); [fill(w, s_ + P(26 * v, 80 + 44 * h, -8), -Z, UP, (48 - 12 * h, 8, 42), W.BLUE, "there were not any boats that would do", 446, 1130) for v in (-0.9, 0.9) for h in range(2)]
    bd = P(330, 300, -590); ball(bd, (46, 34, 34), WATER, "she had taught a bird to talk", 18, 11); ball(bd + P(44, 28, -8), 23, WATER, "she had taught a bird to talk", 14, 10); rod(bd + P(64, 28, -10), bd + P(110, 22, -14), 11, MEN, "she had taught a bird to talk", 24); [fill(w, bd + P(-20 - 34 * m, 40 + 40 * m, 24 * g), P(0.4, 0.4, g), P(-0.5, 1, 0), (46 - 8 * m, 9, 48), W.BLUE if m else WATER, "she had taught a bird to talk", 446, 1130) for g in (-1, 1) for m in range(3)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "a lake on each side of the hill", "that is his nose", "one of them had a cart", "they all went over him", "she had taught a bird to talk", "he did not say anything about it", "they put some boards on his back", "his hands on the other")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "face": eye([720, 300, -1520], [240, 160, 0], 74),
    "back": eye([-460, 1080, -900], [0, 300, 0], 80),
    "river": eye([-60, -420, -1680], [0, -260, 0], 76),
}
PARTS = {"nucleus": "Shields", "membrane": "Oars", "cytoplasm": ("Swallow", "streams"), "sky": "Fjord"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swift", "Space", 3), ("Crab", "Mass", 3))]
HIVES = []
