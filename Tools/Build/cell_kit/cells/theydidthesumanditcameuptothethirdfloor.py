"""It is up to the first floor. Shut the window. Phew.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theydidthesumanditcameuptothethirdfloor"
SEED = 4106
NAME = "They All Went Home Early Because Nobody Could Think"
DESCRIPTION = "It is a street and it is full of horses, and it is full of what horses do. And everything in London went by horse, the buses, and the milk, and the doctor, and there were fifty thousand. And each one did a big bucket every day. And there was a man who did a sum, and he said, in fifty years it will be nine feet deep. And in New York somebody else did it and it came up to the window on the third floor. And so all of the clever people from everywhere had a meeting about it, it was the first one ever. And it was meant to be ten days. And they talked, and they talked, and they said, we need more carts to take it away. And somebody said, and what will pull the carts? And it went very quiet. And after three days they all went home. And the boys used to sweep a path for ladies and you gave them a penny. And then somebody made a car. And in ten years there were hardly any horses. And everybody said, hooray, the cars are so clean. And now they are having another meeting."
SUBJECT = "Great horse manure crisis of 1894, first international urban planning conference New York 1898"
ORIGIN = {
    "maker": "the horse, it is sorry, it was a very big breakfast",
    "today": "clip, clop, plop, two buckets, three buckets",
    "needs": "a cart that pulls itself, one with no bottom",
}
HEAP, HORSE, HOUSE = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    # that is the street, the houses go up both sides, and that is the heap, it has got to the third floor, the core is in it
    PH = "that is the heap and it has got up to the third floor"; FY = -800
    for i in range(23):
        for j in range(23):
            x, z = (i - 11) * 88, (j - 11) * 88; r = math.hypot(x, z); y = FY + 40 + 420 * max(0, 1 - ((r - 560) / 330) ** 2) * (0.25 if z < -330 and abs(x) < 480 else 1) + 26 * math.sin(x / 90) * math.cos(z / 110); q = P(x, y, z)
            if 508 < np.linalg.norm(q) < 1085: fill(w, q, W.unit(P(0.3 * math.sin(x / 90 + i), 1, 0.3 * math.cos(z / 80 + j)) - P(x, 0, z) / 1400), P(1, 0, 0.2 * math.sin(i * j)), (84, 14, 84), W.BLUE if (3 * i + 5 * j) % 17 == 0 else HEAP if (i + j) % 5 else HORSE, PH, 446, 1130)
    for e in (-1, 1):
        for i in range(9):
            z = -430 + 112 * i
            for m in range(15):
                y = -640 + 104 * m; x = e * (720 if i % 3 else 690); q = P(x, y, z); win = m % 3 == 1 and i % 2 == 0
                if 508 < np.linalg.norm(q) < 1088: fill(w, q, X, UP, (104, 13, 97), W.BLUE if win else HOUSE if (i // 3 + m // 3) % 2 else HORSE, "those are the houses and they have shut the windows", 446, 1130)
    # that is the horse, he is ever so big, he has got a hat on, he is not looking at anybody
    PO = "that is the horse and he is not looking at anybody"; c = P(-300, FY + 30, -690); f = X; ball(c + UP * 230, P(170, 78, 78), HORSE, PO, 44, 14); [fill(w, c + P(dx, 46 + 62 * m, dz), Z, UP, (34, 34, 57), W.BLUE if m == 0 else HORSE, PO, 446, 1130) for dx in (-120, 120) for dz in (-44, 44) for m in range(3)]; tube(w, [c + P(150, 280, 0), c + P(215, 380, 0), c + P(250, 440, 0)], [58, 46, 40], HORSE, PO, 8, 52, lambda t, k: W.BLUE if k == 2 else HORSE, th=12); ball(c + P(310, 430, 0), P(78, 38, 38), HORSE, PO, 25, 12); [fill(w, c + P(262, 494 + 28 * g, e * 22), X, UP, (18, 14, 27), HORSE, PO, 446, 1130) for e in (-1, 1) for g in range(2)]; [fill(w, c + P(-190 - 22 * g, 250 - 56 * g, 0), X, UP, (40, 18, 54), W.BLUE if g == 1 else HEAP, PO, 446, 1130) for g in range(3)]; [ball(c + P(-230 + 8 * g, 30 + 34 * g, 0), P(44 - 10 * g, 24, 44 - 10 * g), HEAP, PO, 16, 11) for g in range(3)]
    # those are the clever men, they are at a table on top of it, and that is the boy, he sweeps, it is a penny
    PM = "those are the clever people and nobody can think of anything"
    for i in range(8): [fill(w, P((i - 3.5) * 92, 600, -80 + 88 * g), UP, X, (82, 18, 86), W.BLUE if (i + g) % 4 == 0 else HOUSE, PM, 446, 1130) for g in range(3)]
    for i in range(9): x = (i - 4) * 92; s_ = -1 if i % 2 else 1; c = P(x, 540, 8 + s_ * 210); f = P(0, 0, -s_); sit(w, c, f, HORSE if i % 3 else HEAP, 1.35, ((0.5, 1.7), (0.9, 1.9)), PM); hd(c + UP * 165, 40, W.unit(f - UP * 0.3), W.BLUE, HEAP if i % 3 else HOUSE, PM, i % 4 == 1); [fill(w, c + UP * (212 + 26 * g), UP, X, (76 - 26 * g, 12 + 20 * g, 76 - 26 * g), HOUSE, PM, 446, 1130) for g in range(2)]
    PB = "that is the boy and he makes a path and it is a penny"; c = P(330, FY + 40, -730); f = W.unit(P(-0.6, 0, -0.5)); man(w, c, W.unit(UP + f * 0.2), f, HOUSE, 1.3, ((0.9, 1.0), (0.9, 1.3)), 0.3, part=PB); hd(c + W.unit(UP + f * 0.2) * 255, 40, f, W.BLUE, HORSE, PB, False); d = W.unit(P(-0.6, -0.9, -0.3)); [fill(w, c + UP * 200 + f * 60 + d * (50 * g), -Z, d, (16 if g < 4 else 66, 16, 46), W.BLUE if g == 4 else HOUSE, PB, 446, 1130) for g in range(5)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is the horse and he is not looking at anybody", "those are the clever people and nobody can think of anything", "that is the boy and he makes a path and it is a penny")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "street": eye([-60, 160, -1950], [0, 20, 0], 88),
    "horse": eye([-100, -350, -1950], [-160, -510, -690], 44),
    "meeting": eye([100, 1000, -1500], [0, 640, 0], 48),
}
PARTS = {"nucleus": "Gears", "membrane": "Cartwheels", "cytoplasm": ("Spore", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Pollen", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Ginkgo", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Teasel", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Archaeopteryx", "Mass", 4), ("Colugo", "Space", 4), ("Earwig", "Time", 4), ("Corgi", "Charge", 4), ("Drongo", "Space", 4))]
HIVES = []
