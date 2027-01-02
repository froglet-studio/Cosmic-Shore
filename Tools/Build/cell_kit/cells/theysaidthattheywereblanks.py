"""It is a big round castle and she is on the very top of it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theysaidthattheywereblanks"
SEED = 3306
NAME = "He Is Very Good at Pretending"
DESCRIPTION = "She is a famous singer and he paints pictures in a church. And there is a policeman, and everybody in the town is scared of him. And her boyfriend had hidden somebody down a well, and they got him, and they hurt him in the next room so that she could hear it. And the policeman said, I could let him go. If you are nice to me. And she looked at the table, and there was a knife next to the bread. And he wrote the letter first. And he said that they would only pretend to shoot him, they would not put any bullets in. And then she did it. And she put a candle on each side of him, and she put a cross on his front, and she went out ever so quietly. And it was nearly morning and a boy was singing to his sheep. And they went up on the roof, and there is a big angel up there with a sword. And she said, when they go bang, you fall over. And do not get up until I say. And do it properly, like I do. And they went bang. And he did it ever so well. And she said, what an actor. And they all went down the stairs. And she said, all right, you can get up now. And then they found the policeman, and they came running. And she got up on the wall."
SUBJECT = "Tosca by Puccini: the Castel Sant'Angelo in Rome with the bronze angel, a firing squad on the roof that was meant to be pretending, Tosca on the parapet about to jump, Scarpia between two candles"
ORIGIN = {
    "maker": "an emperor, to be buried in",
    "today": "she is on the wall",
    "needs": "a good look at the other ones",
}
CASTLE, ANGEL, GUARD = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    def ring(y, R, t, col, part, k=0, gap=0.0, h=66, tag=0):                  # it is a big round castle
        k = k or round(math.tau * R / 78)
        for i in range(k):
            a = math.tau * (i + 0.5 * (tag % 2)) / k; v = P(math.cos(a), 0, math.sin(a)); p = v * R + UP * y
            if gap and abs((a + math.pi / 2 + math.pi) % math.tau - math.pi) < gap: continue
            if 452 < np.linalg.norm(p) < 1105: fill(w, p, v, UP, (math.tau * R / k * 0.93, t, h * 0.93), W.BLUE if (i * 5 + tag * 3) % 12 == 0 else col, part, 446, 1130)
    for h in range(4): R = 760; [fill(w, P(sx * (R if q == 0 else 0) + (0 if q == 0 else (j + 0.5) * 95 * sx), -860 + 66 * h, (j + 0.5) * 95 * sz if q == 0 else sz * R * 0.86), X * sx if q == 0 else Z * sz, UP, (88, 18, 61), W.BLUE if (j + h) % 5 == 0 else GUARD, "it was somebody's grave first", 446, 1130) for q in (0, 1) for sx in (-1, 1) for sz in (-1, 1) for j in range(7) if np.linalg.norm(P(sx * (R if q == 0 else (j + 0.5) * 95), -860 + 66 * h, (j + 0.5) * 95 * sz if q == 0 else sz * R * 0.86)) < 1095]
    for h in range(4): ring(-560 + 66 * h, 640, 16, ANGEL if h in (0, 3) else CASTLE, "it is a big round castle", tag=h)
    for h in range(4, 13):
        for i in range(12):                                                   # with great openings all the way round it
            a = math.tau * i / 12 + math.pi / 12; [fill(w, P(math.cos(a + 0.075 * q) * 640, -560 + 66 * h, math.sin(a + 0.075 * q) * 640), P(math.cos(a), 0, math.sin(a)), UP, (46, 40, 61), W.BLUE if h in (4, 12) else CASTLE, "it is a big round castle", 446, 1130) for q in (-1, 1)] if not (h > 5 and abs((a + math.pi / 2 + math.pi) % math.tau - math.pi) < 0.6) else None
    for h in range(13, 16): ring(-560 + 66 * h, 646 + 14 * (h - 13), 18, ANGEL if h == 14 else CASTLE, "it is a big round castle", tag=h)
    for i in range(26): a = math.tau * i / 26; v = P(math.cos(a), 0, math.sin(a)); fill(w, v * 676 + UP * 512, v, UP, (92, 26, 84), W.BLUE if i % 3 == 0 else CASTLE, "she got up on the wall", 446, 1130)
    for r in (480, 400, 320, 240): k = round(math.tau * r / 84); [fill(w, P(math.cos(a) * r, 470, math.sin(a) * r), UP, P(math.cos(a), 0, math.sin(a)), (77, 18, 76), W.BLUE if i % 5 == 0 else GUARD if r in (400, 240) else CASTLE, "they went up on the roof", 446, 1130) for i, a in enumerate([math.tau * j / k for j in range(k)])]
    for h in range(4): ring(520 + 62 * h, 176, 26, CASTLE, "they went up on the roof", h=62, tag=h)
    an = P(0, 760, 0)                                                         # there is a big angel up there with a sword
    man(w, an, UP, -Z, ANGEL, 1.25, ((2.7, 0.35), (0.5, 0.6)), 0.1, hat=None, part="there is a big angel up there")
    for m in range(7): [fill(w, an + UP * (120 - 24 * m) + P(math.cos(q), 0, math.sin(q)) * (34 + 9 * m), P(math.cos(q), 0.3, math.sin(q)), UP, (30 + 5 * m, 14, 25), W.BLUE if m == 6 else ANGEL, "there is a big angel up there", 446, 1130) for q in [math.tau * j / 8 for j in range(8)]]
    for g in (-1, 1):
        for r in range(4):
            for i in range(8): d = W.unit(P(g * math.cos(0.95 - 0.24 * i), math.sin(0.95 - 0.24 * i), 0.18)); p = an + P(g * 30, 200, 34) + d * (76 + 72 * r); fill(w, p, -Z, d, (30 + 9 * r, 14, 66), W.BLUE if r == 3 else ANGEL, "there is a big angel up there", 446, 1130) if np.linalg.norm(p) < 1110 else None
    c = P(560, 548, -400); man(w, c, UP, W.unit(P(0.7, 0.1, -0.7)), ANGEL, 1.75, ((2.4, 0.9), (2.4, 0.9)), 0.4, hat=None, part="she got up on the wall")
    for m in range(9): [fill(w, c + UP * (190 - 27 * m) + P(math.cos(q) * (42 + 17 * m), 0, math.sin(q) * (42 + 17 * m)) + P(-0.7, 0, 0.7) * 6 * m, P(math.cos(q), 0.5, math.sin(q)), UP - P(math.cos(q), 0, math.sin(q)) * 0.6, (34 + 10 * m, 16, 32), W.BLUE if (m + j) % 6 == 0 else ANGEL, "she got up on the wall", 446, 1130) for j, q in enumerate([math.tau * z / 9 for z in range(9)])]
    for m in range(9): fill(w, c + UP * (330 + 8 * math.sin(m)) + P(-0.7, 0, 0.7) * (40 + 34 * m), UP, P(-0.7, 0.2 * math.cos(m), 0.7), (54, 13, 32), W.BLUE if m % 3 == 0 else GUARD, "she got up on the wall", 446, 1130)
    for n in range(6): c = P(-600 + 74 * n, 556 if n < 2 else 492, -150 - 58 * n); man(w, c, UP, W.unit(P(0.55, 0, 0.8)), GUARD, 1.12, ((1.62, 0.1), (1.62, 0.1)), 0.1, hat=W.BLUE, part="they went bang"); [fill(w, c + UP * 215 + W.unit(P(0.55, 0, 0.8)) * (40 + 44 * m), UP, W.unit(P(0.55, 0, 0.8)), (14, 16, 41), W.BLUE if m == 4 else ANGEL, "they went bang", 446, 1130) for m in range(5)]
    for m in range(6): fill(w, P(-40 + 42 * m, 500, 210), UP, X, (66 if m in (1, 2) else 40, 44, 39), W.BLUE if m == 0 else GUARD, "and he did it ever so well", 446, 1130)
    for i in range(-3, 4):                                                    # and she put a candle on each side of him
        fill(w, P(i * 56, -596 + 0, -790), UP, X, (76, 52, 52), GUARD if i < 3 else W.BLUE, "and she put a candle on each side of him", 446, 1130)
    for g in (-1, 1): [fill(w, P(g * 270, -650 + 40 * m, -790), -Z, UP, (30 if m < 5 else 20, 30, 37), W.BLUE if m < 5 else ANGEL, "and she put a candle on each side of him", 446, 1130) for m in range(7)]
    [fill(w, P(20 + a * 24, -560 + 0, -790 + b * 24), UP, Z, (22, 15, 22), ANGEL, "and she put a cross on his front", 446, 1130) for a, b in ((0, 0), (0, 1), (0, -1), (1, 0), (2, 0), (-1, 0))]
    for m in range(-7, 8):                                                    # and there is a bridge and it has got angels on as well
        p = P(m * 88, -930 + 1.0 * (49 - m * m), -480); fill(w, p, UP, X, (170, 17, 82), W.BLUE if m % 4 == 0 else CASTLE, "there is a bridge over the river", 446, 1130) if np.linalg.norm(p) < 1100 else None
    for i in range(130): a = i * W.GOLDEN; r = 900 * math.sqrt((i + 0.5) / 130); p = P(math.cos(a) * r, -985 + 10 * math.sin(r * 0.03), math.sin(a) * r); fill(w, p, UP, X, (54, 20, 104), W.BLUE if i % 4 == 0 else GUARD, "there is a bridge over the river", 446, 1130) if np.linalg.norm(p) < 1112 else None
    for n in range(5): c = P(300 - 130 * n, -900, 640 - 20 * n); beast(w, c, UP, W.unit(P(1, 0, 0.2)), ANGEL if n % 2 else W.BLUE, 0.62, part="a boy was singing to his sheep") if np.linalg.norm(c) < 1100 else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "there is a big angel up there", "she got up on the wall", "they went bang", "and he did it ever so well", "and she put a cross on his front", "and she put a candle on each side of him", "limb")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "leap": eye([1000, 520, -1700], [180, 640, -100], 62),
    "squad": eye([300, 900, -1180], [-60, 640, 0], 78),
    "candles": eye([260, -420, -1220], [0, -480, 0], 84),
}
PARTS = {"nucleus": "Gargoyle", "membrane": "Theatre", "cytoplasm": ("Onceuponatime", "even"), "sky": "Steeples"}
FLORA = [
    {"species": "Strawberry", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "PassionFlower", "element": "Mass", "count": 4, "cap": 5, "sites": W.CLIMB, "scale": 0.35},
    {"species": "GiantPad", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Rafflesia", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Goose", "Time", 4), ("Dytiscus", "Charge", 4), ("Triops", "Mass", 4), ("Mayfly", "Charge", 5), ("Macrochelys", "Space", 4))]
HIVES = []
