"""It goes along on its toes, and the rest of it is in the air.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "onitstoes"
SEED = 3013
NAME = "The Boat Has Got Out of the Water"
DESCRIPTION = "It is a boat, and it starts off like all of the other boats, with its tummy in the water. And it goes faster, and it goes faster, and then it stands up. It really does! It gets right up out of the sea on three little legs, and you can see underneath it. And everything goes quiet, and the bumps stop. It is because it has got wings. They are only small and they are under there, and they work just the same as an aeroplane, only water is much thicker, and so you do not need very much wing. So it is flying. It is flying in the sea. It does not like the water, that is the thing, water is slow, so it has taken all of itself out except for the bit that is holding it up. And when he slows down, it sort of sits. Like my gran. Everybody goes ooh, and their tea goes along the table. There was one to France, and it hit a whale, and they had to put a noise on it to say excuse me."
SUBJECT = "a hydrofoil ferry lifted out of the water on underwater wings, struts, spray, foil lift"
ORIGIN = {
    "maker": "somebody who did not like the bumps",
    "today": "it is up, and it has all gone quiet",
    "needs": "the whale to get out of the way",
}
BOAT, WHALE, WATER = W.TEAMS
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


def build(w):
    P = lambda a, b, c: np.array([a, b, c], float)
    n = 32
    for m in range(n):                                                       # it is a boat, and it has got up out of the sea
        x = -820 + 1640 * (m + 0.5) / n
        u = (x + 820) / 1640                                                 # nose at the left
        beam = 250 * min(1, (u / 0.42) ** 0.62)
        deep = 170 * min(1, (0.25 + u / 0.5))
        for j in range(17):
            g = math.pi * (j / 16)
            z = -beam * math.cos(g)
            y = 640 + 120 * max(0, 0.3 - u) - deep * math.sin(g) ** 0.75
            nn = W.unit(P(-0.25 * (u < 0.4), -math.sin(g) - 0.05, -math.cos(g) * 1.0))
            fill(w, P(x, y, z), nn, X, ((beam * 2 + deep) / 16 * 0.86, 17, 1640 / n * 0.93), W.BLUE if j in (4, 12) or j in (0, 16) else BOAT, "tummy", 424, 1172)
        if u > 0.06:
            for j in range(-4, 5):
                z = j / 4.6 * beam
                fill(w, P(x, 652 + 120 * max(0, 0.3 - u), z), UP, X, (beam / 4.6 * 0.92, 13, 1640 / n * 0.93), W.BLUE, "deck", 424, 1172)
        if 0.24 < u < 0.90:                                                  # their tea is all on the tables
            for e in (-1, 1):
                for j in range(4):
                    win = j in (1, 2) and m % 3 != 0
                    fill(w, P(x, 686 + 46 * j, e * 190), Z * e, UP, (1640 / n * 0.93, 15, 43), W.BLUE if win else BOAT, "cabin", 424, 1172)
            for j in range(-3, 4):
                fill(w, P(x, 872, 54 * j), UP, X, (50, 15, 1640 / n * 0.93), BOAT if (j + m) % 6 else W.BLUE, "cabin", 424, 1172)
    for i in range(8):
        for j in range(-2, 3):
            fill(w, P(-210 + 38 * i, 910 + 17 * min(i, 3), 44 * j), P(-0.4, 1, 0), X, (40, 15, 35), W.BLUE if i < 2 else BOAT, "wheelhouse", 424, 1172)
    SEA = -330.0
    legs = ((-520, 0), (440, -1), (440, 1))
    for x, e in legs:                                                        # on three little legs
        zc = 190 * e if e else -0.0
        sgn = (e,) if e else (-1, 1)
        for s in sgn:
            base = P(x, 520, 150 * s)
            foot = P(x + 40, -560, 520 * s if e == 0 else 560 * s)
            for i in range(26):
                t = (i + 0.5) / 26
                q = base * (1 - t) + foot * t
                fill(w, q, Z, foot - base, (118, 32, 40), W.BLUE if i % 6 == 0 else BOAT, "legs", 424, 1172)
                fill(w, q - X * 74, X, foot - base, (18, 26, 40), WHALE, "legs", 424, 1172)
    for x in (-480, 480):                                                    # it is because it has got wings
        for k in range(-14, 15):
            z = 54 * k
            y = -575 + 3.2 * abs(k) ** 1.6 - 40 * (abs(k) > 9) * 0
            for j in range(4):
                fill(w, P(x + 42 * (j - 1.5) + 5 * abs(k), y + 10 * math.sin(math.pi * j / 3), z), P(-0.25 + 0.17 * j, 1, 0), Z, (40, 22 - 4 * j, 50), W.BLUE if j == 0 else BOAT, "wings", 424, 1172)
    for i in range(-18, 19):                                                 # that is the top of the sea
        for j in range(-18, 19):
            x, z = 60.0 * i, 60.0 * j
            y = SEA + 26 * math.sin(x / 130 + z / 330) + 18 * math.sin(z / 150 - x / 420)
            if (i * 3 + j * 5) % 11 == 0 or z < -150:                        # and this is where you can look under it
                continue
            fill(w, P(x, y, z), P(-0.2 * math.cos(x / 130 + z / 330), 1, -0.1), X, (55, 9, 56), W.BLUE if (y - SEA) > 32 else WATER, "sea", 424, 1172)
    for x, e in legs:                                                        # only a bit of it has to touch
        for s in ((e,) if e else (-1, 1)):
            for k in range(46):
                t = (k * 0.7549) % 1
                a = ((k * 0.5698) % 1 - 0.5)
                q = P(x + 60 + 400 * t, SEA + 60 + 330 * t * (1 - t) * (0.5 + 1.4 * abs(a)) * 1.5, (455 * s) + 260 * a * t)
                fill(w, q, P(0.2, 1, a), P(1, 0.9 - 1.8 * t, a), (17, 15, 40 - 14 * t), WATER if k % 3 else W.BLUE, "spray", 424, 1172)
    body = [P(-820, -640, -420), P(-600, -690, -470), P(-330, -740, -480), P(-20, -770, -480), P(290, -770, -470), P(560, -730, -450), P(760, -640, -420)]
    tube(w, body, [50, 128, 156, 150, 118, 72, 34], WHALE, "whale", 17, 46, lambda u, g: W.BLUE if math.sin(g) < -0.55 or (u < 1.2 and abs(math.sin(g)) < 0.12) else WHALE)
    for e in (-1, 1):
        for i in range(5):
            for j in range(3):
                fill(w, P(770 + 34 * i, -610 + 14 * i + 0 * j, -420 + e * (30 + 38 * i) + 30 * (j - 1)), UP, P(0.6, 0.2, e), (32, 15, 42), WHALE, "tail", 424, 1172)
        for i in range(5):
            fill(w, P(-420 + 40 * i, -800 - 22 * i, -480 + e * (130 + 34 * i)), P(0, 1, 0.3 * e), P(0.7, -0.4, e), (64 - 6 * i, 15, 44), WHALE, "tail", 424, 1172)
    for q in W.fibonacci(12):
        fill(w, P(-640, -650, -596) + q * 20, q, W.tangent_pair(q)[0], (15, 9, 15), WATER, "eye", 424, 1172)
    for m in range(4):                                                       # excuse me
        for i in range(11):
            g = 0.55 * (i / 5 - 1)
            r = 80 + 52 * m
            d = P(-math.cos(g), math.sin(g), 0)
            fill(w, P(-700, -40, -470) + d * r + P(0, 0, 0), d, P(-d[1], d[0], 0), (18, 15, 1.1 * r / 11 * 0.9 + 6), WHALE, "excuse me", 424, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "eye", "wings", "legs", "whale", "tail", "tummy", "cabin", "deck", "wheelhouse", "excuse me", "spray", "sea")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-180, -40, -1140], [0, 10, 0], 116),
    "under": eye([-760, -460, -780], [60, -160, 0], 108),
    "nose": eye([-1100, 330, -240], [0, 260, 0], 104),
    "above": eye([420, 1000, -520], [0, 260, 0], 108),
}
PARTS = {"nucleus": "Steamroller", "membrane": "Dinghies", "cytoplasm": ("Pirouette", "streams"), "sky": "Harbour"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "WaterHyacinth", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swift", "Space", 5), ("Crab", "Mass", 3), ("Lantern", "Charge", 3))]
HIVES = []
