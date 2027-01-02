"""It is a pillow and there is a hole in it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "youhavetogiveitagoodshake"
SEED = 3360
NAME = "They Said That It Might Settle"
DESCRIPTION = "She dropped a thing down the well and she had to go in after it. And there was a field at the bottom, with a sky. And there was an oven, and the bread shouted, get us out, we are done. So she got it out. And there was a tree, and it said, shake me. And there was an old lady with very big teeth, and she was nice. And she said, you can stop here, and there is only one thing that you have to do right, and it is my bed. You have got to give it a good shake, until the feathers fly about. Because then it snows. And she did, every morning, she really went for it, and on top of the world they were all building snowmen. And she got homesick. And the old lady said, off you go then, and she held the gate for her, and it rained, and it was gold, and it all stuck. And her sister said, I am having some of that. And she jumped down. And the bread shouted, and she said, I am not getting mucky. And she did the bed for one day. And the next day she did half of it, and then she did not get up. And it did not snow at all, and a man on the telly was sorry. And she said, can I go home now. And she stood in the gate and she held her apron out. And it was not gold. It was tar. And it has never come off."
SUBJECT = "Mother Holle, Frau Holle, Brothers Grimm: shaking the feather bed makes it snow in the world, the girl who fell down the well, gold rain and pitch rain at the gate, the talking oven with the bread, the apple tree."
ORIGIN = {
    "maker": "an old lady with very big teeth",
    "today": "it has been given a good shake",
    "needs": "somebody to do it again tomorrow",
}
PILLOW, APRON, GOLD = W.TEAMS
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
    def pil(u, v, g): pin = 1 + 0.20 * (abs(u * v)) ** 1.5 - 0.07; return P(u * 760 * pin, v * 560 * pin + 30, g * 540 * max(0.0, (1 - u ** 4) * (1 - v ** 4)) ** 0.6 + 60)
    N, M = 23, 17                                                             # you have to give it a good shake
    for g in (-1, 1):
        for i in range(N):
            for j in range(M):
                u, v = (i + 0.5) / N * 2 - 1, (j + 0.5) / M * 2 - 1; p = pil(u, v, g); du = pil(u + 0.01, v, g) - pil(u - 0.01, v, g); dv = pil(u, v + 0.01, g) - pil(u, v - 0.01, g); n = np.cross(du, dv)
                if g < 0 and (u / 0.47) ** 2 + (v / 0.60) ** 2 < 1 + 0.16 * math.sin(math.atan2(v, u) * 9): continue
                if 478 < np.linalg.norm(p) < 1100: fill(w, p, n, du, (np.linalg.norm(du) * 50 * 2 / N * 0.93, 11, np.linalg.norm(dv) * 50 * 2 / M * 0.93), W.BLUE if i % 5 == 1 else PILLOW, "it is a pillow and there is a hole in it", 446, 1130)
    for i in range(44): a = math.tau * i / 44; u, v = math.cos(a), math.sin(a); m = max(abs(u), abs(v)); p = pil(u / m, v / m, 0) * 1.03; fill(w, p, -Z, P(v, -u, 0), (34, 34, 92), GOLD if i % 2 == 0 else APRON, "it is a pillow and there is a hole in it", 446, 1130) if np.linalg.norm(p) < 1105 else None
    for n in range(84):                                                      # until the feathers fly about, and then it snows
        t = (n + 0.5) / 84; a = n * W.GOLDEN; r = 330 + 560 * t; p = P(math.cos(a) * r * 1.25, 330 * math.sin(a) + 420 * (0.5 - (n * 0.5698) % 1) - 260 * t, -560 - 330 * ((n * 0.7549) % 1) + 420 * t)
        if not 600 < np.linalg.norm(p) < 1080: continue
        d = W.unit(P(math.cos(n * 1.3), math.sin(n * 2.1), 0.4 * math.sin(n))); s = W.unit(np.cross(d, P(0.2, 0.1, 1))); nn = np.cross(d, s)
        fill(w, p, nn, d, (11, 11, 92), W.BLUE, "until the feathers fly about", 446, 1130); [fill(w, p + d * (10 + 17 * m - 20) + s * g * 17, nn + s * g * 0.4, d + s * g * 0.6, (12, 11, 30 - 4 * m), PILLOW if n % 3 else W.BLUE, "until the feathers fly about", 446, 1130) for m in range(3) for g in (-1, 1)]
    for g in (-1, 1):                                                         # she really went for it
        h = P(g * 830, 545, -30); tube(w, [P(g * 1000, 200, 330), P(g * 985, 330, 180), h + P(g * 20, 0, 60)], [84, 74, 62], APRON, "she really went for it", 12, 48, lambda t, k: W.BLUE if t > 0.8 else APRON); [rod(h + P(-g * 10, 50 - 34 * n, -40), h + P(-g * 120, 34 - 30 * n, -96), 30, GOLD if n % 2 == 0 else W.BLUE, "she really went for it", 36) for n in range(4)]
    for r in range(8):                                                        # on top of the world they were all building snowmen
        R = 60 + 88 * r; k = max(5, round(math.tau * R / 88)); [fill(w, P(math.cos(a) * R, -800 - 0.00022 * R * R, math.sin(a) * R - 120), P(math.cos(a) * R / 1400, 1, math.sin(a) * R / 1400), P(-math.sin(a), 0, math.cos(a)), (82, 20, math.tau * R / k * 0.93), W.BLUE if (i + r) % 3 else APRON, "on top of the world", 446, 1130) for i, a in enumerate([math.tau * z / k for z in range(k)]) if np.linalg.norm(P(math.cos(a) * R, -800 - 0.00022 * R * R, math.sin(a) * R - 120)) < 1105]
    for n, (x, z, k) in enumerate(((-330, -600, 1.0), (60, -700, 0.75), (400, -520, 1.1), (-120, -420, 0.8))):
        c = P(x, -815, z); ball(c + UP * 58 * k, 66 * k, W.BLUE, "they were all building snowmen", 30, 12, lambda q: PILLOW if q[1] < -0.2 else W.BLUE); ball(c + UP * 158 * k, 46 * k, W.BLUE, "they were all building snowmen", 24, 12); fill(w, c + UP * 160 * k + P(0, 0, -62 * k), UP, Z, (13, 13, 36), GOLD, "a carrot", 446, 1130); [fill(w, c + UP * (118 * k) + P(math.cos(b), 0, math.sin(b)) * 48 * k, P(math.cos(b), 0, math.sin(b)), UP, (32 * k, 14, 18), APRON, "a carrot", 446, 1130) for b in [math.tau * z / 9 for z in range(9)]]
        [rod(c + P(g * 60 * k, 96 * k, 0), c + P(g * 130 * k, 140 * k, -10), 12, GOLD, "a carrot", 30) for g in (-1, 1)]
    for n, (x, dom) in enumerate(((-690, GOLD), (700, APRON))):               # it rained and it was gold and it all stuck
        c = P(x, -800, -300); [fill(w, c + P(math.cos(a) * 150, 190 + math.sin(a) * 150 if a > 0 else 0, 0), P(math.cos(a), math.sin(a), 0), P(-math.sin(a), math.cos(a), 0), (54, 34, 60), W.BLUE if i % 3 == 0 else dom, "she stood in the gate", 446, 1130) for i, a in enumerate([math.pi * z / 8 for z in range(9)])]; [rod(c + P(g * 150, 0, 0), c + P(g * 150, 180, 0), 44, dom, "she stood in the gate", 58, 3) for g in (-1, 1)]
        man(w, c + P(0, 0, -20), UP, -Z, W.BLUE if n else PILLOW, 1.15, ((0.9, 0.4), (0.9, 0.4)), part="she held her apron out"); [fill(w, c + P(100 * math.cos(i * 2.4) * ((i * 0.618) % 1), 250 + 260 * ((i * 0.7549) % 1), -90 - 60 * math.sin(i * 2.4)), P(0.3, 0.4, -1), UP, (22, 12, 32 if n else 22), dom, "it rained and it was gold", 446, 1130) for i in range(34)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "she held her apron out", "a carrot", "limb", "it rained and it was gold", "she stood in the gate", "they were all building snowmen", "she really went for it", "until the feathers fly about")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "snowmen": eye([-60, -420, -1500], [0, -640, 0], 62),
    "side": eye([1080, 200, -1040], [0, -60, 0], 84),
    "above": eye([-640, 760, -1020], [0, -60, 0], 84),
}
PARTS = {"nucleus": "Tuft", "membrane": "Geese", "cytoplasm": ("Snowman", "even"), "sky": "Frost"}
FLORA = [
    {"species": "Hops", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.51},
    {"species": "Coneflower", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
    {"species": "Poinsettia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Carrot", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Owl", "Space", 2), ("Goose", "Time", 5), ("Grasshopper", "Charge", 4), ("Hornet", "Mass", 4), ("Cicada", "Time", 4))]
HIVES = []
