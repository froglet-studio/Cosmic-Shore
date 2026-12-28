"""It is a cat food tin inside a coffee tin.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itdoesnottouch"
SEED = 2957
NAME = "He Did It With Two Tins and a Hair Dryer"
DESCRIPTION = "He had got a cat food tin and he put it inside a coffee tin, and he blew in it with a hair dryer, over the kitchen scales. And it pushed harder than it should have, because the air came out in a ring, and it made a sort of a wall, and it kept the rest of it in. So he thought, you could sit on that. And he told the navy, and they said, it is not a boat, and he told the air force, and they said that it is not an aeroplane. So they put it on the secret list and then they forgot about it. It does not touch. It goes over the sea and it goes up the beach, and it does not notice. It has got a skirt on. It is very loud, and you can not see out of the windows."
SUBJECT = "The hovercraft, Christopher Cockerell 1955: an annular jet of air from two nested tins and a hair dryer, air cushion, rubber skirt, propellers, crossing the Channel"
ORIGIN = {
    "maker": "a man with two tins and a hair dryer, and nobody would have it",
    "today": "it is halfway up the beach, and it has not noticed",
    "needs": "everybody to hold on to their hats",
}
SKIRT, DECK, SEA = W.TEAMS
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

NOSE = W.unit(np.array([-0.86, 0.0, -0.52]))                                 # which way it is going
BEAM = np.cross(UP, NOSE)


def hull(g, k=1.0):
    """The edge of it, all the way round. It is longer than it is wide, and the back is flatter than the front."""
    c, s = math.cos(g), math.sin(g)
    p = 2 / 3.2
    return NOSE * math.copysign(abs(c) ** p, c) * 850 * k + BEAM * math.copysign(abs(s) ** p, s) * 610 * k


def build(w):
    n = 46
    for i in range(n):                                                       # the skirt. It is all in fingers, and it is full of blow
        g = math.tau * (i + 0.5) / n
        a, b = hull(g - 0.02), hull(g + 0.02)
        t = W.unit(b - a)
        o = np.cross(t, UP) * (1 if np.cross(t, UP) @ hull(g) > 0 else -1)
        wide = np.linalg.norm(hull(g + math.pi / n) - hull(g - math.pi / n))
        for m in range(6):
            f = (m + 0.5) / 6
            out = 74 * math.sin(math.pi * min(1.0, f * 1.25)) - 40 * max(0.0, f - 0.6)
            for e in (-1, 1):
                p = hull(g) + o * (out + 13) + t * e * wide * 0.24 - UP * (440 + 210 * f)
                fill(w, p, o + t * e * 0.55 + UP * (0.7 - 1.5 * f), UP - o * (0.6 - 1.2 * f), (wide * 0.44, 15, 37), SKIRT if m < 5 else W.BLUE if i % 2 else SKIRT, "skirt", 455, 1165)
        for m in range(2):                                                   # the edge of the deck
            fill(w, hull(g, 0.985) - UP * (408 - 40 * m), o, t, (36, 24, wide * 0.9), DECK if i % 5 or m else W.BLUE, "deck", 455, 1165)
    for i in range(-15, 16):
        for j in range(-11, 12):
            p = NOSE * 57 * i + BEAM * 57 * j
            c, s = abs(p @ NOSE) / 820, abs(p @ BEAM) / 580
            if c ** 3.2 + s ** 3.2 < 0.97 and math.hypot(p @ NOSE, p @ BEAM) > 210:
                fill(w, p - UP * 424, UP, NOSE, (53, 15, 53), DECK if (i + j) % 8 else W.BLUE, "deck", 455, 1165)
    for m in range(6):                                                       # where you sit. You can not see out
        for i in range(34):
            g = math.tau * (i + 0.5) / 34
            k = 0.72 - 0.02 * m
            if m in (2, 3) and i % 3 != 0:
                continue
            a = hull(g, k)
            t = W.unit(hull(g + 0.02, k) - hull(g - 0.02, k))
            wide = np.linalg.norm(hull(g + math.pi / 34, k) - hull(g - math.pi / 34, k))
            fill(w, a - UP * (374 - 54.0 * m), np.cross(t, UP) * (1 if np.cross(t, UP) @ a > 0 else -1), t, (48, 15, wide * 0.88), DECK if m not in (4,) else SEA, "cabin", 455, 1165)
    for e in (-1, 1):                                                        # two great big fans on the back, on sticks
        for f in (-1, 1):
            c = NOSE * (-430 if f < 0 else 330) + BEAM * 400 * e + UP * (420 if f < 0 else 330)
            for m in range(9):
                p = c - UP * (70 + 62.0 * m)
                if p[1] > -400:
                    fill(w, p, BEAM, UP, (110 - 5 * m, 34, 56), DECK if m % 3 else SEA, "pylon", 455, 1160)
            T.limb(w, [c + NOSE * 90, c, c - NOSE * 110], 46, DECK, 40, lambda t: 0.75 + 0.5 * math.sin(math.pi * t))
            h = c + NOSE * 118
            for q in range(4):
                g = math.tau * q / 4 + 0.35 + 0.4 * e + f
                d = BEAM * math.cos(g) + UP * math.sin(g)
                for i in range(5):
                    fill(w, h + d * (38 + 41.0 * i), NOSE + np.cross(NOSE, d) * 0.55, d, (46 - 3 * abs(i - 2), 13, 38), SKIRT if i < 4 else W.BLUE, "fan", 455, 1165)
            if f < 0:
                for i in range(-1, 2):
                    for j in range(5):
                        fill(w, c - NOSE * (240 + 40 * i) + UP * (-200 + 60.0 * j) , BEAM, UP, (36, 17, 56), SEA if j != 3 else W.BLUE, "fin", 455, 1160)
    for i in range(-17, 18):                                                 # the sea, and then there is the beach, and it goes over both
        for j in range(-17, 18):
            x, z = 60.0 * i, 60.0 * j
            p = np.array([x, 0.0, z])
            along = p @ NOSE
            shore = along > 130 + 60 * math.sin((p @ BEAM) / 150)
            y = -760 + (26 * math.sin(along / 75 + math.sin((p @ BEAM) / 190)) if not shore else 40 + 0.06 * (along - 130))
            fill(w, np.array([x, y, z]), UP - (NOSE * 0.35 * math.cos(along / 75) if not shore else NOSE * 0.06), NOSE, (55, 15, 55), SEA if not shore else SKIRT if (i * 5 + j * 3) % 8 else W.BLUE, "beach" if shore else "sea", 480, 1140)
    for k in range(70):                                                      # it does make a lot of spray
        g = math.pi + 2.3 * (((k * 0.7549) % 1) - 0.5) * 2
        r = 1.16 + 0.16 * ((k * 0.5698) % 1)
        p = hull(g, r) - UP * (690 - 250 * ((k * 0.618) % 1))
        o = W.unit(hull(g) * 0.6 + UP * 420)
        fill(w, p, np.cross(o, BEAM + 0.1 * UP), o, (15, 13, 52), W.BLUE if k % 3 else SEA, "spray", 480, 1150)
    c = np.array([150.0, -700.0, -880.0])                                     # that is where it started: two tins, on the kitchen scales
    c = c * 1080 / np.linalg.norm(c)
    for r, m0, m1, dom in ((92.0, 2, 5, DECK), (58.0, 1, 4, SEA)):
        for m in range(m0, m1):
            ring(w, c + UP * (66 + 30.0 * m), UP, r, round(math.tau * r / 34), (11, 27), dom if m != m0 + 1 else W.BLUE, "tin")
    ring(w, c + UP * 52, UP, 112, 18, (11, 20), SKIRT, "scales", tilt=1.0)
    for i in range(-2, 3):
        fill(w, c + np.array([40.0 * i, 10, 0]), UP, X, (110, 40, 36), SKIRT, "scales")
    tube(w, [c + UP * 330, c + UP * 262 + X * 6, c + UP * 226 + X * 10], (34, 40, 30), DECK, "hair dryer", 8, 30.0)
    T.limb(w, [c + UP * 312 + X * 30, c + UP * 326 + X * 96, c + UP * 300 + X * 128], 15, SEA, 28)
    a = NOSE * 940 - BEAM * 300
    man(w, np.array([a[0], -676.0, a[2]]) * 0.96, UP, -NOSE, SEA, 1.0, ((0.3, 1.0), (0.2, 1.1)), hat=None, part="man")
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "man", "hair dryer", "tin", "scales", "limb", "fan", "pylon", "fin", "cabin", "deck", "skirt", "spray", "beach", "sea")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-200, 60, -1150], [0, -90, 0], 114),
    "tins": eye([-120, -420, -1080], [130, -560, -720], 84),
    "fans": eye([940, 420, -480], [200, 180, 60], 98),
    "underneath": eye([-1130, -330, -60], [200, -600, 160], 100),
}
PARTS = {"nucleus": "Holdstillsir", "membrane": "Dinghies", "cytoplasm": ("Catflap", "even"), "sky": "Nothingelseon"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.7},
    {"species": "Lotus", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.55},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swift", "Space", 4), ("Crane", "Space", 2), ("Beetle", "Time", 3), ("Glasscud", "Time", 3))]
HIVES = []
