"""It is under the bed and it is trying not to breathe.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itisuptherenow"
SEED = 3121
NAME = "It Has Heard You Get In"
DESCRIPTION = "It is quiet, and it is very still, and it has got its knees up. Because there is something up there. It gets in at the same time every night and it goes creak, and there is a foot that comes down the side. It has got five things on the end of it. And you must not be touched by it. Its mum said that there is nothing up there. She put her head out and she looked, and she said there, there is nothing, it is only covers. And it was moving! It turned over. And it talks sometimes, when it is asleep, it says things and they are not words. And one time it dropped something. It was a bear, and it had only got one eye, and it came down right next to it in the dark. And it stayed as still as anything. And in the morning a hand came. It came all of the way in, and it felt about, and it nearly got it, and it had the bear and it went. And everybody has this. They asked some people and they said that they were grown ups, and lots of them still would not have a foot out. It is because for a very long time it was true, if you were asleep and you were on the ground then there was something. It has only not been true for a little while. And so they are both lying there. And there is about that much between them. And there is a slipper, and it does not belong to either of them now."
SUBJECT = "Monster under the bed, child asleep above, teddy bear dropped, night-time fear, foot over the edge"
ORIGIN = {
    "maker": "the dark, and something that had once been true",
    "today": "it has just heard it get in",
    "needs": "it to go to sleep",
}
BED, FUR, CHILD = W.TEAMS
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
    r2 = np.random.default_rng(9)
    for i, q in enumerate(W.fibonacci(520)):                                 # it is quiet and it has got its knees up
        if q[2] < -0.42 and q[1] > -0.62:
            continue
        r = 520 + 26 * math.sin(9 * q[0]) * math.sin(8 * q[1])
        fill(w, q * r, q + 0.3 * r2.normal(size=3), -UP + q * q[1] + 0.35 * r2.normal(size=3), (40, 13, 88), W.BLUE if i % 6 == 0 else FUR, "it is under the bed", 446, 1130)
    for i in range(46):
        a = math.tau * i / 46
        o = P(math.cos(a), math.sin(a), 0)
        for h in range(2):
            fill(w, o * (490 + 40 * h) - Z * (232 - 66 * h), o - Z * 0.8, o + 0.4 * r2.normal(size=3), (52, 13, 92), W.BLUE if h and i % 3 == 0 else FUR, "it is under the bed", 446, 1130)
    for e in (-1, 1):
        tube(w, [P(330 * e, -490, 60), P(470 * e, -330, -330), P(500 * e, -120, -560), P(460 * e, -430, -590), P(400 * e, -700, -520)], [96, 100, 92, 76, 70], FUR, "its knees", 11, 46, lambda t, g: W.BLUE if 1.8 < t < 2.2 else FUR)
        tube(w, [P(560 * e, 120, -100), P(700 * e, -130, -340), P(560 * e, -300, -640), P(250 * e, -330, -720)], [70, 66, 58, 52], FUR, "its arms", 9, 44, lambda t, g: W.BLUE if int(t * 5) % 5 == 2 else FUR)
        for k in range(4):
            for i in range(3):
                fill(w, P(e * (190 - 34 * i), -290 - 27 * k, -756 - 5 * i), -Z, X, (22, 26, 32), CHILD if i == 2 else FUR, "its arms", 446, 1130)
        for k in range(3):
            ball(P(e * 400 + 62 * (k - 1), -738, -640), (36, 34, 58), FUR, "its feet", 28, 13)
            fill(w, P(e * 400 + 62 * (k - 1), -744, -712), -Z, UP, (18, 30, 28), CHILD, "its feet", 446, 1130)
        for m in range(4):                                                   # it is trying not to breathe
            fill(w, P(e * (250 + 24 * m), 470 + 22 * m, -170), -Z + UP * 0.2, X * e + UP * 0.5, (92 - 16 * m, 32, 44), W.BLUE if m == 1 else FUR, "its ears", 446, 1130)
        fill(w, P(e * 150, 432, -330), -Z, X - UP * 0.35 * e, (24, 22, 130), CHILD, "its eyebrows", 446, 1130)
    BY = 640
    for i in range(-15, 16):                                                 # there is something up there
        for k in range(-7, 8):
            q = P(60 * i, BY, 62 * k)
            if np.linalg.norm(q) < 1090:
                fill(w, q, UP, X, (57, 26, 58), W.BLUE if k % 4 == 0 else BED, "the bed", 446, 1130)
        for z in (-470, 470):
            for h in range(2):
                q = P(60 * i, BY - 12 + 54 * h, z)
                if np.linalg.norm(q) < 1090:
                    fill(w, q, Z, X, (50, 32, 57), BED if (i + h) % 6 else W.BLUE, "the bed", 446, 1130)
    for (x, z) in ((-860, -430), (860, -430), (-800, 440), (800, 440)):
        for i in range(24):
            q = P(x, BY + 50 - 60 * i, z)
            if np.linalg.norm(q) < 1105:
                fill(w, q, Z, UP, (74 + 22 * (i % 6 == 0), 74 + 22 * (i % 6 == 0), 57), W.BLUE if i % 6 == 0 else BED, "the bed", 446, 1130)
    for i in range(-12, 13):                                                 # it is only covers
        for k in range(-7, 8):
            x, z = 62 * i, 58 * k
            y = BY + 86 + 120 * math.exp(-((x - 40) / 420) ** 2 - (z / 170) ** 2) + 16 * math.sin(x / 60 + z / 90)
            q = P(x, y, z)
            if np.linalg.norm(q) < 1095:
                fill(w, q, UP + P(x - 40, 0, z * 3) / 900, X, (59, 13, 56), CHILD if (i // 2 + k // 2) % 2 else W.BLUE, "it is only covers", 446, 1130)
    for i in range(-11, 12):
        if -5 < i < -1:
            continue
        for h in range(3 + (i * 7) % 3):
            q = P(62 * i, BY + 60 - 58 * h, -520 - 10 * math.sin(i + h))
            if np.linalg.norm(q) < 1095:
                fill(w, q, -Z, UP + X * 0.1 * math.sin(i * 1.3), (58, 12, 55), CHILD if (i // 2 + h // 2) % 2 else W.BLUE, "it is only covers", 446, 1130)
    a0 = P(-190, BY + 40, -560)                                              # there is a foot that comes down the side
    tube(w, [P(-180, BY + 110, -460), P(-190, BY + 60, -600), P(-200, BY - 90, -640), P(-205, BY - 240, -640)], [66, 66, 58, 42], CHILD, "a foot", 10, 40, lambda t, g: W.BLUE if t < 1.1 else CHILD)
    for i in range(6):
        fill(w, P(-205, BY - 268 - 6 * i, -640 - 30 * i + 40), UP, Z, (76 + 5 * i, 46 - 3 * i, 29), CHILD, "a foot", 446, 1130)
    for k in range(5):
        ball(P(-258 + 27 * k, BY - 306 + 3 * k, -800 + 7 * abs(k - 1)), 17 + 4 * (k == 4), W.BLUE, "a foot", 17, 10)
    c = P(60, -760, -640)                                                    # it was a bear and it had only got one eye
    ball(c + UP * 70, (62, 74, 56), BED, "a bear", 28, 13, lambda q: W.BLUE if q[2] < -0.7 else BED)
    ball(c + UP * 178, (56, 50, 50), BED, "a bear", 26, 12)
    for e in (-1, 1):
        ball(c + P(48 * e, 226, 0), 21, BED, "a bear", 18, 11)
        ball(c + P(72 * e, 96, -26), (26, 42, 28), BED, "a bear", 22, 11)
        ball(c + P(44 * e, 0, -62), (30, 28, 50), BED, "a bear", 22, 11, lambda q: W.BLUE if q[2] < -0.6 else BED)
    fill(w, c + P(-20, 188, -54), -Z, UP, (15, 12, 15), W.BLUE, "a bear", 446, 1130)
    for i in (-1, 1):
        fill(w, c + P(20, 188, -54), -Z, UP + X * i, (7, 11, 30), FUR, "a bear", 446, 1130) if i > 0 else None
    for i in range(3):
        fill(w, c + P(0, 166 - 9 * i, -62), -Z, X, (12, 14, 28 - 9 * i), FUR, "a bear", 446, 1130)
    for i in range(6):                                                       # and there is a slipper
        for h in range(3):
            if i < 3 and h == 1:
                continue
            fill(w, P(640 + 34 * (h - 1), -810 + 20 * (h == 1) + 14 * (i > 2) * (h == 1), -330 - 42 * i), UP + X * 0.5 * (h - 1), Z, (34, 24 + 22 * (i > 2), 40), W.BLUE if h == 1 and i == 3 else CHILD, "a slipper", 446, 1130)
    for i in range(-15, 16):
        for k in range(-11, 12):
            q = P(62 * i, -850, 62 * k)
            if np.linalg.norm(q) < 1095:
                fill(w, q, UP, Z, (57, 12, 60), BED if i % 7 == 0 else W.BLUE, "the floor", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "a foot", "a bear", "a slipper", "its eyebrows", "its arms", "its knees", "its feet", "its ears", "it is only covers", "the bed", "it is under the bed", "the floor")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "foot": eye([-520, 240, -1100], [-200, 360, -560], 88),
    "bear": eye([260, -420, -1090], [80, -600, -560], 86),
    "side": eye([1090, 60, -240], [0, 60, 0], 108),
}
PARTS = {"nucleus": "Iris", "membrane": "Twentymattresses", "cytoplasm": ("Sock", "even"), "sky": "Well"}
FLORA = [
    {"species": "MorningGlory", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "AngelTrumpet", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
    {"species": "BleedingHeart", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.2},
    {"species": "GhostOrchid", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("VampireSquid", "Charge", 4), ("Nightjar", "Space", 3), ("Flittermouse", "Space", 3), ("Deinopis", "Time", 4), ("Owl", "Space", 2))]
HIVES = []
