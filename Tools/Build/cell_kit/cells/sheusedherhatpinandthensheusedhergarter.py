"""She took the car and she left him a note.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "sheusedherhatpinandthensheusedhergarter"
SEED = 3713
NAME = "She Told Him That They Had Gone to See Her Mother"
DESCRIPTION = "He had made a car, and it was the only one there was, and he was worried about it. And he kept it in the shed and he kept on making it better, and nobody bought one, because nobody had ever seen one go anywhere. So one morning she got up at five, and she got the boys up, and they pushed it down the road until he could not hear. And she left a note on the table. And it was sixty miles. And there were not any roads for it, there were only the marks where the carts had been. And they ran out, so she went in a chemist's, and she bought all of the stain remover, and he said, that is a lot of stains. And a pipe got blocked, and she did it with her hat pin. And a wire wore through, and she put her garter round it. And it would not go up the hills, so the boys got out and pushed, and it would not stop going down them, so she went to a man who did shoes, and he nailed some leather on it. And everybody came out. And a horse sat down. And they got there when it was nearly dark, and they were black all over, and she sent him a telegram. And then she drove it home again. And she said to him, it wants another gear. And he put one in. And everybody has got one now."
SUBJECT = "Bertha Benz's first long journey by motor car, Mannheim to Pforzheim, August 1888, with her sons Eugen and Richard."
ORIGIN = {
    "maker": "a note, on the kitchen table",
    "today": "all of the stain remover",
    "needs": "another gear",
}
MOTOR, FAMILY, ROAD = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    # he had made a car and it was the only one there was: the core is where its big back wheel turns
    def wheel(c, n_, R, k, sp, thick, D_, part):
        n_ = W.unit(n_); a1, a2 = W.tangent_pair(n_)
        for m in range(k):
            v = math.tau * m / k; o = a1 * math.cos(v) + a2 * math.sin(v); t = -a1 * math.sin(v) + a2 * math.cos(v)
            for e in (-1, 0, 1): fill(w, c + o * R + n_ * thick * 0.62 * e, o, t, (thick * 0.56, 24, math.tau * R / k * 0.93), W.BLUE if e == 0 and m % 2 else D_, part, 446, 1130)
            for e in (-1, 1): fill(w, c + o * (R - 40) + n_ * thick * 0.5 * e, n_ * e, t, (52, 11, math.tau * (R - 40) / k * 0.92), D_ if m % 4 else W.BLUE, part, 446, 1130)
        for m in range(sp): v = math.tau * m / sp; o = a1 * math.cos(v) + a2 * math.sin(v); A, B = c + o * (R * 0.16), c + o * (R - 74); (rod(A, B, 12, W.BLUE, part, 60, 0) if np.linalg.norm(c) > 500 else rod(c + o * 520, B, 15, W.BLUE, part, 50, 0) if R > 640 else None)
    wheel(P(0, 0, 0), Z, 700, 46, 30, 84, MOTOR, "it was the only one there was")
    wheel(P(-840, -390, -40), Z, 300, 28, 14, 56, MOTOR, "it was the only one there was")
    # the bench is on the top of it, and she is driving
    tube(w, [P(-840, -60, -40), P(-800, 260, -40), P(-690, 480, -30), P(-430, 700, -20)], [34, 30, 28, 28], FAMILY, "she got the boys up and they went", 8, 48, lambda t, k: W.BLUE if k % 4 == 0 else FAMILY)
    for i in range(-5, 6): [fill(w, P(-60 + 62 * i, 795 - 0.0002 * (62 * i) ** 2, 62 * j_), UP, X, (58, 12, 58), W.BLUE if abs(j_) == 2 else FAMILY, "she got the boys up and they went", 446, 1130) for j_ in range(-2, 3)]
    c = P(-90, 818, -20); f = W.unit(P(-1, 0, -0.25)); sit(w, c, f, ROAD, 1.25, ((1.4, 1.1), (1.4, 1.0)), "she took the car"); q = c + UP * 152; hd(q, 44, f, W.BLUE, MOTOR, "she took the car", 0.4); [fill(w, q + UP * 46 + P(math.cos(v) * 62, 0, math.sin(v) * 62), UP, P(math.cos(v), 0, math.sin(v)), (46, 11, 56), MOTOR, "she took the car", 446, 1130) for v in [math.tau * m / 9 for m in range(9)]]; rod(q + UP * 58 - X * 92, q + UP * 58 + X * 92, 9, W.BLUE, "she used her hat pin", 40, 0)
    c = P(130, 812, 20); sit(w, c, f, FAMILY, 0.95, ((1.4, 2.3), (1.4, 2.3)), "she got the boys up and they went"); hd(c + UP * 116, 34, f, W.BLUE, MOTOR, "she got the boys up and they went")
    # the hill, and it would not go up it, so the boys got out and pushed
    def road(t): return P(-900 + 1720 * t, -830 + 300 * t * t, 0)
    for i in range(18):
        A, B = road(i / 18), road((i + 1) / 18); d = W.unit(B - A); n_ = W.unit(np.cross(Z, d)); n_ = n_ if n_[1] > 0 else -n_
        for j_ in range(-4, 5): q = (A + B) / 2 + Z * 92 * j_; (fill(w, q, n_, d, (86, 11, np.linalg.norm(B - A) * 0.92), W.BLUE if (i + j_) % 5 == 0 else MOTOR if abs(j_) == 2 else ROAD, "there were only the marks where the carts had been", 446, 1130) if np.linalg.norm(q) < 1100 else None)
    b = P(640, -590, -330); f = W.unit(P(-0.95, 0.1, 0.2)); man(w, b, W.unit(UP - X * 0.45), f, FAMILY, 1.9, ((1.7, 1.7), (1.7, 1.5)), 0.8, part="the boys got out and pushed"); hd(b + W.unit(UP - X * 0.45) * 372, 62, f, W.BLUE, MOTOR, "the boys got out and pushed")
    # she went in a chemist's and she bought all of the stain remover
    for n in range(5): c = P(-330 + 120 * n, -760 + 26 * (n % 2), -560); tube(w, [c, c + UP * 110, c + UP * 136, c + UP * 180], [46, 46, 19, 19], (ROAD, FAMILY, MOTOR)[n % 3], "that is a lot of stains", 8, 38, lambda t, k, n=n: W.BLUE if 0.3 < t < 0.55 else (ROAD, FAMILY, MOTOR)[n % 3])
    # and a horse sat down, and everybody came out
    beast(w, P(560, -640, 480), W.unit(UP - X * 0.55), W.unit(P(0.85, 0.5, -0.35)), ROAD, 1.5, part="a horse sat down", trim=W.BLUE)
    for n in range(8): a = math.radians(24 + 132 * n / 7); c = P(math.cos(a) * 760, -640, math.sin(a) * 700); g = W.unit(-c * P(1, 0, 1)); man(w, c, UP, g, (ROAD, FAMILY)[n % 2], 1.3, ((1.0, 2.4), (0.4, 2.5)), 0.0, part="everybody came out"); hd(c + UP * 254, 46, g, W.BLUE, MOTOR, "everybody came out")
    # the smoke
    for n in range(7): c = P(760 + 34 * n, 60 + 100 * n, 200 + 20 * n); (ball(c, 50 + 9 * n, W.BLUE, "they were black all over", 30, 10) if np.linalg.norm(c) < 1020 else None)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "she took the car", "she used her hat pin", "the boys got out and pushed", "a horse sat down", "that is a lot of stains")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "motor": eye([-150, 120, -2250], [-80, 0, 0], 72),
    "bench": eye([-700, 1000, -900], [-60, 740, 0], 66),
    "hill": eye([500, -650, -1700], [0, -560, -200], 66),
}
PARTS = {"nucleus": "Gears", "membrane": "Cartwheels", "cytoplasm": ("Cog", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Houseleek", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ginkgo", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "Cherry", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
    {"species": "PussyWillow", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Protoceratops", "Space", 2), ("Pachycephalosaurus", "Time", 2), ("Fox", "Time", 2), ("Buceros", "Charge", 4), ("Kentrosaurus", "Mass", 2))]
HIVES = []
