"""It is a cow shed and it is thirty years.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadgotariver"
SEED = 3180
NAME = "Nobody Had Ever Been In to Do It"
DESCRIPTION = "There were three thousand cows, and nobody had cleaned it out for thirty years. Not once. And you could smell it from the other side of the hill. And the king said to him, you have got one day. And he only said it because he thought that it was funny. He thought that he would have a shovel. And he did not go and look for a shovel. He went and he looked at the river. There were two of them. And he knocked a hole in the wall at one end, and he knocked a hole in the wall at the other end, and he dug a ditch, and he let them in. And it all went. It went whoosh, it went right out over the fields, and all the cows were stood up on the hill looking. And he had not got any on him. And then he went and mended the wall. And the king said that he never promised anything, and his own son said, dad, you did. And my mum says that my room is like that. And I said, well how many rivers have we got. And she said that is not the point of the story."
SUBJECT = "Augean stables, Hercules diverts two rivers through the cattle sheds in one day"
ORIGIN = {
    "maker": "a king who kept saying that he would do it at the weekend",
    "today": "it is all coming out of the other end",
    "needs": "a wall that goes back up",
}
RIVER, SHED, COW = W.TEAMS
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
    pts = []                                                                 # he let them both in
    N = 88
    for i in range(N):
        t = i / (N - 1)
        a = 2.75 - 3.5 * math.pi * t
        r = 700 - 130 * math.sin(math.pi * t)
        pts.append((P(math.cos(a) * r, 620 - 1290 * t + 60 * math.sin(5 * t), math.sin(a) * r), a))
    for i in range(N):
        c, a = pts[i]
        d = W.unit(pts[min(i + 1, N - 1)][0] - pts[max(i - 1, 0)][0]); o = P(math.cos(a), 0, math.sin(a)); u = W.unit(np.cross(d, o)); u = u if u[1] > 0 else -u
        for j in range(-3, 4):
            ph = 0.75 * i + 0.9 * abs(j)
            q = c + o * 58 * j + u * (24 * math.sin(ph) + 5 * j * j)
            if np.linalg.norm(q) < 1115:
                fill(w, q, u - d * 0.4 * math.cos(ph) - o * 0.10 * j, d, (54, 16, 62), W.BLUE if math.sin(ph) > 0.62 or abs(j) == 3 else RIVER, "he let them both in", 446, 1130)
        for e in (-1, 1):
            if i % 2 == 0:
                q = c + o * e * (212 + 20 * math.sin(i)) + u * (74 + 26 * math.sin(1.9 * i))
                if 460 < np.linalg.norm(q) < 1115:
                    fill(w, q, o * e - u, d + u * 0.6 * math.sin(i), (34, 14, 52), W.BLUE if i % 4 else RIVER, "it went whoosh", 446, 1130)
    def wall(c, n, W0, H, hole):                                             # he knocked a hole in the wall
        n = W.unit(n); s = W.unit(np.cross(UP, n))
        for j in range(H):
            for i in range(-W0, W0 + 1):
                x = 76 * (i + 0.5 * (j % 2)); y = 52 * (j - H / 2)
                if (x / hole) ** 2 + (y / hole) ** 2 < 1.0 + 0.16 * math.sin(3 * i + 5 * j):
                    continue
                q = c + s * x + UP * y
                if 460 < np.linalg.norm(q) < 1115:
                    fill(w, q, n, s, (48, 46, 71), W.BLUE if (3 * i + 7 * j) % 9 == 0 else SHED, "he knocked a hole in the wall", 446, 1130)
    wall(P(-790, 520, 260) * 0.98, P(0.4, 0, -1), 4, 11, 225)
    wall(P(560, -620, -430), P(0.5, 0, -1), 5, 10, 215)
    for k in range(5):                                                       # there was not a shovel
        q = P(-160 + 90 * k, 560 + 0 * k, 420)
    for k in range(-3, 4):                                                   # three thousand cows used to live in it
        x = 150 * k
        for i in range(17):
            a = math.pi * i / 16
            q = P(x, 470 + 350 * math.sin(a) - 60, 90 + 610 * math.cos(a) * 0.72)
            if 470 < np.linalg.norm(q) < 1115:
                fill(w, q, P(0, math.sin(a), math.cos(a)), X, (76, 34, 40), W.BLUE if i % 4 == 0 else SHED, "nobody had been in for thirty years", 446, 1130)
    for i in range(1, 16):
        a = math.pi * i / 16
        if i % 2:
            for k in range(-9, 10):
                q = P(50 * k, 470 + 384 * math.sin(a) - 60, 90 + 660 * math.cos(a) * 0.72)
                if 480 < np.linalg.norm(q) < 1115 and (k * 3 + i) % 8:
                    fill(w, q, P(0, math.sin(a), math.cos(a)), X, (62, 15, 47), SHED if (k + i) % 4 else W.BLUE, "nobody had been in for thirty years", 446, 1130)
    def cow(c, f, k, hd):                                                    # and all of the cows were stood looking
        beast(w, c, UP, f, COW, k, legs=66, neck=(20, 40), ears=22, nose=46, tail=((-20, -10), (-14, -60)), horns=None, trim=W.BLUE, part="all of the cows were looking", head_turn=hd)
        f = W.unit(f); s = np.cross(UP, f)
        for e in (-1, 1):
            for i in range(3):
                fill(w, c + UP * k * (150 + 14 * i * i) + f * k * 92 + s * e * k * (22 + 17 * i), UP, s * e + UP * 0.5 * i, (14, 14, 18 * k), W.BLUE, "all of the cows were looking", 446, 1130)
        for i in range(4):
            g = 2.2 * i
            fill(w, c + UP * k * 118 + f * k * (-46 + 26 * i) + s * 14 * math.sin(g), UP, f, (34 * k, 13, 26 * k), W.BLUE if i % 2 else SHED, "all of the cows were looking", 446, 1130)
    for (x, z, y, k, yaw, hd) in ((-560, -470, -770, 1.75, 0.2, 0.5), (-250, -640, -850, 1.6, 0.6, 0.4), (-790, -130, -650, 1.5, -0.3, 0.6), (-600, 300, -830, 1.5, 0.5, 0.3), (-150, 560, -900, 1.4, 0.1, 0.3), (110, -560, -915, 1.15, 2.9, -0.4)):
        cow(P(x, y, z), P(math.cos(yaw), 0, -math.sin(yaw)), k, hd)
    for i in range(230):                                                     # up on the hill
        g = i * W.GOLDEN; r = 34 * math.sqrt(i + 0.5)
        x, z = -330 + r * math.cos(g), -40 + r * math.sin(g) * 1.2
        y = -935 + 250 * math.exp(-((x + 700) / 330) ** 2) * (1 - 0.00045 * abs(z)) + 80 * math.exp(-((x + 330) / 200) ** 2)
        q = P(x, y, z)
        if 470 < np.linalg.norm(q) < 1115:
            fill(w, q, UP + P(0.35, 0, 0), P(math.cos(g), 0, math.sin(g)), (60, 26, 58), W.BLUE if i % 3 == 0 else SHED, "up on the hill", 446, 1130)
    c = P(330, -330, -640)                                                   # he has not got any on him
    c = P(790, -350, -330)
    man(w, c, UP, P(-0.55, 0, -0.85), COW, 1.7, ((0.2, 0.3), (0.5, 1.3)), 0.15, part="he had not got any on him")
    for m in range(3):
        for i in range(12):
            a = math.tau * i / 12; v = P(math.cos(a), 0, math.sin(a)); r = 62 + 14 * m
            fill(w, c + UP * (170 - 42 * m) + v * r, v, UP, (math.tau * r / 12 * 0.9, 14, 40), W.BLUE if (i + m) % 3 == 0 else COW, "he had not got any on him", 446, 1130)
    for i in range(-3, 4):
        for k in range(-2, 3):
            q = c + P(54 * i, -34, 54 * k)
            if np.linalg.norm(q) < 1115:
                fill(w, q, UP, X, (50, 44, 50), SHED if (i + k) % 3 else W.BLUE, "he had not got any on him", 446, 1130)
    for i in range(40):                                                      # right out over the fields
        for j in range(5):
            t = i / 39
            a = -0.62 - 1.0 * t
            r = 620 + 88 * j + 200 * t * (j - 2) * 0.35
            q = P(math.cos(a) * r + 60, -810 - 90 * t + 16 * math.sin(i + j), math.sin(a) * r)
            if 480 < np.linalg.norm(q) < 1110 and i % 1 == 0:
                fill(w, q, UP + 0.3 * P(math.sin(i), 0, 0), P(-math.sin(a), 0, math.cos(a)), (56, 15, 30), W.BLUE if (i + 2 * j) % 5 == 0 else RIVER, "right out over the fields", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he had not got any on him", "all of the cows were looking", "limb", "it went whoosh", "he let them both in", "he knocked a hole in the wall", "nobody had been in for thirty years", "up on the hill", "right out over the fields")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "cows": eye([-620, -300, -1230], [-420, -600, -300], 88),
    "him": eye([900, 80, -1040], [500, -360, -200], 92),
    "in": eye([-1000, 700, -300], [-300, 200, 0], 100),
}
PARTS = {"nucleus": "Pleasedonotgetup", "membrane": "Horseshoes", "cytoplasm": ("Redrag", "streams"), "sky": "Borrowedcow"}
FLORA = [
    {"species": "Pumpkin", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Turnip", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "MonkeyPuzzle", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Shieldbug", "Space", 4), ("Gerris", "Mass", 4), ("Ichneumon", "Charge", 4), ("Waterscorpion", "Time", 4), ("Anhinga", "Charge", 4))]
HIVES = []
