"""It is a snake in a swamp and it has got too many.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "twoforeveryone"
SEED = 3181
NAME = "You Must Not Cut Them Off"
DESCRIPTION = "There were nine. And he had a sword and he cut one off, and it was easy, and he thought, eight. And then it went all lumpy, and there were two. So he cut one of those off. And it was ten, and it was eleven, and the more that he did it the worse it got. And there was a crab as well. It was not even in it, it was only its friend, and it came out and it bit him on the foot. And he shouted for his nephew. And his nephew set fire to a tree, and he had a burning stick, and every time that one came off he went in quick and he burned the end, so that it could not. And that was how. And there was one in the middle that could not die at all, and they put that one under a rock, and it is still there. It is still cross. And the king said that it did not count because he had had some help. And I have got a wart, and the man froze it, and he said, now do not pick it. And I did pick it. And there are three."
SUBJECT = "Hercules and the Lernaean Hydra, two heads grow for each one cut, Iolaus with the burning torch, the crab"
ORIGIN = {
    "maker": "a swamp that did not want any visitors",
    "today": "it is up to eleven",
    "needs": "the stick with the fire on the end",
}
HYDRA, FIRE, SWAMP = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    def headd(c, f, k, dm, up=UP):                                           # and they have all got teeth
        f = W.unit(f); s = W.unit(np.cross(up, f)); u = np.cross(f, s)
        ball(c, (72 * k, 58 * k, 72 * k), dm, "there were nine of them", 34, 14, lambda q: W.BLUE if q @ u > 0.86 else dm)
        for e, a in ((1, 0.18), (-1, -0.62)):
            d = W.unit(f + u * a)
            for i in range(4):
                for j in (-1, 0, 1):
                    fill(w, c + d * (72 + 34 * i) * k + s * j * (30 - 4 * i) * k + u * e * 14 * k, u * e, d, ((29 - 4 * i) * k, 22, 32 * k), dm if j else W.BLUE, "there were nine of them", 446, 1130)
            for i in range(3):
                for j in (-1, 1):
                    fill(w, c + d * (92 + 34 * i) * k + s * j * (34 - 4 * i) * k - u * e * 14 * k, s * j, u, (13, 13, 28 * k), W.BLUE, "there were nine of them", 446, 1130)
        for e in (-1, 1):
            fill(w, c + f * 44 * k + s * e * 46 * k + u * 42 * k, s * e + u * 0.6 + f * 0.6, f, (30 * k, 24, 34 * k), FIRE, "they were all looking at him", 446, 1130)
            for i in range(3):
                fill(w, c - f * (44 + 26 * i) * k + s * e * (40 + 12 * i) * k + u * (44 + 12 * i) * k, u, f, (20 - 4 * i, 16, 34 * k), W.BLUE, "there were nine of them", 446, 1130)
    angs = [-2.35, -1.80, -1.22, -0.62, 0.0, 0.60, 1.20, 1.78, 2.34]
    root = P(0, -520, 420)
    for n, a in enumerate(angs):
        v = P(math.sin(a), math.cos(a), 0)
        s = P(math.cos(a), -math.sin(a), 0) * (1 if n % 2 else -1)
        R = 800 + 70 * (n % 2)
        pts = [root + v * 60, P(0, 0, 500) + v * 330, v * 640 + Z * 260 + s * 60, v * (R + 60) - Z * 60 + s * 40, v * (R - 40) - Z * 330 - s * 40]
        if n == 6:                                                           # so he cut one off
            tube(w, pts[:4], [104, 92, 80, 74], HYDRA, "there were nine of them", 10, 50, lambda t, g: W.BLUE if g in (0, 5) else FIRE if g in (2, 3) else HYDRA)
            for e in (-1, 1):                                                # and it went all lumpy, and there were two
                p0 = pts[3] - Z * 20
                tube(w, [p0, p0 + s * e * 90 - Z * 120, p0 + s * e * 140 - Z * 250 - v * 40], [54, 48, 42], HYDRA, "then there were two", 9, 40, lambda t, g: W.BLUE if g == 0 else HYDRA)
                headd(p0 + s * e * 150 - Z * 300 - v * 60, -Z - v * 0.4, 0.72, HYDRA, v)
            continue
        if n == 1:                                                           # and that one was burnt
            tube(w, pts[:4], [104, 92, 80, 74], HYDRA, "there were nine of them", 10, 50, lambda t, g: W.BLUE if g in (0, 5) else FIRE if g in (2, 3) else HYDRA)
            for i in range(26):
                g = i * W.GOLDEN; r = 74 * math.sqrt((i % 9 + 0.5) / 9); h = i // 9
                fill(w, pts[3] - Z * (40 + 56 * h) + v * r * math.cos(g) * (1 - 0.25 * h) + s * r * math.sin(g) * (1 - 0.25 * h) + UP * 20 * h, P(math.cos(g), math.sin(g), 0), -Z + UP * 0.5, (30, 16, 60), W.BLUE if h == 2 else FIRE, "he burned the end", 446, 1130)
            continue
        tube(w, pts, [104, 92, 78, 66, 58], HYDRA, "there were nine of them", 10, 50, lambda t, g: W.BLUE if g in (0, 5) else FIRE if g in (2, 3) else HYDRA)
        headd(pts[4] - Z * 60 - v * 20, -Z - v * 0.55, 1.1, HYDRA, v)
    tube(w, [root, P(-300, -760, 420), P(-640, -760, 60), P(-560, -780, -330), P(-180, -800, -520), P(150, -790, -500)], [170, 150, 120, 92, 62, 24], HYDRA, "it is all one snake", 12, 54, lambda t, g: W.BLUE if g in (2, 8, 5) else FIRE if g in (6, 7) else HYDRA)
    c = P(330, -860, -560)                                                   # he had a sword
    man(w, c, UP, P(-0.5, 0, -0.85), FIRE, 1.9, ((0.2, 1.5), (0.8, 0.6)), 0.6, part="he thought, eight")
    h = c + P(-120, 1.9 * 215, 20)
    rod(h, h + P(-40, 290, -30), 22, W.BLUE, "he thought, eight", 44)
    for i in range(3):
        fill(w, h + X * (40 * (i - 1)), UP, X, (24, 24, 36), FIRE, "he thought, eight", 446, 1130)
    for i in range(-2, 3):
        for m in range(4):
            fill(w, c + UP * (330 - 62 * m) + P(0.5, 0, 0.85) * (70 + 9 * m) + P(0.85, 0, -0.5) * i * (38 + 5 * m), P(0.5, 0, 0.85), UP, (36 + 5 * m, 15, 58), W.BLUE if (i + m) % 3 == 0 else FIRE, "he thought, eight", 446, 1130)
    c = P(-330, -850, -640)                                                  # and he shouted for his nephew
    man(w, c, UP, P(0.3, 0, -0.95), SWAMP, 1.35, ((0.3, 1.45), (0.4, 0.0)), 0.4, part="he shouted for his nephew")
    t0 = c + P(80, 330, -20)
    rod(t0 - UP * 40, t0 + UP * 90, 22, W.BLUE, "he burned the end", 40)
    for i in range(30):
        g = i * W.GOLDEN; t = (i + 0.5) / 30
        r = 58 * math.sin(math.pi * (0.15 + 0.85 * t))
        fill(w, t0 + UP * (100 + 190 * t) + P(math.cos(g), 0, math.sin(g)) * r, P(math.cos(g), 0.3, math.sin(g)), UP, (26, 14, 46), W.BLUE if i > 26 else FIRE, "he burned the end", 446, 1130)
    k0 = P(400, -850, -470)                                                  # and it bit him on the foot
    ball(k0, (86, 42, 66), SWAMP, "it was only its friend", 30, 14, lambda q: W.BLUE if q[1] > 0.8 else SWAMP)
    for e in (-1, 1):
        T.limb(w, [k0 + P(-60, 10, -50 * e * 0.5 - 20), k0 + P(-130, 50, 60 * e - 30), k0 + P(-190, 20, 50 * e - 40)], 24, SWAMP, 34)
        for m in range(2):
            fill(w, k0 + P(-210 - 10 * m, 34 - 30 * m, 50 * e - 40), UP, X, (30, 22, 60), W.BLUE if m else SWAMP, "it was only its friend", 446, 1130)
        for i in range(3):
            T.limb(w, [k0 + P(40 * i - 30, 0, e * 60), k0 + P(60 * i - 40, 22, e * 120), k0 + P(70 * i - 45, -36, e * 160)], 17, SWAMP, 32)
    for i in range(-15, 16):
        for k in range(-14, 14):
            q = P(64 * i, 0, 64 * k)
            r = math.hypot(q[0] - 90, q[2] + 330)
            q[1] = -952 + 18 * math.cos(r / 34)
            if np.linalg.norm(q) < 1105:
                fill(w, q, UP, W.unit(P(q[0] - 90.1, 0, q[2] + 330)), (60, 48, 60), W.BLUE if math.cos(r / 34) > 0.55 else SWAMP, "it is only a swamp", 446, 1130)
    for k in range(9):
        a = 0.5 + 0.32 * k; q = P(math.cos(a) * 780, -930, math.sin(a) * 700)
        for j in range(4):
            g = 2.4 * j + k
            rod(q + P(math.cos(g), 0, math.sin(g)) * 34, q + P(math.cos(g) * 60, 240 + 50 * j, math.sin(g) * 60), 18, SWAMP, "it is only a swamp", 48)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "they were all looking at him", "he burned the end", "he thought, eight", "it was only its friend", "he shouted for his nephew", "limb", "then there were two", "there were nine of them", "it is all one snake", "it is only a swamp")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "him": eye([140, -480, -1280], [120, -560, -400], 88),
    "two": eye([940, 300, -900], [700, 260, -100], 92),
    "above": eye([-300, 920, -760], [0, 0, 100], 108),
}
PARTS = {"nucleus": "Dragons", "membrane": "Skydragon", "cytoplasm": ("Tooth", "even"), "sky": "Rushes"}
FLORA = [
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "GiantPad", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hyacinth", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.51},
    {"species": "Papyrus", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.55},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Dytiscus", "Space", 4), ("Crocodile", "Mass", 2), ("Minnow", "Time", 5), ("Polliwog", "Charge", 4), ("Chelodina", "Charge", 4))]
HIVES = []
