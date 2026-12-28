"""They are two ships, and they have been next to each other since China.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itwasonlyteaandtheywereallwaitingforit"
SEED = 3760
NAME = "They Came Sixteen Thousand Miles and It Was Twelve Minutes"
DESCRIPTION = "Everybody wanted the first tea. It was not any nicer. It was only that it was first. And there were some ships in China, and the men ran up and down with the boxes, and they banged them in with a mallet so that they would not rattle. And they all went on the same day. And there were two of them that were the fastest that there have ever been, and they had thirty sails each, and they had put up some more ones in between, and one of them had put up the captain's shirt. And they went past Java. And they went round Africa. And they could not see each other for weeks, and each of them said, I expect that they have sunk. And it was ninety nine days. And they came round the corner by Cornwall, and the sun came up, and there was the other one. And it was just there. And they went all the way up the Channel side by side, and people stood on the cliffs, and it was in the newspaper what they had got on. And one of them was in front by as long as it takes to boil an egg twice. And then they had to wait for the tide, and there was a tug, and it was a better tug. And they both got in on the same tide. And the men who owned them had a talk, and they were frightened that nobody would pay, so they said, let us say that it was a draw. And they shared the money. And somebody put the kettle on."
SUBJECT = "The Great Tea Race of 1866, the clippers Taeping and Ariel sailing from Foochow to London and docking on one tide."
ORIGIN = {
    "maker": "a man in London, who wanted his tea",
    "today": "they can see Cornwall, and they can see each other",
    "needs": "one more sail, and there is only his shirt",
}
SEA, TAEPING, ARIEL = W.TEAMS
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
    # there were two of them, and they had thirty sails each
    for e, C_ in ((-1, TAEPING), (1, ARIEL)):
        c = P(590 * e, -430, -60); f = W.unit(P(-0.16 * e, 0.05, -1)); s_ = np.cross(UP, f); L = 1180
        for i in range(17):
            z = -0.5 + (i + 0.5) / 17; wd = 118 * (1 - abs(2 * z) ** 3.2) ** 0.6 + 6; top = 26 + 70 * (2 * z) ** 2
            for m in range(4):
                for side in (-1, 1): d = wd * (1 - 0.30 * m ** 1.3 / 3); q = c + f * L * z + s_ * side * d + UP * (top - 46 * m); fill(w, q, W.unit(s_ * side - UP * 0.22 * m), W.unit(f), (43, 12, L / 17 * 0.92), W.BLUE if m == 1 else C_, "the fastest that there have ever been", 446, 1130)
            fill(w, c + f * L * z + UP * (top - 30), UP, f, (wd * 1.7, 9, L / 17 * 0.9), W.BLUE if i % 3 == 0 else C_, "the fastest that there have ever been", 446, 1130)
        rod(c + f * L * 0.49 + UP * 90, c + f * (L * 0.49 + 170) + UP * 150, 18, C_, "the fastest that there have ever been", 48)
        for mi, z in enumerate((0.29, 0.0, -0.29)):
            b = c + f * L * z + UP * 40; H = (880, 960, 800)[mi]; rod(b, b + UP * H, 16, W.BLUE, "they had thirty sails each", 62)
            for m in range(6):
                y = 110 + 132 * m; W_ = (290 - 34 * m) * (1.0 if mi < 2 else 0.86); 
                if y + 60 > H: continue
                for i in range(4):
                    x = (i - 1.5) / 4; q = b + UP * (y + 8) + s_ * x * W_ + f * (34 + 46 * (1 - (2 * x) ** 2)); 
                    if 440 < np.linalg.norm(q) < 1100: fill(w, q, W.unit(f - s_ * x * 0.7), UP, (W_ / 4 * 0.93, 9, 104), W.BLUE if m == 5 or (m == 2 and i in (1, 2)) else C_, "they had thirty sails each", 446, 1130)
        for m in range(4): q0 = c + f * (L * 0.49 + 150 - 46 * m) + UP * (150 - 14 * m); q1 = c + f * (L * 0.29 + 40) + UP * (800 - 120 * m); [fill(w, q0 + (q1 - q0) * (j_ + 0.5) / 7, s_, W.unit(q1 - q0), (40 - 4 * j_, 9, np.linalg.norm(q1 - q0) / 7 * 0.9), C_ if j_ % 3 else W.BLUE, "they had thirty sails each", 446, 1130) for j_ in range(7) if 440 < np.linalg.norm(q0 + (q1 - q0) * (j_ + 0.5) / 7) < 1100] if m % 2 == 0 else None
        b = c + f * 60 + UP * 40 - s_ * e * 60; man(w, b, UP, W.unit(-s_ * (s_[0] * e) + 0.2 * f), W.BLUE, 0.95, ((0.7, 2.7), (0.6, 0.7)), 0.0, part="each of them said I expect that they have sunk"); hd(b + UP * 186, 32, f, W.BLUE, C_, "each of them said I expect that they have sunk")
    # one of them had put up the captain's shirt
    q = P(330, 640, -330); [fill(w, q + P(47 * i, -46 * m, 6 * m), -Z, UP, (43, 10, 42), W.BLUE if (i, m) != (0, 0) else ARIEL, "put up the captain's shirt", 446, 1130) for m in range(4) for i in (-1, 0, 1)]; [fill(w, q + P(96 * e, -14, 0), -Z, W.unit(P(e, -0.6, 0)), (38, 10, 66), W.BLUE, "put up the captain's shirt", 446, 1130) for e in (-1, 1)]; rod(q + P(-150, 32, 0), q + P(150, 32, 0), 9, ARIEL, "put up the captain's shirt", 50)
    # and they came up the Channel side by side
    for r in range(8):
        R = 300 + 104 * r; k = round(math.tau * R / 128)
        for n in range(k):
            a = math.tau * (n + 0.5 * (r % 2)) / k; x, z = math.cos(a) * R, math.sin(a) * R; y = -690 + 34 * math.sin(z / 96 + x / 210); (fill(w, P(x, y, z), W.unit(P(-0.16 * math.cos(z / 96 + x / 210), 1, -0.36 * math.cos(z / 96 + x / 210))), P(-math.sin(a), 0, math.cos(a)), (96, 11, 120), W.BLUE if math.sin(z / 96 + x / 210) > 0.72 else SEA, "all the way up the Channel side by side", 446, 1130) if math.hypot(R, y) < 1105 else None)
    # they banged the boxes in with a mallet so that they would not rattle, and a man wanted his tea
    for n, (x, y, z, C_) in enumerate(((-90, -620, -700, SEA), (30, -620, -720, TAEPING), (-30, -535, -705, ARIEL), (120, -620, -600, SEA))): cx = P(x, y, z); [[fill(w, cx + d * 38, d, UP if abs(d[1]) < 0.5 else X, (70, 9, 70), C_ if d[1] < 0.5 else W.BLUE, "they banged the boxes in with a mallet", 446, 1130) for d in (-Z, UP, X, -X)], fill(w, cx - Z * 46, -Z, X, (12, 9, 44), W.BLUE, "they banged the boxes in with a mallet", 446, 1130)]
    q = P(-20, 560, 520); tube(w, [q, q + UP * 90, q + UP * 150], [70, 104, 64], SEA, "somebody put the kettle on", 14, 44, lambda t, k: W.BLUE if 0.4 < t < 0.6 else SEA); tube(w, [q + X * 100 + UP * 50, q + X * 165 + UP * 100, q + X * 190 + UP * 160], [30, 20, 14], SEA, "somebody put the kettle on", 7, 34); [fill(w, q + UP * (150 + 88 * math.sin(v)) + X * 88 * math.cos(v), Z, W.unit(-X * math.sin(v) + UP * math.cos(v)), (14, 12, 36), TAEPING, "somebody put the kettle on", 446, 1130) for v in np.linspace(0.3, math.pi - 0.3, 7)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "they had thirty sails each", "put up the captain's shirt", "they banged the boxes in with a mallet", "somebody put the kettle on")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "purple": eye([-250, -50, -2000], [-560, -30, -200], 52),
    "boxes": eye([0, -450, -1500], [0, -570, -680], 46),
    "side": eye([1900, 100, -900], [200, -60, -60], 58),
}
PARTS = {"nucleus": "Lightship", "membrane": "Buoys", "cytoplasm": ("Drop", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Mangrove", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "VenusBasket", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "PipeCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.8},
    {"species": "SeaSquirt", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Delphinapterus", "Mass", 2), ("Octopus", "Charge", 4), ("SpinyLobster", "Space", 4), ("Turtle", "Time", 2), ("Torpedo", "Space", 4))]
HIVES = []
