"""They are throwing stones and they are not looking.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "donotturnroundyet"
SEED = 3310
NAME = "It Was Not Her Real Mum That He Meant"
DESCRIPTION = "It had rained for nine days and it had all gone under, and there were dolphins in the trees. And there was one little boat, more like a box, and it bumped on the top of a mountain. And it was only the two of them. An old man and an old lady. And everybody else had gone. And it was so quiet. And they were too old to make any more people. So they went to a temple, and it was all over seaweed, and the fire was out. And it said, go outside, and cover your heads up, and throw your mum's bones over your shoulder. And she started to cry. And she said, I will not do that to my mum. And he thought about it. And he said, I think that it means the ground. And the bones are only stones. And they felt a bit silly, and they said, well, it can not hurt. So they picked some up and they threw them behind them, and they walked along, and they did not look. And the stones went soft. And then they went a bit like somebody that you have not finished. And the wet bits went to skin, and the hard bits went to bones, and the veins stayed veins. And all of his ones were men and all of hers were ladies. And that is why people are so stubborn."
SUBJECT = "Deucalion and Pyrrha after the flood of Zeus: two old people on Mount Parnassus throwing stones over their shoulders that turn into men and women, the box they floated in, dolphins in the treetops"
ORIGIN = {
    "maker": "the ground, a very long time ago",
    "today": "it is stood up and it wants its breakfast",
    "needs": "somebody to say hello to",
}
SEA, ROCK, FOLK = W.TEAMS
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
    def stone(c, R, n, dm):
        for j, q in enumerate(W.fibonacci(max(12, int(12.6 * (R / 30) ** 2)))): rr = R * (1 + 0.14 * math.sin(q[0] * 5 + n) * math.cos(q[1] * 4 + n * 2)); fill(w, c + q * rr, q, W.tangent_pair(q)[0], (30, 14, 30), W.BLUE if j % 7 == 0 else dm, "the stones went soft", 446, 1130)
    for g, R, z in ((-1, 500, -250), (1, 640, -90)):                          # they threw them behind them and they did not look
        for m in range(9):
            t = m / 8; a = math.pi * (0.90 - 0.80 * t); v = P(-g * -math.cos(a) , math.sin(a), 0); v = P(math.cos(a) * (1 if g < 0 else -1), math.sin(a), 0); p = v * R + Z * z; dm = ROCK if m < 4 else FOLK
            if m < 3: stone(p, 50 + 6 * m, m + g, ROCK)
            elif m < 5: stone(p, 52, m + g, dm); stone(p + v * 78, 30, m, dm); [fill(w, p + v * 10 + W.tangent_pair(v)[0] * 70 * e, W.tangent_pair(v)[0] * e, v, (30, 22, 46), dm, "a bit like somebody that you have not finished", 446, 1130) for e in (-1, 1)]
            else: man(w, p - v * 62, v, -Z, FOLK, 0.95, ((0.7 + 0.2 * m, 0.4), (1.9 - 0.2 * m, 0.5)), 0.5, hat=None, part="all of his ones were men")
            for q in range(2): b = a - math.pi * 0.05 * (1 if q else -1) * 0.7; fill(w, P(math.cos(b) * (1 if g < 0 else -1), math.sin(b), 0) * (R - 10) + Z * (z + 60), v, P(-v[1], v[0], 0), (12, 12, 34), W.BLUE, "they threw them behind them", 446, 1130)
    for g, dm in ((-1, SEA), (1, ROCK)):                                      # cover your heads up
        c = P(g * 640, -470, -330); f = W.unit(P(g * 0.75, 0, -0.66)); man(w, c, UP, f, dm, 2.05, ((-1.7, 1.2), (0.7, 0.4)), 0.7, hat=None, part="an old man and an old lady"); s = np.cross(UP, f)
        for m in range(13):
            y = 440 - 32 * m; rr = (54 + 10 * m) if m < 3 else 72 + 9 * (m - 3)
            for j in range(9): q = -math.pi * 0.78 + math.pi * 1.56 * j / 8; d = -f * math.cos(q) + s * math.sin(q); fill(w, c + UP * y + d * rr, d, UP - d * 0.2, (rr * 1.56 * math.pi / 8 * 0.9, 13, 30), W.BLUE if (j + m) % 5 == 0 else dm, "cover your heads up", 446, 1130)
        fill(w, c + UP * 462, UP, f, (76, 14, 76), W.BLUE, "cover your heads up", 446, 1130)
        for n in range(6): stone(c + f * (40 * (n % 3) + 60) + s * (60 * (n % 2) - 30) + UP * (-20 + 0 * n), 26, n, ROCK if g < 0 else FOLK)
    for i in range(250):                                                      # and it bumped on the top of a mountain
        a = i * W.GOLDEN; r = 900 * math.sqrt((i + 0.5) / 250); y = -500 - 0.42 * r + 60 * math.sin(a * 3) * r / 900 + 90 * math.exp(-((abs(math.cos(a) * r) - 640) ** 2) / 26000) * 1.2; p = P(math.cos(a) * r, y, math.sin(a) * r)
        if y > -880 and 456 < np.linalg.norm(p) < 1100: fill(w, p, UP + P(math.cos(a), 0, math.sin(a)) * 0.42 + P(math.sin(i * 3), 0, math.cos(i * 7)) * 0.18, P(-math.sin(a), 0, math.cos(a)), (94, 34, 92), W.BLUE if i % 9 == 0 else ROCK, "it bumped on the top of a mountain", 446, 1130)
    for i in range(230):                                                      # and it had all gone under
        a = i * W.GOLDEN; r = 380 + 640 * math.sqrt((i + 0.5) / 230); p = P(math.cos(a) * r, -800 + 24 * math.sin(r * 0.025 + a * 2), math.sin(a) * r)
        if np.linalg.norm(p) < 1112: fill(w, p, UP + P(math.cos(a), 0, math.sin(a)) * 0.35 * math.cos(r * 0.025 + a * 2), P(-math.sin(a), 0, math.cos(a)), (60, 18, 118), W.BLUE if math.sin(r * 0.025 + a * 2) > 0.8 else SEA, "it had all gone under", 446, 1130)
    for n, (x, z) in enumerate(((-330, -760), (300, -790), (-40, 860))):      # there were dolphins in the trees
        o = P(x, -800, z); [fill(w, o + UP * (40 + 46 * m) + P(math.cos(q), 0, math.sin(q)) * (92 - 24 * m), P(math.cos(q), 0.7, math.sin(q)), UP, (math.tau * (92 - 24 * m) / 8 * 0.85, 16, 48), W.BLUE if m == 3 else FOLK, "there were dolphins in the trees", 446, 1130) for m in range(4) for q in [math.tau * j / 8 for j in range(8)] if np.linalg.norm(o) < 1100]
        e = 1 if n % 2 else -1; pts = [o + P(e * (-150 + 60 * m), 120 + 150 * math.sin(math.pi * m / 5), -30) for m in range(6)]; tube(w, pts, [10, 34, 46, 42, 26, 9], SEA, "there were dolphins in the trees", 8, 34, lambda t, k: W.BLUE if k in (5, 6) else SEA); [fill(w, pts[2] + UP * (50 + 20 * m) - X * e * 14 * m, Z, UP, (36 - 12 * m, 14, 24), W.BLUE, "there were dolphins in the trees", 446, 1130) for m in range(2)]; [fill(w, pts[0] + P(-e * 26, 6, 30 * q), UP, P(-e, 0, q), (26, 13, 46), SEA, "there were dolphins in the trees", 446, 1130) for q in (-1, 1)]
    ak = P(60, -470, 620)                                                     # one little boat more like a box
    for r in range(5):
        for i in range(-3, 4): [fill(w, ak + P(i * 72, r * 58, g * 130 + 8 * r * g), Z * g, UP, (68, 24, 54), W.BLUE if r == 4 else FOLK, "one little boat more like a box", 446, 1130) for g in (-1, 1)]
        for j in range(-1, 2): [fill(w, ak + P(g * 262, r * 58, j * 80), X * g, UP, (76, 24, 54), W.BLUE if r == 4 else FOLK, "one little boat more like a box", 446, 1130) for g in (-1, 1)]
    for i in range(-3, 4): [fill(w, ak + P(i * 72, 310 + 40 * (1 - q) , g * (40 + 86 * q)), P(0, 1, 0.5 * g), X, (68, 24, 92), SEA if (i + q) % 2 else W.BLUE, "one little boat more like a box", 446, 1130) for g in (-1, 1) for q in (0, 1)]
    for n in range(9): a = math.pi * (0.10 + 0.10 * n); c = P(math.cos(a) * 640, -640, 120 + math.sin(a) * 440); man(w, c, UP, W.unit(P(math.sin(n * 2.2), 0, -0.6)), FOLK, 0.95 + 0.1 * (n % 3), ((1.5, 1.6 * (n % 2)), (0.6, 0.6)), 0.4, hat=None, part="and that is why people are so stubborn") if 640 < np.linalg.norm(c) < 1090 else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "the stones went soft", "a bit like somebody that you have not finished", "all of his ones were men", "cover your heads up", "there were dolphins in the trees", "one little boat more like a box", "and that is why people are so stubborn", "limb")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "him": eye([-1120, 160, -900], [-300, 40, -100], 84),
    "arch": eye([360, 760, -1240], [0, 360, 0], 80),
    "ark": eye([-360, -160, 1180], [0, -300, 0], 88),
}
PARTS = {"nucleus": "Trebuchet", "membrane": "Whales", "cytoplasm": ("Ancientgames", "even"), "sky": "Allfrill"}
FLORA = [
    {"species": "MonkeyPuzzle", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "ScaleTree", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cypress", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.45},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Manis", "Mass", 4), ("Scallop", "Charge", 4), ("Chimaera", "Time", 4), ("Hymenocera", "Space", 4), ("Euprymna", "Mass", 4))]
HIVES = []
