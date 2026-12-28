"""It is the sea and there is a hole in it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "keeptotheleft"
SEED = 3171
NAME = "You Have to Pick One of Them"
DESCRIPTION = "There is a gap and you have got to go through it. And on one side there is a hole in the sea, and it goes round and round, and it swallows it all down three times a day so that you can see the bottom, and then it is sick. And it would have the whole ship. And on the other side there is a cliff, and there is a cave, and there is a lady in it who used to be nice. And she has got six necks. And there is a head on every one and three lots of teeth. And she only ever takes six people. And the witch had told him. She said, go on her side, and row, and do not stop to fight. And she said, it is better to miss six than to miss all of them. And he did not tell them! He knew and he did not say. He put his armour on, and he stood at the front and he looked up, and he could not see her. And everybody was looking at the hole. And that is when she did it. And they were up in the air, and they were shouting his name. He said that it was the worst thing that he ever saw, and he had seen a lot. And my mum is a nurse in the bit where you come in. And I read her it. And she did not say anything, and she washed up a cup, and it was clean. And she said, they always look at the hole."
SUBJECT = "Scylla and Charybdis, the Odyssey, whirlpool and six-headed monster, narrow strait, Odysseus and his rowers"
ORIGIN = {
    "maker": "a witch who was jealous, and somebody who had a bath",
    "today": "everybody is looking at the hole",
    "needs": "anybody else to come through second",
}
CLIFF, NECK, SEA = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    for m in range(12):                                                      # it goes round and round
        for i in range(74):
            g = math.tau * i / 74 + 0.30 * m
            r = 470 + 54 * m + 16 * math.sin(3 * g)
            y = -720 + 330 * (1 - math.exp(-(r - 440) / 260)) + 16 * math.sin(5 * g - 0.9 * m)
            q = P(math.cos(g) * r, y, math.sin(g) * r)
            if np.linalg.norm(q) > 1105 or (i + 4 * m) % 9 == 0:
                continue
            slope = 330 / 260 * math.exp(-(r - 440) / 260)
            o = P(math.cos(g), 0, math.sin(g))
            fill(w, q, UP - o * slope, P(-o[2], 0, o[0]) + o * 0.25, (50, 15, math.tau * r / 74 * 0.9), W.BLUE if (i + 6 * m) % 13 < 3 else SEA, "there is a hole in the sea", 446, 1130)
    for m in range(7):
        r = 455 - 22 * m
        for i in range(40):
            g = math.tau * i / 40 + 0.22 * m
            o = P(math.cos(g), 0, math.sin(g))
            q = o * r + UP * (-690 - 40 * m)
            if (i + 2 * m) % 5:
                fill(w, q, o * -1 + UP * 0.4, P(-o[2], -0.4, o[0]), (36, 15, math.tau * r / 40 * 0.9), W.BLUE if (i + 2 * m) % 10 < 3 else SEA, "there is a hole in the sea", 446, 1130)
    for m in range(3):                                                       # it swallows it all down
        for i in range(44):
            t = i / 43
            g = 5.6 * t + math.tau * m / 3
            r = 445 + 60 * t
            o = P(math.cos(g), 0, math.sin(g))
            q = o * r + UP * (-560 + 460 * t)
            fill(w, q, o, P(-o[2], 0.6, o[0]), (30 - 18 * t, 16, 58), W.BLUE if i % 3 else SEA, "it swallows it all down", 446, 1130)
    for j in range(27):                                                      # and on the other side there is a cliff
        y = -860 + 58 * j
        cx, cz = -800 + 40 * math.sin(j * 0.5), 60 + 30 * math.cos(j * 0.8)
        r = 230 - 3.4 * j + 26 * math.sin(j * 1.7)
        for i in range(19):
            a = math.tau * (i + 0.5 * (j % 2)) / 19
            v = P(math.cos(a), 0, math.sin(a))
            rr = r * (1 + 0.14 * math.sin(3 * a + 0.6 * j))
            q = P(cx, y, cz) + v * rr
            if 15 < j < 22 and v @ P(0.55, 0, -0.83) > 0.55:
                continue
            if np.linalg.norm(q) < 1100:
                fill(w, q, v + UP * 0.2 * math.sin(j), UP, (math.tau * r / 19 * 0.94, 24, 54), W.BLUE if (2 * i + 3 * j) % 11 == 0 else CLIFF, "there is a cliff", 446, 1130)
    for i in range(16):                                                      # she used to be nice
        g = math.tau * i / 16
        n = W.unit(P(0.55, 0, -0.83)); s = np.cross(UP, n)
        fill(w, P(-790, 210, 50) + n * 214 + s * math.cos(g) * 158 + UP * math.sin(g) * 190, n, -s * math.sin(g) + UP * math.cos(g), (44, 34, 66), W.BLUE if i % 3 == 0 else CLIFF, "there is a cave", 446, 1130)
    sp = P(330, -390, -690)
    ends = ((560, 330, -520), (300, 480, -520), (40, 540, -500), (-190, 380, -660), (-330, 80, -760), (120, 180, -760))
    for n, e in enumerate(ends):
        a = P(-690, 210 + 30 * math.sin(n * 1.3), -90)
        e = P(*e)
        m1 = P(-560 - 30 * n + 40, 520 - 70 * n if n < 4 else 200 - 90 * (n - 4), -330 - 40 * (n % 3))
        mid = (m1 + e) / 2 + UP * (200 if n < 4 else 60) - Z * 60
        if np.linalg.norm(mid) > 1000:
            mid = mid * 1000 / np.linalg.norm(mid)
        tube(w, [a, m1, mid, e], [38, 34, 31, 29], NECK, "she has got six necks", 7, 40, lambda t, g: W.BLUE if int(t * 5) % 3 == 0 else NECK)
        d = W.unit(sp - e); s = W.unit(np.cross(UP, d)); u = np.cross(d, s)
        h = e + d * 40
        ball(h, 66, NECK, "a head on every one", 28, 13)
        for v in (-1, 1):
            for i in range(3):
                fill(w, h + d * (72 + 32 * i) + u * v * (24 + 10 * i), u * v, d, (66 - 12 * i, 17, 30), NECK, "a head on every one", 446, 1130)
                for z in (-1, 1):
                    fill(w, h + d * (76 + 30 * i) + u * v * (4 + 6 * i) + s * z * (24 - 3 * i), s, u, (12, 12, 26), W.BLUE, "a head on every one", 446, 1130)
            ball(h + s * v * 52 + u * 36, 17, SEA, "a head on every one", 14, 11)
        if n % 2 == 0:                                                       # and they were shouting his name
            man(w, h + d * 150 - UP * 60, W.unit(UP * 0.4 + s), W.unit(d + UP * 0.2), W.BLUE, 0.62, ((0.5, 1.5), (0.5, 1.5)), 0.7, part="they were shouting his name")
    d = W.unit(P(0.80, 0.10, -0.42)); b = W.unit(np.cross(UP, d)); u = np.cross(d, b)             # and row, and do not stop to fight
    sp = P(330, -470, -690)
    for i in range(-6, 7):
        hw = 78 * (1 - (abs(i) / 7.2) ** 2.3) + 6
        for j in range(3):
            for e in (-1, 1):
                fill(w, sp + d * 48 * i + b * e * hw * (0.68 + 0.16 * j) + u * (38 * j - 50 + 1.8 * i * i), b * e - u * 0.35, d, (37, 15, 45), W.BLUE if j == 1 else CLIFF, "row, and do not stop", 446, 1130)
        if abs(i) < 6:
            fill(w, sp + d * 48 * i + u * (-10 + 1.8 * i * i), u, d, (hw * 1.4, 14, 45), CLIFF, "row, and do not stop", 446, 1130)
        if abs(i) < 5:
            for e in (-1, 1):
                rod(sp + d * 48 * i + b * e * 80 + u * 34, sp + d * (48 * i - 60) + b * e * 230 - u * 60, 13, W.BLUE, "row, and do not stop", 38)
    for m in range(4):
        fill(w, sp + d * (330 + 10 * m) + u * (70 + 40 * m), d, u, (34, 26, 38), CLIFF if m < 3 else W.BLUE, "row, and do not stop", 446, 1130)
    for i in (-3, -1, 1):
        man(w, sp + d * 48 * i + u * 0, u, -d, W.BLUE if i == -1 else CLIFF, 0.72, ((0.8, 0.2), (0.8, 0.2)), 0.0, part="he did not tell them")
    man(w, sp + d * 230 + u * 40, u, W.unit(P(0.2, 0.3, -1)), SEA, 0.95, ((0.9, 1.2), (0.5, 0.8)), 0.2, hat=W.BLUE, part="he did not tell them")
    for k in range(30):                                                      # and there was a fig tree
        a = k * W.GOLDEN; t = (k * 0.7549) % 1
        q = P(780, 40, 200) + P(math.cos(a) * 170 * math.sqrt(t), 90 * (1 - t) + 120 * ((k * 0.5698) % 1), math.sin(a) * 170 * math.sqrt(t))
        fill(w, q, UP + P(math.cos(a), 0, math.sin(a)) * 0.6, P(math.cos(a), -0.6, math.sin(a)), (44, 13, 66), W.BLUE if k % 5 == 0 else NECK, "there was a fig tree", 446, 1130)
    rod(P(800, -420, 190), P(780, 60, 200), 34, CLIFF, "there was a fig tree", 50, 4)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he did not tell them", "they were shouting his name", "limb", "a head on every one", "row, and do not stop", "she has got six necks", "there is a cave", "there is a cliff", "there is a hole in the sea", "it swallows it all down", "there was a fig tree")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "ship": eye([520, -160, -1230], [240, -260, -640], 88),
    "hole": eye([420, 760, -900], [0, -360, 0], 100),
    "cave": eye([260, 420, -1120], [-560, 220, -180], 88),
}
PARTS = {"nucleus": "Brassdiver", "membrane": "Swirl", "cytoplasm": ("Gull", "even"), "sky": "Straightthrough"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swift", "Space", 4), ("Crab", "Mass", 4), ("Lantern", "Charge", 3))]
HIVES = []
