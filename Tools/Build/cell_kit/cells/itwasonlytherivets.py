"""It is a boat and there is not any boat in it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itwasonlytherivets"
SEED = 3325
NAME = "She Had a Feeling About the Bump"
DESCRIPTION = "There was a lady and she had some bumps in her garden, great big ones, by the river. And her friend saw some soldiers walking about on them at night, and they were not there. So she got a man on a bicycle from the museum, and he talked like the people round there, and he had never been to a proper school for it. And he dug it with a coal shovel and a pastry brush. And he found a bit of iron, and he knew what it was. It was a rivet. And then there was another one. And they went all along in rows, and it was a boat. And there was no wood at all. It had all gone. But it had pressed itself into the sand, so there was every plank, only it was made of nothing. And somebody had pulled it up from the river, the whole thing, and put it in a hole and put a hill on it, for a king. And in the middle there was a room. And there was a helmet in a hundred bits, and it has got a face, and its eyebrows and its nose and its moustache are a bird. And there was a gold buckle, and a purse with no purse left. And there was not a king. They looked for him everywhere. And she said, they can have it all, for the museum. And then there was a war on, so it went down in a tube station. And somebody drove tanks over the boat."
SUBJECT = "The Sutton Hoo ship burial, Suffolk 1939: Basil Brown uncovers rows of rivets and the ghost of an Anglo-Saxon ship in the sand, the helmet whose face is a flying bird, Mrs Pretty and the mounds"
ORIGIN = {
    "maker": "a king, or his friends",
    "today": "there is no wood left",
    "needs": "to be put back under",
}
SHIP, HILL, FACE = W.TEAMS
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


def tube(w, pts, radii, dom, part, n=12, step=46.0, bands=None):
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
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, 16, L[-1] / m * 0.88), dom if bands is None else bands(u, e), part, 448.0, 1150.0)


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
    half = lambda t: 520 * max(0.0, 1 - abs(t) ** 2.4) ** 0.62                 # it was only the rivets
    keel = lambda t: -760 + 330 * abs(t) ** 3.2
    def hull(t, u): b = half(t); s = 1 if u > 0 else -1; q = abs(u); return P(t * 960, keel(t) + (330 + 90 * abs(t) ** 2) * q ** 1.9 * (1 - 0.15 * abs(t)), s * b * math.sin(q * math.pi / 2) - 40)
    for i in range(-24, 25):
        t = i / 25
        for j in range(-8, 9):
            u = j / 8; p = hull(t, u)
            if half(t) < 60 and j % 2: continue
            du = hull(t, min(1, u + 0.02)) - hull(t, max(-1, u - 0.02)); dt = hull(t + 0.01, u) - hull(t - 0.01, u)
            if np.linalg.norm(du) < 1e-6 or not 446 < np.linalg.norm(p) < 1125: continue
            n = W.unit(np.cross(du, dt)); n = n if n[1] < 0 else -n
            if i % 4 == 0: fill(w, p - n * 24, n, du, (34, 34, max(24, np.linalg.norm(hull(t, min(1, u + 1 / 16)) - hull(t, max(-1, u - 1 / 16))) * 0.92)), W.BLUE if i % 8 == 0 else SHIP, "it was a boat", 446, 1130)
            elif abs(j) % 2 == 0 or j == 0: fill(w, p, n, dt, (30, 18, 38), SHIP if (i + j) % 5 else W.BLUE, "it was only the rivets", 446, 1130)
    for g in (-1, 1): tube(w, [hull(g * 0.93, 0), hull(g * 0.99, 0) + P(g * 10, 40, 0), P(g * 1000, -230, -40), P(g * 985, -60, -40), P(g * 900, 60, -40)], [40, 40, 36, 30, 22], SHIP, "it was a boat", 9, 46, lambda t, k: W.BLUE if k % 4 == 0 else SHIP)
    on = lambda x, y, r=486: P(x, y, -math.sqrt(max(0.0, r * r - x * x - y * y)))      # its face is a bird
    def arc(pts, wd, dom, part, th=20, r=492, rows=1):
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            L = math.hypot(x1 - x0, y1 - y0); k = max(1, round(L / 40))
            for m in range(k):
                t = (m + 0.5) / k; x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t; d = P(x1 - x0, y1 - y0, 0); s = P(-d[1], d[0], 0) / L
                for q in range(rows): o = (q - (rows - 1) / 2) * wd; p = on(x + s[0] * o, y + s[1] * o, r); fill(w, p, p, d, (wd * 0.92, th, L / k * 0.92), W.BLUE if rows == 3 and q == 1 else dom, part, 446, 1130)
    for g in (-1, 1):
        arc([(g * 40, 110), (g * 120, 166), (g * 220, 180), (g * 320, 130), (g * 370, 60)], 28, FACE, "its eyebrows are a bird", 26, 500, 3)
        arc([(g * 20, -170), (g * 80, -196), (g * 160, -190), (g * 220, -160)], 26, FACE, "and its moustache", 24, 500, 3)
        for a in range(12): b = math.tau * a / 12; p = on(g * 175 + math.cos(b) * 84, 40 + math.sin(b) * 58, 488); fill(w, p, p, P(-math.sin(b) * 84, math.cos(b) * 58, 0), (22, 16, 36), HILL if a % 2 else W.BLUE, "it has got a face", 446, 1130)
        for r in range(6): [fill(w, on(g * (300 + 30 * q - 8 * r), -90 - 56 * r, 488), on(g * (300 + 30 * q), -90 - 56 * r, 488), UP, (28, 18, 51), W.BLUE if (r + q) % 3 == 0 else HILL, "there was a helmet in a hundred bits", 446, 1130) for q in range(0, 4) if (300 + 30 * q - 8 * r) ** 2 + (90 + 56 * r) ** 2 < 470 ** 2]
    arc([(0, 130), (0, 20), (0, -150)], 30, FACE, "its nose", 34, 506, 3)
    for m in range(4): p = on(0, 176 + 40 * m, 506); fill(w, p, p, UP, (52 - 9 * m if m else 40, 30, 37), FACE if m else W.BLUE, "its eyebrows are a bird", 446, 1130)
    for i in range(-5, 6): p = on(i * 40, -262 - 0.0006 * (i * 40) ** 2, 490); fill(w, p, p, X, (24, 16, 37), HILL if i % 2 else W.BLUE, "it has got a face", 446, 1130)
    for m in range(26):                                                       # over the top
        a = -0.95 + 0.09 * m; v = P(0, math.cos(a), math.sin(a)); [fill(w, v * 508 + X * q * 34, v, np.cross(X, v), (32, 40 if q == 0 else 24, 42), FACE if q == 0 else W.BLUE if m % 3 == 0 else SHIP, "over the top of its head", 446, 1130) for q in (-1, 0, 1)] if a > -0.62 else None
    for i in range(260):                                                      # and put a hill on it
        a = i * W.GOLDEN; r = 900 * math.sqrt((i + 0.5) / 260); x, z = math.cos(a) * r, math.sin(a) * r
        if z < 120 - 0.1 * abs(x): continue
        p = P(x, 640 - 0.00095 * r * r, z); n = P(x * 0.0019, 1, z * 0.0019)
        fill(w, p, n, X, (84, 19, 84), W.BLUE if i % 7 == 0 else HILL, "and put a hill on it", 446, 1130) if np.linalg.norm(p) < 1110 else None
        if i % 3 == 0 and np.linalg.norm(p) < 1060: fill(w, p + W.unit(n) * 44, P(0.2, 0, -1), n + P(0.3 * math.sin(i), 0, 0), (13, 11, 50), HILL, "and put a hill on it", 446, 1130)
    c = P(-400, -620, -560); man(w, c, UP, P(0.8, 0, 0.4), HILL, 1.5, ((1.2, 0.0), (1.1, 0.2)), 0.3, part="with a coal shovel and a pastry brush"); [fill(w, c + UP * 182 * 1.5 + P(q * 34, 44, 0), UP, X, (62, 22, 32), W.BLUE, "with a coal shovel and a pastry brush", 446, 1130) for q in (-1, 0, 1)]
    for m in range(5): fill(w, c + P(74 + 20 * m, 130 - 26 * m, 26 + 8 * m), P(0, 0.5, -1), P(0.6, -0.8, 0.2), (13 if m < 3 else 44, 13, 31), W.BLUE if m < 3 else FACE, "with a coal shovel and a pastry brush", 446, 1130)
    c = P(460, -590, -590); man(w, c, UP, P(-0.9, 0, -0.2), FACE, 1.5, ((0.5, 0.9), (0.3, 0.1)), part="she had a feeling about the bump"); disc(c + UP * 228 * 1.5, UP, 74, W.BLUE, "she had a feeling about the bump", 30, 13)
    bk = P(800, -470, -380)                                                   # a man on a bicycle
    for g in (-1, 1): [fill(w, bk + P(g * 84 + math.cos(a) * 62, math.sin(a) * 62, 0), P(math.cos(a), math.sin(a), 0), P(-math.sin(a), math.cos(a), 0), (14, 14, 30), HILL, "a man on a bicycle", 446, 1130) for a in [math.tau * i / 13 for i in range(13)]]
    for a, b in ((P(-84, 0, 0), P(-30, 84, 0)), (P(-30, 84, 0), P(66, 84, 0)), (P(66, 100, 0), P(84, 0, 0)), (P(-84, 0, 0), P(0, 0, 0)), (P(0, 0, 0), P(60, 80, 0)), (P(0, 0, 0), P(-34, 100, 0))): rod(bk + a, bk + b, 13, FACE, "a man on a bicycle", 34)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "its nose", "its eyebrows are a bird", "and its moustache", "it has got a face", "limb", "with a coal shovel and a pastry brush", "a man on a bicycle", "over the top of its head", "it was only the rivets")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "face": eye([-380, 60, -1260], [0, -20, 0], 62),
    "boat": eye([700, 320, -1200], [0, -560, 0], 84),
    "dig": eye([-960, -260, -1160], [-300, -460, 0], 72),
}
PARTS = {"nucleus": "Otherwayround", "membrane": "Longships", "cytoplasm": ("Grain", "even"), "sky": "Longgrass"}
FLORA = [
    {"species": "Mangrove", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "PipeCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.8},
    {"species": "VenusBasket", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "SeaGrapes", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Chimaera", "Charge", 4), ("BlanketOctopus", "Time", 4), ("Gharial", "Mass", 2), ("Cuttlefish", "Space", 3), ("Caddis", "Space", 4))]
HIVES = []
