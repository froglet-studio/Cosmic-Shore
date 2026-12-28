"""She is up on a rock and she is doing her hair.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hewaslookingupandnotdown"
SEED = 3377
NAME = "It Was a Very Good Song, Everybody Says So"
DESCRIPTION = "It is a big river and it goes round a corner, and there is a rock there, and it goes straight up. And at the bottom it is narrow and there are more rocks, and you can not see those. And the man in the boat had been down it a hundred times. He knew where all of the stones were. He could have done it with his eyes shut. And it was getting dark, and the top of the rock was still in the sun. And there was a lady up there. And she was doing her hair. And it was gold, and the comb was gold, and there was a very great deal of it, and it came all of the way down. And she was singing while she did it. And it was not even to him. And he thought, I will just listen to the end of this bit. And his boat went round a little, and it went round a little more. And his friend on the bank was shouting something, and he was waving both of his arms. And he thought, I wish that he would be quiet. And they say that it was her fault. And she has read that, and she has thought about it. And she would like to know where else you are meant to dry it."
SUBJECT = "The Lorelei: siren of the Rhine rock near St Goar combing her golden hair, Heinrich Heine and Clemens Brentano, the boatman wrecked on the reef."
ORIGIN = {
    "maker": "nobody, she is just always there",
    "today": "it is getting dark and it is still sunny up here",
    "needs": "her comb",
}
HAIR, ROCK, BOAT = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    for h in range(17):                                                       # it goes straight up
        y = -960 + 76 * h; R = 250 - 6 * h + 34 * math.sin(h * 1.7); cx = 640 + 26 * math.sin(h * 0.9); cz = 60; k = max(9, round(math.tau * R / 84))
        for i in range(k): a = math.tau * (i + 0.5 * (h % 2)) / k; v = P(math.cos(a), 0, math.sin(a)); p = P(cx, y, cz) + v * (R + 26 * math.sin(i * 2.7 + h)); fill(w, p, v + UP * 0.25 * math.sin(i * 1.9 + h), UP, (math.tau * R / k * 0.95, 14, 74), W.BLUE if (i * 3 + h * 5) % 11 == 0 else ROCK, "it goes straight up", 446, 1130) if 456 < np.linalg.norm(p) < 1105 else None
    c = P(560, 335, -60); sit(w, c, P(-0.45, 0, -1), BOAT, 1.95, ((0.5, 1.4), (0.6, 0.9)), "she is up on a rock"); hd = c + UP * 124 * 1.95      # she is doing her hair
    disc(P(620, 326, 60), UP, 236, ROCK, "it goes straight up", 66, 22)
    [fill(w, c + P(-40 - 34 * m, -10 - 46 * m, -120 - 16 * m) + X * 38 * q, -Z + UP * 0.4, UP, (36, 14, 44), W.BLUE if m == 4 else BOAT, "she is up on a rock", 446, 1130) for m in range(5) for q in (-1, 0, 1)]
    cp = hd + P(-150, 20, -60); [fill(w, cp + P(0, -44 + 22 * q, 0) + X * -30, Z, X, (13, 13, 62), HAIR, "the comb was gold", 446, 1130) for q in range(5)]; rod(cp + P(8, -64, 0), cp + P(8, 64, 0), 24, W.BLUE, "the comb was gold", 34)
    for s in range(11):                                                       # and it came all of the way down
        q = s - 5; ph = 0.09 * q; pts = [hd + P(-10 + 5 * q, 46 - 3 * abs(q), 10 * q), hd + P(-120 + 6 * q, 120 - 10 * abs(q), 26 * q)]
        for m in range(1, 34):
            t = m / 33; a = math.radians(58 + 600 * t) + 0.05 * math.sin(m * 0.9 + s); R = 545 + 13 * q * math.cos(m * 0.4) + 80 * t; y = 600 - 1330 * t + 32 * q * (1 - 0.3 * t) + 24 * math.sin(m * 0.7 + s * 0.5); rr = math.sqrt(max(0.0, R * R - y * y)) if abs(y) < 420 else max(330 if y > 0 else 420, math.sqrt(max(0.0, R * R - y * y))); pts.append(P(math.cos(a) * rr, y, math.sin(a) * rr))
        for m, (a0, b0) in enumerate(zip(pts, pts[1:])):
            L = np.linalg.norm(b0 - a0); d = (b0 - a0) / L; n = max(1, round(L / 84)); o = W.unit((a0 + b0) / 2)
            for z in range(n): fill(w, a0 + (b0 - a0) * (z + 0.5) / n, o, d, (29, 15, L / n * 0.95), W.BLUE if s in (2, 7) else HAIR, "it came all of the way down", 446, 1130)
    bt = P(-250, -840, -590); ax = W.unit(P(0.75, 0, 0.45)); sd = np.cross(UP, ax)      # he was not looking where he was going
    for i in range(9): t = (i + 0.5) / 9; wd = 74 * math.sin(math.pi * (0.1 + 0.8 * t)); [fill(w, bt + ax * (-210 + 420 * t) + UP * (-20 * q + 70 * (2 * t - 1) ** 2) + sd * g * (wd - 16 * q), sd * g - UP * 0.4 * q, ax, (44, 15, 32), W.BLUE if q == 0 else BOAT, "his boat went round a little", 446, 1130) for q in range(3) for g in (-1, 1)]
    rod(bt, bt + UP * 300, 17, BOAT, "his boat went round a little", 48); [fill(w, bt + ax * (-90 + 46 * x) + UP * (110 + 50 * y) - sd * (20 + 24 * math.cos((x - 2) * 0.7)), -sd, UP, (43, 12, 47), W.BLUE if x == 2 else BOAT, "his boat went round a little", 446, 1130) for x in range(5) for y in range(4) if x <= 4 - y * 0.6]
    man(w, bt - ax * 130 + UP * 10, W.unit(UP - ax * 0.25), P(0.9, 0.5, 0.2), HAIR, 1.05, ((0.8, 0.9), (0.3, 0.2)), 0.2, part="I will just listen to the end of this bit")
    fr = P(-800, -560, -260); [fill(w, fr + P(60 * x, -26 - 60 * h, 60 * z), UP, X, (56, 56, 56), W.BLUE if (x + z + h) % 5 == 0 else ROCK, "his friend on the bank", 446, 1130) for x in range(-2, 3) for z in range(-2, 3) for h in range(3) if x * x + z * z < 6 + 3 * h and np.linalg.norm(fr + P(60 * x, -26 - 60 * h, 60 * z)) < 1100]; man(w, fr + UP * 4, UP, P(0.8, 0, -0.5), BOAT, 1.25, ((0.5, 1.4), (-0.4, 1.4)), 0.4, part="his friend on the bank")
    for n, (x, z, H) in enumerate(((60, -520, 210), (190, -640, 150), (-20, -300, 170), (300, -470, 240), (-420, -260, 130), (150, -160, 120))): [fill(w, P(x, -930 + 48 * h, z) + P(math.cos(a), 0, math.sin(a)) * (92 * (1 - 48 * h / (H + 40)) + 8), P(math.cos(a), 0.6, math.sin(a)), UP, (58 * (1 - 48 * h / (H + 60)) + 12, 20, 50), W.BLUE if h == 0 else ROCK, "you can not see those", 446, 1130) for h in range(H // 48) for a in [math.tau * q / 7 + h for q in range(7)] if np.linalg.norm(P(x, -930 + 48 * h, z)) < 1050]
    for x in range(-12, 13): [fill(w, P(x * 82, -940 + 26 * math.sin(x * 0.7 + z * 1.1), z * 82), P(0.3 * math.sin(x * 0.9 + z), 1, 0.25 * math.cos(z * 1.1 + x)), P(0.8, 0, 0.5), (77, 18, 77), W.BLUE if (x * 2 + z) % 5 == 0 else ROCK if (x + z) % 7 == 0 else BOAT, "it is a big river", 446, 1130) for z in range(-10, 11) if np.linalg.norm(P(x * 82, -940, z * 82)) < 1108]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "the comb was gold", "I will just listen to the end of this bit", "his friend on the bank", "limb", "she is up on a rock", "his boat went round a little")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "boat": eye([-160, -520, -1560], [0, -660, 0], 62),
    "her": eye([860, 760, -1160], [160, 180, 0], 80),
    "side": eye([-1120, 220, -900], [0, 0, 0], 86),
}
PARTS = {"nucleus": "Koi", "membrane": "Buoys", "cytoplasm": ("Violin", "streams"), "sky": "Castles"}
FLORA = [
    {"species": "Houseleek", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "ScaleTree", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Clubmoss", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.43},
    {"species": "Cypress", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.45},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Zebra", "Space", 2), ("Spoonbill", "Charge", 5), ("Ammon", "Time", 3), ("Echidna", "Mass", 3), ("Protoceratops", "Charge", 2))]
HIVES = []
