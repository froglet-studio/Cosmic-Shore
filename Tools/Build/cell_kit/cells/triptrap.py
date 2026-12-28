"""It is a bridge and there are three goats, and there is somebody under it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "triptrap"
SEED = 3087
NAME = "Wait for My Brother"
DESCRIPTION = "It is a bridge, and it goes trip trap. And there is a troll under it, and he has got eyes like plates and a nose like a poker. And there are three goats and they have all got the same name! And the little one goes first. And he says, who is that on my bridge? And the little goat is not brave at all. He says do not eat me, there is a bigger one coming. And the next one says it as well. And I said to my dad, that is not very nice. He is telling on his brother. And dad said no, he knows his brother. And the troll could have had one goat. And he could have had two goats. He said yes both times, because the next one was going to be better. And there is a test that they do with a sweet. You can have one now, or if you wait then you can have two. And they say that you should wait! And that is what he did. He waited, and it was the biggest one that he had ever seen. And it had horns. And they got to the grass and they were so fat that they could not walk home. And there is nobody on that bridge now. And you still go a bit quicker over the middle."
SUBJECT = "Three Billy Goats Gruff, troll under the bridge, trip trap, marshmallow test delayed gratification"
ORIGIN = {
    "maker": "somebody with a cart",
    "today": "he has said yes twice",
    "needs": "a bigger one",
}
BRIDGE, TROLL, GOAT = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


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


def build(w):
    P = lambda a, b, c: np.array([a, b, c], float)
    dk = lambda x: 545 - 0.00082 * x * x                                     # it is a bridge
    sl = lambda x: -0.00164 * x
    for i in range(-18, 19):
        x = 50 * i
        y = dk(x)
        t = W.unit(P(1, sl(x), 0))
        n = P(-t[1], t[0], 0)
        for j in range(-3, 4):
            fill(w, P(x, y, 56 * j), n, Z, (46, 10, 53), W.BLUE if (i + j) % 4 == 0 else BRIDGE, "a bridge", 446, 1130)
        for e in (-1, 1):
            if i % 3 == 0 and not (e < 0 and abs(i) < 1):
                for m in range(2):
                    fill(w, P(x, y + 34 + 42 * m, 196 * e), Z, UP, (20, 20, 39), W.BLUE, "a bridge", 446, 1130)
            fill(w, P(x, y + 108, 196 * e), n, t, (24, 18, 48), BRIDGE, "a bridge", 446, 1130)
    for i in range(33):                                                      # and there is somebody under it
        a = -0.42 + (math.pi + 0.84) * i / 32
        o = P(math.cos(a), math.sin(a), 0)
        for j in range(-3, 4):
            r = 474
            fill(w, o * r + Z * 56 * j, o, Z, (math.tau * r / 60 * 0.94, 9, 52), W.BLUE if (i + 2 * j) % 5 == 0 else BRIDGE, "a bridge", 446, 1130)
        for m in range(1, 5):
            r = 474 + 52 * m
            q = o * r
            if q[1] > dk(q[0]) - 40 or abs(q[0]) > 760:
                continue
            for z in (-168, 168):
                fill(w, q + Z * z, Z, o, (math.tau * r / 60 * 0.9, 12, 47), W.BLUE if (i + m) % 4 == 0 else BRIDGE, "a bridge", 446, 1130)
    def goat(x, k, d, nm):                                                   # and they have all got the same name
        t = W.unit(P(1, sl(x), 0)) * d
        nn = W.unit(P(-sl(x), 1, 0))
        c = P(x, dk(x) + 16, -20)
        beast(w, c, nn, t, GOAT, k, legs=54, neck=(34, 58), ears=22, nose=26, tail=((-10, 16), (-16, 36)), horns=None, trim=W.BLUE, part="three goats", head_turn=-0.75 * d)
        s = np.cross(nn, t)
        g = W.unit(t * math.cos(-0.75 * d) + s * math.sin(-0.75 * d))
        tt = np.cross(nn, g)
        hd = c + (t * 106 + nn * 146) * k
        for e in (-1, 1):
            for m in range(nm):
                b = 0.36 * m
                fill(w, hd + (tt * e * (14 + 10 * m) + nn * (36 + 74 * math.sin(b)) - g * 62 * (1 - math.cos(b))) * k, tt, nn * math.cos(b) - g * math.sin(b), ((20 - 2 * m) * k, (18 - 1.6 * m) * k, 25 * k), TROLL, "three goats", 446, 1130)
        for m in range(3):
            fill(w, hd + (g * 48 - nn * (40 + 17 * m)) * k, g, nn, ((18 - 4 * m) * k, 12, 16 * k), W.BLUE, "three goats", 446, 1130)
        for e in (-1, 1):
            fill(w, hd + (g * 32 + tt * 25 * e + nn * 12) * k, g + tt * e * 0.7, nn, (11 * k, 13, 11 * k), TROLL, "three goats", 446, 1130)
    goat(590, 0.80, 1, 2)
    goat(120, 1.10, 1, 3)
    goat(-470, 1.72, 1, 6)
    c = P(-40, -490, -670)                                                   # there is a troll under it
    f = W.unit(P(0.05, 0.10, -1))
    s = np.cross(UP, f)
    u = np.cross(f, s)
    for q in W.fibonacci(280):
        r = P(250, 178, 170)
        v = s * q[0] * r[0] + u * q[1] * r[1] + f * q[2] * r[2]
        fill(w, c + v, s * q[0] / r[0] + u * q[1] / r[1] + f * q[2] / r[2], u + s * 0.01, (43, 20, 43), W.BLUE if q[2] > 0.75 and q[1] < 0.05 else TROLL, "a troll", 446, 1130)
    for e in (-1, 1):                                                        # he has got eyes like plates
        ec = c + s * 104 * e + u * 78 + f * 168
        for m in range(4):
            r = 14 + 21 * m
            n = max(4, round(math.tau * r / 26))
            for i in range(n):
                g = math.tau * i / n
                o = s * math.cos(g) + u * math.sin(g)
                fill(w, ec + o * r, f, o, (math.tau * r / n * 0.92, 18, 20), (TROLL, GOAT, W.BLUE, W.BLUE)[m], "eyes like plates", 446, 1130)
        for m in range(6):
            fill(w, c + s * e * (248 + 36 * m) + u * (56 + 24 * m), f, s * e + u * 0.6, (112 - 17 * m, 18, 36), TROLL if m % 2 == 0 else W.BLUE, "a troll", 446, 1130)
        for i in range(4):
            fill(w, c + s * e * (54 + 40 * i) + u * (172 - 8 * i) + f * 128, f + u, s * e - u * 0.3, (36, 22, 37), BRIDGE, "a troll", 446, 1130)
    for m in range(8):                                                       # and a nose like a poker
        r = 34 - 2 * m
        for i in range(6):
            g = math.tau * i / 6
            o = s * math.cos(g) + u * math.sin(g)
            fill(w, c + f * (178 + 33 * m) - u * (6 + 3 * m * m) + o * r, o, f, (math.tau * r / 6 * 0.95, 11, 31), GOAT if m > 5 else TROLL, "a nose like a poker", 446, 1130)
    for i in range(13):
        a = math.pi * (1.06 + 0.88 * i / 12)
        q = c + s * 178 * math.cos(a) + u * (100 * math.sin(a) - 4) + f * 150
        fill(w, q, f, -s * math.sin(a) + u * math.cos(a), (24, 20, 38), GOAT, "a troll", 446, 1130)
        if i % 3 == 1:
            fill(w, q + u * 26 + f * 8, f, u, (26, 18, 36), W.BLUE, "a troll", 446, 1130)
    for i in range(24):                                                      # hair
        a = math.pi * (0.12 + 0.76 * i / 23)
        for m in range(2):
            fill(w, c + s * 226 * math.cos(a) + u * 180 * math.sin(a) + (s * math.cos(a) + u * math.sin(a)) * 46 * m, f, s * math.cos(a) + u * math.sin(a) + s * 0.4 * math.sin(i * 2.2), (22, 13, 50), BRIDGE if (i + m) % 3 else W.BLUE, "a troll", 446, 1130)
    for e in (-1, 1):                                                        # and he has got hold of it
        tube(w, [c + s * 196 * e - u * 90, c + s * 400 * e - u * 130 + f * 60, c + s * 520 * e + u * 90 + f * 30, c + s * 500 * e + u * 330 - f * 150], [66, 60, 54, 46], TROLL, "a troll", 11, 44, None)
        for i in range(4):
            for m in range(3):
                fill(w, c + s * e * (505 - 22 * m) + u * (320 + 36 * i) - f * (190 + 0 * m) + f * (90 - 0 * m) - f * 20 * m, f, s * e, (30, 28, 24), W.BLUE if m == 2 else TROLL, "a troll", 446, 1130)
    for i in range(-20, 21):                                                 # some water
        for j in range(-9, 18):
            x, z = 52 * i, 56 * j
            y = -640 + 16 * math.sin(z / 70 + 1.4 * math.sin(x / 210))
            q = P(x, y - 40, z)
            if np.linalg.norm(q) > 1080:
                continue
            fill(w, q, UP + Z * 0.2 * math.cos(z / 70), Z, (49, 9, 53), TROLL if (j + int(1.5 * math.sin(x / 210))) % 5 == 0 else W.BLUE, "some water", 446, 1130)
    for e in (-1, 1):                                                        # and they got to the grass
        for i in range(8):
            for j in range(-7, 8):
                x, z = e * (640 + 48 * i), 58 * j
                y = (170 if e > 0 else 150) - 0.35 * (x * e - 640) + 14 * math.sin(z / 80) - 90 - 0.0004 * z * z
                q = P(x, y, z)
                if np.linalg.norm(q) > 1080 or abs(z) < 215 and abs(x) < 760:
                    continue
                fill(w, q, UP + X * 0.35 * e, Z, (45, 12, 55), W.BLUE if e < 0 and (i + j) % 2 else (GOAT if e < 0 else BRIDGE), "the grass", 446, 1130)
                if e > 0:
                    for h in (-1, 1):
                        fill(w, q + UP * 38 + Z * 14 * h, X, UP + Z * 0.3 * h, (10, 10, 58), BRIDGE, "the grass", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "a nose like a poker", "eyes like plates", "beast", "limb", "three goats", "a troll", "a bridge", "the grass", "some water")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 120, -1168], [0, -20, 0], 124),
    "troll": eye([200, -300, -1140], [-20, -480, -620], 92),
    "goats": eye([60, 780, -900], [-60, 660, 0], 96),
    "side": eye([1060, 420, -340], [0, 100, 0], 104),
}
PARTS = {"nucleus": "Keepthemgoing", "membrane": "Bulrushes", "cytoplasm": ("Clover", "even"), "sky": "Fjord"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Bee", "Mass", 3), ("Swift", "Space", 4), ("Hare", "Time", 3))]
HIVES = []
