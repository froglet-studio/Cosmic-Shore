"""Somebody has sent him a carpet and it has got feet.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itwasreallyheavy"
SEED = 3222
NAME = "Be Careful, This One Is Heavy"
DESCRIPTION = "She was the queen and she was only twenty-one, and her brother had chucked her out. And there was a man from another country who was in charge of everything, and he was in her house. And she wanted to go and talk to him. But there were soldiers at all the doors, and her brother's friends, and they were not going to let her in. So she got into a little boat in the dark, with just one friend. And she lay down in a carpet, and he rolled it up with her inside, and he tied it up with a string, and he put it on his shoulder. And he was a big man. And he went up to the door and he said, I have got a carpet. And they said, go on then. And he carried it all up the stairs. And he put it down and he undid the string and he gave it a push, and it all unrolled across the floor. And there she was. And she got up and she brushed herself down. And I have been in a carpet, and it is really hot and you can not hear anything, and you want to sneeze. And she did not sneeze."
SUBJECT = "Cleopatra smuggled in to Julius Caesar rolled up in a carpet carried by Apollodorus the Sicilian, palace at Alexandria"
ORIGIN = {
    "maker": "somebody who is not allowed in",
    "today": "she is inside of it and she wants to sneeze",
    "needs": "him to undo the string",
}
RUG, PALACE, HER = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    prof = []; th = 0.0; r = 640.0                                            # he rolled it up with her inside
    while th < 4.35 * math.pi and len(prof) < 260:
        prof.append((math.cos(-math.pi / 2 - th) * r, math.sin(-math.pi / 2 - th) * r)); dth = 62 / r; th += dth; r -= 46 * dth / math.tau * 1.0
    out = [(x, -640.0 - 0.02 * x) for x in np.arange(62, 760, 62)]           # and it all unrolled across the floor
    strip = [(x, y, True) for x, y in reversed(out)] + [(x, y, False) for x, y in prof]
    for i, (x, y, flat) in enumerate(strip):
        if i + 1 < len(strip): dx, dy = strip[i + 1][0] - x, strip[i + 1][1] - y
        t0 = W.unit(P(dx, dy, 0)); nn = np.cross(t0, Z)
        for k in range(-7, 8):
            z = 66 * k; p = P(x, y, z)
            if not 470 < np.linalg.norm(p) < 1112: continue
            if not flat and i > 78 and abs(k) < 7 and k % 2: continue
            edge = abs(k) == 7; line = abs(k) == 6
            m = (i + abs(k)) % 8; dia = abs((i % 14) - 7) + abs(k) 
            dm = HER if edge else W.BLUE if line or dia in (6, 7) else PALACE if dia < 3 else RUG
            fill(w, p, nn, t0, (62, 18, 58), dm, "it all unrolled across the floor" if flat else "he rolled it up with her inside", 446, 1130)
        if i % 1 == 0:
            for g in (-1, 1):                                                # the ends, with the fringe
                p = P(x, y, g * 520)
                if 480 < np.linalg.norm(p) < 1112: fill(w, p, nn, Z * g + t0 * 0.2 * math.sin(i), (18, 13, 58), W.BLUE if i % 2 else HER, "she lay down in a carpet", 446, 1130)
    for k in range(-15, 16): 
        p = P(790, -655, 34 * k)
        if np.linalg.norm(p) < 1112: fill(w, p, UP, X, (22, 13, 74), W.BLUE if k % 2 else HER, "it all unrolled across the floor", 446, 1130)
    for z in (-330, 330):                                                    # and he tied it up with a string
        for i in range(56):
            a = -math.pi / 2 - 0.5 - (math.tau - 0.9) * i / 55; fill(w, P(math.cos(a) * 690, math.sin(a) * 690, z), P(math.cos(a), math.sin(a), 0), P(-math.sin(a), math.cos(a), 0), (44, 24, 66), W.BLUE if i % 3 == 0 else HER, "he tied it up with a string", 446, 1130)
    c = P(560, -610, -330); f = W.unit(P(0.75, 0, -0.65)); s = np.cross(UP, f); k = 2.25       # and there she was
    man(w, c, UP, f, W.BLUE, k, ((0.3, 0.4), (0.4, 1.3)), 0.12, part="and there she was")
    h = c + UP * 186 * k
    for m in range(5):
        for i in range(9):
            a = math.pi * (0.28 + 1.44 * i / 8); v = f * math.cos(a) + s * math.sin(a); fill(w, h + v * 50 + UP * (40 - 30 * m), v, UP, (26, 15, 29), HER if m else PALACE, "and there she was", 446, 1130)
    for i in range(4): fill(w, h + UP * (58 + 22 * i) + f * (38 + 7 * i), f, UP + f * 0.4, (16, 14, 22), PALACE if i < 3 else RUG, "she was the queen", 446, 1130)
    for m in range(5):
        r = (30 + 6 * m) * k * 0.72
        for i in range(12):
            a = math.tau * (i + 0.5 * (m % 2)) / 12; v = f * math.cos(a) + s * math.sin(a); fill(w, c + UP * (104 - 21 * m) * k + v * r, v, UP, (math.tau * r / 12 * 0.92, 14, 45), W.BLUE if i % 3 == 0 else HER, "she was the queen", 446, 1130)
    for i in range(14):
        a = math.tau * i / 14; v = f * math.cos(a) + s * math.sin(a); fill(w, c + UP * 156 * k + v * 62, v + UP * 0.8, v - UP, (24, 14, 52), PALACE if i % 2 else RUG, "she was the queen", 446, 1130)
    c = P(-770, -760, -330); f = W.unit(P(1, 0, 0.05))                       # he gave it a push
    man(w, c * (1040 / np.linalg.norm(c)), UP, f, PALACE, 2.7, ((0.85, 1.0), (0.85, 0.85)), 0.5, hat=W.BLUE, part="he gave it a push")
    c = P(330, -860, -640); c = c * min(1, 1060 / np.linalg.norm(c)); f = W.unit(P(0.35, 0, 0.8))      # there was a man from another country
    for i in range(-1, 2): fill(w, c + np.cross(UP, f) * 48 * i + UP * 40, UP, f, (46, 80, 110), RUG if i else W.BLUE, "there was a man from another country", 446, 1130)
    h2 = sit(w, c + UP * 90, f, RUG, 1.6, ((0.4, 1.3), (0.6, 0.3)), "there was a man from another country")
    for i in range(10):
        a = math.tau * i / 10; fill(w, h2 + UP * 34 + P(math.cos(a), 0, math.sin(a)) * 46, P(math.cos(a), 0.4, math.sin(a)), P(-math.sin(a), 0.5, math.cos(a)), (15, 13, 36), PALACE if i % 3 else W.BLUE, "there was a man from another country", 446, 1130)
    for (x, z) in ((-880, 200), (-640, 640), (640, 640), (880, 200)):         # there were soldiers at all the doors
        for m in range(26):
            y = -860 + 66 * m; R = 74 - 8 * math.sin(m * 0.12)
            if m > 21: R = 74 + 26 * (m - 21)
            for i in range(9):
                a = math.tau * i / 9; p = P(x + math.cos(a) * R, y, z + math.sin(a) * R)
                if 480 < np.linalg.norm(p) < 1112: fill(w, p, P(math.cos(a), 0, math.sin(a)), UP, (math.tau * R / 9 * 0.9, 22, 62), W.BLUE if m % 7 == 0 or i % 3 == 0 else RUG if m > 21 and i % 2 else PALACE, "he was in her house", 446, 1130)
    for (x, z) in ((-430, 800), (430, 800)):
        cc = P(x, -640, z); cc = cc * min(1, 1040 / np.linalg.norm(cc)); man(w, cc, UP, W.unit(P(-x, 0, -z)), RUG, 1.5, ((0.5, 0.9), (0.5, 0.2)), 0.1, hat=HER, part="there were soldiers at all the doors")
        rod(cc + P(70, 0, -30), cc + P(70, 390, -30), 17, W.BLUE, "there were soldiers at all the doors", 48)
    for i in range(-14, 15):
        for kk in range(-14, 15):
            p = P(66 * i, -905, 66 * kk)
            if np.linalg.norm(p) < 1112: fill(w, p, UP, Z, (62, 18, 62), W.BLUE if (i // 2 + kk // 2) % 3 == 0 else PALACE if (i // 2 + kk // 2) % 2 else HER, "all up the stairs", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and there she was", "she was the queen", "he gave it a push", "there was a man from another country", "limb", "he tied it up with a string", "it all unrolled across the floor", "he rolled it up with her inside", "she lay down in a carpet", "there were soldiers at all the doors", "he was in her house", "all up the stairs")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "her": eye([860, -260, -1040], [380, -340, -200], 80),
    "roll": eye([-420, 240, -1240], [-60, -80, 0], 90),
    "above": eye([700, 760, -760], [160, -160, 0], 98),
}
PARTS = {"nucleus": "Kusudama", "membrane": "Oneofyoumustgetout", "cytoplasm": ("Spark", "even"), "sky": "Mindthebannister"}
FLORA = [
    {"species": "SpiderPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Ginkgo", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Boojum", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "StranglerFig", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Monitor", "Time", 4), ("Vinegaroon", "Charge", 4), ("Orycteropus", "Space", 4), ("Oryx", "Mass", 2), ("Chlamyphorus", "Space", 4))]
HIVES = []
