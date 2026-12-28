"""That is four thousand. And one that is just being silly.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theypaidthemonksineelsandthentheybuiltacathedral"
SEED = 4072
NAME = "You Could Have a House for Two Sticks of Eels"
DESCRIPTION = "It is a cathedral and it is on an island in the fog, and it is made of eels, well, it is made of stone, but they paid for it with eels. And there was not any money, and it was all water, and there were eels in it, as many as there are blades of grass. And so if you owed somebody something you gave them eels. And twenty-five of them on a stick is called a stick. And the monks wanted some stone, and it was somebody else's stone, and he said, that will be eight thousand eels a year, please. And so they did. And if you had got a house by the river you paid your eels at Easter. And they were smoked, so that they did not go bad, and they were like leather, and you could wear one for a garter so that your legs did not ache. And a king had a whole fork full and it killed him, or that was a different fish. And the place is called after them. And every year there is a parade and there is a big one made of cloth and it has got children's legs. And there is a man who still catches them, and he is the last one."
SUBJECT = "Eel rents of Ely Cathedral, Barnack stone, sticks of eels, Fens, Ely Eel Day"
ORIGIN = {
    "maker": "the last man who catches them, he is having a sit down",
    "today": "one stick, two sticks, mind, that one is not dead",
    "needs": "a bigger church, or fewer monks",
}
EEL, STONE, MONKS = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    # that is the cathedral, it is on an island, it has got a great eight sided tower, and the core is the lantern in it
    PC = "it is a cathedral and it cost ever so many eels"; FY = -800
    for s in range(8):
        a = math.tau * (s + 0.5) / 8; p_ = P(math.cos(a) * 640, 0, math.sin(a) * 640)
        for m in range(17): y = FY + 60 + 92 * m; R = 58 - 1.6 * m; [fill(w, q, P(math.cos(b), 0.05, math.sin(b)), UP, (math.tau * R / 5 * 0.88, 13, 86), W.BLUE if m % 5 == 4 else STONE, PC, 446, 1130) for n in range(5) for b in [math.tau * n / 5] for q in [P(p_[0] + R * math.cos(b), y, p_[2] + R * math.sin(b))] if 505 < np.linalg.norm(q) < 1088]
        a2 = math.tau * (s + 1.0) / 8; mid = P(math.cos(a2), 0, math.sin(a2)); t_ = P(-math.sin(a2), 0, math.cos(a2))
        for g in range(9): u_ = (g - 4) / 4; q = mid * 600 + t_ * u_ * 200 + UP * (560 + 150 * (1 - abs(u_) ** 1.7)); fill(w, q, mid, W.unit(t_ - UP * np.sign(u_) * 1.2 * abs(u_)), (52, 18, 62), W.BLUE if g == 4 else STONE, "those are the arches and they are pointy", 446, 1130) if np.linalg.norm(q) < 1088 else None
        for m in range(2): [fill(w, mid * 600 + t_ * (g - 1) * 140 + UP * (790 + 66 * m), mid, t_, (60, 20, 132), W.BLUE if (g + m + s) % 4 == 0 else MONKS if m else STONE, PC, 446, 1130) for g in range(3) if np.linalg.norm(mid * 600 + t_ * (g - 1) * 140 + UP * (790 + 66 * m)) < 1080]
    # those are the eels, there are thousands, they come up out of the water and they go round and round the pillars
    PE = "those are the eels and that is the rent"
    for i in range(9):
        a0 = math.tau * i / 9 + 0.2; pts = []
        for g in range(8): t = g / 7; a = a0 + 0.95 * t; R = 800 - 60 * math.sin(math.pi * t) + 70 * math.sin(9 * t + i); y = -770 + ((150 if math.sin(a0 + 0.5) < -0.45 else 520 + 200 * (i % 3))) * t + 60 * math.sin(7 * t + 2 * i); pts.append(P(math.cos(a) * R, y, math.sin(a) * R))
        if any(520 > np.linalg.norm(p_) or np.linalg.norm(p_) > 1120 for p_ in pts): pts = [p_ for p_ in pts if 560 < np.linalg.norm(p_) < 1100]
        if len(pts) < 3: continue
        tube(w, pts, [40 + 0 * g if 0 < g < len(pts) - 1 else 26 for g in range(len(pts))], EEL, PE, 6, 66, lambda t, k: W.BLUE if k == 1 else EEL, th=12); d = W.unit(pts[-1] - pts[-2]); h = pts[-1] + d * 40; ball(h, P(44, 36, 44), EEL, PE, 16, 12); s = W.unit(np.cross(d, UP)); [ball(h + s * e * 32 + UP * 20 + d * 10, P(10, 11, 10), W.BLUE, PE, 5, 8) for e in (-1, 1)]
    # that is a stick, there are twenty-five of them on a stick, and that is the monk who counts, and that is the man with the stone
    PK = "that is a stick and there are twenty-five on it"; [fill(w, P(-340 + 76 * g, -470, -800 + 0 * g), P(0, 0, -1), X, (24, 24, 72), W.BLUE if g % 4 == 0 else MONKS, PK, 446, 1130) for g in range(10)]; [fill(w, P(-330 + 56 * g + 6 * m, -510 - 58 * m, -800), W.unit(P(0.2, 0, -1)), W.unit(P(0.2 * (-1) ** m, -1, 0)), (30 - 6 * m, 20, 54), W.BLUE if m == 0 else EEL, PK, 446, 1130) for g in range(13) for m in range(3)]
    for (e, C, nm) in ((-1, MONKS, "that is a monk and he counts them"), (1, MONKS, "and that is another monk and he does not like eels")): c = P(e * 400, FY + 16, -740); f = P(0, 0, -1); man(w, c, UP, f, C, 1.75, ((0.4, 1.75), (0.7, 1.6)), 0.0, part=nm); hd(c + UP * 343, 48, f, W.BLUE, STONE, nm, False)

    for i in range(9):
        a = math.radians(16 + (164 - (16)) * i / max(1, 9 - 1)); c = P(math.cos(a) * 960, FY + 10, math.sin(a) * 960); f = W.unit(P(-math.cos(a), 0, -math.sin(a))); C = (MONKS, STONE)[i % len((MONKS, STONE))]
        if np.linalg.norm(c) < 1150: man(w, c, UP, f, C, 1.2, ((0.2, 0.3), (0.7, 1.9)), 0.15, part="they have all come to pay and it is Easter"); hd(c + UP * 1.2 * 196, 27 * 1.2, W.unit(f + UP * 0.3), W.BLUE, (MONKS, STONE)[(i + 1) % len((MONKS, STONE))], "they have all come to pay and it is Easter", i % 3 == 0)

    for i in range(23):
        for j_ in range(23):
            x, z = (i - 11) * 90, (j_ - 11) * 90; q = P(x, FY - 6, z); r_ = math.hypot(x, z)
            if np.linalg.norm(q) < 1102: fill(w, q, UP, Z, (85, 13, 85), W.BLUE if (i + 2 * j_) % 7 == 0 else MONKS if r_ < 520 else EEL if (i + j_) % 2 else STONE if (i // 2) % 2 else MONKS, "that is the water and it is all eels underneath", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "those are the eels and that is the rent", "it is a cathedral and it cost ever so many eels", "that is a stick and there are twenty-five on it")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "tower": eye([-60, 60, -1950], [0, 60, 0], 88),
    "stick": eye([-250, -250, -1950], [0, -560, -780], 44),
    "eels": eye([1450, 250, -1050], [500, -250, 0], 52),
}
PARTS = {"nucleus": "Lightship", "membrane": "Fishbones", "cytoplasm": ("Drop", "even"), "sky": "Justthechimneyplease"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Swift", "Space", 2))]
HIVES = []
