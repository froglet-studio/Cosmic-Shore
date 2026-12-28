"""It is a tower and there is a man in it with all the corn.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theycouldswimaswell"
SEED = 3529
NAME = "He Said That They Could Not Get Him Out There"
DESCRIPTION = "It had rained all summer, and there was not any corn. And there was a bishop, and he had got lots, and he had got it in a barn. And they came and asked him. And they kept on coming. So he said, all right, you all go in the barn and I will see to it. And they went in. And he locked the door. And I am not going to say what he did then. But he said that it was the mice that he could hear. And in the morning there was a picture of him on the wall, and something had eaten his face out of it. And a man came running, and he said that there was not any corn left. And then another man came running, and he said, look out of the window. And it was all moving. It was coming down the hill, and it was grey, and it went right back to the sky. So he got in a boat. And he had got a tower, and it was in the middle of the river, and it was stone, and it had got one little window. And he went in and he shut everything. And his cat had come. And it was screaming. And he looked out. And you could see all of their little noses. They were swimming. And there was not a gap."
SUBJECT = "Bishop Hatto and the Mouse Tower of Bingen on the Rhine: the archbishop of Mainz who burned the starving poor in a barn, eaten by an army of mice that swam the river; Robert Southey's ballad God's Judgment on a Wicked Bishop."
ORIGIN = {
    "maker": "a bishop, and it was for charging the boats",
    "today": "they have just got to the bottom step",
    "needs": "one more cat",
}
TOWER, MICE, RIVER = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    def mouse(c, f, k, dom, part, u=UP):
        f = W.unit(np.array(f, float)); s_ = W.unit(np.cross(u, f)); ball(c, 62 * k, dom, part, 34 * k ** 0.5, 12); ball(c + f * 74 * k + u * 8 * k, 40 * k, dom, part, 25 * k ** 0.5, 12); [disc(c + f * 60 * k + u * 50 * k + s_ * 34 * k * e, f, 24 * k, W.BLUE, part, 19 * k ** 0.5, 11) for e in (-1, 1)]; [ball(c + f * 104 * k + u * 18 * k + s_ * 20 * k * e, 8 * k, W.BLUE, part, 9, 11) for e in (-1, 1)]; tube(w, [c - f * 60 * k, c - f * 120 * k + u * 30 * k, c - f * 180 * k + u * 4 * k], [10 * k, 8 * k, 5 * k], dom, part, 5, 34)
    for m in range(14):                                                       # and he had got a tower, and it was stone
        for i in range(34):
            a = math.tau * (i + 0.5 * (m % 2)) / 34; y = -680 + 92 * m; R = 560 + 50 * max(0, 3 - m) / 3 + (70 if m > 11 else 0); p = P(math.cos(a) * R, y, math.sin(a) * R)
            if p[2] < 0 and (p[0] / 400) ** 2 + ((y - 20) / 440) ** 2 < 1 or np.linalg.norm(p) > 1090: continue
            if m == 13 and i % 2: continue
            fill(w, p, P(math.cos(a), 0, math.sin(a)), UP, (94, 11.2 + 5 * ((i * 3 + m) % 3), 84), W.BLUE if (i * 5 + m * 7) % 19 == 0 else TOWER, "it was stone", 446, 1130)
    for i in range(24): a = math.tau * i / 24; p = P(math.cos(a) * 430, 20 + math.sin(a) * 466, -400 - 0 * i); fill(w, p, P(0, 0, -1), P(-math.sin(a), math.cos(a), 0), (58, 44, 104), W.BLUE if i % 3 == 0 else RIVER, "it had got one little window", 446, 1130)
    b = P(-150, 560, -600); man(w, b - UP * 130, UP, P(0.2, -0.3, -1), RIVER, 1.9, ((1.3, 1.9), (1.2, 2.3)), 0.0, part="he looked out"); mt = b + UP * 250 ; [fill(w, mt + P(20 * x * (1 - m / 4), 34 * m, -30), P(0, 0, -1), UP, (40 - 7 * m, 18, 34), W.BLUE if x == 0 else TOWER, "there was a bishop", 446, 1130) for m in range(3) for x in (-1, 0, 1)]
    ct = P(180, 560, -640); ball(ct, (74, 60, 60), RIVER, "it was screaming", 30, 12); ball(ct + P(-50, 80, -20), 50, RIVER, "it was screaming", 26, 12); [fill(w, ct + P(-50 + 30 * e, 140, -20), P(0, 0, -1), P(0.3 * e, 1, 0), (22, 13, 40), RIVER, "it was screaming", 446, 1130) for e in (-1, 1)]; [ball(ct + P(-50 + 20 * e, 90, -66), 10, W.BLUE, "it was screaming", 10, 11) for e in (-1, 1)]; tube(w, [ct + P(66, 20, 0), ct + P(130, 90, 0), ct + P(110, 200, 0)], [18, 24, 12], RIVER, "it was screaming", 6, 34)
    for r in range(6, 12):                                                    # it was in the middle of the river
        R = 94 * r; k = round(math.tau * R / 94); [fill(w, P(math.cos(a) * R, -770 + 20 * math.sin(R * 0.05 + 6 * a), math.sin(a) * R), P(0.2 * math.sin(6 * a), 1, 0), P(-math.sin(a), 0, math.cos(a)), (88, 15, 88), W.BLUE if (r * 5 + i * 2) % 13 == 0 else RIVER, "it was in the middle of the river", 446, 1130) for i, a in enumerate([math.tau * z / k for z in range(k)]) if np.linalg.norm(P(math.cos(a) * R, -770, math.sin(a) * R)) < 1110]
    for n in range(38):                                                       # they were swimming
        a = n * W.GOLDEN; R = 700 + 270 * ((n * 0.7549) % 1); c = P(math.cos(a) * R, -716, math.sin(a) * R)
        if np.linalg.norm(c) < 1060: mouse(c, P(-math.cos(a) - 0.5 * math.sin(a), 0, -math.sin(a) + 0.5 * math.cos(a)), 1.0, MICE, "they were swimming")
    for n in range(26):                                                       # and there was not a gap
        a = math.radians(-90 + (1 if n % 2 else -1) * (48 + 120 * ((n * 0.7549) % 1))); y = -590 + 880 * ((n * 0.5698) % 1); d = P(math.cos(a), 0, math.sin(a)); c = d * (650 + 40 * (y < -500)) + UP * y; mouse(c, UP + P(0.3 * math.sin(n), 0, 0), 1.05, MICE, "there was not a gap", d)
    for n, a in enumerate((206, 334)): a = math.radians(a); c = P(math.cos(a) * 860, -690, math.sin(a) * 860); [fill(w, c + P(-130 + 52 * i, -20 + 0.004 * (i * 52 - 130) ** 2, 46 * e), P(0, 0.3, e), X, (56, 18, 50), W.BLUE if i in (0, 5) else TOWER, "he got in a boat", 446, 1130) for i in range(6) for e in (-1, 1)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it was screaming", "there was a bishop", "he looked out", "it had got one little window", "there was not a gap", "they were swimming", "he got in a boat")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "tower": eye([0, 140, -2050], [0, 0, 0], 78),
    "mice": eye([-420, -380, -1650], [-60, -280, 0], 74),
    "bishop": eye([420, 720, -1450], [0, 330, 0], 70),
}
PARTS = {"nucleus": "Sheaves", "membrane": "Onetoomanyinthelegs", "cytoplasm": ("Mouse", "even"), "sky": "Castles"}
FLORA = [
    {"species": "Milkweed", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.44},
    {"species": "Teasel", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.55},
    {"species": "Baobab", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Birch", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Spoonwing", "Time", 4), ("Samara", "Space", 4), ("Tipula", "Mass", 4), ("Flyingfish", "Charge", 5), ("Hobby", "Time", 3))]
HIVES = []
