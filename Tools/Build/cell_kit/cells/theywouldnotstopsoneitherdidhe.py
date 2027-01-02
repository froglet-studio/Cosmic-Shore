"""It is a lake and you have to do the rowing.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theywouldnotstopsoneitherdidhe"
SEED = 3366
NAME = "It Goes Brekekekex and Then Two More"
DESCRIPTION = "There were not any good poets left. They had all died. And there was a god who liked going to plays, and he said, right, I will go down and I will get one back. And he was scared, so he put a lion skin on, over his nice yellow dress. And he had a club. And he asked somebody the way who had been before, and he laughed so much that he had to hold his mouth. And you get to a lake, and it has not got a bottom, and there is a man with a boat. And he said, sit to your oar. And he sat on the oar. And he said, not on it. And he said, I have never done this. And the man said, you will hear some singing, it will help you, it is lovely. And they set off. And it was frogs. And they went brekekekex, koax, koax. And he got a blister, and he said, can you stop. And they said no, we are musical. And they went brekekekex, koax, koax. And his bottom hurt. And he said, I will burst. And they said koax. So he did it back to them. And he did it louder. And they did it louder, and he was rowing and he was shouting, and he had forgotten to be frightened. And he went BREKEKEKEX. And it all went quiet. And he said, I knew that I would stop you in the end. And they had got to the other side. And the man said, that will be two pence."
SUBJECT = "The Frogs by Aristophanes: Dionysus in a lion skin rows Charon's boat across the lake to Hades with a chorus of frogs croaking brekekekex koax koax, Heracles, Aeschylus and Euripides."
ORIGIN = {
    "maker": "some frogs who are musical",
    "today": "they have got to the bit that goes koax",
    "needs": "somebody to do it back",
}
WATER, BOAT, FROG = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    for g in (-1, 1):                                                         # and it was frogs
        c = P(g * 330, 600, -60); ball(c, 172, FROG, "it was frogs", 50, 20, lambda q: W.BLUE if q[1] > 0.9 else FROG, lambda q: q[2] > -0.55); ball(c - Z * 40, 128, W.BLUE, "it was frogs", 40, 15, lambda q: BOAT, lambda q: q[2] < -0.62); [fill(w, c + P(24 * m, 0, -180), -Z, UP, (22, 18, 58), WATER, "it was frogs", 446, 1130) for m in (-1.5, -0.5, 0.5, 1.5)]
    for i in range(33):                                                       # a very wide mouth
        t = i / 32 * 2 - 1; a = t * 1.32; p = P(math.sin(a) * 760, 400 - 90 * (1 - math.cos(a)) * 1.5 + 0, -60 - math.cos(a) * 400); [fill(w, p + UP * 36 * q - P(math.sin(a), 0, -math.cos(a)) * 30 * abs(q), P(math.sin(a), 0.5 * q, -math.cos(a)), P(math.cos(a), 0, math.sin(a)), (33, 15, 58), W.BLUE if q == 0 else FROG, "a very wide mouth", 446, 1130) for q in (-1, 0, 1)]
    for i in range(23):                                                       # the rest of him, behind
        for m in range(11):
            a = math.radians(-14 + 208 * i / 22); el = math.radians(52 - 11.4 * m); v = P(math.cos(a) * math.cos(el), math.sin(el), math.sin(a) * math.cos(el)); p = v * P(800, 640, 640) + P(0, -40, 90)
            if 452 < np.linalg.norm(p) < 1085: fill(w, p, v, P(-math.sin(a), 0, math.cos(a)), (92, 12, 112), W.BLUE if (i * 2 + m * 3) % 4 == 0 else WATER if (i * 3 + m * 5) % 13 == 0 else FROG, "it was frogs", 446, 1130)
    for g in (-1, 1): tube(w, [P(g * 690, -190, -180), P(g * 840, -390, -330), P(g * 700, -610, -430), P(g * 620, -720, -520)], [130, 104, 76, 60], FROG, "it was frogs", 13, 56, lambda t, k: W.BLUE if k % 3 == 1 else FROG); [tube(w, [P(g * 620, -735, -520), P(g * 620 + 120 * math.sin(b), -752, -520 - 120 * math.cos(b)), P(g * 620 + 180 * math.sin(b), -756, -520 - 180 * math.cos(b))], [24, 20, 30], FROG, "it was frogs", 6, 38, lambda t, k: BOAT if t > 0.8 else FROG) for b in (-0.8, 0, 0.8)]
    bx = lambda t: P(-430 + 860 * t, -700 + 150 * (2 * t - 1) ** 4 - 0, -600 - 40 * math.sin(math.pi * t))      # there is a man with a boat
    for i in range(17):
        t = (i + 0.5) / 17; c = bx(t); wd = 104 * math.sin(math.pi * (0.06 + 0.88 * t)) ** 0.7; [fill(w, c + P(0, -34 + 42 * q, g * wd * (0.62 + 0.2 * q)), P(0, -0.3, g), X, (48, 28, 40), W.BLUE if q == 2 else BOAT, "a man with a boat", 446, 1130) for q in range(3) for g in (-1, 1)]; fill(w, c - UP * 64, UP, X, (48, 30, wd * 1.2), BOAT, "a man with a boat", 446, 1130)
    for g in (-1, 1): tube(w, [bx(0.5 + 0.5 * g), bx(0.5 + 0.5 * g) + P(g * 60, 90, 0), bx(0.5 + 0.5 * g) + P(g * 30, 170, 0)], [26, 22, 18], BOAT, "a man with a boat", 6, 36, lambda t, k: W.BLUE if k == 2 else BOAT)
    c = bx(0.42) - UP * 10; sit(w, c, P(1, 0, 0), BOAT, 1.75, ((1.3, 0.4), (1.3, 0.5)), "he put a lion skin on"); hd = c + UP * 124 * 1.75; [fill(w, hd + P(math.cos(b) * 66, math.sin(b) * 66, 0) - X * 16, P(math.cos(b), math.sin(b), 0), Z, (38, 22, 74), W.BLUE if i % 3 == 0 else BOAT, "he put a lion skin on", 446, 1130) for i, b in enumerate([math.tau * z / 13 + 0.7 for z in range(10)])]; [fill(w, c + P(-70 - 13 * m, 176 - 36 * m, 0), P(-1, 0.3, 0), UP, (74, 14, 35), BOAT if m % 2 else W.BLUE, "he put a lion skin on", 446, 1130) for m in range(5)]
    for g in (-1, 1): o = c + P(80, 90, g * 90); d = W.unit(P(-0.35, -0.42, g)); rod(o - d * 70, o + d * 230, 17, W.BLUE, "sit to your oar", 50); fill(w, o + d * 270, np.cross(d, X), d, (46, 13, 80), BOAT, "sit to your oar", 446, 1130)
    c = bx(0.80); man(w, c, UP, P(-1, 0, 0), WATER, 1.45, ((0.9, 1.2), (0.7, 1.0)), 0.1, WATER, part="that will be two pence"); rod(c + P(-70, -60, -20), c + P(-90, 380, -20), 15, W.BLUE, "that will be two pence", 48)
    for n in range(15):                                                       # and they went brekekekex, koax, koax
        a = math.radians(-172 + 164 * ((n * 0.618) % 1)) if n < 11 else math.radians(30 + 40 * (n - 11)); r = 620 + 330 * ((n * 0.7549) % 1); c = P(math.cos(a) * r, -770, math.sin(a) * r * 0.95); k = 0.8 + 0.5 * ((n * 0.5698) % 1)
        if abs(c[2] + 610) < 150 and abs(c[0]) < 560: c[2] = -840 if n % 2 else -400; c[0] *= 0.8
        if np.linalg.norm(c) > 1085: continue
        f = W.unit(P(-c[0], 0, -620 - c[2])); s = np.cross(UP, f); disc(c - UP * 12, UP, 104 * k, FROG, "we are musical", 36, 12, lambda t: W.BLUE if t > 0.9 else WATER); ball(c + UP * 46 * k, (62 * k, 44 * k, 58 * k), FROG, "we are musical", 25, 12); ball(c + f * 56 * k + UP * 40 * k, 33 * k, W.BLUE, "we are musical", 19, 11); [ball(c + f * 22 * k + s * g * 32 * k + UP * 98 * k, 18 * k, BOAT, "we are musical", 13, 11) for g in (-1, 1)]
    for r in range(9): R = 120 + 104 * r; k = round(math.tau * R / 98); [fill(w, P(math.cos(a) * R, -826 + 11 * math.sin(R * 0.03), math.sin(a) * R), UP + P(math.cos(a), 0, math.sin(a)) * 0.3 * math.cos(R * 0.03), P(-math.sin(a), 0, math.cos(a)), (96, 26, math.tau * R / k * 0.93), W.BLUE if r % 3 == 1 else WATER, "it has not got a bottom", 446, 1130) for a in [math.tau * (z + 0.5 * (r % 2)) / k for z in range(k)] if np.linalg.norm(P(R, -826, 0)) < 1105]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he put a lion skin on", "sit to your oar", "that will be two pence", "limb", "a man with a boat", "we are musical", "a very wide mouth")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "boat": eye([-60, -460, -1520], [0, -640, 0], 60),
    "frog": eye([640, 420, -1280], [0, 120, 0], 84),
    "side": eye([-1140, 60, -920], [0, -160, 0], 84),
}
PARTS = {"nucleus": "Suds", "membrane": "Lilypads", "cytoplasm": ("Tulip", "even"), "sky": "Stillwater"}
FLORA = [
    {"species": "KangarooPaw", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "CobraLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "GiantPad", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "BirdOfParadise", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("FlyingFrog", "Space", 3), ("WaterStrider", "Space", 5), ("Hydrochoerus", "Time", 4), ("Waterscorpion", "Mass", 4), ("Carassius", "Charge", 4))]
HIVES = []
