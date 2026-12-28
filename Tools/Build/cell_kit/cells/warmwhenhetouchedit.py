"""It is a statue and somebody is still making it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "warmwhenhetouchedit"
SEED = 3159
NAME = "He Had Only Done As Far As Her Knees"
DESCRIPTION = "He was good at statues and he was not good at people. So he made one. It was a lady, and it was out of a tooth, an elephant's one. And he did her head first and then he did down. And he started to say good morning to it. And he put a hat on it, and he got it some shells and a bird, and he put a cushion under its head in case. And everybody could see him through the window. And there was a day for wishing and you had to go up to the front, and he was too shy. He said, please could I have somebody like the statue. He did not say the statue. But she knew. And he went home and he touched its arm and it was warm. And it had gone in where his thumb was, like wax does. And she went red. And she opened her eyes and the first thing that she saw was him and the sky, both at once. And I said, but what did she think? Because it does not say. She did not even get a name, not for about two thousand years. She was a rock and then she was married. And my auntie makes them, she does heads, and she says that there is always a bit where you go out of the room and you come back in and somebody is there. And she says that you have to say sorry to it then, for the nose."
SUBJECT = "Pygmalion and Galatea, ivory statue comes to life, sculptor, chisel, scaffold, Ovid, Aphrodite"
ORIGIN = {
    "maker": "somebody who was better at stone than at people",
    "today": "he has got to her knees, and she is warm",
    "needs": "a name",
}
IVORY, MAN, GIFT = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    H = [P(690, -420, -60), P(700, -180, -90), P(660, 60, -120), P(610, 280, -150), P(560, 430, -170)]        # she was a statue
    tube(w, H, [215, 178, 122, 140, 118], IVORY, "a lady out of ivory", 15, 50, lambda t, g: W.BLUE if g % 5 == 0 and t < 2 or abs(t - 2) < 0.15 else IVORY)
    hd = P(500, 590, -215)
    f = W.unit(P(-0.80, -0.22, -0.55)); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    ball(hd, (92, 104, 92), IVORY, "a lady out of ivory", 36, 14, lambda q: IVORY)
    for q in W.fibonacci(90):                                                # and he did her hair
        if q @ f < 0.15 and q[1] > -0.6:
            fill(w, hd + q * 118, q, UP - q * q[1] + X * 0.01, (36, 16, 42), W.BLUE if int(q[1] * 6 + 9) % 3 == 0 else IVORY, "he did her head first", 446, 1130)
    ball(hd - f * 120 + UP * 60, 54, W.BLUE, "he did her head first", 32, 14)
    for e in (-1, 1):
        fill(w, hd + f * 96 + s * e * 34 + u * 14, f, s, (24, 13, 12), MAN, "she opened her eyes", 446, 1130)
    fill(w, hd + f * 102 - u * 34, f, s, (13, 13, 32), GIFT, "she opened her eyes", 446, 1130)
    tube(w, [P(540, 440, -270), P(400, 400, -400), P(250, 430, -430), P(95, 470, -400)], [46, 38, 30, 24], IVORY, "it was warm", 8, 42, lambda t, g: IVORY)
    for i in range(4):
        for m in range(3):
            fill(w, P(70 - 32 * m, 500 - 18 * i + 3 * m, -400 - 8 * i), P(0, 0.2, -1), X, (14, 16, 29), W.BLUE if m == 2 else IVORY, "it was warm", 446, 1130)
    tube(w, [P(740, 380, -60), P(860, 200, -120), P(800, 0, -260)], [46, 38, 28], IVORY, "a lady out of ivory", 8, 44, lambda t, g: IVORY)
    for j in range(9):                                                       # and then it was only a lump
        y = -470 - 45 * j
        for i in range(16):
            a = math.tau * (i + 0.5 * (j % 2)) / 16
            r = 236 + 10 * j + 26 * math.sin(i * 2.4 + j * 1.7)
            v = P(math.cos(a), 0, math.sin(a))
            fill(w, P(690, y, -60) + v * r, v + 0.4 * P(math.sin(i * 3.1), math.cos(i + j), math.cos(i * 2.2)), UP, (76, 30, 42), W.BLUE if (i * 5 + j * 3) % 9 == 0 else IVORY, "the rest was only a lump", 446, 1130)
    c = P(-640, -290, -190)                                                  # he was not good at people
    f = W.unit(P(0.86, 0, -0.42)); s = np.cross(UP, f)
    man(w, c, UP, f, MAN, 3.3, ((0.2, 0.2), (0.2, 0.2)), 0.18, part="he was not good at people")
    tube(w, [c + UP * 445 + f * 60, P(-420, 270, -400), P(-250, 380, -440), P(-80, 455, -410)], [38, 34, 29, 22], MAN, "he touched it", 8, 42, lambda t, g: W.BLUE if abs(t - 1.2) < 0.15 else MAN)
    for i in range(4):
        for m in range(3):
            fill(w, P(-62 + 26 * m, 482 - 18 * i, -412 - 8 * i), P(0, 0.2, -1), X, (14, 16, 24), W.BLUE if m == 2 else MAN, "he touched it", 446, 1130)
    m0 = c + UP * 330 - s * 210 + f * 90
    rod(m0 - UP * 130, m0 + UP * 90, 26, W.BLUE, "a mallet", 42)
    for i in range(12):
        g = math.tau * i / 12
        v = UP * math.cos(g) + s * math.sin(g)
        for m in range(3):
            fill(w, m0 + UP * 120 + f * (52 * m - 52) + v * 60, v, f, (30, 14, 49), GIFT if m != 1 else W.BLUE, "a mallet", 446, 1130)
    for (x, z) in ((-860, -40), (-440, -40), (-860, -380), (-440, -380)):    # you have to have a ladder
        rod(P(x, -880, z), P(x, -330, z), 30, MAN, "a scaffold", 52, 4)
    for i in range(-4, 5):
        for k in range(-3, 4):
            fill(w, P(-650 + 58 * i, -320, -210 + 58 * k), UP, X, (54, 24, 54), W.BLUE if k % 3 == 0 else MAN, "a scaffold", 446, 1130)
    for i in range(8):
        a, b = (P(-860, -850 + 66 * i, -380), P(-440, -850 + 66 * i, -380))
        if i % 2 == 0:
            rod(a, b, 24, W.BLUE if i % 4 else MAN, "a scaffold", 52)
    def shell(c, R, sd):                                                     # and he got it some shells
        for m in range(5):
            for i in range(-m - 1, m + 2):
                a = 0.24 * i
                q = c + (UP * math.cos(a) + X * math.sin(a)) * (R * (m + 1) / 5) - Z * (R * 0.28 * math.sin(math.pi * (m + 1) / 6))
                fill(w, q, -Z + UP * (0.3 * (m - 2)), UP * math.cos(a) + X * math.sin(a), (R * 0.21 * (m + 1) / 5 + 8, 13, R / 5.6), W.BLUE if i % 2 else GIFT, "he got it some shells", 446, 1130)
    shell(P(-170, -740, -620), 190, 0); shell(P(130, -780, -680), 130, 1); shell(P(330, -800, -560), 150, 2)
    b0 = P(-20, -520, -560)                                                  # and a bird
    ball(b0, (56, 50, 80), GIFT, "and a bird", 28, 13, lambda q: W.BLUE if q[1] < -0.5 else GIFT)
    ball(b0 + P(0, 52, -66), 34, GIFT, "and a bird", 22, 12)
    fill(w, b0 + P(0, 48, -112), UP, Z, (13, 13, 30), W.BLUE, "and a bird", 446, 1130)
    for e in (-1, 1):
        for i in range(5):
            fill(w, b0 + P(e * (62 + 34 * i), 30 + 24 * i, 10 + 10 * i), UP - X * e * 0.5, Z, (32, 12, 104 - 13 * i), W.BLUE if i % 2 else GIFT, "and a bird", 446, 1130)
    for i in range(-15, 16):                                                 # there were bits all over the floor
        for k in range(-13, 14):
            q = P(64 * i, -892, 64 * k)
            if np.linalg.norm(q) < 1105 and (3 * i + 5 * k) % 7:
                fill(w, q, UP, X, (59, 13, 59), W.BLUE if (i + k) % 6 == 0 else GIFT, "the floor", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he touched it", "it was warm", "she opened her eyes", "he did her head first", "a mallet", "he was not good at people", "limb", "a lady out of ivory", "he got it some shells", "and a bird", "a scaffold", "the rest was only a lump", "the floor")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "hands": eye([-60, 640, -1180], [10, 440, -380], 84),
    "her": eye([-120, 260, -1120], [560, 300, -160], 92),
    "him": eye([240, 60, -1180], [-560, 40, -200], 92),
}
PARTS = {"nucleus": "Stonehead", "membrane": "Nothingtowear", "cytoplasm": ("Shaving", "even"), "sky": "Attic"}
FLORA = [
    {"species": "NoddingMoss", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Maidenhair", "element": "Space", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Muguet", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Teasel", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.55},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Chlamydoselachus", "Time", 4), ("Echidna", "Mass", 3), ("Ailurus", "Charge", 4), ("Apteryx", "Space", 4), ("Owl", "Space", 2))]
HIVES = []
