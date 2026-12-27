"""It is in that pocket, or it might be the other one.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "haveyoutriedyourotherone"
SEED = 3296
NAME = "It Was in the Wash for Six Weeks"
DESCRIPTION = "It was the biggest one in the world, nearly, and it was for the queen. And somebody had to look after it until the boat came. And there were three of them in charge, and they gave it to the one who was good with money, and he said, I am no good with things like that, and they said, go on. So he put it in his waistcoat pocket. It was in a little tin, with a bit of rag round. And he had his dinner. And he got changed, and he threw the waistcoat over a chair. And that was that, for six weeks. And then a letter came and it said, the queen would like it now please. And they read it out. And he said, well, send for it then. And his brother said, you have got it. And he said, oh yes. And he did not go red or anything. He finished the meeting. And he went home and he said to his old servant, have you seen a little box, it was in my waistcoat. And he said, yes sahib, I put it in your trunk. And he said, open it. And the old man undid the rag, and he said, there is nothing in here, sahib. It is only a bit of glass."
SUBJECT = "The Koh-i-Noor diamond left in John Lawrence's waistcoat pocket at Lahore in 1849 and forgotten for six weeks, his servant keeping it in a tin box wrapped in rags as a bit of glass, before it was sent to Queen Victoria"
ORIGIN = {
    "maker": "nobody made it, it was in a river",
    "today": "it is in the left one",
    "needs": "a better pocket",
}
CLOTH, GOLD, SILK = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    def cloth(x, y): return -300 - 190 * math.cos(x / 760 * 1.35) * math.cos((y + 120) / 900 * 1.1)
    for r in range(26):                                                       # so he put it in his waistcoat pocket
        y = 760 - 62 * r
        for i in range(-10, 11):
            x = i * 76; hw = 760 - 0.10 * abs(y + 150) - (260 if 330 < y < 640 else 0) * (1 - abs(y - 480) / 160 if abs(y - 480) < 160 else 0)
            v = max(0, (y - 130) * 0.62)
            if abs(x) > hw or abs(x) < v - 30 or (y < -640 and abs(abs(x) - 300) > 330 + (y + 640) * 1.2): continue
            if math.hypot(x, y) < 470 and abs(x) >= 0: continue
            p = P(x, y, cloth(x, y)); 
            if np.linalg.norm(p) > 1100 or np.linalg.norm(p) < 452: continue
            n = W.unit(P(-0.0008 * x * 1.0, 0.0002 * y, -1)); fill(w, p, n, UP, (71, 26, 57), W.BLUE if (i * 2 + r) % 7 == 0 else GOLD if (i + r) % 4 == 0 and r % 2 else CLOTH, "his waistcoat", 446, 1130)
        for i in range(-10, 11):                                              # and the back of it is silk
            x = i * 76; p = P(x, y, 330 + 130 * math.cos(x / 760 * 1.4)); fill(w, p, Z, UP, (71, 16, 57), W.BLUE if i % 5 == 0 else SILK, "and the back of it was silk", 446, 1130) if abs(x) < 740 and 452 < np.linalg.norm(p) < 1100 and r % 1 == 0 else None
    for g in (-1, 1):
        for r in range(11): y = 700 - 58 * r; x = g * (34 + (y - 100) * 0.62); [fill(w, P(x + g * 42 * q, y, cloth(x, y) - 44), -Z, W.unit(P(g * 0.62, 1, 0)), (40, 24, 62), W.BLUE if q else SILK, "it had lapels", 446, 1130) for q in (0, 1) if math.hypot(x, y) > 480]
        for r in range(9): p = P(g * 742, 300 - 80 * r, 40); [fill(w, p + Z * 90 * q, X * g, UP, (84, 24, 74), W.BLUE if (r + q) % 5 == 0 else SILK, "and the back of it was silk", 446, 1130) for q in (-2, -1, 0, 1, 2)]
    for i in range(44):                                                       # it is in that pocket
        a = math.tau * i / 44; v = P(math.cos(a), math.sin(a), 0); z = -230 if math.sin(a) < 0.3 else -190; fill(w, v * 486 + Z * z, -Z + v * 0.3, P(-v[1], v[0], 0), (54, 34, 64), GOLD if i % 2 else W.BLUE, "it is in that pocket", 446, 1130)
    for r in range(5):
        for i in range(-7, 8):
            x = i * 66; y = -210 - 58 * r; z = -520 + 16 * r + 0.00036 * x * x
            if abs(x) < 460 - 0.18 * (r * 58): fill(w, P(x, y - 60, z), P(0, 0.12, -1), X, (54, 26, 61), GOLD if r == 0 else W.BLUE if (i + r) % 5 == 0 else CLOTH, "it is in that pocket", 446, 1130)
    for r in range(5): fill(w, P(0 + 34 * 0, -640 - 62 * r, -520 + 30 * r), -Z, UP, (12, 24, 44), SILK, "his waistcoat", 446, 1130) if r < 6 else None
    for n in range(4): y = -590 - 92 * n; disc(P(66, y, -560 + 44 * n), -Z, 32, GOLD, "his waistcoat", 16, 18) if np.linalg.norm(P(66, y, -560 + 44 * n)) < 1090 else None
    for m in range(30):                                                       # and a chain across it
        t = m / 29; p = P(-620 + 1240 * t, -640 - 110 * math.sin(math.pi * t) + 60 * (1 - t), -600 + 120 * abs(t - 0.5)); fill(w, p, -Z, P(1, -0.28 * math.cos(math.pi * t), 0), (34 if m % 2 else 18, 18 if m % 2 else 34, 41), GOLD if m % 4 else W.BLUE, "and a watch on a chain", 446, 1130) if np.linalg.norm(p) < 1095 else None
    disc(P(-640, -480, -520), P(-0.3, 0, -1), 92, GOLD, "and a watch on a chain", 24, 20, lambda t: W.BLUE if t < 0.8 else GOLD); [fill(w, P(-640, -480, -550) + d * 28, -Z, d, (11, 12, 52), CLOTH, "and a watch on a chain", 446, 1130) for d in (P(0.5, 0.86, 0), P(-0.9, 0.3, 0))]
    for i in range(40): a = i * W.GOLDEN; v = W.unit(P(math.cos(a), math.sin(a), -0.35)); q = 520 + 130 * (i % 3); [fill(w, v * (q + 46 * m), W.tangent_pair(v)[0], v, (9, 9, 42), W.BLUE, "it was the biggest one in the world nearly", 446, 1130) for m in range(2) if math.sin(a) > 0.05 or i % 5 == 0]
    c = P(-560, 700, -230); man(w, c - UP * 70, UP, W.unit(P(0.4, 0, -0.9)), GOLD, 1.0, ((0.7, 1.2), (2.2, 0.7)), 0.0, hat=None, part="have you seen a little box") if np.linalg.norm(c + UP * 180) < 1080 else None
    c = P(640, -760, -330); man(w, c, UP, W.unit(P(-0.6, 0, -0.7)), SILK, 1.55, ((1.6, 0.4), (1.3, 0.6)), 0.05, hat=W.BLUE, part="it is only a bit of glass"); bx = c + P(-110, 230, -130); [fill(w, bx + P(x * 34, 0, z * 34), UP, X, (32, 30, 32), GOLD if x or z else W.BLUE, "it was in a little tin", 446, 1130) for x in (-1, 0, 1) for z in (-1, 0, 1)]
    for m in range(6): fill(w, bx + P(-90 - 30 * m, 14 - 26 * m + 12 * math.sin(m), 0), P(0, 0.5, -1), P(-0.8, -0.6, 0), (46, 14, 36), SILK if m % 2 else W.BLUE, "with a bit of rag round it", 446, 1130)
    for n in range(3): c = P(-760 + 150 * n, -790, -80 - 150 * n); man(w, c, UP, W.unit(P(0.4, 0, -0.9)), (SILK, CLOTH, GOLD)[n], 1.2, ((0.6, 0.6), (1.5 if n == 1 else 0.4, 0.7)), 0.0, hat=(GOLD, SILK, CLOTH)[n], part="there were three of them in charge") if np.linalg.norm(c) < 1095 else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it is in that pocket", "and a watch on a chain", "it was in a little tin", "it is only a bit of glass", "there were three of them in charge", "have you seen a little box", "it had lapels", "limb")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "pocket": eye([120, 160, -1190], [0, -120, 0], 82),
    "servant": eye([960, -520, -780], [240, -420, 0], 82),
    "back": eye([-720, 260, 900], [0, 0, 0], 94),
}
PARTS = {"nucleus": "Icebloom", "membrane": "Dresser", "cytoplasm": ("Button", "even"), "sky": "Office"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Kitten", "Mass", 4), ("Hare", "Time", 4), ("Lantern", "Charge", 3))]
HIVES = []
