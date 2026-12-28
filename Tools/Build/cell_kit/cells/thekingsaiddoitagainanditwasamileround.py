"""Hold hands, all of you, and he will touch the jar.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "thekingsaiddoitagainanditwasamileround"
SEED = 3915
NAME = "There Were Two Hundred Monks and They All Jumped at Once"
DESCRIPTION = "It is some monks and they are in a very big ring, and they have got a bit of wire each. And there was a man who had a jar, and it was full of the electric. And he wanted to know how quick it was. So he got two hundred of them, and he put them in a ring, and it was a mile round. And they did not know what it was for. And he touched the jar on the first one and the last one. And they all went up in the air. And they all said something, and it was not a prayer. And it was all of them at the same time, so it is quick. And he had done it with the king's guards before that, and the king had laughed and laughed. And he had a boy hanging up on silk strings, and bits of paper flew up to him."
SUBJECT = "Jean-Antoine Nollet's ring of two hundred Carthusian monks, 1746, Leyden jar discharge, iron wires, a mile round, speed of electricity"
ORIGIN = {
    "maker": "a monk who has got hold of the other end",
    "today": "hold hands, and do not let go",
    "needs": "bread, he was holding it at the time",
}
JAR, MONKS, SPARKS = W.TEAMS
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
    # it is a jar and it is full of the electric, and the core is the electric
    for r in range(9):
        y = -490 + 92 * r; k = 34; R = 520 if r < 7 else 520 - 60 * (r - 6)
        for n in range(k):
            a = math.tau * (n + 0.5 * (r % 2)) / k; d = P(math.cos(a), 0, math.sin(a)); 
            if r > 2 and n % 3: continue
            (fill(w, d * R + UP * y, d, UP, (math.tau * R / k * 0.9 if r < 3 else 26, 9 if r < 3 else 20, 84), (W.BLUE if (n + 2 * r) % 7 == 0 else JAR) if r < 3 else W.BLUE if n % 2 else JAR, "it is a jar and he had filled it up", 446, 1130) if np.linalg.norm(d * R + UP * y) > 462 else None)
    for (y, R) in ((330, 455), (390, 390), (450, 330)): k = round(math.tau * R / 76); [fill(w, P(math.cos(a) * R, y, math.sin(a) * R), W.unit(P(math.cos(a), 0.7, math.sin(a))), P(-math.sin(a), 0, math.cos(a)), (57, 17, math.tau * R / k * 0.9), W.BLUE if n % 4 == 0 else JAR, "it is a jar and he had filled it up", 446, 1130) for n in range(k) for a in [math.tau * n / k]]
    [fill(w, P(math.cos(b) * 21, 490 + 60 * m, math.sin(b) * 21), P(math.cos(b), 0, math.sin(b)), UP, (22, 14, 56), W.BLUE if m % 3 == 0 else JAR, "he only had to touch the top of it", 446, 1130) for m in range(6) for b in [math.tau * n / 4 for n in range(4)]]; ball(P(0, 910, 0), P(92, 92, 92), JAR, "he only had to touch the top of it", 34, 13)
    # there are the sparks
    for i in range(14):
        a = math.tau * i / 14 + 0.2; u = P(math.cos(a), 0, math.sin(a)); s_ = P(-u[2], 0, u[0]); p = P(0, 910, 0) + u * 105
        for m in range(6): st = u * 62 + UP * (-34 - 13 * m) + s_ * (42 if (m + i) % 2 else -42); q = p + st * 0.5; (fill(w, q, W.unit(np.cross(st, UP)), W.unit(st), (15, 13, float(np.linalg.norm(st)) * 0.9), W.BLUE if m % 3 == 0 else SPARKS, "and it went all the way round at once", 446, 1130) if np.linalg.norm(q) < 1090 else None); p = p + st
    # those are the monks, there are two hundred, and they have all gone up in the air
    N = 30
    for i in range(N):
        a = math.tau * i / N + math.radians(-90 + 6); d = P(math.cos(a), 0, math.sin(a)); y = -720 + 130 * abs(math.sin(i * 1.7)) + 40; R = 800; c = d * R + UP * y; f = -d; s_ = P(-d[2], 0, d[0]); C = MONKS if i % 5 else SPARKS; [fill(w, c + UP * (26 + 42 * m) + (f * math.cos(b) + s_ * math.sin(b)) * (66 - 8 * m), W.unit(f * math.cos(b) + s_ * math.sin(b) + UP * 0.2), UP, (math.tau * (66 - 8 * m) / 8 * 0.9, 13, 39), W.BLUE if m == 2 and n % 2 else C, "they all jumped at once and they said something", 446, 1130) for m in range(5) for n in range(8) for b in [math.tau * n / 8]]; hd(c + UP * 258, 34, f, W.BLUE, C, "they all jumped at once and they said something", False)
        for e in (-1, 1): fill(w, c + UP * 190 + s_ * e * 62 + UP * 14, f, W.unit(s_ * e + UP * 0.5), (22, 20, 62), C, "they all jumped at once and they said something", 446, 1130)
        b2 = a + math.pi / N; y2 = y + 220; fill(w, P(math.cos(b2), 0, math.sin(b2)) * 800 + UP * (-720 + 130 * 0.6 + 270), d, s_, (13, 13, 54), W.BLUE, "they had got a bit of wire each", 446, 1130)
        for e in (-1, 1): fill(w, c + s_ * e * 24 - UP * 34, UP, f, (26, 15, 44), W.BLUE, "they all jumped at once and they said something", 446, 1130)
    # that is him, and that is the king, he says do it again
    for i in range(2): c = P((-170, 190)[i], -780, -560); f = W.unit(P((0.3, -0.3)[i], 0, -1)); C = (SPARKS, JAR)[i]; part = ("he wanted to know how quick it was", "the king said do it again")[i]; man(w, c, UP, f, C, 1.45, ((0.8, 2.3), (0.9, 1.5)), 0.1, part=part); hd(c + UP * 284, 42, f, W.BLUE, C, part, i == 1); ([fill(w, c + UP * 326 + P(math.cos(b), 0, math.sin(b)) * 40, P(math.cos(b), 0, math.sin(b)), UP, (21, 13, 34 + 18 * (n % 2)), SPARKS, part, 446, 1130) for n in range(9) for b in [math.tau * n / 9]] if i else None)
    for r in range(9): R = 60 + 92 * r; k = max(6, round(math.tau * R / 98)); [fill(w, q, UP, P(-math.sin(a), 0, math.cos(a)), (86, 11, math.tau * R / k * 0.9), W.BLUE if (n + 2 * r) % 6 == 0 else SPARKS if (n // 2 + r) % 3 == 0 else MONKS if r % 2 else JAR, "it was a mile all the way round", 446, 1130) for n in range(k) for a in [math.tau * n / k] for q in [P(math.cos(a) * R, -800, math.sin(a) * R)] if np.linalg.norm(q) < 1112]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "the king said do it again", "he wanted to know how quick it was", "they all jumped at once and they said something", "they had got a bit of wire each")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "jar": eye([0, 200, -1950], [0, 0, 0], 66),
    "monks": eye([-700, -250, -1750], [0, -600, -550], 50),
    "above": eye([700, 1500, -1200], [0, 0, 0], 60),
}
PARTS = {"nucleus": "Druse", "membrane": "Signals", "cytoplasm": ("Spore", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Rafflesia", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
    {"species": "CobraLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "Flytrap", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "JugVine", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Parasaurolophus", "Mass", 2), ("Centrocercus", "Time", 4), ("Toucan", "Charge", 4), ("Velociraptor", "Space", 2), ("Opisthocomus", "Charge", 4))]
HIVES = []
