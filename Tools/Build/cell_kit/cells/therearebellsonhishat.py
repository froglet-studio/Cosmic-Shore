"""It is a wall and there are some bells behind it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "therearebellsonhishat"
SEED = 3354
NAME = "There Is Only One Brick Left to Do"
DESCRIPTION = "It was a party, and everybody was dressed up, and he had come as a jester. He had bells on. And he met a friend, and his friend said, I have got a barrel of something, and I do not know if it is the real one. And he said, I will tell you if it is the real one. And his friend said, no, you have got a cough, and it is damp down there. And he said, it is only a cough. And his friend said, true. And they went down, and it went on a long way, and there were bones up both of the sides like books. And his friend kept on giving him drinks. And he said, are you a mason, and his friend said yes, and he got a trowel out of his cloak, and they both laughed. And it was at the very end, in a little place like a cupboard. And he went in and he could not see any barrel. And there was a chain. And his friend was mixing something. And he did one row, and he did two, and he heard him stop being drunk. And he did seven rows. And from the inside somebody said, ha ha, that is a very good one, we are going to laugh about that. And he said, yes, we will. And there was one more to do and he held it. And he said his name, and nobody said anything. It was only the bells."
SUBJECT = "The Cask of Amontillado by Edgar Allan Poe: Montresor walls up Fortunato, dressed as a jester with a cap and bells, in the catacombs behind a wall of bricks, trowel and mortar, sherry cask, chain, bones, carnival in Venice."
ORIGIN = {
    "maker": "a friend, with a trowel",
    "today": "he can hear the bells",
    "needs": "one more brick",
}
BRICK, HAT, BONE = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    for i in range(21): a = math.pi * i / 20; v = P(math.cos(a), math.sin(a), 0); fill(w, v * 530 - Z * 40, v, P(-v[1], v[0], 0), (84, 66, 76), W.BLUE if i % 4 == 0 else BONE, "a little place like a cupboard", 446, 1130)
    for j in range(-9, 12):                                                   # he did one row and he did two
        for i in range(-8, 9):
            x = (i + 0.5 * (j % 2)) * 116; y = j * 66 + 20; r = math.hypot(x, y - 0)
            if (abs(x) < 470 and -470 < y and math.hypot(x, max(0, y)) < 478) or (y > -40 and math.hypot(max(0, abs(x) - 58), max(0, abs(y) - 34)) < 580) or math.hypot(x, y) > 960 or y > 700: continue
            fill(w, P(x, y, -20 + 10 * math.sin(i * 3 + j)), P(0.05 * math.sin(i * 5 + j), 0, -1), UP, (110, 34, 60), W.BLUE if (i * 3 + j * 5) % 8 == 0 else BRICK, "he did seven rows", 446, 1130)
    for j in range(5): [fill(w, P((i + 0.5 * (j % 2)) * 116, -470 + 66 * j, -160 - 0 * j) if True else 0, -Z, UP, (110, 50, 60), W.BLUE if (i + j) % 7 == 0 else BRICK, "he did seven rows", 446, 1130) for i in range(-4, 5) if abs((i + 0.5 * (j % 2)) * 116) < 480 and np.linalg.norm(P((i + 0.5 * (j % 2)) * 116, -470 + 66 * j, -160)) > 470]
    for g, tip in ((-1, P(-560, 330, -520)), (0, P(90, 830, -430)), (1, P(590, 420, -480))):      # he had come as a jester
        b0 = P(g * 230, 430, -190); mid = P(g * 480, 660 if g else 700, -380); tube(w, [b0, (b0 + mid) / 2 + UP * 40, mid, (mid + tip) / 2 + UP * (70 if g else 0), tip], [112, 100, 78, 52, 26], HAT, "he had come as a jester", 12, 48, lambda t, k, g=g: W.BLUE if k % 4 == 3 else HAT); ball(tip - UP * 62, 54, BRICK, "he had bells on", 26, 13, lambda q: W.BLUE if q[1] < -0.8 else BRICK)
    for i in range(15): a = math.radians(24 + 132 * i / 14); v = P(math.cos(a), math.sin(a), 0); [fill(w, v * 462 - Z * (150 + 44 * m), v * 0.4 - Z, P(-v[1], v[0], 0), (46, 22, 70), W.BLUE if m == 0 else HAT if i % 2 else BONE, "he had come as a jester", 446, 1130) for m in range(3)]
    c = P(-430, -800, -560); f = W.unit(P(0.75, 0, 0.62)); k0 = 2.2; man(w, c, UP, f, BONE, k0, ((1.9, 1.2), (0.9, 1.3)), 0.2, part="his friend was mixing something"); s = W.unit(np.cross(UP, f))
    for h in range(8): R = 58 + 13 * h; k = round(math.tau * R / 40); [fill(w, c + UP * (330 - 40 * h) + P(math.cos(a) * R, 0, math.sin(a) * R), P(math.cos(a), 0.2, math.sin(a)), UP, (37, 13, 42), HAT if h == 7 else BONE, "his friend was mixing something", 446, 1130) for a in [math.tau * z / k for z in range(k)] if P(math.cos(a), 0, math.sin(a)) @ f < 0.62]
    disc(c + UP * (182 * k0 + 52), UP, 120, HAT, "his friend was mixing something", 34, 12); br = P(-150, -330, -520); [fill(w, br + P(x * 60, y * 40, 0), P(0, 0.1, -1), UP + X * 0.12, (57, 74, 37), BRICK, "one more to do and he held it", 446, 1130) for x in (-0.5, 0.5) for y in (-0.5, 0.5)]
    tr = c + f * 190 + UP * 250 + P(60, -90, -80); [fill(w, tr + P(0, 0, 0) + X * 38 * m, UP, X, (84 - 22 * m, 13, 36), W.BLUE, "one more to do and he held it", 446, 1130) for m in range(4)]; rod(tr - X * 24, tr - X * 90, 18, BRICK, "one more to do and he held it", 30)
    for g in (-1, 1):                                                         # there were bones up both of the sides like books
        for m in range(5):
            for q in range(3):
                p = P(g * (640 + 120 * q), -590 + 118 * m, -190 - 110 * (2 - q) + 40 * m)
                if np.linalg.norm(p) > 1060 or (g < 0 and m < 2 and q < 1): continue
                ball(p, 48, BONE, "bones up both of the sides", 25, 13, lambda b: W.BLUE if b[1] > 0.6 else BONE, lambda b: b[1] > -0.6); [fill(w, p + P(17 * e, 4, -54), -Z, UP, (19, 14, 21), HAT, "bones up both of the sides", 446, 1130) for e in (-1, 1)]
    for n, (x, z) in enumerate(((420, -600), (640, -420), (250, -740))):      # a barrel of something
        c = P(x, -760, z); [fill(w, c + P(math.cos(a) * R, y, math.sin(a) * R), P(math.cos(a), 0, math.sin(a)), UP, (math.tau * R / 13 * 0.93, 18, 58), W.BLUE if m in (0, 3) else HAT if n == 1 else BRICK, "a barrel of something", 446, 1130) for m, (y, R) in enumerate(((-60, 86), (0, 104), (60, 104), (120, 86))) for a in [math.tau * z / 13 for z in range(13)] if np.linalg.norm(c) < 1080]; disc(c + UP * 142, UP, 74, BONE, "a barrel of something", 34, 12)
    for x in range(-10, 11): [fill(w, P(x * 88 + 40 * (z % 2), -850, z * 88), UP, X, (82, 22, 82), W.BLUE if (x * 2 + z) % 5 == 0 else BONE if (x + z) % 3 == 0 else HAT, "it is damp down there", 446, 1130) for z in range(-8, 2) if np.linalg.norm(P(x * 88, -850, z * 88)) < 1105]
    for m in range(12): t = m / 11; p = P(-330 + 240 * t, -190 - 260 * math.sin(math.pi * t) * 0.5, -330); fill(w, p, -Z if m % 2 else UP, X + UP * 0.6 * math.cos(math.pi * t), (24, 13, 40), W.BLUE, "there was a chain", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he had bells on", "one more to do and he held it", "there was a chain", "limb", "his friend was mixing something", "he had come as a jester", "bones up both of the sides", "a barrel of something")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "friend": eye([-500, -260, -1460], [-260, -420, 0], 66),
    "hat": eye([460, 560, -1260], [0, 260, 0], 84),
    "barrels": eye([1040, -300, -1040], [260, -300, 0], 80),
}
PARTS = {"nucleus": "Lowerthanthat", "membrane": "Skulls", "cytoplasm": ("Brick", "even"), "sky": "Quarterpast"}
FLORA = [
    {"species": "SpiderLily", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "BirdOfParadise", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.8},
    {"species": "CobraLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "TorchLily", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Corythosaurus", "Mass", 2), ("Lion", "Mass", 2), ("Kangaroo", "Time", 2), ("PeacockSpider", "Space", 4), ("Parasaurolophus", "Charge", 2))]
HIVES = []
