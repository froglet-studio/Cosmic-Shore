"""It is a girl who was better at it, and she has got too many legs now.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "shehadnotevencheated"
SEED = 3133
NAME = "She Should Have Done It a Bit Worse"
DESCRIPTION = "She was the best at weaving in the whole world and she said so. And somebody heard. And it was the lady who invented it, she had got a helmet and an owl. And she put on a grey wig and a stick, and she came and she said, you ought to say sorry. And the girl said, she can come here and have a go if she likes. And she took the wig off. So they had two looms, and they went as fast as they could. And the lady did herself, winning. And the girl did all of the gods and all of the bad things that they had ever done, there were twenty-one, and she did the bull so well that you would have thought it was wet. And there was nothing wrong with it. They looked and they looked! And that is what made her so cross. She ripped it up and she hit her on the head with the bit of wood. If it had been rubbish then she would have been all right. And then she was sorry, a bit, and she said, you can live then, but you have to hang. And her hair fell out and her fingers went down her sides. And she is still doing it. She is in our bathroom. And nobody can do one as good as that, not even now, they have tried to make it in a factory and they had to use a goat. And I told her that it was very good. She went behind the pipe."
SUBJECT = "Arachne and Athena weaving contest, Ovid, girl turned into a spider, tapestry, spider silk"
ORIGIN = {
    "maker": "a girl who was only telling the truth about it",
    "today": "she has got as far as the sixth leg",
    "needs": "somebody to say that it was very good",
}
GIRL, CLOTH, LADY = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    """A thick thing with a bend in it. bands says what colour it is, by how far along."""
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
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, 16, L[-1] / m * 0.88), dom if bands is None else bands(u, g), part, 448.0, 1150.0)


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
    for i, q in enumerate(W.fibonacci(300)):                                 # she has got too many legs now
        if q[2] < -0.30 and q[1] < 0.80:
            continue
        fill(w, q * P(500, 520, 540), q, UP - q * q[1] + X * 0.01, (66, 13, 74), W.BLUE if abs(q[1] + 0.25) < 0.05 or i % 12 == 0 else GIRL, "too many legs", 446, 1130)
    for i in range(36):
        a = math.tau * i / 36
        o = P(math.cos(a), math.sin(a), 0)
        fill(w, o * 484 - Z * 150, o * 0.7 - Z, o, (72, 16, 74), W.BLUE if i % 3 == 0 else GIRL, "too many legs", 446, 1130)
    for e in (-1, 1):
        for k in range(4):
            y = 250 - 150 * k
            r0 = math.sqrt(500 ** 2 - y * y)
            kx, ky = 880 - 40 * abs(k - 1), y + 330 - 130 * k
            z = -150 + 60 * k
            pts = [P(e * r0, y, z), P(e * (r0 + kx) * 0.52, (y + ky) / 2 + 90, z - 60), P(e * kx * 0.93, ky, z - 90), P(e * (kx * 0.98), ky - 260, z - 150), P(e * (kx - 130), ky - 520 if k < 3 else -800, z - 230)]
            tube(w, [p for p in pts if np.linalg.norm(p) < 1085], [40, 34, 30, 24, 16], GIRL, "too many legs", 7, 48, lambda t, g: W.BLUE if abs(t - 2) < 0.14 or t > 3.6 else GIRL)
    c = P(0, 470, -160)                                                      # she was the best at weaving
    f = W.unit(P(0.12, -0.10, -1)); s = W.unit(np.cross(UP, f)); s = -s if s[0] < 0 else s
    for m in range(5):
        r = 118 - 10 * m if m < 3 else (100, 60)[m - 3]
        n = 12
        for i in range(n):
            a = math.tau * i / n
            v = P(math.cos(a), 0, 0.75 * math.sin(a))
            fill(w, c + UP * (28 + 42 * m) + v * r, v, UP, (math.tau * r / n * 0.92, 13, 39), W.BLUE if m == 4 else CLOTH, "she was the best", 446, 1130)
    hd = c + UP * 312
    for q in W.fibonacci(60):
        fill(w, hd + q * 86, q, UP - q * q[1] + X * 0.01, (39, 13, 39), W.BLUE if q @ f > 0.15 else GIRL, "she was the best", 446, 1130)
    for e in (-1, 1):
        fill(w, hd + f * 92 + s * e * 34 + UP * 8, f, UP, (17, 13, 26), GIRL, "she was the best", 446, 1130)
        T.limb(w, [c + UP * 145 + s * e * 118, c + UP * 60 + s * e * 270 + f * 60, c + UP * -40 + s * e * 300 + f * 330], 24, W.BLUE, 40)
        for m in range(7):                                                   # her hair fell out
            fill(w, hd + s * e * (84 + 16 * m) - f * 30 - UP * (26 * m - 34) , s * e, UP - s * e * 0.5, (26 - 2 * m, 13, 31), GIRL, "her hair fell out", 446, 1130)
    for i in range(7):                                                       # you have to hang
        fill(w, hd + UP * (112 + 46 * i), Z, UP, (15, 15, 42), W.BLUE, "you have to hang", 446, 1130)
    ZL = 610                                                                 # there were twenty-one
    for i in range(-13, 14):
        for j in range(-10, 13):
            q = P(66 * i, 66 * j, ZL + 40 * math.sin(i * 0.5))
            rip = abs(i - 2.2 * math.sin(j * 1.3) + 0.35 * j) < 1.3
            if rip or np.linalg.norm(q) > 1085:
                continue
            pic = (i % 7 in (2, 3, 4)) and ((j + 30) % 6 in (1, 2, 3, 4)) and not (i % 7 != 3 and (j + 30) % 6 == 4)
            fill(w, q, -Z, UP, (60, 13, 61), W.BLUE if (i + 13) % 7 == 0 or (j + 30) % 6 == 0 else (GIRL if pic else CLOTH), "she did all of the gods", 446, 1130)
    c = P(-590, -800, -560)                                                  # she had got a helmet and an owl
    f = W.unit(P(0.75, 0, 0.12))
    man(w, c, UP, f, LADY, 2.9, ((0.8, 1.45), (0.5, 0.2)), 0.25, part="she had got a helmet")
    s = np.cross(UP, f)
    for m in range(10):
        r = 76 + 11 * m
        for i in range(13):
            g = math.tau * i / 13
            v = f * math.cos(g) + s * math.sin(g)
            fill(w, c + UP * (375 - 38 * m) + v * r, v, UP, (math.tau * r / 13 * 0.92, 14, 36), W.BLUE if i % 4 == 0 else LADY, "she had got a helmet", 446, 1130)
    hd = c + UP * 2.9 * 184
    for q in W.fibonacci(46):
        if q[1] > 0.0 or q @ f < -0.1:
            fill(w, hd + q * 98, q, UP - q * q[1] + s * 0.01, (46, 15, 46), LADY, "she had got a helmet", 446, 1130)
    for i in range(11):
        g = -0.5 + 2.7 * i / 10
        d = f * math.cos(g) + UP * math.sin(g)
        fill(w, hd + d * 142, s, d, (36, 22, 62), CLOTH if i % 2 else W.BLUE, "she had got a helmet", 446, 1130)
    fill(w, c + UP * 640 + f * 250, s, f + UP * 0.6, (40, 26, 190), CLOTH, "the bit of wood", 446, 1130)
    o = P(560, -700, -620)                                                   # and that is the owl
    f = W.unit(P(-0.6, 0, -0.7)); s = np.cross(UP, f)
    for q in W.fibonacci(90):
        fill(w, o + f * (q @ f) * 100 + s * (q @ s) * 112 + UP * q[1] * 150, q, UP - q * q[1] + s * 0.01, (44, 15, 44), W.BLUE if q @ f > 0.55 and int(q[1] * 8) % 2 else LADY, "and an owl", 446, 1130)
    for e in (-1, 1):
        for i in range(10):
            g = math.tau * i / 10
            fill(w, o + UP * 178 + f * 82 + s * e * 48 + (s * math.cos(g) + UP * math.sin(g)) * 40, f, -s * math.sin(g) + UP * math.cos(g), (20, 13, 23), CLOTH, "and an owl", 446, 1130)
        fill(w, o + UP * 178 + f * 88 + s * e * 48, f, UP, (26, 13, 26), W.BLUE, "and an owl", 446, 1130)
        fill(w, o + UP * 250 + f * 40 + s * e * 66, f, UP + s * e * 0.6, (30, 13, 52), LADY, "and an owl", 446, 1130)
    ball(o + UP * 178, (100, 80, 92), LADY, "and an owl", 40, 14)
    fill(w, o + UP * 150 + f * 100, s, f - UP, (18, 18, 36), CLOTH, "and an owl", 446, 1130)
    for i in range(-15, 16):
        for k in range(-13, 9):
            q = P(62 * i, -838, 62 * k)
            if np.linalg.norm(q) < 1095 and (i // 3 + k // 3) % 2:
                fill(w, q, UP, X, (58, 14, 58), W.BLUE if i % 3 == 1 and k % 3 == 1 else LADY, "the floor", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "she was the best", "her hair fell out", "the bit of wood", "she had got a helmet", "and an owl", "limb", "too many legs", "you have to hang", "she did all of the gods", "the floor")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "her": eye([160, 420, -1100], [0, 460, -160], 90),
    "lady": eye([-240, -200, -1180], [-520, -360, -520], 88),
    "side": eye([1120, 120, -420], [0, 0, 60], 98),
}
PARTS = {"nucleus": "Web", "membrane": "School", "cytoplasm": ("Needles", "even"), "sky": "Vigil"}
FLORA = [
    {"species": "Maidenhair", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Calla", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Salvinia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Papyrus", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.55},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Pipa", "Space", 4), ("Dytiscus", "Mass", 4), ("Axolotl", "Time", 3), ("Beaver", "Charge", 2), ("WaterBug", "Time", 4))]
HIVES = []
