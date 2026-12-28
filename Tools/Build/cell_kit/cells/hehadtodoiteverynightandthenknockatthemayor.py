"""Shh. He is going to do it. It is nine o'clock.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadtodoiteverynightandthenknockatthemayor"
SEED = 4053
NAME = "It Has Been Eleven Hundred Years and He Has Not Missed One"
DESCRIPTION = "It is a horn and it is as long as a car, and it goes right round, and he is blowing it. And it is nine o'clock and he does it at all four corners of the big pointy stone in the market. And it was a king, and he came and he did not have anything to give them, and he gave them his horn. And he said, look after the town, and mind the Vikings. And so a man walked about all night and looked, and if you got burgled he had to pay you for it. And everybody paid him a penny for each door, and twopence if you had got a back door too, because that is where burglars come in. And then he has to go and find the mayor, wherever he is, he might be having his dinner, and he blows it three times outside, and he takes off his hat and he says, Mister Mayor, the watch is set. And he has done it in the snow. And he did it when everybody had to stay indoors, and he did it in his own garden."
SUBJECT = "Ripon Hornblower setting the watch, Wakeman of Ripon, market square obelisk, King Alfred's horn 886"
ORIGIN = {
    "maker": "a Viking, he is only passing",
    "today": "booooo, and then he does the next corner, booooo",
    "needs": "a night off, or somebody else to do it",
}
HORN, STONE, WATCH = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    # that is the horn, it goes nearly all the way round the core, it is as long as a car, and it has got silver bands
    PH = "it is his horn and a king gave it to them"; FY = -800
    pts = []; rad = []
    for i in range(25): t = i / 24; a = math.radians(-128 - 292 * t); R = 610 + 90 * t; pts.append(P(math.cos(a) * R, 60 + math.sin(a) * R, -130 - 130 * t)); rad.append(26 + 130 * t ** 1.4)
    for i in range(24):
        c = (pts[i] + pts[i + 1]) / 2; d = W.unit(pts[i + 1] - pts[i]); L = np.linalg.norm(pts[i + 1] - pts[i]); o1 = W.unit(c - d * float(np.dot(c, d))); o2 = W.unit(np.cross(d, o1)); R = (rad[i] + rad[i + 1]) / 2; k = max(5, round(math.tau * R / 62)); 
        for n in range(k): b = math.tau * (n + 0.5 * (i % 2)) / k; e_ = o1 * math.cos(b) + o2 * math.sin(b); q = c + e_ * R; fill(w, q, e_, d, (math.tau * R / k * 0.88, 14, L * 0.86), W.BLUE if i % 6 == 3 else WATCH if i % 6 == 0 and i else HORN, PH, 446, 1130) if 505 < np.linalg.norm(q) < 1085 else None
    mth = pts[-1]; d = W.unit(pts[-1] - pts[-2]); o1, o2 = W.tangent_pair(d); [fill(w, mth + d * 20 + (o1 * math.cos(b) + o2 * math.sin(b)) * 180, W.unit(o1 * math.cos(b) + o2 * math.sin(b) - d * 0.6), -o1 * math.sin(b) + o2 * math.cos(b), (62, 17, 88), W.BLUE if n % 2 else WATCH, PH, 446, 1130) for n in range(11) for b in [math.tau * n / 11] if np.linalg.norm(mth) < 1000]
    # that is him, he has got a hat with three corners and a big coat, and he has got his cheeks out
    PM = "he does it at all four corners and his cheeks go out"; c = P(-330, FY + 14, -640); f = W.unit(P(-0.15, 0, -1)); man(w, c, UP, f, WATCH, 2.1, ((0.6, 1.9), (0.7, 1.7)), 0.1, part=PM); h = c + UP * 412; hd(h, 58, f, W.BLUE, HORN, PM, False); s = P(-f[2], 0, f[0]); [fill(w, h + UP * 60 + (f * math.cos(b) + s * math.sin(b)) * 66, W.unit((f * math.cos(b) + s * math.sin(b)) + UP * 0.6), W.unit(-f * math.sin(b) + s * math.cos(b)), (62, 17, 108), W.BLUE if n == 0 else WATCH, PM, 446, 1130) for n in range(3) for b in [math.tau * n / 3 + math.pi]]; [fill(w, c + UP * (90 + 74 * m) + (f * math.cos(b) + s * math.sin(b)) * (118 - 26 * m), W.unit(f * math.cos(b) + s * math.sin(b) + UP * 0.35), -f * math.sin(b) + s * math.cos(b), (70, 13, 62 - 10 * m), W.BLUE if m == 0 and n % 3 == 0 else WATCH, PM, 446, 1130) for m in range(2) for n in range(10) for b in [math.tau * (n + 0.5 * m) / 10]]
    # that is the big pointy stone, it is in the market, and it has got a horn on the top for the wind
    PO = "that is the big pointy stone and it has got four corners"
    for m in range(18):
        y = FY + 110 + 88 * m; R = 118 - 4.4 * m; q0 = P(330, y, 480)
        for (dx, dz) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            for g in (-1, 1): q = q0 + P(dx * R + dz * g * R * 0.5, 0, dz * R + dx * g * R * 0.5); fill(w, q, P(dx, 0.05, dz), UP, (R * 0.92, 14, 82), W.BLUE if m % 6 == 5 else STONE, PO, 446, 1130) if 505 < np.linalg.norm(q) < 1085 else None
    # that is the mayor, he was having his dinner, he has still got his napkin on, and that is his front door
    PD = "that is the mayor and he was in the middle of his dinner"; c = P(500, FY + 14, -640); f = W.unit(P(-0.6, 0, -0.75)); man(w, c, UP, f, STONE, 1.8, ((0.8, 1.3), (0.1, 0.3)), 0.0, part=PD); hd(c + UP * 353, 50, f, W.BLUE, HORN, PD, False); s = P(-f[2], 0, f[0]); [fill(w, c + UP * (262 - 44 * g) + f * 84, f, UP, (88 - 26 * g, 12, 40), W.BLUE, PD, 446, 1130) for g in range(3)]; [ball(c + UP * (250) + (f * math.cos(b) + s * math.sin(b)) * 104, P(20, 20, 12), HORN, "and that is his gold chain", 8, 10) for b in (-1.0, -0.55, 0.55, 1.0)]
    for i in range(9):
        a = math.radians(10 + 20 * i); c = P(math.cos(a) * 860, 0, math.sin(a) * 860); r_ = W.unit(P(-math.cos(a), 0, -math.sin(a))); t_ = P(-math.sin(a), 0, math.cos(a)); ht = 3 + (i * 2) % 3
        for m in range(ht):
            for g in (-1, 0, 1): q = c + t_ * g * 84 + UP * (FY + 60 + 88 * m); lit = g == 0 and m; fill(w, q, r_, UP, (79, 13, 82), W.BLUE if lit else HORN if g == 0 else STONE if i % 2 else WATCH, "those are the houses and it is a penny for each door", 446, 1130) if np.linalg.norm(q) < 1090 else None
        [fill(w, c + UP * (FY + 60 + 88 * ht - 10 + 40 * 1) + t_ * g * 66, W.unit(r_ * 0.3 + UP + t_ * g * 0.8), W.unit(t_ * g - UP * 0.8), (92, 14, 150), HORN if i % 2 else STONE, "those are the houses and it is a penny for each door", 446, 1130) for g in (-1, 1)]

    for i in range(23):
        for j_ in range(23):
            x, z = (i - 11) * 90, (j_ - 11) * 90; q = P(x, FY - 6, z); r_ = math.hypot(x, z)
            if np.linalg.norm(q) < 1102: fill(w, q, UP, Z, (85, 13, 85), W.BLUE if (3 * i + 5 * j_) % 13 == 0 else HORN if (i // 2 + j_ // 2) % 2 else STONE if (i + j_) % 2 else WATCH, "that is the market place and it is nine o'clock at night", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it is his horn and a king gave it to them", "he does it at all four corners and his cheeks go out", "that is the mayor and he was in the middle of his dinner")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "horn": eye([-60, 120, -1950], [0, 50, 0], 86),
    "hornblower": eye([-450, -300, -1950], [-300, -540, -620], 44),
    "mouth": eye([750, 250, -1650], [300, 450, -200], 56),
}
PARTS = {"nucleus": "Ithasbeensometime", "membrane": "Kites", "cytoplasm": ("Star", "even"), "sky": "Skyrockets"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swift", "Space", 3), ("Moth", "Space", 2))]
HIVES = []
