"""It is a coat and there is nobody in it, and she wants it back.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "underthethatch"
SEED = 3115
NAME = "It Was in the Roof the Whole Time"
DESCRIPTION = "She had taken it off. It was only so that she could dance. They come up on the flat rocks when there is a moon, and they take off their skins and they are people. And there was a man behind a rock and he took one. And the rest of them went back in the water and she could not go. So she married him. And she was a good mum, they had seven. And she never got a fright and she never got cross, and she used to stand at the edge. And one day they were all out, and the smallest one had got a bad foot and she had stayed at home. And she said, what are you looking for? And her mum said, it is a skin, it is a nice soft one. And she said, oh. I know where that is. Dad gets it down when you are in bed, and he looks at it, and he puts it back in the roof. And her mum gave her a kiss. And that is all, she went. And the man was in his boat and she came up next to it, and she said, I did like you. But I liked the other one first. And at the museum they have got a seal and it is just the bones. And it has got a hand. It has! It is inside of the flipper, it has got five fingers and it has got all of the knuckles, and it has got a wrist. And I put mine on the glass next to it. So I do not think that somebody just made it up. I think somebody was cutting up a seal and went very quiet."
SUBJECT = "Selkie, seal wife, stolen sealskin hidden in the thatch, Orkney and Shetland, seal flipper hand bones"
ORIGIN = {
    "maker": "the sea",
    "today": "somebody has just found it",
    "needs": "to be put back where it was got from",
}
SEA, ROOF, SKIN = W.TEAMS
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
    hw = lambda v: (0.30 + 0.62 * math.sin(math.pi * min(1, v * 0.86 + 0.14)) ** 0.8) if v > 0.16 else 0.30 + 1.1 * v       # it is a coat and there is nobody in it
    for i in range(-14, 15):
        for j in range(-16, 17):
            x, y = 50 * i, 56 * j
            v = (y + 900) / 1800
            if not 0 <= v <= 1:
                continue
            w0 = 660 * hw(1 - v) * (1 if v < 0.9 else math.sqrt(max(0, 1 - ((v - 0.9) / 0.11) ** 2)))
            if abs(x) > w0 or math.hypot(x, y) < 440:
                continue
            e = abs(x) / max(w0, 1)
            spot = math.sin(x * 0.021 + 1.7) * math.sin(y * 0.017 + 0.6) > 0.55
            fill(w, P(x, y, -40 - 190 * e * e + 24 * math.sin(y / 120)), P(-0.8 * e * (1 if x > 0 else -1), 0, -1), UP, (47, 13, 53), W.BLUE if spot else SKIN, "it is a coat", 446, 1130)
    for i in range(46):
        a = math.tau * i / 46
        o = P(math.cos(a), math.sin(a), 0)
        fill(w, o * 486 - Z * 92, o - Z, P(-o[1], o[0], 0), (46, 22, 60), W.BLUE if i % 4 == 0 else SKIN, "where you get in", 446, 1130)
    for e in (-1, 1):
        for i in range(7):                                                   # it is inside of the flipper
            for h in range(-2, 3):
                fill(w, P(e * (560 + 54 * i), 250 - 62 * i + 36 * h * (1 + 0.07 * i), -190 - 10 * i), -Z, P(e, -1.1, 0), (36, 12, 66), SKIN, "a hand", 446, 1130)
        for k in range(5):
            for i in range(4):
                a = -0.86 + 0.17 * (k - 2)
                q = P(e * 600, 205, -240) + P(e * math.cos(a), math.sin(a), -0.08) * (40 + 74 * i)
                fill(w, q, -Z, P(e * math.cos(a), math.sin(a), 0), (15 if i else 22, 15, 64), W.BLUE, "a hand", 446, 1130)
        for i in range(5):
            fill(w, P(e * (66 + 34 * i), -900 - 26 * i, -140), -Z, P(e, -0.7, 0), (60 - 6 * i, 13, 44), SKIN, "it is a coat", 446, 1130)
    h = P(0, 880, -150)
    for e in (-1, 1):
        fill(w, P(74 * e, 760, -160), -Z, UP, (38, 14, 38), SEA, "its face", 446, 1130)
        for i in range(3):
            fill(w, P(e * (52 + 34 * i), 668 - 16 * (i - 1) * 1.0, -170), -Z, P(e, 0.3 - 0.3 * i, 0), (8, 9, 36), W.BLUE, "its face", 446, 1130)
    fill(w, P(0, 690, -166), -Z, X, (30, 16, 48), SEA, "its face", 446, 1130)
    for e in (-1, 1):                                                        # it was in the roof the whole time
        for i in range(15):
            q = P(e * (60 + 62 * i), 930 - 58 * i, 0)
            d = W.unit(P(e, -0.94, 0))
            for h in range(5):
                z = 60 + 84 * h
                if np.linalg.norm(q + Z * z) > 1090:
                    continue
                fill(w, q + Z * z + P(0, 12 * (h % 2), 0), np.cross(Z, d) * e, d, (79, 22, 66), W.BLUE if (i + h) % 5 == 0 else ROOF, "the roof", 446, 1130)
        for k in range(3):
            rod(P(e * 30, 880 - 0 * k, 90 + 150 * k), P(e * 880, 90, 90 + 150 * k), 44, ROOF, "the roof", 60, 4)
    for i in range(-14, 15):
        fill(w, P(60 * i, 78, 130), Z, X, (58, 58, 56), W.BLUE if i % 5 == 0 else ROOF, "a beam", 446, 1130)
    for i in range(-16, 17):                                                 # and she used to stand at the edge
        for j in range(-6, 9):
            x, z = 60 * i, -180 - 62 * j
            y = -760 + 44 * math.sin(x / 130 + j * 0.9) + 20 * math.sin(j * 1.7)
            q = P(x, y, z)
            if np.linalg.norm(q) < 1100:
                fill(w, q, UP - X * 0.32 * math.cos(x / 130 + j * 0.9), X, (56, 12, 56), W.BLUE if y > -724 else SEA, "the sea", 446, 1130)
    c = P(-470, -640, -620)
    f = W.unit(P(0.62, 0, 0.60))
    man(w, c, UP, f, SEA, 2.1, ((0.8, 1.05), (0.75, 0.9)), 0.1, part="she wants it back")
    s = np.cross(UP, f)
    for m in range(8):
        r = 48 + 12 * m
        for i in range(11):
            a = math.tau * i / 11
            v = f * math.cos(a) + s * math.sin(a)
            fill(w, c + UP * (240 - 32 * m) + v * r, v, UP, (math.tau * r / 11 * 0.9, 10, 32), W.BLUE if m % 4 == 3 else SEA, "she wants it back", 446, 1130)
    hd = c + UP * 2.1 * 184
    for i in range(8):
        for h in (-1, 0, 1):
            fill(w, hd - f * (56 + 4 * i) + s * 30 * h + UP * (40 - 30 * i), f, UP + s * 0.3 * math.sin(i), (27, 13, 29), ROOF if i % 3 else W.BLUE, "she wants it back", 446, 1130)
    c = P(450, -650, -610)                                                   # dad gets it down when you are in bed
    man(w, c, UP, W.unit(P(-0.8, 0, 0.3)), ROOF, 1.35, ((0.2, 0.1), (0.75, 1.3)), 0.0, part="the smallest one")
    for k, (x, z) in enumerate(((120, -860), (-120, -800), (700, -500), (-760, -420), (300, -760))):       # and the rest of them went back in the water
        c = P(x, -690, z)
        ball(c, (58, 74, 62), SKIN, "the rest of them", 28, 12, lambda q: W.BLUE if q[2] < -0.72 else SKIN, lambda q: q[1] > -0.75)
        for e in (-1, 1):
            fill(w, c + P(24 * e, 22, -62), -Z, UP, (15, 13, 17), SEA, "the rest of them", 446, 1130)
        disc(c - UP * 46, UP, 118, W.BLUE, "the rest of them", 40, 8, lambda t: W.BLUE if t > 0.7 else SEA)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "she wants it back", "the smallest one", "limb", "the rest of them", "its face", "a hand", "where you get in", "it is a coat", "a beam", "the roof", "the sea")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "her": eye([-420, -260, -1130], [-280, -420, -560], 88),
    "hand": eye([760, 260, -960], [600, 60, -200], 80),
    "roof": eye([-200, 700, 880], [0, 160, 0], 106),
}
PARTS = {"nucleus": "Knittingball", "membrane": "Comesundone", "cytoplasm": ("Wardrobe", "even"), "sky": "Moonrise"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Crab", "Mass", 4), ("Swift", "Space", 4), ("Lantern", "Charge", 3))]
HIVES = []
