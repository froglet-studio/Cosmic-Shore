"""He has got to keep walking or the dinner will burn.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "dogandtheroast"
SEED = 2948
NAME = "It Was His Day Off on Sunday"
DESCRIPTION = "There was a fire, and there was a big piece of beef in front of it on a stick, and it has got to go round, or it is black on one side. And somebody has to turn it, and it takes three hours. So there was a wheel up on the wall, like the one that a hamster has, and there was a dog in it. He was a special sort. He was long, and he had bendy legs, and one of his eyes was a different colour. When he walked, the beef went round. And there were two of them, and they took turns, and they knew whose turn it was. On Sunday they went to church, and they lay on everybody's feet."
SUBJECT = "The turnspit dog, a long bodied short legged kitchen breed that ran in a wheel mounted on the wall to turn meat roasting on a spit before the fire"
ORIGIN = {
    "maker": "a cook, who had only got two hands",
    "today": "it wants another hour, and he can smell it from there",
    "needs": "the other dog, because it is his turn",
}
DOG, BRICKS, FIRE = W.TEAMS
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


def wheel(w, c, ax, r, wide, dom, part, spokes=8, near=455.0):
    """A big wheel that you can get inside. It has got two rims, and boards to walk on."""
    x, y = W.tangent_pair(ax)
    n = round(math.tau * r / 52)
    for i in range(n):
        g = math.tau * i / n
        o = x * math.cos(g) + y * math.sin(g)
        t = np.cross(ax, o)
        fill(w, c + o * r, o, ax, (math.tau * r / n * 0.62, 12, wide - 34), dom if i % 6 else W.BLUE, part, near)
        for e in (-1, 1):
            fill(w, c + o * (r + 14) + ax * e * wide / 2, ax, t, (52, 16, math.tau * r / n * 0.9), dom, part, near)
    for k in range(spokes):
        g = math.tau * (k + 0.5) / spokes
        o = x * math.cos(g) + y * math.sin(g)
        for m in range(max(1, int((r - 60) / 50))):
            fill(w, c + o * (52 + 50.0 * m) + ax * wide / 2, ax, o, (18, 14, 45), dom, part, near)
    ring(w, c + ax * wide / 2, ax, 30, 8, (15, 22), W.BLUE, part)


def build(w):
    for k in range(5):                                                       # the beef. It is tied up with string
        x = -270.0 + 135 * k
        r = math.sqrt(456.0 ** 2 - x * x)
        ring(w, np.array([x, 0.0, 0.0]), X, r, round(math.tau * r / 50), (15, 24), FIRE, "string")
    for q in W.fibonacci(210):
        v = math.sin(3.3 * q[1] + 2) + math.sin(4.1 * q[2] - 2 * q[0]) + math.sin(3 * q[0] + 1)
        if v > -0.45:
            fill(w, q * 448, q, W.tangent_pair(q)[0], (76, 16, 76), BRICKS, "beef", 430)
    for s in (-1, 1):                                                        # the stick goes in one end and it comes out of the other
        for m in range(11):
            p = X * s * (468 + 58.0 * m)
            for e in range(6):
                g = math.tau * e / 6
                o = np.array([0, math.cos(g), math.sin(g)])
                fill(w, p + o * 26, o, X, (25, 13, 52), W.BLUE if m % 3 == 2 else DOG, "spit", 450)
        for m in range(4):                                                   # a prong
            g = math.tau * m / 4 + 0.4
            o = np.array([0, math.cos(g), math.sin(g)])
            T.limb(w, [X * s * 560 + o * 40, X * s * 545 + o * 150, X * s * 455 + o * 200], 10, DOG, 40)
        for m in range(15):                                                  # and it sits in a fork
            y = -52 - 50.0 * m
            fill(w, np.array([s * 830.0, y, 0]), X, UP, (40, 26, 46), DOG, "stand")
        for e in (-1, 1):
            for m in range(3):
                fill(w, np.array([s * 830.0, -36 + 28.0 * m, e * (34 + 16 * m)]), X, UP + Z * e * 0.6, (22, 26, 32), DOG, "stand")
    ring(w, np.array([-960.0, 0, 0]), X, 118, 16, (24, 40), FIRE, "pulley")
    c = np.array([-560.0, 590, -300])                                        # his wheel, up on the wall
    wheel(w, c, Z, 268, 170, FIRE, "wheel")
    beast(w, c + np.array([10.0, -252, 0]), UP, X, DOG, 1.12, legs=46, neck=(48, 50), ears=44, nose=58, tail=((-30, 24), (-46, 66)), part="dog")
    for a, b in ((np.array([-815.0, 500, -200]), np.array([-1000.0, 100, -70])), (np.array([-790.0, 690, -190]), np.array([-1010.0, -60, 118]))):
        m = int(np.linalg.norm(b - a) / 40)
        for i in range(m):                                                   # the chain, from him to the dinner
            fill(w, a + (b - a) * (i + 0.5) / m, Z if i % 2 else X, b - a, (26, 12, 36), W.BLUE, "chain")
    for i in range(-14, 15):                                                 # the fire. It is as wide as the wall
        for layer in range(3):
            x = 54.0 * i + 24 * (layer % 2)
            tall = (980 - 0.00052 * x * x * 1.1) * (0.55 + 0.45 * abs(math.sin(1.3 * i + 2.1 * layer))) - 90 * layer
            z = 640 - 95.0 * layer
            m = int(tall / 58)
            for k in range(m):
                t = k / max(1, m)
                p = np.array([x + 26 * math.sin(0.8 * k + i + layer), -640 + 58.0 * k, z])
                fill(w, p, Z + X * 0.5 * math.sin(k + i), UP + X * 0.45 * math.cos(0.8 * k + i + layer), (48 * (1 - 0.72 * t), 13, 56), FIRE if t < 0.8 else W.BLUE, "flame", 500, 1130)
    for k in range(9):                                                       # logs
        a = np.array([-600.0 + 140 * k, -690.0 + 34 * (k % 2), 480 + 40.0 * (k % 3)])
        T.limb(w, [a, a + np.array([150.0, 8, 60 * (-1) ** k])], 36, BRICKS, 46)
    for i in range(40):                                                      # the chimney goes right round it, in bricks
        g = -0.42 + (math.pi + 0.84) * i / 39
        for j in range(5):
            r = 935 + 62.0 * (j % 2 == 0) * 0
            z = 700 - 116.0 * j
            rr = min(r, math.sqrt(1118.0 ** 2 - z * z))
            o = np.array([math.cos(g), math.sin(g), 0])
            fill(w, o * rr + Z * (z + (28 if i % 2 else 0)) - UP * 40, o, Z, (math.pi * rr * 1.27 / 40 * 0.88, 26, 104), BRICKS if (i + 2 * j) % 9 else W.BLUE, "arch")
    for i in range(-15, 16):                                                 # the floor
        for j in range(-16, 14):
            p = np.array([62.0 * i, -800.0, 62.0 * j])
            if fits(p, 480, 1130):
                fill(w, p, UP, X, (57, 16, 57), BRICKS if (i + j) % 2 else DOG, "floor")
    for m in range(7):                                                       # a dish underneath, for the drips
        x = -240.0 + 80 * m
        for j in range(-1, 2):
            fill(w, np.array([x, -560.0, 62.0 * j - 40]), UP, X, (56, 13, 74), DOG, "dish")
        for e in (-1, 1):
            fill(w, np.array([x, -536.0, 104.0 * e - 40]), Z * e + UP * 0.5, X, (44, 12, 74), DOG, "dish")
    f = np.array([330.0, -782, -640])                                        # and that is the other one. He knows
    tube(w, [f + np.array([-150.0, 58, 0]), f + np.array([-40.0, 72, -30]), f + np.array([90.0, 64, -10]), f + np.array([170.0, 50, 40])], (50, 64, 60, 44), DOG, "asleep", 11, 40.0)
    h = f + np.array([-235.0, 56, -30])
    for q in W.fibonacci(54):
        fill(w, h + q * np.array([72, 50, 54.0]), q, W.tangent_pair(q)[0], (29, 13, 29), DOG if q[0] > -0.62 else W.BLUE, "asleep")
    for e in (-1, 1):
        for i in range(4):
            fill(w, h + np.array([26.0, 30 - 24 * i, e * (56 + 5 * i) - 4]), Z * e, UP, (40 - 4 * i, 11, 25), FIRE, "sleepy ear")
        T.limb(w, [f + np.array([-90.0, 24, e * 56]), f + np.array([-190.0, 16, e * 84 - 20])], 15, DOG, 34)
    tube(w, [f + np.array([200.0, 44, 60]), f + np.array([270.0, 26, 10]), f + np.array([230.0, 20, -90]), f + np.array([110.0, 20, -120])], (17, 15, 12, 8), DOG, "asleep", 7, 34.0)
    man(w, np.array([-430.0, -780, -620]), UP, np.array([0.5, 0, 0.8]), BRICKS, 1.55, ((0.9, 0.7), (0.4, 0.1)), part="cook")
    for m in range(4):                                                       # that is a cook, he has got the hat
        ring(w, np.array([-430.0, -780 + 1.55 * 178 + 26 * m, -620]), UP, 36 + (12 if m > 1 else 0), 10, (11, 24), W.BLUE, "cook hat")
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "dog", "cook", "cook hat", "sleepy ear", "asleep", "string", "beef", "spit", "wheel", "pulley", "chain", "stand", "dish", "limb", "flame", "arch", "floor")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 20, -1172], [0, 20, 0], 116),
    "dog": eye([-420, 480, -1000], [-560, 540, -300], 78),
    "other dog": eye([160, -480, -1080], [260, -740, -620], 78),
    "fire": eye([760, 260, -860], [-160, -240, 420], 104),
}
PARTS = {"nucleus": "Itisanutroast", "membrane": "Justtheonebiscuit", "cytoplasm": ("Fanfare", "even"), "sky": "Hehasseenyou"}
FLORA = [
    {"species": "Cholla", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Beetle", "Time", 3), ("Glasscud", "Charge", 2), ("Ant", "Mass", 3))]
HIVES = []
