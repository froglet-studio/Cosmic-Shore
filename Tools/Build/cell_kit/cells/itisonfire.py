"""It is on fire, and they are bringing it in.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itisonfire"
SEED = 2996
NAME = "I Got the Sixpence and I Swallowed It"
DESCRIPTION = "They turn all the lights off. And then she comes in, and it is on fire. It is blue. It goes all down the sides and round the plate, and it does not burn anything, it only looks as if it does. There is a bit of holly on the top and that has caught. And everybody says ooh. She made it in October. Everybody in the house has to stir it, and you have to go the same way round as the sun, and you do a wish, and you are not allowed to say. And then it was in a bowl with a cloth on, and it was in the cupboard under the stairs for all of that time, by itself, in the dark, getting blacker. And there is a sixpence in there. It is the same one. It was my great gran's. Whoever gets it is lucky, and then you have to give it back. I had it in my mouth, and I thought, there it is, and I was so pleased that I went gulp."
SUBJECT = "Christmas pudding, plum pudding: a round dark steamed pudding alight with blue brandy flames, holly sprig on top, silver sixpence hidden inside, currants, stir-up Sunday, pudding cloth, dark dining room"
ORIGIN = {
    "maker": "everybody in the house, stirring the same way as the sun",
    "today": "all the lights are off, and it is alight",
    "needs": "a cupboard under the stairs, since October",
}
FIRE, PUDDING, GOLD = W.TEAMS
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
    CUT = 0.62                                                               # somebody has had the first slice
    ahead = -math.pi / 2 - 0.12
    gone = lambda q: abs((math.atan2(q[2], q[0]) - ahead + math.pi) % math.tau - math.pi) < CUT and q[1] > -0.92
    R = P(590, 540, 590)
    for k, q in enumerate(W.fibonacci(620)):
        if gone(q):
            continue
        cream = q[1] > 0.50 + 0.17 * math.sin(5 * math.atan2(q[2], q[0])) + 0.08 * math.sin(11 * math.atan2(q[2], q[0]))
        p = q * R * (1.045 if cream else 1.0)
        n = W.unit(q / R)
        fill(w, p, n, W.tangent_pair(n)[0], (66, 26 if cream else 20, 66), W.BLUE if cream else PUDDING, "cream" if cream else "pudding", 424, 1160)
        if not cream and k % 5 == 0:
            fill(w, q * R + n * 24, n, W.tangent_pair(n)[1], (26, 22, 34), GOLD, "currants", 424, 1160)
    for e in (-1, 1):                                                        # the cut side, and what is in it
        a = ahead + e * CUT
        o = P(math.cos(a), 0, math.sin(a))
        side = P(-math.sin(a), 0, math.cos(a)) * -e
        for i in range(-10, 11):
            for j in range(0, 13):
                y, r = 50.0 * i, 24 + 50.0 * j
                if (r / 560) ** 2 + (y / 515) ** 2 > 1 or math.hypot(r, y) < 436:
                    continue
                fruit = (i * 7 + j * 5) % 6 == 0
                fill(w, o * r + UP * y, side, o, (45, 16, 45), GOLD if fruit else PUDDING, "inside", 420, 1160)
        for i in range(30):
            g = -math.pi / 2 + math.pi * (i + 0.5) / 30
            fill(w, o * 588 * math.cos(g) + UP * 540 * math.sin(g), side, -o * math.sin(g) + UP * math.cos(g), (24, 30, 56), W.BLUE, "crumbs", 424, 1160)
    c = P(150, -330, -470)                                                   # there it is. It is the same one
    tilt = W.unit(P(-0.25, 0.35, -1))
    x, y = W.tangent_pair(tilt)
    ring(w, c, tilt, 70, 18, (22, 22), GOLD, "sixpence")
    for i in range(-2, 3):
        for j in range(-2, 3):
            if math.hypot(i, j) < 2.4:
                fill(w, c + x * 25 * i + y * 25 * j, tilt, x, (23, 14, 23), W.BLUE if (i, j) in ((0, 0), (0, 1), (1, 0), (0, -1)) else GOLD, "sixpence", 424, 1172)
    for k in range(3):                                                       # there is a bit of holly on the top, and that has caught
        a = 2.1 * k + 0.5
        d = P(math.cos(a), 0.24, math.sin(a))
        s = W.unit(np.cross(UP, d))
        for i in range(8):
            wide = 88 * math.sin(math.pi * (i + 0.8) / 8.6) * (1.25 if i % 2 else 0.8)
            for e in (-1, 1):
                fill(w, UP * (628 + 30 * math.sin(i * 0.5)) + d * (66 + 40 * i) + s * e * wide * 0.52, UP + 0.4 * s * e, d, (wide * 0.96, 16, 37), W.BLUE if i == 7 else FIRE, "holly", 424, 1172)
    for k in range(4):
        b = UP * 672 + P(46 * math.cos(1.57 * k), 0 if k else 40, 46 * math.sin(1.57 * k))
        for q in W.fibonacci(18):
            fill(w, b + q * 40, q, W.tangent_pair(q)[0], (24, 13, 24), GOLD, "berries", 424, 1172)
    for k in range(34):                                                      # it is on fire. It is blue, and it does not burn anything
        a = W.GOLDEN * k
        q = P(math.cos(a), 0, math.sin(a))
        if gone(q):
            continue
        y0 = -430 + 620 * ((k * 0.7549) % 1)
        tall = 5 + k % 4
        for i in range(tall):
            u = i / tall
            y = y0 + 58 * i
            r = 590 * math.sqrt(max(0.12, 1 - (min(abs(y), 520) / 545.0) ** 2)) + 74 + 20 * math.sin(2.1 * i + k)
            wob = 0.05 * math.sin(1.4 * i + 2 * k)
            o = P(math.cos(a + wob), 0, math.sin(a + wob))
            fill(w, o * r + UP * y, o, UP + 0.3 * math.cos(1.4 * i + 2 * k) * P(-o[2], 0, o[0]), (62 * math.sin(math.pi * (u * 0.8 + 0.2)) + 8, 14, 55), W.BLUE if i == 0 else FIRE, "fire", 424, 1172)
    for m in range(6):                                                       # and all round the plate
        r = 440 + 76 * m
        n = round(math.tau * r / 74)
        for i in range(n):
            g = math.tau * i / n
            fill(w, P(r * math.cos(g), -590 + (0, 0, 0, 10, 34, 66)[m], r * math.sin(g)), UP - 0.4 * (m > 3) * P(math.cos(g), 0, math.sin(g)), P(math.cos(g), 0, math.sin(g)), (math.tau * r / n * 0.9, 20, 70), GOLD if m == 5 or (m == 3 and i % 2) else W.BLUE, "plate", 424, 1172)
            if m == 3 and i % 2 == 0 and not abs((g - ahead + math.pi) % math.tau - math.pi) < 0.5:
                for h in range(3):
                    fill(w, P(r * math.cos(g), -552 + 46 * h, r * math.sin(g)), P(math.cos(g), 0, math.sin(g)), UP, (40 - 12 * h, 14, 43), FIRE, "fire", 424, 1172)
    G = -985.0
    for m in range(4):
        ring(w, UP * (-646 - 56 * m), UP, 250 - 36 * m if m < 2 else 180 + 40 * (m - 2), 24, (24, 52), PUDDING if m % 2 else GOLD, "stand")
    for i in range(-10, 11):
        for j in range(-10, 11):
            p = P(58 * i, G + 95, 58 * j)
            if math.hypot(p[0], p[2]) > 200:
                fill(w, p, UP, X, (53, 14, 53), (PUDDING if (i + j) % 2 else W.BLUE) if max(abs(i), abs(j)) < 8 else FIRE, "table", 600, 1172)
    for k in range(8):                                                       # and everybody says ooh
        g = 0.39 + math.tau * k / 8
        c = P(735 * math.cos(g), G + 100, 735 * math.sin(g))
        man(w, c, UP, -c * P(1, 0, 1), (GOLD, FIRE, PUDDING)[k % 3], 0.94, ((0.6, 0.7), (0.6, 0.7)) if k % 2 else ((0.5, 0.1), (0.5, 0.1)), hat=GOLD if k % 3 else FIRE, part="everybody")
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "sixpence", "berries", "holly", "crumbs", "currants", "cream", "inside", "pudding", "plate", "fire", "everybody", "limb", "stand", "table")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([60, 200, -1125], [0, -30, 0], 116),
    "slice": eye([-330, -160, -1060], [40, -100, 0], 92),
    "holly": eye([560, 860, -480], [0, 300, 0], 104),
    "table": eye([-880, -480, 480], [0, -200, 0], 110),
}
PARTS = {"nucleus": "Catherinewheel", "membrane": "Goldenallover", "cytoplasm": ("Spark", "even"), "sky": "Hearth"}
FLORA = [
    {"species": "OldManCactus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SpiralAloe", "element": "Space", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "DevilsClaw", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Stapelia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Chameleon", "Space", 2), ("Cordylus", "Charge", 4), ("Armadillo", "Mass", 4), ("FrilledLizard", "Charge", 4), ("Warthog", "Time", 4))]
HIVES = []
