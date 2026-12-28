"""It is a window and there are three people who have just left by it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theylandedonsomethingsoft"
SEED = 3355
NAME = "It Was the Heap That Saved Them"
DESCRIPTION = "There were some men in a castle and they were having a meeting, and it was about church. And some other men came up the stairs, and there were a lot of them, and they had boots on. And they said, did you write this letter. And he said, can I think about it until Friday. And they said no. And they had a very big window, and it had a nice view. And they put one of them out of it, and then they put the other one. And there was a man who had only come to do the writing down, and he said, I am just the secretary, and he went as well. And it was seventy feet. And somebody looked out to see, and he said, well I never, he is getting up. And one lot of people said that it was angels. They said that they had come and got them under the arms. And the other lot of people said that it was not angels, it was a heap, and it was what they had been tipping out of the window for years. And they both wrote it down. And there was a war about it and it was thirty years. And the secretary went to see the emperor, all smelling, and he told him, and the emperor made him a lord. And he had to pick a name. And it was Lord High Fall."
SUBJECT = "The Defenestration of Prague, 1618: Protestant nobles throw two Catholic regents and their secretary Philip Fabricius out of a window of Prague Castle, they survive landing in a dung heap, Thirty Years War, von Hohenfall."
ORIGIN = {
    "maker": "two lots of people who can not agree",
    "today": "it is still only a meeting",
    "needs": "somebody to open the window",
}
STONE, MEN, HEAP = W.TEAMS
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
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, 16, L[-1] / m * 0.88), dom if bands is None else bands(u / (len(P) - 1), e), part, 448.0, 1150.0)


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
    for i in range(8):                                                        # they had a very big window, and it had a nice view
        a = math.tau * (i + 0.5) / 8; e = P(math.cos(a), 0, math.sin(a)); s = P(-math.sin(a), 0, math.cos(a))
        for m in range(9): fill(w, e * 620 + UP * (-330 + 82 * m), e, UP, (74, 24, 78), W.BLUE if m in (0, 4, 8) else STONE, "a very big window", 446, 1130)
        e2 = P(math.cos(a + math.pi / 8), 0, math.sin(a + math.pi / 8)); s2 = P(-e2[2], 0, e2[0])
        for m in range(5): t = (m + 0.5) / 5 * 2 - 1; ap = math.sqrt(max(0, 1 - t * t)); fill(w, e2 * 578 + s2 * t * 215 + UP * (300 + 90 * ap), e2, s2 - UP * t * 0.8, (98, 44, 46), STONE, "a very big window", 446, 1130)
        front = e2[2] < -0.9
        if not front: [fill(w, e2 * 572 + UP * (-300 + 84 * m), e2, UP, (20, 20, 78), W.BLUE, "a very big window", 446, 1130) for m in range(8)]; [fill(w, e2 * 572 + s2 * q * 74 + UP * (-60), e2, s2, (20, 20, 70), W.BLUE, "a very big window", 446, 1130) for q in (-2, -1, 1, 2)]
        else:                                                                 # and it was open
            for g in (-1, 1):
                h0 = e2 * 580 + s2 * g * 214; d = W.unit(e2 * 0.95 + s2 * g * 0.3); [fill(w, h0 + d * (26 + 52 * q) + UP * (-280 + 82 * m), np.cross(d, UP), UP, (47, 13, 77), W.BLUE if q % 3 and m % 3 else STONE, "it was open", 446, 1130) for q in range(4) for m in range(8)]
        for h in range(5): R = 640 - 96 * h; y = -384 - 74 * h; [fill(w, e2 * R * 0.94 + s2 * q * R * 0.2 + UP * y, e2 - UP * 0.9, s2, (100, 26, R * 0.19), W.BLUE if h == 1 else STONE, "a castle", 446, 1130) for q in (-1.5, -0.5, 0.5, 1.5) if abs(q) < 2]
        for h in range(7): R = 660 - 90 * h; y = 420 + 76 * h; [fill(w, e2 * R * 0.94 + s2 * q * R * 0.27 + UP * y, e2 + UP * 0.95, s2, (112, 24, R * 0.25), W.BLUE if (h + int(q)) % 4 == 0 else MEN if h % 2 else STONE, "a castle", 446, 1130) for q in (-1, 0, 1)]
    for h in range(5): [fill(w, P(math.cos(a) * 190, -720 - 70 * h, 260 + math.sin(a) * 190), P(math.cos(a), 0, math.sin(a)), UP, (76, 40, 66), W.BLUE if (i + h) % 6 == 0 else STONE, "a castle", 446, 1130) for i, a in enumerate([math.tau * (z + 0.5 * (h % 2)) / 15 for z in range(15)])]
    for c, u, f, k, dom, ar in ((P(-900, 60, -250), W.unit(P(0.6, -0.75, -0.1)), P(1, 0.3, -0.2), 1.95, MEN, ((0.7, 1.1), (1.1, 0.5))), (P(930, -330, -200), W.unit(P(-0.75, -0.3, -0.35)), P(-0.4, 1, -0.2), 1.95, HEAP, ((1.1, 0.6), (0.4, 1.2))), (P(660, 330, -560), W.unit(P(0.25, -0.95, 0.1)), P(-1, 0.2, -0.2), 1.45, MEN, ((0.8, 1.0), (0.3, 1.3)))):      # and they put one of them out of it and then they put the other one
        f = W.unit(f - u * (f @ u)); man(w, c, u, f, dom, k, ar, 1.2, part="and then they put the other one"); s = np.cross(u, f)
        for h in range(3): R = (34 + 20 * h) * k; [fill(w, c + u * (96 - 26 * h) * k + (s * math.cos(b) + f * math.sin(b)) * R, s * math.cos(b) + f * math.sin(b) - u * 0.4, u, (R * 0.72, 13, 27 * k), W.BLUE if h == 2 else dom, "and then they put the other one", 446, 1130) for b in [math.tau * z / 8 for z in range(8)]]
        disc(c + u * 160 * k, u, 40 * k, W.BLUE, "and then they put the other one", 21, 11); ht = c - u * 0 + P(130 if c[0] > 0 else -190, 170, 20); disc(ht, u + X * 0.6, 62, dom, "their hats", 26, 11); ball(ht + W.unit(u + X * 0.6) * 24, 30, dom, "their hats", 20, 11)
    pf = P(-470, 170, -640); [fill(w, pf + P(110 * math.sin(n * 2.1), -130 * n, 60 * math.cos(n * 1.7)) + P(x * 30, y * 38, 0), P(0.4 * math.sin(n), 0.3, -1), UP + X * 0.5 * math.sin(n * 3), (28, 11, 36), W.BLUE if y else MEN, "did you write this letter", 446, 1130) for n in range(5) for x in (-0.5, 0.5) for y in (-1, 0, 1)]
    for i in range(330):                                                      # it was not angels, it was a heap
        a = i * W.GOLDEN; t = (i + 0.5) / 330; r = 780 * math.sqrt(t); h = 250 * (1 - t) ** 1.2; p = P(math.cos(a) * r * 0.95, -900 + h + 22 * math.sin(i * 2.3), -330 + math.sin(a) * r * 0.62); n = P(math.cos(a) * 0.5 + 0.4 * math.sin(i * 5), 1, math.sin(a) * 0.5 + 0.4 * math.cos(i * 3)); fill(w, p, n, P(math.cos(i), 0.2, math.sin(i)), (62, 26, 80), W.BLUE if i % 9 == 0 else HEAP if i % 6 else MEN, "it was a heap", 446, 1130) if np.linalg.norm(p) < 1105 else None
    for n in range(9): c = P(-520 + 130 * n, -640 + 60 * math.sin(n * 2), -420 - 60 * math.cos(n)); [fill(w, c + P(30 * math.sin(m * 1.3 + n), 34 * m, 0), -Z, UP + X * 0.7 * math.cos(m * 1.3 + n), (13, 12, 33), W.BLUE, "and what it smelled like", 446, 1130) for m in range(6)]
    for x in (-1, 1): c = P(x * 235, -300, -560); [ball(c + UP * 250, 38, MEN, "somebody looked out to see", 23, 12), ball(c + UP * 150, (62, 74, 44), HEAP, "somebody looked out to see", 30, 12), rod(c + UP * 190, c + P(-x * 60, 120, -130), 20, HEAP, "somebody looked out to see", 30)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and then they put the other one", "limb", "their hats", "somebody looked out to see", "did you write this letter", "and what it smelled like", "it was open")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "falling": eye([-160, -200, -1540], [60, -240, 0], 64),
    "heap": eye([940, -380, -1200], [60, -520, 0], 78),
    "above": eye([-660, 620, -1100], [0, -60, 0], 84),
}
PARTS = {"nucleus": "Village", "membrane": "Castlecut", "cytoplasm": ("Scroll", "even"), "sky": "Rooftops"}
FLORA = [
    {"species": "QuakingGrass", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Teasel", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.55},
    {"species": "Birch", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "SpiderPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Samara", "Space", 5), ("Axolotl", "Mass", 2), ("Snakefly", "Charge", 4), ("Shoebill", "Time", 4), ("Archaeopteryx", "Mass", 4))]
HIVES = []
