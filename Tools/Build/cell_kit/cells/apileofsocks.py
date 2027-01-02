"""It has got a cow in it, and an apple, and a very big screw.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "apileofsocks"
SEED = 3012
NAME = "Do Not Ask What the Brown Bits Are"
DESCRIPTION = "First you bash all of the apples up, and there is a stone as big as a table that goes round in a ditch, and there is a horse who does that. And then you get some straw, or it is a sort of a blanket with holes in, and you put the apples in and you fold it up like a parcel. And then another one on top. And another one. They call it a cheese and it is not. And there are ten of them, and it is as tall as my dad. And before you have even done anything it starts to dribble! Just from sitting on itself. And then there is the screw. It is a whole tree, with a twist cut in it, and four of them push it round, and it comes down very, very slowly, and it creaks. And it all runs out of the sides, brown, and there are about a thousand wasps. They do not sting you, they are too happy. And you can drink it with a straw, just there. And in the spring it wakes up. My uncle's barrel took the door off."
SUBJECT = "a cider press, layers of pomace wrapped in cloths under a big wooden screw, stone mill with a horse, juice and wasps"
ORIGIN = {
    "maker": "a whole tree, with a twist cut in it",
    "today": "it is dribbling, and nobody has even pushed yet",
    "needs": "four of them, and a very long time",
}
WOOD, JUICE, APPLES = W.TEAMS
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


X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])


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


def build(w):
    P = lambda a, b, c: np.array([a, b, c], float)
    for k in range(7):                                                       # they call it a cheese, and it is not
        y = -390 + 128 * k
        half = 545 + 12 * math.sin(k * 2.3)
        bulge = 30
        for q in range(4):
            g = math.pi / 2 * q
            o = P(math.cos(g), 0, math.sin(g))
            s = P(-math.sin(g), 0, math.cos(g))
            c = 20
            for i in range(c):
                x = (2 * (i + 0.5) / c - 1) * half
                for m in range(3):                                           # all folded up like a parcel
                    h = (m - 1) * 0.95
                    wob = 7 * math.sin(i * 1.7 + k)
                    fill(w, o * (half - 34 + bulge * math.cos(h) + wob) + s * x + UP * (y + 27 * math.sin(h)), o * math.cos(h) + UP * math.sin(h), s, (24, 13, 2 * half / c * 0.92), W.BLUE if m == 1 and (i + 2 * k) % 5 == 0 else APPLES, "a cheese", 424, 1172)
        for i in range(24):                                                  # it is so full that some of them look out
            g = math.tau * i / 24 + k
            if (i * 5 + k * 3) % 11 == 0:
                q = P(math.cos(g), 0, math.sin(g))
                sc = half / max(abs(q[0]), abs(q[2])) + 12
                fill(w, q * sc + UP * (y + 48), q, UP, (30, 30, 24), JUICE, "bits", 424, 1172)
    for k in range(38):                                                      # and it all runs out of the sides
        q = k % 4
        g = math.pi / 2 * q
        o = P(math.cos(g), 0, math.sin(g))
        s = P(-math.sin(g), 0, math.cos(g))
        x = (2 * ((k * 0.7549) % 1) - 1) * 500
        y0 = 380 - 620 * ((k * 0.5698) % 1)
        long = 4 + int(9 * ((k * 0.31) % 1))
        for i in range(long):
            y = y0 - 38 * i
            if y < -470:
                break
            fill(w, o * (598 + 5 * math.sin(i)) + s * (x + 7 * math.sin(0.8 * i + k)), o, UP, (17 + 9 * (i == long - 1), 15, 35), JUICE, "dribble", 424, 1172) if False else fill(w, o * (598 + 5 * math.sin(i)) + s * (x + 7 * math.sin(0.8 * i + k)) + UP * y, o, UP, (17 + 10 * (i == long - 1), 15, 35), JUICE, "dribble", 424, 1172)
    for i in range(-11, 12):                                                 # there is a tray, with a lip on it for a jug
        for j in range(-11, 12):
            x, z = 60.0 * i, 60.0 * j
            edge = max(abs(i), abs(j)) == 11
            fill(w, P(x, -510 + (26 if edge else 0), z), UP, X, (56, 16 if not edge else 52, 56), WOOD if edge or (i % 4) else JUICE, "tray", 424, 1172)
    for e in (-1, 1):                                                        # a frame, for pushing against
        for m in range(33):
            y = -770 + 48 * m
            for z in (-32, 32):
                fill(w, P(740 * e, y, z), X, UP, (58, 60, 45), W.BLUE if m % 8 == 0 else WOOD, "frame", 424, 1172)
    for i in range(-12, 13):
        for z in (-46, 46):
            fill(w, P(57 * i, 700, z), UP, X, (84, 70, 53), WOOD, "frame", 424, 1172)
        for z in range(-4, 5):
            if abs(i) < 9 and i % 2 == 0:
                fill(w, P(57 * i, 520, 100 * z), UP, X, (92, 34, 106), WOOD if i % 4 else W.BLUE, "lid", 424, 1172)
    for i in range(84):                                                      # it is a whole tree
        y = 560 + 6.2 * i
        g = math.tau * i / 14
        o = P(math.cos(g), 0, math.sin(g))
        if 640 < y < 760:
            continue
        fill(w, o * 92 + UP * y, o, P(-o[2], 0.16, o[0]), (30, 34, 42), WOOD if i % 14 else W.BLUE, "screw", 424, 1172)
        if i % 4 == 0:
            fill(w, o * 46 + UP * y, o, UP, (40, 17, 26), JUICE, "screw", 424, 1172)
    for e in (-1, 1):                                                        # and four of them push it round
        for i in range(11):
            d = P(e * math.cos(0.5), 0, e * math.sin(0.5))
            fill(w, UP * 850 + d * (110 + 44 * i), UP, d, (32, 32, 41), WOOD if i < 9 else W.BLUE, "pole", 424, 1172)
    G = -800.0
    for i in range(-13, 14):
        for j in range(-13, 14):
            x, z = 60.0 * i, 60.0 * j
            fill(w, P(x, G, z), UP, X, (56, 11, 56), W.BLUE if (i * i + j * j) % 11 == 0 else JUICE, "yard", 560, 1172)
    c = P(-420, G + 60, -560)                                                # that is the stone, in a ditch, and a horse does that
    for m in range(4):
        r = 24 + 36 * m
        k = max(5, round(math.tau * r / 38))
        for i in range(k):
            g = math.tau * i / k
            for e in (-1, 1):
                fill(w, c + P(math.cos(g) * r, 80 + math.sin(g) * r, 34 * e), Z * e, P(math.cos(g), math.sin(g), 0), (math.tau * r / k * 0.9, 16, 33), W.BLUE if m == 0 else WOOD, "stone", 424, 1172)
    beast(w, P(140, G + 8, -640), UP, P(-1, 0, 0.1), APPLES, 1.7, 74, (62, 104), 42, 50, ((-26, -10), (-34, -50)), trim=W.BLUE, part="horse")
    for i in range(7):
        fill(w, P(-330 + 46 * i, G + 170, -590 - 4 * i), UP, X, (18, 18, 42), W.BLUE, "harness", 424, 1172)
    for m in range(8):                                                       # and this is what took the door off
        ring(w, P(560, G + 40 + 40 * m, -560), UP, 104 + 26 * math.sin(math.pi * m / 7), 17, (14, 38), W.BLUE if m in (1, 6) else WOOD, "barrel")
    for k in range(90):                                                      # there are about a thousand wasps
        q = W.unit(P(math.cos(k * W.GOLDEN), 0.9 * math.sin(k * 1.9), math.sin(k * W.GOLDEN)))
        r = 800 + 230 * ((k * 0.7549) % 1)
        c = q * r * P(1, 0.62, 1)
        v = np.cross(q, UP)
        fill(w, c, UP, v, (17, 17, 20), APPLES, "wasps", 424, 1172)
        fill(w, c - v * 22, UP, v, (20, 18, 19), JUICE, "wasps", 424, 1172)
        fill(w, c - v * 41, UP, v, (13, 13, 16), APPLES, "wasps", 424, 1172)
        fill(w, c + UP * 17, UP, q, (17, 5, 50), W.BLUE, "wasps", 424, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "screw", "pole", "bits", "dribble", "a cheese", "horse", "stone", "harness", "barrel", "lid", "frame", "wasps", "tray", "yard")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-300, 260, -1100], [0, 20, 0], 116),
    "cheese": eye([330, -160, -1060], [40, -40, -200], 100),
    "screw": eye([-560, 940, -560], [0, 480, 0], 104),
    "horse": eye([-160, -520, -1040], [0, -420, 0], 108),
}
PARTS = {"nucleus": "Fruitbowl", "membrane": "Fourseasons", "cytoplasm": ("Pip", "twine"), "sky": "Cowherd"}
FLORA = [
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Carrot", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Daffodil", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cabbage", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Badger", "Mass", 4), ("Panorpa", "Charge", 4), ("Diplodocus", "Space", 2), ("Wasp", "Time", 4), ("Squirrel", "Mass", 3))]
HIVES = []
