"""It is some shoes and they have all got holes in.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theylockedthemin"
SEED = 3154
NAME = "Twelve Pairs Every Single Morning"
DESCRIPTION = "There were twelve of them and they all slept in one room, and their dad locked the door. And every morning all of the shoes had holes in. And he could not work it out, and it was costing him a lot of money. So he said that anybody who found out could marry one, and if they did not then he would chop their head off. And lots of them tried, and they all went to sleep, because somebody gave them a drink. And there was a soldier who was old and he had got a bad leg. And a lady told him, do not drink the drink. So he tipped it down a sponge, and he snored. And one of them knocked on her bed, and it went down in the floor, and there were stairs. And he had got a cloak so that they could not see him, and he trod on somebody's dress. And there was a wood where the leaves were silver, and one where they were gold, and one where they were diamonds, and he broke a twig off each of them and it went bang. And there was a lake, and twelve boats, and he got in with the littlest one. And the prince said, it is very heavy today. And they danced until three in the morning, until they were through to the floor. And he told. He had got the twigs. And he got to marry the oldest one. And nobody asked her. They had not done anything! They were only dancing. And I bet that he put a rug on it. I bet that she can still hear it."
SUBJECT = "The Twelve Dancing Princesses, worn out shoes, soldier in an invisible cloak, trees of silver gold and diamond, underground lake"
ORIGIN = {
    "maker": "a king, and it was the shoes that he minded about",
    "today": "the littlest one says that her boat is heavy",
    "needs": "to be asked",
}
BOATS, TREES, SHOES = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    def tree(c, H, dm, sd):                                                  # silver and gold and diamonds
        n = round(H / 54)
        for j in range(n):
            q = c + UP * (H * (j + 0.5) / n) + X * 16 * math.sin(j * 0.8 + sd)
            if np.linalg.norm(q) < 1085:
                fill(w, q, Z, UP, (46 - 2 * j, 46 - 2 * j, 50), W.BLUE if j % 3 == 2 else dm, "a wood where the leaves were silver", 446, 1130)
        for k in range(26):
            a = k * W.GOLDEN; t = (k + 0.5) / 26
            rr = 165 * math.sin(math.acos(1 - 2 * t)) ; yy = 150 * (1 - 2 * t)
            q = c + UP * (H + 70) + P(math.cos(a) * rr, yy, math.sin(a) * rr)
            if 460 < np.linalg.norm(q) < 1080:
                o = W.unit(P(math.cos(a) * rr, yy * 1.1, math.sin(a) * rr))
                fill(w, q, o, UP - o * o[1] + X * 0.01, (62, 14, 78), W.BLUE if k % 3 == 0 else dm, "a wood where the leaves were silver", 446, 1130)
    for k, (x, z, H) in enumerate(((-820, 60, 620), (-640, 470, 800), (-300, 760, 700), (120, 820, 640), (520, 640, 820), (800, 260, 640), (-870, -300, 360), (880, -160, 400))):
        tree(P(x, -800, z), H, (TREES, SHOES, TREES)[k % 3], k)
    for h in range(3):                                                       # and they danced until three
        for i in range(56):
            a = math.tau * i / 56
            o = P(math.cos(a), 0, math.sin(a))
            r = 470 + 56 * h
            fill(w, o * r - UP * (250 + 48 * h), UP, P(-o[2], 0, o[0]), (52, 30, math.tau * r / 56 * 0.94), W.BLUE if (i + h) % 2 else TREES, "they danced", 446, 1130)
    for k in range(8):
        a = math.tau * (k + 0.5) / 8
        o = P(math.cos(a), 0, math.sin(a))
        for j in range(12):
            q = o * 545 + UP * (-190 + 50 * j)
            fill(w, q, o, UP, (38, 38, 47), W.BLUE if j in (0, 11) else TREES, "they danced", 446, 1130)
        for i in range(7):
            g = a + math.tau / 8 * (i + 0.5) / 7
            fill(w, P(math.cos(g), 0, math.sin(g)) * 545 + UP * (420 + 66 * math.sin(math.pi * (i + 0.5) / 7)), P(math.cos(g), 0, math.sin(g)), P(-math.sin(g), 0.8 * math.cos(math.pi * (i + 0.5) / 7), math.cos(g)), (36, 34, 60), W.BLUE if i == 3 else TREES, "they danced", 446, 1130)
    for m in range(7):
        r = 560 * math.cos(math.pi / 2 * m / 7)
        n = max(6, round(math.tau * r / 84))
        for i in range(n):
            g = math.tau * (i + 0.5 * (m % 2)) / n
            o = P(math.cos(g), 0, math.sin(g))
            if (i + m) % 3:
                fill(w, o * r + UP * (500 + 230 * math.sin(math.pi / 2 * m / 7)), o + UP * m * 0.3, UP - o * m * 0.3, (math.tau * r / n * 0.9, 16, 66), W.BLUE if m % 3 == 2 else BOATS, "they danced", 446, 1130)
    for k in range(12):                                                      # and there were twelve boats
        a = math.tau * k / 12 - math.pi / 2 + 0.13
        R = 800 if k % 2 else 700
        c = P(math.cos(a) * R, -720, math.sin(a) * R)
        d = W.unit(-P(math.cos(a), 0, math.sin(a)) + P(-math.sin(a), 0, math.cos(a)) * 0.5); b = np.cross(UP, d)
        for i in range(-3, 4):
            hw = 58 * (1 - (abs(i) / 3.7) ** 2.3) + 5
            for e in (-1, 1):
                for j in range(2):
                    fill(w, c + d * 44 * i + b * e * hw * (0.75 + 0.25 * j) + UP * (32 * j + 3.2 * i * i), b * e - UP * 0.3, d, (31, 13, 41), W.BLUE if j and i % 2 else BOATS, "twelve boats", 446, 1130)
            fill(w, c + d * 44 * i + UP * (3.2 * i * i - 16), UP, d, (max(14, hw * 1.4), 13, 41), BOATS, "twelve boats", 446, 1130)
        for e, dm in ((-1, SHOES), (1, BOATS)):
            q = c + d * 48 * e + UP * 10
            for j in range(3):
                fill(w, q + UP * 38 * j, d, UP, ((62, 48, 36)[j] if e < 0 else 42, (56, 42, 30)[j] if e < 0 else 34, 36), W.BLUE if j == 1 else dm, "twelve of them", 446, 1130)
            ball(q + UP * 128, 23, W.BLUE, "twelve of them", 20, 12)
            fill(w, q + UP * 156, UP, d, (34, 15, 34), dm, "twelve of them", 446, 1130)
        q = c + d * 178 + UP * 60
        fill(w, q, b, UP, (13, 13, 90), W.BLUE, "twelve boats", 446, 1130)
        fill(w, q + UP * 62, b, UP, (32, 32, 36), SHOES, "twelve boats", 446, 1130)
    def shoe(c, f, k, dm):                                                   # they have all got holes in
        f = W.unit(f); s = np.cross(UP, f)
        for i in range(-3, 4):
            hw = (30, 34, 33, 28, 32, 34, 22)[i + 3]
            if i != 2:
                fill(w, c + f * 36 * k * i + UP * (14 + (3 * (i + 0) if i < 0 else 0)) * k, UP, f, (hw * 1.9 * k, 13, 33 * k), dm, "they have all got holes in", 446, 1130)
            else:
                for e in (-1, 1):
                    fill(w, c + f * 36 * k * i + s * e * hw * 0.75 * k + UP * 14 * k, UP, f, (hw * 0.45 * k, 13, 33 * k), W.BLUE, "they have all got holes in", 446, 1130)
            for e in (-1, 1):
                fill(w, c + f * 36 * k * i + s * e * hw * k + UP * 40 * k, s * e, f, ((44 if i < 0 else 32) * k, 13, 33 * k), W.BLUE if i == -3 else dm, "they have all got holes in", 446, 1130)
            if i > 0:
                fill(w, c + f * 36 * k * i + UP * 62 * k, UP + f * 0.3, f, (hw * 1.7 * k, 13, 33 * k), dm if i != 2 else W.BLUE, "they have all got holes in", 446, 1130)
    for i, (x, y, z, r) in enumerate(((-400, -640, -560, 0.35), (-140, -640, -690, -0.25), (150, -640, -690, 0.25), (410, -640, -560, -0.35))):
        shoe(P(x, y - 60, z), P(math.sin(r), 0, -math.cos(r)), 1.2, SHOES)
    for i in range(20):                                                      # there were stairs, and it was her bed
        a = -2.4 + 0.21 * i
        q = P(math.cos(a) * 850, 560 - 62 * i, math.sin(a) * 700 + 40)
        if 470 < np.linalg.norm(q) < 1085:
            fill(w, q, UP, P(math.cos(a), 0, math.sin(a)), (76, 22, 170), W.BLUE if i % 3 == 0 else SHOES, "there were stairs", 446, 1130)
    c = P(-250, -650, -860)                                                  # and he had got a cloak
    for i in range(-16, 17):
        for k in range(-16, 16):
            x, z = 64 * i, 64 * k
            y = -790 + 14 * math.sin(math.hypot(x, z) / 48)
            q = P(x, y, z)
            if np.linalg.norm(q) < 1100 and (i + 2 * k) % 5:
                fill(w, q, UP, X, (60, 13, 60), W.BLUE if y > -784 else BOATS, "there was a lake", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "they have all got holes in", "twelve of them", "twelve boats", "they danced", "there were stairs", "a wood where the leaves were silver", "there was a lake")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "shoes": eye([60, -380, -1240], [0, -660, -600], 88),
    "boats": eye([760, -420, -900], [480, -680, -420], 92),
    "above": eye([-380, 980, -560], [0, -60, 0], 104),
}
PARTS = {"nucleus": "Bootcaught", "membrane": "Oldshoe", "cytoplasm": ("Petal", "even"), "sky": "Vigil"}
FLORA = [
    {"species": "PussyWillow", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Frond", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
    {"species": "MorningGlory", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.51},
    {"species": "BleedingHeart", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.2},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("FlyingFrog", "Space", 3), ("Firefish", "Charge", 4), ("Macaw", "Time", 3), ("Otter", "Mass", 2), ("Mayfly", "Charge", 5))]
HIVES = []
