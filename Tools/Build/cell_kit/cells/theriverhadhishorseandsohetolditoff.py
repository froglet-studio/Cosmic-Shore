"""You wet my horse. You stay there. I am going to get a spade.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theriverhadhishorseandsohetolditoff"
SEED = 4021
NAME = "He Was Going to Have a War and He Stopped for the Summer"
DESCRIPTION = "It is a river and it is in a lot of trouble, and there is a king and he is pointing at it. And he had got some white horses, and they were special, they were holy. And they came to a river, and one of them was showing off, and it jumped in, and it went under and it did not come out. And he was ever so angry. And he said to the river, I will make you so small that a lady can walk over you and not get her knees wet. And he was on his way to a war, and he stopped. And he got all of his soldiers, and he put them in two rows, one row on each side, and he gave them a spade each. And they dug a hundred and eighty ditches on that side and a hundred and eighty on this side, and it took them all the summer. And all the water went off in little bits. And then he went and did the war. And I do not think that the river knew."
SUBJECT = "Cyrus the Great punishes the river Gyndes, 360 channels, Herodotus, sacred white horse"
ORIGIN = {
    "maker": "a king, he is ever so cross with some water",
    "today": "and you, and you, and dig, and DIG",
    "needs": "a new white horse, and a bucket",
}
KING, RIVER, SAND = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    # that is the river, it goes right round and it comes at you, and the core is where it goes under, and he told it off
    PR = "it had got his horse and so he told it off"; FY = -760
    def rz(x, z): return 90 * math.sin(z / 260)
    for i in range(25):
        for j_ in range(25):
            x, z = (i - 12) * 86, (j_ - 12) * 86; d = x - rz(x, z); r = math.hypot(x, z); w_ = 210
            y = FY - 20 if abs(d) < w_ else FY + 40; dit = abs(d) >= w_ and j_ % 4 == 1
            if dit: y = FY - 12
            q = P(x, y + (14 * math.sin(z / 70 + x / 90) if abs(d) < w_ else 0), z)
            if np.linalg.norm(q) < 1102: fill(w, q, UP if abs(d) >= w_ else W.unit(P(0, 1, -0.2 * math.cos(z / 70 + x / 90))), Z, (81, 13, 81), (W.BLUE if (i + 2 * j_) % 4 == 0 else RIVER) if abs(d) < w_ or dit else SAND, PR if abs(d) < w_ else "they dug three hundred and sixty of them and it took all summer", 446, 1130)
    # and that is the horse, he is white, he was showing off, he has jumped in, and that is the splash
    PH = "he was a holy horse and he was showing off"; c = P(-90, -560, -640); u = W.unit(P(-0.5, 0.85, 0)); f = W.unit(P(0.85, 0.5, -0.12)); beast(w, c, u, f, W.BLUE, 1.5, legs=70, neck=(52, 58), ears=18, nose=40, tail=((-34, 30), (-60, 10)), part=PH); s = W.unit(np.cross(u, f)); [fill(w, c + f * (44 + 12 * g) + u * (108 + 20 * g) - f * 18, s, u, (54, 11, 30), KING, PH, 446, 1130) for g in range(4)]
    for i in range(30): b = i * W.GOLDEN; R = 210 + 90 * ((i * 0.7549) % 1); h = 130 * ((i * 0.5698) % 1); q = P(-60 + math.cos(b) * R, FY + 30 + h, -640 + math.sin(b) * R * 0.8); dn = W.unit(P(math.cos(b), 1.4, math.sin(b))); fill(w, q, W.unit(np.cross(dn, P(-math.sin(b), 0, math.cos(b)))), dn, (24, 12, 62), RIVER if i % 3 else W.BLUE, "and it went splash and it did not come out", 446, 1130) if np.linalg.norm(q) > 520 else None
    # that is the king, he is on the core, no, that is his crown, it is on the core, and that is his beard, it is all curls, and he is shouting
    PK = "I will make you so small that a lady can walk over you"
    for r in range(3): R = 448 - 6 * r; [fill(w, q, P(math.cos(a), 0, math.sin(a)), UP, (math.tau * R / 34 * 0.9, 17, 76), W.BLUE if (n + r) % 4 == 0 else KING, PK, 446, 1130) for n in range(34) for a in [math.tau * (n + 0.5 * (r % 2)) / 34] for q in [P(math.cos(a) * R, 260 + 82 * r, math.sin(a) * R)] if np.linalg.norm(q) > 500]
    for n in range(12): a = math.tau * n / 12; [fill(w, P(math.cos(a) * 440, 500 + 62 * m, math.sin(a) * 440), P(math.cos(a), 0, math.sin(a)), UP, (120 - 40 * m, 17, 58), W.BLUE if m == 2 else KING, PK, 446, 1130) for m in range(3)]
    for r in range(6):
        for i in range(9 - abs(r - 1)): t = (i - (8 - abs(r - 1)) / 2); a = math.radians(-90 + t * 13.5); R = 500 + 13 * r; q = P(math.cos(a) * R * 1.0, -175 - 62 * r, math.sin(a) * R); fill(w, q, W.unit(P(math.cos(a), 0.1, math.sin(a))), W.unit(P(0.6 * (1 if (i + r) % 2 else -1), 1, 0)), (56, 26, 66), W.BLUE if (i + r) % 5 == 0 else KING, PK, 446, 1130) if np.linalg.norm(q) > 498 and r < 5 else None
    for e in (-1, 1): ball(P(e * 145, 110, -492), P(52, 32, 24), W.BLUE, PK, 22, 13); ball(P(e * 138, 100, -516), P(22, 22, 14), RIVER, PK, 13, 11); [fill(w, P(e * (66 + 56 * g), 160 + 26 * g, -500 + 12 * g), W.unit(P(0, 0.2, -1)), W.unit(P(e, 0.45, 0)), (26, 24, 54), KING, PK, 446, 1130) for g in range(4)]
    [fill(w, P(0, 50 - 48 * g, -506 - 9 * g), -Z, UP, (32 + 10 * g, 26, 44), SAND, PK, 446, 1130) for g in range(3)]; [fill(w, P(math.cos(b) * 74, -128 + math.sin(b) * 34, -502), -Z, P(-math.sin(b), math.cos(b) * 0.5, 0), (15, 22, 38), RIVER, PK, 446, 1130) for n in range(9) for b in [math.tau * n / 9]]
    # and those are the soldiers, there is a row on this side and a row on that side, and they have all got a spade
    PS = "and he put them in two rows and he gave them a spade each"
    for i in range(8):
        for e in (-1, 1):
            z = -620 + 172 * i; x = e * (470 + 90 * (i % 2)) + rz(0, z); c = P(x, FY + 54, z)
            if np.linalg.norm(c) > 1010: continue
            f = W.unit(P(-e * 0.5, 0, -0.8)); C = KING if (i + (e > 0)) % 3 == 0 else SAND; man(w, c, UP, f, C, 1.35, ((0.8, 1.0), (0.8, 0.7)), 0.35, part=PS); hd(c + UP * 264, 37, W.unit(f - UP * 0.4), W.BLUE, RIVER, PS, False); p0 = c + f * 104 + UP * 170; [fill(w, p0 - UP * 52 * m + f * 8 * m, f, UP, (13 if m < 3 else 56, 13, 47), W.BLUE if m == 3 else KING, PS, 446, 1130) for m in range(4)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he was a holy horse and he was showing off", "and he put them in two rows and he gave them a spade each", "I will make you so small that a lady can walk over you")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "king": eye([-60, 180, -1950], [0, 0, 0], 84),
    "horse": eye([350, -250, -1950], [-20, -560, -620], 42),
    "soldiers": eye([1050, 250, -1500], [150, -560, -100], 56),
}
PARTS = {"nucleus": "Druse", "membrane": "Signals", "cytoplasm": ("Drop", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "OldManCactus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Boojum", "element": "Time", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "WaterNet", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "DesertRose", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Pike", "Charge", 2), ("Apalone", "Space", 4), ("Backswimmer", "Time", 3), ("Tadpole", "Mass", 4), ("Monitor", "Charge", 4))]
HIVES = []
