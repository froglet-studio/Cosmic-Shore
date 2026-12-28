"""It goes in like a shirt, and it comes out like a letter.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "mindyourfingers"
SEED = 2985
NAME = "Mind Your Fingers, Mind Your Tie"
DESCRIPTION = "It has got two big wooden rollers, one on top of the other, and a handle on the side. And you put the wet things in there, at the front, only the edge, and somebody turns it, and it goes in, and all of the water comes out and runs into the bucket. And what comes out at the back is flat. It is as flat as paper. The shirts come out with their arms up. You have to do the buttons on the inside, or else it breaks them, and you hear them go. My great gran had one in the yard. She did the whole street on Mondays. She had very big arms. And she said, never do it in a tie. She would not say why. There is a wheel on top that you screw down to squash it more, and we put a biscuit through. And we put in a frog that was dead already. She was not cross. She just turned the handle back the other way and gave it to us."
SUBJECT = "Mangle or wringer: two wooden rollers turned by a crank handle and gears squeezing water from wet laundry, wash day Monday, shirts and sheets going through, tub and dolly, pressure screw"
ORIGIN = {
    "maker": "somebody with very big arms, on a Monday",
    "today": "there is a shirt half way through",
    "needs": "no ties",
}
ROLL, IRON, SHIRT = W.TEAMS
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


def cog(w, c, ax, r, teeth, dom, part):
    ring(w, c, ax, r, max(12, round(r / 6.5)), (24, 44), dom, part)
    ring(w, c, ax, r * 0.32, 9, (18, 44), W.BLUE, part)
    x, y = W.tangent_pair(ax)
    for i in range(teeth):
        g = math.tau * i / teeth
        o = x * math.cos(g) + y * math.sin(g)
        fill(w, c + o * (r + 32), o, ax, (r * 2.7 / teeth, 34, 42), dom, part)
    for i in range(6):
        g = math.tau * i / 6 + 0.2
        o = x * math.cos(g) + y * math.sin(g)
        fill(w, c + o * r * 0.64, ax, o, (24, 20, r * 0.44), dom, part)


def build(w):
    P = lambda a, b, c: np.array([a, b, c], float)
    for e in (-1, 1):                                                        # two big wooden rollers, and what is in between
        c = P(0, 688 * e, 0)
        for m in range(22):
            x = -588 + 56.0 * m
            for i in range(26):
                g = math.tau * (i + 0.5 * (m % 2)) / 26
                o = P(0, math.cos(g), math.sin(g))
                fill(w, c + X * x + o * 232, o, X, (50, 17, 52), W.BLUE if m in (1, 20) else ROLL, "rollers", 440, 1172)
        for s in (-1, 1):
            for r, n in ((165, 18), (95, 11)):
                ring(w, c + X * 622 * s, X, r, n, (60, 16), W.BLUE if r == 95 else ROLL, "ends")
            fill(w, c + X * 650 * s, X, UP, (62, 60, 62), IRON, "ends", 440, 1172)
    for s in (-1, 1):                                                        # the iron bit
        for m in range(30):
            y = -870 + 60.0 * m
            if abs(abs(y) - 688) < 66:
                continue
            for z in (-62, 62):
                fill(w, P(716 * s, y, z), X, UP, (74, 40, 56), IRON, "iron", 440, 1172)
        for m in range(12):
            for z in (-1, 1):
                fill(w, P(716 * s, -560 - 34 * m, z * (110 + 30 * m)), X, P(0, -34, 30 * z), (56, 40, 42), IRON, "iron", 440, 1172)
    for m in range(5):                                                       # you screw that down to squash it more
        ring(w, UP * (966 + 26.0 * m), UP, 46, 9, (14, 23), W.BLUE if m % 2 else IRON, "screw")
    ring(w, UP * 1108, UP, 150, 26, (26, 26), SHIRT, "screw")
    for i in range(4):
        o = P(math.cos(math.pi * i / 2), 0, math.sin(math.pi * i / 2))
        fill(w, UP * 1108 + o * 92, UP, o, (24, 18, 84), SHIRT, "screw", 440, 1172)
    cog(w, P(800, 500, -330), X, 205, 16, IRON, "cogs")
    cog(w, P(800, 40, -330), X, 205, 16, SHIRT, "cogs")
    a = P(860, 40, -330)                                                     # and that is the handle
    for i in range(7):
        fill(w, a + P(0, -36, -20) * i * 1.0 + P(20, -20, 0), X, P(0, -36, -20), (40, 26, 38), W.BLUE, "handle", 440, 1172)

    def flat(s, t):                                                          # what comes out is as flat as paper
        y = -26 - 560 * t ** 1.5
        return P(s, y, -436 - 560 * t)
    for i in range(-15, 16):
        for j in range(24):
            s, t = 40.0 * i, (j + 0.5) / 24
            body = abs(s) < 262
            sleeve = 0.62 < t < 0.90 and abs(s) < 610 - 700 * abs(t - 0.76)
            neck = t > 0.90 and abs(s) < 92
            if not (body and t < 0.95 or sleeve) or neck:
                continue
            q = flat(s, t)
            d = W.unit(flat(s, t + 0.01) - q)
            n = W.unit(np.cross(d, X))
            n = n if n[1] > 0 else -n
            edge = abs(s) > 236 and t < 0.62 or t > 0.90
            fill(w, q, n, d, (37, 15, 30), W.BLUE if edge else SHIRT, "shirt", 424, 1160)
            if i == 0 and j % 4 == 2:
                ring(w, q + n * 24, n, 20, 7, (9, 13), IRON, "buttons")
            if 3 <= i <= 5 and 13 <= j <= 16:
                fill(w, q + n * 22, n, d, (36, 13, 29), IRON, "pocket", 440, 1160)

    for i in range(-9, 10):                                                  # and that is what went in
        for j in range(17):
            t = j / 16
            s = 46.0 * i * (1 - 0.35 * t)
            q = P(s, -40 - 800 * t ** 1.3 + 0 * s, 440 + 300 * math.sin(t * 2.2) + 46 * math.sin(i * 1.3) * t)
            fill(w, q, P(0.5 * math.cos(i * 1.3), 0.3, 1), P(0, -1, 0.35), (41, 15, 46), ROLL if (i + 9) % 5 == 0 else SHIRT, "wet", 424, 1160)
    for m in range(5):                                                       # the tub
        ring(w, P(0, -770 - 46.0 * m, 560), UP, 330 - 9 * m, 40, (20, 42), W.BLUE if m == 1 else IRON, "tub")
    for k in range(64):                                                      # and all of the water comes out
        x = -540 + 1080 * ((k * 0.7549) % 1)
        y = -470 - 560 * ((k * 0.5698) % 1)
        fill(w, P(x, y, -270 - 60 * math.sin(k)), Z, UP, (15, 15, 40), ROLL, "drips", 440, 1160)
    G = -900.0
    for i in range(-10, 11):
        for j in range(-10, 11):
            p = P(58 * i, G - 40, 58 * j)
            if math.hypot(p[0], p[2] - 560) > 345:
                fill(w, p, UP, X, (53, 14, 53), ROLL if (i // 2 + j) % 2 else W.BLUE, "yard", 600, 1160)
    man(w, P(560, G, -470), UP, P(0.8, 0, 0.5), IRON, 1.7, ((0.9, 0.7), (0.9, 0.5)), 0.3, hat=SHIRT, part="great gran")
    for x in (-420, -250):
        beast(w, P(x, G, -520), UP, P(1, 0, -0.5), ROLL, 0.0001 + 0.9, 40, (30, 30), 22, 22, part="nobody") if False else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "buttons", "pocket", "shirt", "cogs", "handle", "rollers", "ends", "iron", "screw", "wet", "tub", "great gran", "limb", "drips", "yard")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-420, 130, -1060], [0, -70, 0], 112),
    "shirt": eye([-120, 220, -1130], [0, -280, -560], 100),
    "gran": eye([1010, 40, -330], [200, -260, -330], 104),
    "behind": eye([-520, -120, 1020], [0, -300, 200], 110),
}
PARTS = {"nucleus": "Samurai", "membrane": "Steam", "cytoplasm": ("Washday", "streams"), "sky": "Coal"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.7},
    {"species": "WaterHyacinth", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 4), ("Beetle", "Time", 3), ("Ant", "Mass", 2))]
HIVES = []
