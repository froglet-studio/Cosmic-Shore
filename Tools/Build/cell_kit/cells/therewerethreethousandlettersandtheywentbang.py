"""Stand back from the letter box. Further. Further than that.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "therewerethreethousandlettersandtheywentbang"
SEED = 4030
NAME = "They Took the Bomb Out and They Put the Post In"
DESCRIPTION = "It is a rocket and it is red and blue, and it is coming down in a field, and it is full of letters. And it was a proper one, it was the kind that you have in a war. And they took the bang bit out of the end, and they put in two metal boxes, and there were three thousand letters in them. And they were all the same letter. And a submarine fired it, and it went over the sea, and it only took twenty two minutes, and it landed on its tummy. And the postmaster was there, and he had got his hat on, and he opened it with a screwdriver. And he said, before there is a man on the moon you will get your letters by rocket. And there were stamps on them for four cents. And nobody ever did it again. And there was a man on the moon ten years after. And my birthday card took nine days, and it was only from my aunty in Leeds."
SUBJECT = "Regulus missile mail 1959, USS Barbero, Arthur Summerfield, Mayport Florida, 3000 letters"
ORIGIN = {
    "maker": "a postmaster, he has got a screwdriver",
    "today": "before there is a man on the moon, I promise",
    "needs": "a softer field, and quite a lot of sticky tape",
}
ROCKET, LETTERS, SEA = W.TEAMS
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
    # that is the rocket, it is red and blue, and it is coming in, and the core is the box with the letters in
    PR = "they took the bang bit out and they put the post in"; FY = -790; ax = W.unit(P(0.93, -0.26, -0.26)); e1 = W.unit(np.cross(ax, UP)); e2 = np.cross(e1, ax)
    for s_ in range(-11, 13):
        t = s_ * 86; r = 505 if t < 420 else 505 * math.sqrt(max(0.02, 1 - ((t - 420) / 640) ** 2)); k = max(6, round(math.tau * r / 86))
        for n in range(k):
            b = math.tau * (n + 0.5 * (s_ % 2)) / k; d = e1 * math.cos(b) + e2 * math.sin(b)
            if d[2] < -0.10 and -330 < t < 330 and d[1] > -0.75: continue
            q = ax * t + d * r; fill(w, q, W.unit(d + ax * (0 if t < 420 else (t - 420) / 640)), ax, (math.tau * r / k * 0.9, 14, 81), W.BLUE if s_ in (-5, 5) or (s_ % 4 == 0 and n % 3 == 0) else LETTERS if s_ in (-4, 4) else ROCKET, PR, 446, 1130) if 498 < np.linalg.norm(q) < 1085 else None
    for b in (0, math.pi, math.pi / 2, -math.pi / 2): d = e1 * math.cos(b) + e2 * math.sin(b); nn = np.cross(d, ax); [fill(w, q, nn, d, (84, 20, 80), W.BLUE if g == 3 else SEA, PR, 446, 1130) for g in range(4) for m in range(3 - (g > 1)) for q in [ax * (-840 + 88 * m + 40 * g) + d * (300 + 86 * g)] if 500 < np.linalg.norm(q) < 1085]
    # and those are the letters, there are three thousand, and they are all the same letter, and they are coming out
    PL = "there were three thousand of them and they were all the same letter"
    for i in range(90):
        t = i / 90; b = i * 0.9; q = P(-330 + 760 * ((i * 0.7549) % 1), -330 - 380 * t, -430 - 330 * ((i * 0.5698) % 1)); n_ = W.unit(P(0.5 * math.sin(b), 0.9, -0.7)); tt = W.unit(np.cross(n_, P(math.cos(b), 0, 0.3))); fill(w, q, n_, tt, (60, 11, 88), W.BLUE if i % 4 == 0 else LETTERS, PL, 446, 1130) if 510 < np.linalg.norm(q) < 1085 else None
    # that is the postmaster, he has got his hat on, and he has got a screwdriver, and those are the sailors, they are saluting
    PM = "that is the postmaster and he opened it with a screwdriver"; c = P(-380, FY + 14, -660); f = W.unit(P(0.7, 0, 0.35)); man(w, c, UP, f, SEA, 2.0, ((1.0, 1.9), (0.1, 0.2)), 0.1, part=PM); h = c + UP * 392; hd(h, 54, W.unit(f + UP * 0.4), W.BLUE, ROCKET, PM, False); [fill(w, h + UP * (48 + 34 * g), UP if g == 0 else f, X, (136, 13, 136) if g == 0 else (80, 76, 34), W.BLUE if g == 1 else SEA, PM, 446, 1130) for g in range(4)]
    for i in range(6): a = math.radians(-60 + 22 * i); c = P(math.cos(a) * 790, FY + 12, math.sin(a) * 760); f = W.unit(P(-math.cos(a) - 0.4, 0, -math.sin(a) - 0.5)); man(w, c, UP, f, (SEA, LETTERS)[i % 2], 1.6, ((0.3, 2.2), (0.0, 0.1)), 0.0, part="and those are the sailors and they are being ever so good"); hd(c + UP * 314, 43, f, W.BLUE, ROCKET, "and those are the sailors and they are being ever so good", False); fill(w, c + UP * 366, UP, X, (74, 24, 74), W.BLUE, "and those are the sailors and they are being ever so good", 446, 1130)
    # and that is the submarine, it went whoosh, it is over there in the sea, and there is the smoke
    PS = "it was a submarine and it went whoosh and it took twenty minutes"; S = P(-560, -560, 560); u = W.unit(P(-0.75, 0, -0.65)); tube(w, [S - u * 330, S - u * 200, S + u * 200, S + u * 330], [40, 96, 96, 40], SEA, PS, 11, 80, lambda t, k: W.BLUE if k == 3 else SEA, th=13); [fill(w, S + UP * (130 + 70 * m) + u * (g - 0.5) * 80 + W.unit(P(-u[2], 0, u[0])) * e * 38, P(-u[2] * e, 0, u[0] * e), UP, (75, 14, 66), W.BLUE if m else SEA, PS, 446, 1130) for m in range(2) for g in range(2) for e in (-1, 1)]
    for g in range(9): t = g / 8; q = P(-720 + 60 * math.sin(t * 3), -330 + 900 * t, 520 - 260 * t); q = q * min(1, 1000 / np.linalg.norm(q)); ball(q, P(40 + 46 * (1 - t), 36 + 34 * (1 - t), 40 + 46 * (1 - t)), W.BLUE if g % 3 == 2 else LETTERS, PS, 22, 13) if np.linalg.norm(q) > 660 else None
    for i in range(24):
        for j_ in range(24):
            x, z = (i - 11.5) * 87, (j_ - 11.5) * 87; sea = z > 250 - 0.35 * x; y = FY + (26 * math.sin(x / 120 + z / 90) - 16 if sea else 0); q = P(x, y, z)
            if np.linalg.norm(q) < 1100: fill(w, q, W.unit(P(-0.2 * math.cos(x / 120 + z / 90), 1, -0.26 * math.cos(x / 120 + z / 90))) if sea else UP, W.unit(P(0, 0.26 * math.cos(x / 120 + z / 90) if sea else 0, 1)), (82, 13, 82), W.BLUE if (3 * i + 5 * j_) % 13 == 0 else SEA if sea else LETTERS if (i + j_) % 2 else ROCKET, "that is the field and it came down on its tummy", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "there were three thousand of them and they were all the same letter", "that is the postmaster and he opened it with a screwdriver", "it was a submarine and it went whoosh and it took twenty minutes")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "rocket": eye([-60, 140, -1950], [0, 10, 0], 84),
    "postmaster": eye([-150, -350, -1950], [-280, -580, -620], 46),
    "submarine": eye([-950, -250, 1750], [-560, -520, 500], 50),
}
PARTS = {"nucleus": "Lightship", "membrane": "Signals", "cytoplasm": ("Star", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "MonkeyPuzzle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Gentian", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.9},
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "AngelTrumpet", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Fox", "Time", 2), ("Badger", "Mass", 4), ("Stegosaur", "Space", 2), ("Ammon", "Time", 3), ("Styracosaurus", "Charge", 2))]
HIVES = []
