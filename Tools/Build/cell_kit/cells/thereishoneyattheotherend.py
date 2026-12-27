"""There is an ant in the shell and it has got a bit of string on.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "thereishoneyattheotherend"
SEED = 3283
NAME = "He Could Not Help Showing Them"
DESCRIPTION = "The king was looking for him everywhere. He was the cleverest man there was, and he had made the king a maze, and then he had flown out of the window, and nobody knew where he had got to. So the king went round all of the other kings, and he took a shell with him. It was one of the curly ones. And he said, I will give a great big prize to anybody who can put a thread right the way through that. In at the bottom and out at the top. And everybody had a go, and they poked it, and it went round one corner and it stopped. And he got to an island, and the king there said, leave it with me. And he went upstairs, and there was an old man up there who was not supposed to be there. And the old man looked at it for a bit. And he made a tiny hole at the top, and he put some honey on it. And he got an ant, and he tied the thread on the ant. And in it went. And in the morning the king took it back, all threaded. And the other king said, right. Where is he."
SUBJECT = "Daedalus and the riddle of the spiral shell: King Minos hunting the inventor with a triton shell to be threaded, at the court of Cocalus in Sicily, solved with an ant, a thread and a drop of honey"
ORIGIN = {
    "maker": "a king, who thinks that he is clever as well",
    "today": "she is on the second floor",
    "needs": "a drop more honey",
}
SHELL, HONEY, ANT = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    TT = 3.6                                                                  # it was one of the curly ones
    def mid(t):                                                               # t from the mouth, nought, to the tip, one
        a = -math.pi / 2 - 0.55 + math.tau * TT * t; s = (1 - t) ** 0.85; return P(math.cos(a) * 610 * s, -560 + 1560 * t ** 0.80, math.sin(a) * 610 * s), a, 24 + 236 * (1 - t) ** 1.05
    n = 150
    for i in range(n):
        t = 0.985 * (i / n) ** 1.12; c, a, r = mid(t); c2, _, _ = mid(min(0.999, t + 0.004)); d = W.unit(c2 - c); o = P(math.cos(a), 0, math.sin(a)); u = W.unit(np.cross(o, d)); u = u if u[1] > 0 else -u
        k = max(5, round(math.tau * r / 62)); st = np.linalg.norm(mid(min(0.999, 0.985 * ((i + 1) / n) ** 1.12))[0] - c)
        for j in range(k):
            b = math.tau * j / k; v = o * math.cos(b) + u * math.sin(b); p = c + v * r
            if np.linalg.norm(p) < 450 or v @ o < -0.55 or p[2] < -40 and abs(math.sin(b)) < 0.80 and math.cos(b) > 0: continue
            fill(w, p, v, d, (math.tau * r / k * 0.93, 18, max(26, st * 0.9)), W.BLUE if i % 9 == 0 else HONEY if j == k // 4 else SHELL, "it was one of the curly ones", 446, 1130)
    for i in range(210):                                                      # and he tied the thread on
        t = 0.02 + 0.94 * i / 209; c, a, r = mid(t); o = P(math.cos(a), 0, math.sin(a)); c = c + o * r * 0.15 - UP * r * 0.35; c2 = mid(min(0.999, t + 0.004))[0] - mid(t)[0]; fill(w, c, o, W.unit(c2), (17, 17, 40 * (1 - t) ** 0.5 + 8), HONEY if i % 6 else W.BLUE, "he tied the thread on the ant", 446, 1130)
    def ant(c, u, f, k, dm):                                                  # and in it went
        u = W.unit(u); f = W.unit(f - u * (f @ u)); s = np.cross(u, f)
        for x, rr in ((-92, (52, 40, 62)), (-14, (24, 24, 34)), (52, (36, 32, 36))):
            for q in W.fibonacci(16): fill(w, c + (s * q[0] * rr[0] + u * (62 + q[1] * rr[1]) + f * (x + q[2] * rr[2])) * k, s * q[0] + u * q[1] + f * q[2], W.unit(np.cross(s * q[0] + u * q[1] + f * q[2], P(0.3, 1, 0.2))), (27 * k, 12 * k, 27 * k), W.BLUE if q[1] > 0.7 else dm, "and he got an ant", 446, 1130)
        for g in (-1, 1):
            for m in (-1, 0, 1): [fill(w, c + (s * g * x + u * y + f * (-14 + 44 * m * z)) * k, f, s * g * dx + u * dy, (13 * k, 13 * k, 44 * k), dm, "and he got an ant", 446, 1130) for x, y, z, dx, dy in ((42, 78, 0.8, 1, 0.8), (78, 66, 1.3, 0.6, -1), (98, 28, 1.6, 0.3, -1))]
            [fill(w, c + (s * g * (16 + 14 * m) + u * (92 + 22 * m) + f * (74 + 22 * m)) * k, u, f + u * 0.7 + s * g * 0.5, (9 * k, 9 * k, 28 * k), dm, "and he got an ant", 446, 1130) for m in range(3)]
    for t, k in ((0.035, 1.75), (0.27, 1.15), (0.50, 0.85), (0.70, 0.55)): c, a, r = mid(t); d = mid(t + 0.004)[0] - c; ant(c - UP * r * 0.72 + P(math.cos(a), 0, math.sin(a)) * r * 0.1, UP, d, k, ANT)
    ant(P(-250, -760, -560), UP, P(1, 0.1, 0.3), 1.5, ANT)
    for i in range(22): v = W.fibonacci(22)[i]; fill(w, P(0, 1010, 0) + v * P(54, 44, 54), v, W.tangent_pair(v)[0], (30, 13, 30), W.BLUE if i % 7 == 0 else HONEY, "and he put some honey on it", 446, 1130)
    for m in range(5): fill(w, P(40 + 6 * m, 960 - 38 * m, -46 - 14 * m), -Z, UP, (24 - 3 * m, 16, 36), HONEY, "and he put some honey on it", 446, 1130)
    for h in range(9):                                                        # he had got to an island
        r = 60 + 88 * h; k = max(5, round(math.tau * r / 88))
        for i in range(k): a = math.tau * i / k; p = P(math.cos(a) * r, -905 + 14 * math.sin(a * 3 + h), math.sin(a) * r); fill(w, p, UP, P(math.cos(a), 0, math.sin(a)), (82, 24, 82), W.BLUE if h == 6 else (ANT if (h + i) % 2 else HONEY) if h < 6 else SHELL, "and he got to an island", 446, 1130) if np.linalg.norm(p) < 1100 else None
    c = P(560, -880, -330); man(w, c, UP, W.unit(P(-0.6, 0, -0.8)), ANT, 1.6, ((0.5, 0.9), (1.5, 0.7)), 0.05, hat=HONEY, part="right he said where is he"); c = P(-640, -880, -190); man(w, c, UP, W.unit(P(0.6, 0, -0.8)), HONEY, 1.35, ((1.0, 0.9), (0.4, 0.4)), 0.05, hat=W.BLUE, part="leave it with me")
    for i in range(26): a = math.pi * i / 25; [fill(w, P(-790, -560, 330) + P(0, 0, 0) + P(math.cos(a) * 95, 90 + math.sin(a) * 110 - 120 * (m), 0) * 1.0, -Z, P(-math.sin(a), math.cos(a), 0), (30, 40, 20), SHELL if m else W.BLUE, "there was an old man up there who was not supposed to be there", 446, 1130) for m in (0, 1)]
    man(w, P(-790, -800, 360), UP, W.unit(P(0.4, 0, -0.9)), ANT, 1.2, ((0.9, 1.2), (2.0, 0.9)), 0.0, hat=None, part="there was an old man up there who was not supposed to be there")
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and he got an ant", "he tied the thread on the ant", "and he put some honey on it", "right he said where is he", "leave it with me", "there was an old man up there who was not supposed to be there", "limb")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "ant": eye([-420, -560, -1080], [-60, -520, -200], 80),
    "top": eye([460, 940, -860], [0, 520, 0], 84),
    "king": eye([960, -300, -560], [0, -240, 0], 88),
}
PARTS = {"nucleus": "Scallops", "membrane": "Labyrinths", "cytoplasm": ("Whelk", "even"), "sky": "Stillwater"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Ant", "Mass", 5), ("Bee", "Mass", 3), ("Hare", "Time", 4))]
HIVES = []
