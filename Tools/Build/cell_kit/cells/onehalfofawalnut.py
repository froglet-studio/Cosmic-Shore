"""It is a flower and somebody was in it when it opened.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "onehalfofawalnut"
SEED = 3112
NAME = "She Slept in Half a Walnut"
DESCRIPTION = "She came out of a flower. It was a big red one and it went pop, and she was sitting in it, and she was as long as a thumb. And she had half a walnut for a bed, and a rose leaf over her. And she had a plate of water with a petal on it, and she went across and back, and she rowed it with two white hairs. And everybody wanted her. There was a toad who took her out of the window, bed and all. And there was a beetle, and the other beetles said she has only got two legs. And then it was a mole, and he had a very nice coat and he did not like the sun, he said it was silly, and he had never even seen it. And there was a bird in his tunnel and it was dead. And she put some hay on it. And it was only cold! It was a swallow and it had missed the rest of them. And people really thought that, for hundreds of years. They did not know where swallows went. They thought that they went down in the mud at the bottom of the pond and they stayed there until spring, and clever people wrote it down. And nobody went to look. And it was Africa. It was all the way to Africa, and they weigh about as much as four sheets of paper. So she got on, and she tied herself to a feather with her belt. And she was the only one who had looked after it when it was not any use."
SUBJECT = "Thumbelina by Hans Christian Andersen, walnut shell cradle, toad and lily pad, mole's tunnel, swallow, migration"
ORIGIN = {
    "maker": "a grain of barley, and it cost twelve pence",
    "today": "she has just sat up",
    "needs": "a petal, for a boat",
}
LEAF, TULIP, NUT = W.TEAMS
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
    for k in range(6):                                                       # she came out of a flower
        a0 = math.tau * (k + 0.5) / 6 - math.pi / 2
        inner = k % 2
        for i in range(15):
            t = i / 14
            rr = (150 + 470 * math.sin(math.pi * min(1, t * 0.72 + 0.03)) ** 0.8) * (0.93 if inner else 1.05)
            y = -560 + 1180 * t
            hw = 0.60 * math.sin(math.pi * (0.10 + 0.88 * t)) ** 0.6
            if math.sin(a0) < -0.6 and t > 0.30:                             # and it went pop
                rr += 260 * (t - 0.30); y -= 900 * (t - 0.30) ** 1.2
            for j in range(-4, 5):
                a = a0 + hw * j / 4.4
                v = P(math.cos(a), 0, math.sin(a))
                q = v * rr + UP * y
                if np.linalg.norm(q) < 470:
                    q = q * 470 / np.linalg.norm(q)
                fill(w, q, v + UP * 0.8 * (t - 0.55), UP + v * 0.4, (rr * hw * 2 / 9 * 0.95, 5, 82), W.BLUE if j == 0 or (i + j) % 3 == 0 else TULIP, "a flower", 446, 1130)
    for i in range(9):
        fill(w, P(0, -600 - 52 * i, 0), Z, UP, (74, 74, 50), LEAF if i % 3 else W.BLUE, "its stalk", 446, 1130)
    for e in (-1, 1):
        for i in range(14):
            for h in range(-2, 3):
                wd = 34 * math.sin(math.pi * (0.12 + 0.86 * i / 13))
                q = P(e * (110 + 40 * i), -930 + 74 * i - 0.9 * i * i, 130 + 12 * i) + Z * h * wd * 1.9
                fill(w, q, UP - X * e * 0.8, X * e + UP * 1.2, (wd * 1.8, 18, 78), W.BLUE if h == 0 else LEAF, "its leaves", 446, 1130)
    c = P(-130, -560, -640)                                                  # and she had half a walnut for a bed
    ball(c, (210, 130, 150), NUT, "half a walnut", 38, 26, lambda q: W.BLUE if abs(q[2] + 0.35 * math.sin(6 * q[0])) < 0.13 else NUT, lambda q: q[1] < 0.06)
    for i in range(30):
        a = math.tau * i / 30
        fill(w, c + P(212 * math.cos(a), 12, 152 * math.sin(a)), UP, P(-math.sin(a) * 212, 0, math.cos(a) * 152), (30, 22, 38), W.BLUE if i % 5 == 0 else NUT, "half a walnut", 446, 1130)
    for i in range(-2, 5):
        for j in range(-2, 3):
            fill(w, c + P(34 * i, 34 - 5 * j * j + 9 * math.sin(i), 46 * j), UP + Z * -0.18 * j, X, (43, 12, 32), W.BLUE if j == 0 else LEAF, "a rose leaf", 446, 1130)
    hd = sit(w, c + P(-92, 34, 0), P(0.8, 0, -0.6), TULIP, 1.05, ((0.5, 0.9), (0.4, 0.95)), "somebody as long as a thumb")
    for i in range(9):
        fill(w, hd + P(-24 - 3 * i, 26 - 19 * i, 14), -Z, UP, (34 - 2 * i, 24, 18), NUT if i % 3 else W.BLUE, "somebody as long as a thumb", 446, 1130)
    b = P(560, 420, -420)                                                    # it was a swallow and it was only cold
    f = W.unit(P(-0.70, 0.22, -0.68)); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    for q in W.fibonacci(120):
        fill(w, b + f * q[0] * 170 + u * q[1] * 74 + s * q[2] * 74, f * q[0] / 170 + u * q[1] / 74 + s * q[2] / 74, f + u * 0.01, (32, 13, 40), W.BLUE if q[1] < -0.25 else (TULIP if q[0] > 0.72 else NUT), "a swallow", 446, 1130)
    for e in (-1, 1):
        for i in range(13):
            q = b + s * e * (62 + 36 * i) + u * (26 + 74 * math.sin(i * 0.17)) - f * (0.95 * i * i - 40)
            for h in range(3 if i < 9 else 2):
                fill(w, q - f * 42 * h, u - s * e * 0.12, s * e - f * 0.16 * i * 0.6, (41, 15, 35), W.BLUE if h == 2 else NUT, "a swallow", 446, 1130)
        for i in range(7):
            fill(w, b - f * (165 + 38 * i) + s * e * (18 + 13 * i), u, f - s * e * 0.34, (27 - 3 * i, 10, 36), NUT, "a swallow", 446, 1130)
        fill(w, b + f * 128 + s * e * 48 + u * 22, s * e, f, (18, 12, 18), W.BLUE, "a swallow", 446, 1130)
    fill(w, b + f * 186, u, f, (20, 14, 34), W.BLUE, "a swallow", 446, 1130)
    c = P(-690, -330, -420)                                                  # there was a toad
    disc(c - UP * 84, UP, 215, LEAF, "a lily pad", 48, 20, lambda t: W.BLUE if 0.45 < t < 0.6 else LEAF)
    ball(c, (130, 88, 118), LEAF, "a toad", 38, 26, lambda q: W.BLUE if q[1] < -0.3 else LEAF)
    for e in (-1, 1):
        v = P(0.62 * e - 0.0, 0, -0.78)
        ball(c + P(72 * e, 78, -44), 34, LEAF, "a toad", 24, 11)
        fill(w, c + P(72 * e, 84, -80), -Z, UP, (28, 14, 14), NUT, "a toad", 446, 1130)
        ball(c + P(134 * e, -44, 18), (50, 44, 70), LEAF, "a toad", 30, 12)
    for i in range(-3, 4):
        fill(w, c + P(30 * i, 4 + 3 * i * i, -116 + 4 * i * i), -Z, X, (12, 14, 28), W.BLUE, "a toad", 446, 1130)
    c = P(560, -560, -470)                                                   # and he had a very nice coat
    f = W.unit(P(-0.8, 0, -0.6)); s = np.cross(UP, f)
    ball(c, (128, 176, 122), TULIP, "a mole", 38, 14, lambda q: W.BLUE if q @ f > 0.72 else TULIP)
    ball(c + UP * 176 + f * 30, (76, 66, 76), TULIP, "a mole", 32, 12)
    for i in range(4):
        fill(w, c + UP * (168 - 6 * i) + f * (112 + 22 * i), UP, f, (44 - 9 * i, 36 - 8 * i, 21), NUT if i == 3 else TULIP, "a mole", 446, 1130)
    for e in (-1, 1):
        for i in range(-1, 2):
            fill(w, c + s * e * 126 + f * 60 + UP * (30 * i - 10), f, s * e - UP * 0.3 * i, (22, 16, 74), W.BLUE, "a mole", 446, 1130)
        ring = [(math.cos(math.tau * i / 9), math.sin(math.tau * i / 9)) for i in range(9)]
        for (x, y) in ring:
            fill(w, c + UP * (196 + 26 * y) + f * 104 + s * (34 * e + 26 * x), f, s * -y + UP * x, (9, 12, 18), NUT, "a mole", 446, 1130)
    for i in range(-3, 4):
        for e in (-1, 1):
            fill(w, P(180 + 60 * i, -760 + 16 * abs(i), -500 + 66 * e), UP, X, (62, 24, 56), LEAF if (i + e) % 3 else W.BLUE, "a plate of water", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "somebody as long as a thumb", "limb", "a rose leaf", "half a walnut", "a swallow", "a toad", "a lily pad", "a mole", "a plate of water", "a flower", "its stalk", "its leaves")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "her": eye([-260, -240, -1130], [-120, -470, -600], 88),
    "bird": eye([300, 640, -1000], [480, 380, -380], 90),
    "above": eye([-560, 900, -480], [0, -60, 0], 104),
}
PARTS = {"nucleus": "Posy", "membrane": "Butterflies", "cytoplasm": ("Petal", "even"), "sky": "Didntfeelathing"}
FLORA = [
    {"species": "Hyacinth", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.51},
    {"species": "Carrot", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cabbage", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Sunflower", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Goose", "Mass", 3), ("Equus", "Time", 2), ("Micromys", "Space", 4), ("Chameleon", "Charge", 2), ("Ichneumon", "Space", 4))]
HIVES = []
