"""It is a room and the door is coming down.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theyhadfilledtheirpockets"
SEED = 3523
NAME = "They Had Filled Their Pockets and Then They Heard the Door"
DESCRIPTION = "There were three of them, and one had got an eyeglass and false teeth, and he was in his shirt. And they had got a map, and it was three hundred years old, and it was done in blood. And they went across a desert and they went over a mountain. And there was an old woman, and she was as old as anything, and she was like a monkey, and she had got a lamp. And she showed them round. And there was a big long table, and there were dead kings sitting at it, and they had been dripped on for so long that they had gone to stone. And there was a skeleton at the end, and it was fifteen foot, and it was giving them out a spear. And she pressed something, and a bit of the wall went up. And there was a room, and there were boxes. And they were full of diamonds, and some of them were as big as an egg. And they had their hands in it up to the elbow. And they were laughing. And she went off very quietly. And then there was a sort of a rumble. And it was the door, and it was rock, and it was as thick as a bus, and it was coming down. And they had got all of the diamonds in the world, and they had got one bottle of water."
SUBJECT = "King Solomon's Mines by H. Rider Haggard, 1885: Allan Quatermain, Captain Good and Sir Henry Curtis in Solomon's treasure chamber, Gagool and the falling rock door, the Place of Death and its stone kings."
ORIGIN = {
    "maker": "a king, and he had wanted it kept nice",
    "today": "the door is about half way",
    "needs": "the thing that you press",
}
KINGS, ROCK, DIAMONDS = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    def rows(c, R, s, th, part, col, keep=lambda q: True, ax=UP, sx=X):         # a ball or an egg, laid in rows like bricks
        R = np.array(R, float); sz = np.cross(sx, ax); n = max(4, round(math.pi * R.mean() / s))
        for m in range(n):
            ph = math.pi * (m + 0.5) / n; k = max(4, round(math.tau * R.mean() * math.sin(ph) / s))
            for i in range(k):
                a = math.tau * (i + 0.5 * (m % 2)) / k; l = np.array([math.sin(ph) * math.sin(a), math.cos(ph), -math.sin(ph) * math.cos(a)])
                if not keep(l): continue
                g = lambda v: sx * v[0] + ax * v[1] + sz * v[2]
                e = np.array([math.cos(ph) * math.sin(a), -math.sin(ph), -math.cos(ph) * math.cos(a)]) * R; fill(w, c + g(l * R), W.unit(g(l / R)), W.unit(g(e)), (math.tau * R.mean() * math.sin(ph) / k * 0.95, th, math.pi * np.linalg.norm(e) / n * 0.96), col(l, m, i), part, 446, 1130)
    def hd(c, R, f, skin, hair, part, long=0.0):
        c = np.array(c, float); f = W.unit(np.array(f, float)); s_ = W.unit(np.cross(UP, f)); u_ = np.cross(f, s_)
        ball(c, R, skin, part, max(26, R * 0.36), 12, lambda q: hair if q @ u_ > 0.45 or q @ f < -0.05 else skin)
        [ball(c + f * R * 0.95 + s_ * R * 0.36 * e + u_ * R * 0.14, R * 0.15, W.BLUE, part, 14, 11) for e in (-1, 1)]
        [fill(w, c + f * R * (1.04 - 0.06 * abs(e)) + s_ * R * 0.17 * e - u_ * R * (0.4 - 0.07 * abs(e)), f, s_, (R * 0.12, 12, R * 0.17), W.BLUE, part, 446, 1130) for e in (-1, 0, 1)]
        if long: [tube(w, [c + s_ * e * R * 0.95 + u_ * R * 0.3, c + s_ * e * R * 1.15 - u_ * R * long * 0.5, c + s_ * e * R * (1.0 + 0.3 * long) - u_ * R * long], [R * 0.24, R * 0.28, R * 0.1], hair, part, 7, 40) for e in (-1, 1)]
    for y in range(5):                                                        # and it was the door, and it was as thick as a bus, and it was coming down
        for x in range(-6, 7):
            for z in (-1, 0, 1):
                p = P(x * 92, 520 + 86 * y, -120 + 100 * z)
                if (y in (0, 4) or z != 0) and 480 < np.linalg.norm(p) < 1120: fill(w, p, UP * -1 if y == 0 else P(0, 0, z or 1), X, (92 if y == 0 else 78, 34, 86), W.BLUE if y == 0 and x % 2 == 0 or (x * 3 + y * 5 + z) % 13 == 0 else KINGS, "it was as thick as a bus", 446, 1130)
    for i in range(9): x = -480 + 120 * i; [fill(w, P(x, 455 - 60 * v, -230), P(0, 0, -1), UP, (70 - 34 * v, 26, 54), W.BLUE if v else KINGS, "it was coming down", 446, 1130) for v in (0, 1)]
    for e in (-1, 1):                                                         # there was a room
        for y in range(15):
            for z in range(4): p = P(e * (660 + 26 * math.sin(y * 1.7 + z)), -780 + 92 * y, -260 + 170 * z); fill(w, p, P(-e, 0, 0.2 * math.sin(y + z)), UP, (156, 40 + 24 * ((y + z) % 2), 84), W.BLUE if (y * 3 + z * 5) % 13 == 0 else ROCK, "there was a room", 446, 1130) if np.linalg.norm(p) < 1120 else None
        for n in range(3):                                                    # and there were dead kings sitting at it
            c = P(e * (520 + 130 * n), -560 + 50 * n, -640 + 130 * n); c = c if np.linalg.norm(c) < 980 else c * 0.9; f = W.unit(P(-e * 0.7, 0, -0.7)); sit(w, c, f, KINGS, 2.3, ((0.7, 0.4), (0.7, 0.4)), "there were dead kings sitting at it"); t_ = c + UP * 236; [fill(w, t_ + P(math.cos(q) * 44, 12 + 24 * (z % 2), math.sin(q) * 44), P(math.cos(q), 0, math.sin(q)), UP, (26, 13, 58), DIAMONDS if z % 2 else W.BLUE, "there were dead kings sitting at it", 446, 1130) for z in range(8) for q in [math.tau * z / 8]]
            for v in range(3): fill(w, c + P(0, -70 - 0 * v, 40) + UP * (-50 * v), f, UP, (120 + 16 * v, 60, 46), W.BLUE if v == 1 else ROCK, "they had gone to stone", 446, 1130)
    for n in range(11): x = -600 + 120 * n; L_ = 2 + (n * 5) % 4; [fill(w, P(x + 20 * math.sin(n), 400 - 0 * n + 0, 0), UP, X, (1, 1, 1), ROCK, "they had been dripped on for so long", 446, 1130) for v in ()]
    for n in range(9):                                                        # and they were full of diamonds
        a = math.radians(200 + 17.5 * n); c = P(math.cos(a) * 610, -640 + 26 * math.sin(n * 2.2), math.sin(a) * 560)
        if n == 4: continue
        for i, (dx, dz) in enumerate(((0, -1), (1, 0), (0, 1), (-1, 0))): d = P(dx, 0, dz); [fill(w, c + d * 66 + UP * (34 * m - 30), d, np.cross(UP, d), (30, 16, 118), W.BLUE if m == 1 else ROCK, "there were boxes", 446, 1130) for m in range(3)]
        for i in range(12): q = i * W.GOLDEN; r = 54 * math.sqrt((i + 0.5) / 12); fill(w, c + P(math.cos(q) * r, 74 + 44 * (1 - r / 54), math.sin(q) * r), P(math.sin(i * 2.1), 1, math.cos(i * 1.7)), P(math.cos(i), 0.4, math.sin(i)), (34, 30, 34), W.BLUE if i % 4 == 0 else DIAMONDS, "some of them were as big as an egg", 446, 1130)
    for r in range(1, 9):                                                     # they had got all of the diamonds in the world
        R = 62 * r + 20; k = round(math.tau * R / 72)
        for i in range(k): a = math.tau * (i + 0.37 * r) / k; p = P(math.cos(a) * R, -500 - 0.42 * R + 16 * math.sin(i * 2.4 + r), math.sin(a) * R); fill(w, p, P(math.sin(i * 2.3 + r), 1.2, math.cos(i * 1.9 + r * 2)), P(math.cos(i * 1.1), 0.5, math.sin(i * 1.3)), (54, 44, 54), W.BLUE if (i * 3 + r) % 6 == 0 else DIAMONDS, "they had got all of the diamonds in the world", 446, 1130)
    for n, (x, z, dm) in enumerate(((-250, -620, ROCK), (40, -680, KINGS), (290, -610, ROCK))): man(w, P(x, -830, z), UP, W.unit(P(-0.0006 * x, 0.2, 1)), dm, 2.0, ((1.4, 0.4), (1.3, 0.7)) if n != 1 else ((0.9, 2.5), (1.0, 2.2)), 0.2, hat=W.BLUE if n != 1 else None, part="they had their hands in it up to the elbow")
    g = P(-430, -240, -700); man(w, g, W.unit(P(-0.5, 0.9, 0)), P(-1, 0, -0.3), KINGS, 1.5, ((1.3, 1.2), (0.6, 0.5)), 0.6, part="she went off very quietly"); ball(g + P(-150, 220, -40), 34, DIAMONDS, "she had got a lamp", 20, 12); [fill(w, g + P(-150, 220, -40) + P(math.cos(q), math.sin(q), 0) * 68, P(0, 0, -1), P(math.cos(q), math.sin(q), 0), (12, 11, 34), W.BLUE, "she had got a lamp", 446, 1130) for q in [math.tau * z / 9 for z in range(9)]]
    for x in range(-12, 13): [fill(w, P(x * 92, -866, z * 92), UP, X, (87, 14, 87), W.BLUE if (x + z * 2) % 5 == 0 else ROCK if (x + z) % 2 else KINGS, "she showed them round", 446, 1130) for z in range(-11, 12) if np.linalg.norm(P(x * 92, -866, z * 92)) < 1100]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "she had got a lamp", "she went off very quietly", "they had their hands in it up to the elbow", "some of them were as big as an egg", "there were boxes", "there were dead kings sitting at it")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "door": eye([0, 60, -2000], [0, -20, 0], 76),
    "kings": eye([-860, 60, -1500], [-180, -160, -100], 72),
    "diamonds": eye([260, 100, -1600], [0, -260, 0], 72),
}
PARTS = {"nucleus": "Druse", "membrane": "Pendulums", "cytoplasm": ("Bauble", "even"), "sky": "Coal"}
FLORA = [
    {"species": "MonkeyPuzzle", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cooksonia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.48},
    {"species": "SpiderPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cypress", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.45},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Fox", "Time", 2), ("Manis", "Charge", 4), ("Kentrosaurus", "Mass", 2), ("Rupicola", "Space", 4), ("Pterosaur", "Space", 2))]
HIVES = []
