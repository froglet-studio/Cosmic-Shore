"""It is two friends and it is very early.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itwasonlyadance"
SEED = 3344
NAME = "Neither of Them Wanted To"
DESCRIPTION = "There were two friends and one of them was in love, and he made the other one come to a party. And it was boring, and there were too many people, and the soup. And he was cross that he had been made to go. So he danced with his friend's girl, on purpose. He danced with her twice. And he whispered something, and it was only about the weather. And his friend went white, and he got his hat. And in the morning there was a letter, and it said six o'clock, by the mill. And he thought, that is stupid, I will say sorry. And then he thought about what people would say. And he slept in. So they stood about, by the mill, in the snow, and one of them wrote a poem. And then he came. And they did not say anything. And they could have laughed. They had been friends for ages. And somebody walked it out, and it was thirty-two steps, and he put their coats down for the ends of it. And they had to walk at each other. And one, two, three, four. And he put his arm up first, and it was the one who did not even care. And the snow was so quiet. And his friend put his hand on his front as if he had lost something. And his hat had come off. And he stood there for a very long time. And there was a girl who had written him a letter as well, and he had told her to grow up."
SUBJECT = "Eugene Onegin by Pushkin and Tchaikovsky: the duel at dawn in the snow by the watermill, Onegin shoots his friend the young poet Lensky, two cloaks for the barriers, Tatiana's letter"
ORIGIN = {
    "maker": "a miller, but it is frozen",
    "today": "it is not too late",
    "needs": "somebody to laugh",
}
MILL, NIGHT, SNOW = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    for r in (500, 660):                                                      # it was six o'clock, by the mill
        k = 40
        for i in range(k): a = math.tau * i / k; v = P(math.cos(a), math.sin(a), 0); [fill(w, v * r + Z * z, v, np.cross(Z, v), (40, 26, math.tau * r / k * 0.92), W.BLUE if i % 5 == 0 else MILL, "by the mill", 446, 1130) for z in (-110, 110)]
    for i in range(18):
        a = math.tau * i / 18; v = P(math.cos(a), math.sin(a), 0); [fill(w, v * (520 + 62 * q) + Z * z, np.cross(Z, v), v, (68, 20, 58), W.BLUE if q == 3 else MILL, "by the mill", 446, 1130) for q in range(5) for z in (-70, 0, 70)]
        ln = 3 + (i * 5) % 4; b = v * 768; [fill(w, b - UP * (26 + 40 * m) + Z * (50 * (i % 3) - 50), -Z, UP, (30 - 4 * m, 20 - 2 * m, 38), W.BLUE if m % 2 else SNOW, "it was frozen", 446, 1130) for m in range(ln) if v[1] > -0.75 and np.linalg.norm(b) < 1100]
        fill(w, v * 806 + UP * 0, v, np.cross(Z, v), (190, 22, 70), W.BLUE, "it was frozen", 446, 1130) if v[1] > 0.3 else None
    ml = P(0, -120, 560)
    for x in range(-6, 7):
        for y in range(-7, 7): p = P(x * 84, y * 74 - 40, 520); fill(w, p, -Z, UP, (79, 26, 69), W.BLUE if (x + y) % 6 == 0 else NIGHT if (abs(x + 0.5) // 1) % 3 or y % 3 else MILL, "by the mill", 446, 1130) if 460 < np.linalg.norm(p) < 1090 else None
    for x in range(-7, 8): [fill(w, P(x * 84, 480 + 56 * r, 480 + 40 * r), P(0, 0.8, -0.6), X, (76, 34, 79), W.BLUE if r % 2 else SNOW, "it was frozen", 446, 1130) for r in range(4) if np.linalg.norm(P(x * 84, 480 + 56 * r, 480 + 40 * r)) < 1080]
    for x in range(-11, 12):                                                  # and the snow was so quiet
        for z in range(-9, 8):
            y = -840 + 26 * math.sin(x * 0.7 + z * 0.4) + 18 * math.cos(z * 0.9); p = P(x * 84, y, z * 84)
            if np.linalg.norm(p) < 1108: fill(w, p, UP + P(-0.2 * math.cos(x * 0.7 + z * 0.4), 0, 0.15 * math.sin(z * 0.9)), X, (80, 22, 80), W.BLUE if (x * 5 + z * 3) % 4 == 0 else SNOW, "the snow was so quiet", 446, 1130)
    for m in range(17): x = -520 + 65 * m; [fill(w, P(x, -800 + 16 * math.sin(m), -590 + 14 * g), UP, X, (16, 12, 34), NIGHT, "it was thirty two steps", 446, 1130) for g in (-1, 1)] if m % 2 == 0 or True else None
    for g, dom, arms, lean in ((-1, NIGHT, ((0.2, 0.1), (1.9, 1.05)), 0), (1, MILL, ((0.7, 1.0), (0.4, 0.2)), 0.16)):      # neither of them wanted to
        c = P(g * 640, -812, -430); f = P(-g, 0, -0.35); man(w, c, W.unit(UP + X * g * lean), f, dom, 2.1, arms, 0.15, part="neither of them wanted to"); hd = c + UP * 182 * 2.1
        for q in range(3): [fill(w, c + UP * (60 + 74 * r) * 1.0 - W.unit(f) * (58 + 6 * (3 - r)) + np.cross(UP, W.unit(f)) * 36 * (q - 1), -f, UP, (34, 16, 70), W.BLUE if (q + r) % 5 == 0 else dom, "neither of them wanted to", 446, 1130) for r in range(4)]
        if g < 0: h1 = c + W.unit(f) * 150 + UP * 318; rod(h1, h1 + W.unit(f) * 74, 18, W.BLUE, "he put his arm up first", 26); disc(hd + UP * 34, UP, 74, NIGHT, "he put his arm up first", 28, 13); [fill(w, hd + UP * (56 + 30 * r) + P(math.cos(b), 0, math.sin(b)) * 40, P(math.cos(b), 0, math.sin(b)), UP, (28, 13, 28), W.BLUE if r == 0 else NIGHT, "he put his arm up first", 446, 1130) for r in range(3) for b in [math.tau * i / 8 for i in range(8)]]; [ball(h1 + W.unit(f) * (112 + 46 * m) + UP * 10 * m, 20 + 9 * m, W.BLUE, "he put his arm up first", 20, 11) for m in range(3)]
        else: ht = P(420, -780, -640); disc(ht, UP + X * 0.4, 70, MILL, "his hat had come off", 28, 13); [fill(w, ht - P(0.37, 0.93, 0) * -(20 + 28 * r) + P(math.cos(b), -0.4 * math.cos(b), math.sin(b)) * 40, P(math.cos(b), 0, math.sin(b)), UP + X * 0.4, (28, 13, 26), W.BLUE if r == 0 else MILL, "his hat had come off", 446, 1130) for r in range(3) for b in [math.tau * i / 8 for i in range(8)]]
        ck = P(g * 260, -806, -640); [fill(w, ck + P(q * 40, 8 * math.sin(q * 2 + z), z * 40), UP + P(0.3 * math.sin(q), 0, 0.2), X, (38, 16, 38), dom if (q + z) % 3 else W.BLUE, "he put their coats down for the ends of it", 446, 1130) for q in range(-1, 2) for z in range(-1, 2)]
    lt = P(690, 300, -300); [fill(w, lt + P(q * 44, r * 40, 0.3 * q * 44), P(0.3, 0, -1), X, (37, 13, 42), W.BLUE if (r % 2 or abs(q) == 2) else NIGHT, "a girl who had written him a letter", 446, 1130) for q in range(-2, 3) for r in range(-3, 4)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he put his arm up first", "neither of them wanted to", "his hat had come off", "it was thirty two steps", "limb", "he put their coats down for the ends of it")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "duel": eye([0, -420, -1480], [0, -600, 0], 76),
    "him": eye([1040, -340, -1120], [440, -480, 0], 70),
    "wheel": eye([-900, 420, -1100], [0, 40, 0], 86),
}
PARTS = {"nucleus": "Shelovesme", "membrane": "Sleddogs", "cytoplasm": ("Icicle", "even"), "sky": "Winterroom"}
FLORA = [
    {"species": "TorchLily", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Maidenhair", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Bromeliad", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "CobraLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Paradisaea", "Charge", 4), ("Phyllosoma", "Mass", 4), ("Sloth", "Mass", 2), ("PeacockSpider", "Time", 4), ("Ailurus", "Space", 4))]
HIVES = []
