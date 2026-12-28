"""Any books? Anything to read? No, I am afraid that is a book.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theylookedinallthebagsforbooksandyougotacopy"
SEED = 4032
NAME = "They Were Not Looking for Gold and They Took His Cookbook"
DESCRIPTION = "It is a ship and there are men on it, and they are going through everybody's bags, and they are from the library. And the king wanted to have all the books there are, every one. And he bought them, and he borrowed them and he did not give them back. And then he had an idea. And when a ship came in, some men got on it. And they were not looking for treasure. And they said, have you got any books. And they took them all away, even if you were half way down one, and there were people in the library who copied them out, very fast. And you did get one back. And it was the copy. And they kept yours, and they wrote on it, from the ships. And he borrowed some plays from another town, they were the only ones, and he had to leave a huge heap of silver so that he would bring them back. And he kept the plays. And he said, you can keep the silver."
SUBJECT = "Library of Alexandria ships collection, books seized from ships, Ptolemy III, copies returned, Athens tragedies deposit"
ORIGIN = {
    "maker": "a captain, he only wanted some water",
    "today": "have you finished it, no, well, that is a pity",
    "needs": "a longer reading list, and somewhere to sit",
}
SHIP, SCROLL, WALL = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    # that is the library, it goes right round, it is all holes and there is a book in every one, and the core is the reading lamp
    PL = "he wanted all of the books there are and he meant all of them"; FY = -790
    for i in range(31):
        a = math.radians(-34 + 248 * i / 30); d = P(math.cos(a), 0, math.sin(a)); t = P(-d[2], 0, d[0])
        for m in range(9):
            y = -590 + 140 * m; R = 880 if abs(y) < 500 else 790; q = d * R + UP * y
            if np.linalg.norm(q) > 1040: continue
            fill(w, q - UP * 66, UP, t, (110, 13, 126), W.BLUE if (i + m) % 8 == 0 else WALL, PL, 446, 1130); fill(w, q + t * 63, t, UP, (110, 13, 116), WALL, PL, 446, 1130) if i % 2 == 0 else None
            if (i * 5 + m * 3) % 7: [fill(w, q - d * 44 + t * x_ * 30 + UP * (y_ * 27 - 24), -d, UP, (25, 24, 25), W.BLUE if (x_ + y_ + i) % 2 else SCROLL, PL, 446, 1130) for x_ in (-1, 0, 1) for y_ in range(2)]
    # that is the ship, it has come in, and there are the men, and they are going through all of the bags
    PS = "a ship came in and they were not looking for gold"; S = P(60, -560, -600); u = W.unit(P(1, 0, 0.12)); v = P(-u[2], 0, u[0])
    for m in range(9):
        t = (m - 4) * 86; wd = 150 * math.sqrt(max(0.05, 1 - (t / 430) ** 2)); lift = 0.00055 * t * t
        for g in range(3):
            for e in (-1, 1): q = S + u * t + v * e * (wd * (0.45 + 0.3 * g)) + UP * (-120 + 58 * g + lift); fill(w, q, W.unit(v * e - UP * (0.9 - 0.4 * g)), u, (62, 14, 82), W.BLUE if g == 2 and m % 2 else SHIP, PS, 446, 1130) if 500 < np.linalg.norm(q) < 1085 else None
        q = S + u * t + UP * (-10 + lift * 0.4); fill(w, q, UP, u, (wd * 1.4, 13, 82), SCROLL if m % 2 else W.BLUE, PS, 446, 1130) if 500 < np.linalg.norm(q) < 1085 else None
    pr = S + u * 480 + UP * 110; tube(w, [S + u * 400 + UP * 20, pr, pr + UP * 90 - u * 20], [26, 22, 18], SHIP, PS, 6, 52, th=12); ball(pr + UP * 120, P(30, 34, 30), W.BLUE, PS, 16, 12)
    for (t, C, k_, a1, a2) in ((-250, WALL, 1.35, (0.9, 0.6), (0.9, 0.9)), (-70, SHIP, 1.35, (0.3, 2.0), (0.3, 2.0)), (130, WALL, 1.35, (0.7, 1.7), (0.2, 0.2)), (300, SHIP, 1.25, (0.8, 1.3), (0.8, 1.3))): c = S + u * t + UP * 4 - v * 0; f = W.unit(P(0.4 * (1 if t < 0 else -1), 0, -1)); man(w, c, UP, f, C, k_, (a1, a2), 0.1, part="they looked in all of the bags and they took his cookery book"); hd(c + UP * k_ * 196, 27 * k_, f, W.BLUE, SCROLL, "they looked in all of the bags and they took his cookery book", False); b0 = c + f * 90 + UP * (60 if t != 130 else 230); [fill(w, b0 + X * (g - 1) * 26, Z, UP, (23, 23, 64), W.BLUE if g == 1 else SCROLL, "they looked in all of the bags and they took his cookery book", 446, 1130) for g in range(3)]
    # and those are the men who copy them out, they are ever so quick, and there is one going all the way round the core
    PC = "they copied it out ever so fast and you got the copy"
    for n in range(80):
        a = math.radians(-60 + 300 * n / 79); y = -250 + 520 * n / 79; R = 545 + 26 * math.sin(4 * a); q = P(math.cos(a) * R, y, math.sin(a) * R)
        if math.sin(a) < -0.5 and abs(y) < 200: continue
        [fill(w, q + UP * (g - 1) * 38, P(math.cos(a), 0, math.sin(a)), UP, (37, 12, 35), W.BLUE if (n % 3 and g != 1 and n % 5) else SCROLL, PC, 446, 1130) for g in range(3)]
    for (x, z) in ((-620, -330), (-700, 120), (620, 330), (700, -130)): c = P(x, FY + 60, z); f = W.unit(P(-x, 0, -z)); sit(w, c + UP * 40, f, (SHIP, WALL)[z > 0], 1.6, ((0.8, 0.7), (0.8, 0.5)), PC); hd(c + UP * 236, 42, W.unit(f - UP * 0.5), W.BLUE, SCROLL, PC, False); [fill(w, c + f * 130 + UP * (100 - 40 * g), W.unit(UP - f * 0.3) if g == 0 else f, f if g == 0 else UP, (130 if g == 0 else 40, 14, 90 if g == 0 else 74), W.BLUE if g == 0 else SHIP, PC, 446, 1130) for g in range(2)]
    for i in range(23):
        for j_ in range(23):
            x, z = (i - 11) * 90, (j_ - 11) * 90; sea = z < -330; q = P(x, FY - 6 + (16 * math.sin(x / 80 + z / 60) if sea else 0), z)
            if np.linalg.norm(q) < 1102: fill(w, q, UP, Z, (85, 13, 85), W.BLUE if ((i + 2 * j_) % 4 == 0 if sea else (i + j_) % 5 == 0) else SHIP if sea else WALL if (i + j_) % 2 else SHIP, "that is the harbour and that is as far as you can go", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "they looked in all of the bags and they took his cookery book", "a ship came in and they were not looking for gold", "they copied it out ever so fast and you got the copy")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "library": eye([-100, 200, -1950], [0, 0, 0], 84),
    "ship": eye([250, -200, -1950], [60, -510, -620], 44),
    "copying": eye([-1200, -100, -1300], [-560, -450, -100], 52),
}
PARTS = {"nucleus": "Candles", "membrane": "Compasses", "cytoplasm": ("Feather", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "PassionFlower", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "Elkhorn", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "SeaLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "SpiderLily", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("CoconutCrab", "Mass", 4), ("Hapalochlaena", "Space", 4), ("Solaster", "Charge", 4), ("Amphiprion", "Time", 4), ("Guitarfish", "Charge", 4))]
HIVES = []
