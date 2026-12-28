"""There is nobody in there, it is only the teeth.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "onlytheteeth"
SEED = 2977
NAME = "Grandad, They Have Got Out"
DESCRIPTION = "You wind them up, and you put them on the table, and off they go. Yacketa yacketa yacketa. There is no head. There is no anything. They have got two feet, and they are pink, and they are laughing at something, and they go all the way along the table and round the marmalade, and then they fall off the end, and they are still laughing on the floor. It was a man who saw an advert for something to put your teeth in at night, and it was called a tooth garage. So then he could not stop thinking about them driving out. When they run down they stop with their mouth open, as if they were just about to tell you. My grandad has got his in a glass. They have never said anything. I do look, though."
SUBJECT = "Wind-up chattering teeth toy: clockwork false teeth, Eddy Goldfarb 1949 Yakity Yak Talking Teeth, gums, key and feet"
ORIGIN = {
    "maker": "a man who saw something called a tooth garage",
    "today": "they have got as far as the marmalade, and it is still funny",
    "needs": "winding up",
}
CLOTH, GUMS, WORKS = W.TEAMS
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

def jaw(w, c, k, top, tilt, gum, fine=1.0):
    """Half of a mouth. It is a horseshoe, and the open end is at the back. top is 1 for the upstairs one."""
    ct, st = math.cos(tilt), math.sin(tilt)
    put = lambda x, y, z: c + np.array([x, y * ct - (z - 420) * st, 420 + (z - 420) * ct + y * st]) * k
    way = lambda x, y, z: np.array([x, y * ct - z * st, z * ct + y * st])
    n = round(46 * fine)
    for i in range(n):
        g = -2.05 + 4.10 * (i + 0.5) / n
        o = np.array([math.sin(g), 0, -math.cos(g)])
        t = np.array([math.cos(g), 0, math.sin(g)])
        p = np.array([600 * math.sin(g), 0, -650 * math.cos(g) + 60])
        for m in range(5):                                                   # the gum. It is fat, and it is very pink
            a = -0.55 + 1.05 * m
            q = o * 92 * math.cos(a) + UP * top * (112 + 92 * math.sin(a))
            r = p + q
            fill(w, put(*r), way(*(o * math.cos(a) + UP * top * math.sin(a))), way(*t), (90 * k, 22 * k + 3, 2750 / n * k * 0.88), gum, "gums", 440, 1172)
    teeth = 14
    for i in range(teeth):                                                   # and the teeth. They are all the same, they came out of a machine
        g = -1.92 + 3.84 * (i + 0.5) / teeth
        o = np.array([math.sin(g), 0, -math.cos(g)])
        t = np.array([math.cos(g), 0, math.sin(g)])
        p = np.array([600 * math.sin(g), 0, -650 * math.cos(g) + 60])
        back = abs(g) > 1.15
        for m in range(3):
            for e in (-1, 1):
                for f in ((-1, 1) if back else (1,)):
                    r = p + o * (62 if not back else 62 * f) + t * e * 37 + UP * top * (26 - 46.0 * m)
                    fill(w, put(*r), way(*(o * f + t * 0.28 * e)), way(*UP), (68 * k, 24 * k + 2, 43 * k), W.BLUE, "teeth", 440, 1172)
            if m == 2:
                fill(w, put(*(p + UP * top * -92)), way(*(-UP * top)), way(*t), ((100 if back else 60) * k, 20 * k, 120 * k), W.BLUE, "teeth", 440, 1172)


def build(w):
    jaw(w, np.array([0.0, 210, 0]), 1.0, 1, -0.24, GUMS)
    jaw(w, np.array([0.0, -210, 0]), 1.0, -1, 0.10, GUMS)
    for e in (-1, 1):                                                        # the feet
        c = np.array([230.0 * e, -720.0, -330.0 - (120 if e > 0 else 0)])
        turn = W.unit(np.array([0.22 * e, 0.0 if e < 0 else 0.35, -1.0]))
        side = W.unit(np.cross(UP, turn))
        for i in range(-3, 6):
            for j in range(-2, 3):
                if (i / 5.6) ** 2 + (j / 2.7) ** 2 < 1:
                    for m in range(2):
                        fill(w, c + turn * 50 * i + side * 48 * j + UP * (40 * m), UP, turn, (45, 34, 47), WORKS if m else W.BLUE, "feet", 440, 1172)
        T.limb(w, [c + UP * 60 - turn * 70, c + UP * 210 - turn * 60], 40, WORKS, 34)
    c = np.array([905.0, -60.0, 330.0])                                      # the key. It is still going round
    for m in range(7):
        ring(w, np.array([640.0 + 40 * m, -60, 330]), X, 27, 7, (13, 36), WORKS, "key")
    for e in (-1, 1):
        for i in range(20):
            g = math.tau * i / 20
            for r in (104, 70):
                fill(w, c + X * 40 + UP * 0 + (UP * math.cos(0.5) + Z * math.sin(0.5)) * e * 122 + (X * math.cos(g) * 0.75 + (UP * math.cos(0.5) + Z * math.sin(0.5)) * math.sin(g)) * r, W.unit(np.cross(X, UP * math.cos(0.5) + Z * math.sin(0.5))), X * -math.sin(g) + UP * math.cos(g), (30, 30, 34 if r > 80 else 22), WORKS, "key", 440, 1172)
    for z, r, k in ((560.0, 190, 16), (560.0, 120, 10), (690.0, 235, 20)):   # the works
        x0 = {190: -170, 120: 150, 235: 30}[r]
        for i in range(k * 2):
            g = math.tau * i / (k * 2)
            o = X * math.cos(g) + UP * math.sin(g)
            for m, s in enumerate((1.0, 0.72, 0.44)):
                if m == 0 or i % 2 == 0:
                    fill(w, np.array([x0, -30.0, z]) + o * r * s * (1.12 if m == 0 and i % 2 else 1), Z, o, (math.tau * r * s / k * (0.42 if m == 0 else 0.8), 40, 42), WORKS if m != 1 else W.BLUE, "wheels", 440, 1172)
    for i in range(-16, 17):                                                 # the table
        for j in range(-16, 17):
            p = np.array([62.0 * i, -775.0, 62.0 * j])
            fill(w, p, UP, X, (57, 16, 57), CLOTH if (i // 2 + j // 2) % 2 else W.BLUE if (i + j) % 2 else CLOTH, "table", 480, 1160)
    j0 = np.array([-810.0, -745.0, -330.0])                                  # the marmalade
    for m in range(7):
        ring(w, j0 + UP * (24 + 46.0 * m), UP, 112 if m < 5 else 124, 16, (18, 42), WORKS if m < 5 else CLOTH, "marmalade")
    fill(w, j0 + UP * 330, UP, X, (170, 22, 170), CLOTH, "marmalade", 440, 1172)
    for i in range(16):                                                      # yacketa
        g = (0.62 + 0.13 * (i % 4)) * (1 if i % 8 < 4 else -1)
        r = 900 + 90 * (i // 8)
        fill(w, np.array([r * math.sin(g), 60 + 100 * math.sin(2.2 * i), -r * math.cos(g)]), np.array([math.sin(g), 0, -math.cos(g)]), UP + X * math.sin(2.0 * i), (13, 11, 62), CLOTH, "noise", 440, 1165)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "teeth", "gums", "feet", "limb", "key", "wheels", "marmalade", "noise", "table")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-60, 40, -1172], [0, -40, 0], 116),
    "bite": eye([-560, 60, -980], [60, 0, 0], 96),
    "key": eye([1090, 200, -160], [200, -80, 260], 100),
    "works": eye([-330, 330, 1080], [0, -80, 200], 104),
}
PARTS = {"nucleus": "Hippopotamus", "membrane": "Headoffice", "cytoplasm": ("Smile", "even"), "sky": "Jackolanterns"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.7},
    {"species": "Lotus", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.55},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Ant", "Mass", 4), ("Beetle", "Time", 3))]
HIVES = []
