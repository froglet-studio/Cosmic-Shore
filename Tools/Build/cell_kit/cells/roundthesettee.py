"""He is going to be late, and he has only got to the corner of the settee.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "roundthesettee"
SEED = 2964
NAME = "It Goes Behind the Settee and Then It Comes Back"
DESCRIPTION = "It starts at the station, and it goes round the leg of the table, and it goes behind the settee, where there is a mountain. He made the mountain out of newspaper. There are nineteen people on the platform and they have been waiting since before I was born. There is a cow, and it is bigger than the bus. He does all the times. There is a proper timetable, and if it is late then he writes it down in the book. You are allowed to do the signal. You are not allowed to do the crash. And you put your head right down on the carpet with one eye shut, and it comes round the corner, and it is a train. It is a real one. It is coming right at you."
SUBJECT = "A model railway in the living room: train set track loop, papier mache tunnel, tiny platform figures, signal box, engine seen at eye level"
ORIGIN = {
    "maker": "somebody's dad, over eleven years",
    "today": "it has just come out from behind the settee, and it is on time",
    "needs": "you to put your head right down and shut one eye",
}
CARPET, HIM, TRAIN = W.TEAMS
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

FLOOR = -520.0
A, B = 940.0, 860.0                                                          # how long the loop is, and how wide


def way(g):
    """Where the rails are, which way they go, and which way is out."""
    p = np.array([A * math.sin(g), FLOOR + 34, -B * math.cos(g)])
    t = W.unit(np.array([A * math.cos(g), 0, B * math.sin(g)]))
    return p, t, W.unit(np.cross(t, UP) if np.cross(t, UP) @ p > 0 else -np.cross(t, UP))


def box(w, c, t, o, long, wide, tall, dom, part, roof=None):
    """One coach. It has windows down both sides."""
    n = round(long / 40)
    for i in range(n):
        a = c + t * (long * (i + 0.5) / n - long / 2)
        for e in (-1, 1):
            for m in range(3):
                fill(w, a + o * e * wide / 2 + UP * (tall * (m + 0.5) / 3), o, t, (tall / 3 * 0.88, 14, long / n * 0.88), W.BLUE if m == 1 and 0 < i < n - 1 else dom, part, 440, 1172)
        for e in (-1, 0, 1):
            fill(w, a + o * e * wide * 0.32 + UP * (tall + 12 - 9 * abs(e)), UP + o * 0.5 * e, t, (wide * 0.32, 13, long / n * 0.9), roof if roof is not None else dom, part, 440, 1172)
    for s in (-1, 1):
        fill(w, c + t * s * long / 2 + UP * tall * 0.5, t, UP, (wide * 0.8, 14, tall * 0.9), dom, part, 440, 1172)
    for i in (-0.34, 0.34):
        for e in (-1, 1):
            for k in range(6):
                g = math.tau * k / 6
                fill(w, c + t * (i * long + 17 * math.cos(g)) + o * e * wide * 0.42 + UP * (-16 + 17 * math.sin(g)), o, t, (15, 11, 15), W.BLUE, part, 440, 1172)


def build(w):
    n = 116
    for i in range(n):                                                       # the rails
        p, t, o = way(math.tau * i / n)
        fill(w, p - UP * 22, UP, o, (22, 12, 116), HIM if i % 2 else TRAIN, "sleeper", 440, 1172)
        for e in (-1, 1):
            fill(w, p + o * e * 36, UP, t, (12, 16, math.tau * 900 / n * 0.94), W.BLUE, "rail", 440, 1172)
    for k in range(6):                                                       # the coaches, and then the engine on the front
        p, t, o = way(-0.78 - 0.245 * k)
        if k:
            box(w, p + UP * 34, t, o, 190, 84, 86, TRAIN, "coach", HIM if k % 2 else TRAIN)
        else:
            t = -t if False else t
            for m in range(6):                                               # the boiler
                ring(w, p + t * (10 + 27.0 * m) + UP * 74, t, 43, 9, (14, 24), TRAIN if m not in (1, 4) else W.BLUE, "engine")
            fill(w, p + t * 160 + UP * 74, t, UP, (58, 14, 58), W.BLUE, "engine", 440, 1172)
            box(w, p - t * 62 + UP * 34, t, o, 100, 96, 118, TRAIN, "engine", HIM)
            for m in range(3):
                ring(w, p + t * 124 + UP * (132 + 24 * m), UP, 17 + 4 * m, 7, (10, 21), TRAIN if m < 2 else W.BLUE, "chimney")
            ring(w, p + t * 66 + UP * 128, UP, 19, 7, (10, 20), W.BLUE, "chimney")
            for m in range(17):                                              # and the steam
                q = p + t * (112 - 27.0 * m) + UP * (226 + 118 * (m / 16) ** 0.7) + o * 20 * math.sin(m)
                for v in W.fibonacci(7):
                    fill(w, q + v * (15 + 2.3 * m), v, W.tangent_pair(v)[0], (15 + 1.3 * m, 8, 15 + 1.3 * m), W.BLUE, "steam", 440, 1172)
    # him. He is lying on the carpet with one eye shut
    F = np.array([0.0, 0.0, -1.0])
    for e in (-1, 1):
        c = np.array([168.0 * e, 60.0, -425.0])
        n0 = W.unit(c)
        x, y = W.unit(np.cross(UP, n0)), None
        y = np.cross(n0, x)
        if e > 0:                                                            # this one is looking
            for r, d in ((92, HIM), (62, W.BLUE), (30, HIM)):
                m = max(6, round(math.tau * r / 27))
                for i in range(m):
                    g = math.tau * i / m
                    fill(w, c * 1.04 + (x * math.cos(g) + y * math.sin(g)) * r, n0, -x * math.sin(g) + y * math.cos(g), (24, 20, math.tau * r / m * 0.88), d, "eye", 430, 1172)
        else:                                                                # and this one is not
            for i in range(9):
                u = (i - 4) / 4
                fill(w, c * 1.04 + x * 88 * u + y * (-30 + 30 * u * u), n0, x + y * 0.7 * u, (24, 20, 22), HIM, "eye", 430, 1172)
                if i % 2 == 0:
                    fill(w, c * 1.05 + x * 100 * u + y * (-66 + 20 * u * u), n0, y - x * 0.5 * u, (11, 12, 32), HIM, "eye", 430, 1172)
        for i in range(8):                                                   # eyebrows
            u = (i - 3.5) / 3.5
            fill(w, c * 1.05 + x * 100 * u + y * ((150 if e > 0 else 92) - 22 * u * u), n0, x - y * 0.4 * u, (30, 20, 27), CARPET, "brow", 430, 1172)
        a = np.array([452.0 * e, -30.0, -20.0])                               # ears
        for i in range(12):
            g = -1.9 + 3.8 * i / 11
            for r, d in ((86, HIM), (54, HIM)):
                fill(w, a + X * e * (24 if r > 60 else 10) + UP * r * math.sin(g) + (Z * 0.75 + X * e * 0.66) * r * (0.1 + 0.8 * math.cos(g)), X * e - Z * 0.5, UP * math.cos(g), (30, 18, 26), d, "ear", 430, 1172)
    for i in range(4):
        for k in range(8):
            g = math.tau * k / 8
            r = 24 + 13.0 * i
            fill(w, np.array([r * math.cos(g), 10 - 34.0 * i, -455 - 22.0 * i]) + UP * r * 0.5 * math.sin(g), F + np.array([math.cos(g), math.sin(g), 0]), UP, (22, 12, 32), HIM, "nose", 430, 1172)
    for i in range(15):                                                      # and he is very pleased
        u = (i - 7) / 7
        c = np.array([195 * u, -235 + 75 * u * u, 0.0])
        c[2] = -math.sqrt(max(0.0, 452.0 ** 2 - c[0] ** 2 - c[1] ** 2))
        fill(w, c, c, X + UP * 0.75 * u, (26, 20, 27), HIM, "mouth", 430, 1172)
    for i in range(260):                                                     # hair. It has not been brushed
        g = i * W.GOLDEN
        y = 0.30 + 0.70 * ((i * 0.7549) % 1)
        v = np.array([math.sqrt(1 - y * y) * math.cos(g), y, math.sqrt(1 - y * y) * math.sin(g)])
        if v[2] < -0.42 and v[1] < 0.74:
            continue
        s = W.unit(np.cross(v, np.array([0.2, 1.0, 0.35])))
        for m in range(3):
            fill(w, v * (446 + 34 * m) + s * 25 * m * m, s if m == 2 else v, np.cross(v, s) + v * 0.5 + s * 0.4 * m, (30 - 6 * m, 8, 64 - 12 * m), CARPET, "hair", 430, 1172)
    for i in range(25):                                                      # the settee
        for j in range(12):
            x, y = 58.0 * (i - 12), -470 + 56.0 * j
            z = 800 + 40 * math.cos(x / 58 / 12 * math.pi * 3) - 0.0002 * x * x + (30 if j > 9 else 0)
            fill(w, np.array([x, y, z]), Z + 0.12 * UP, X, (51, 26, 54), TRAIN if j != 5 else W.BLUE, "settee", 455, 1165)
    for m in range(8):                                                       # the mountain. It is made out of newspaper
        r = 215 * (1 - m / 8.2) ** 0.8
        k = max(5, round(math.tau * r / 54))
        for i in range(k):
            g = math.tau * (i + 0.5 * (m % 2)) / k
            o = np.array([math.cos(g), 0, math.sin(g)])
            p = np.array([-800.0, FLOOR + 24 + 52.0 * m, 270.0]) + o * r * (1 + 0.10 * math.sin(3 * g + m))
            q, t, _ = way(math.atan2(p[0] / A, -p[2] / B))
            if m < 4 and np.linalg.norm((p - q)[[0, 2]]) < 78 - 10 * max(0, m - 1):
                continue
            fill(w, p, o + UP * 0.7, UP - o * 0.7, (math.tau * r / k * 0.9, 11, 56), CARPET if m < 6 else W.BLUE, "mountain", 440, 1172)
    for i in range(13):                                                      # the platform, and everybody on it
        p, t, o = way(0.42 + 0.052 * i)
        for m in (0, 1):
            fill(w, p - o * (92 + 48 * m) + UP * 14, UP, t, (44, 34, 44), TRAIN if m else W.BLUE, "platform", 440, 1172)
        if i % 2 == 0:
            man(w, p - o * 124 + UP * 34, UP, o, HIM if i % 4 else CARPET, 0.52, ((0.1, 0.0), (0.1, 0.9 if i == 4 else 0.0)), hat=TRAIN if i % 3 == 0 else None, part="people")
    for i in range(-18, 19):                                                 # the carpet
        for j in range(-18, 19):
            p = np.array([58.0 * i, FLOOR - 14, 58.0 * j])
            r = math.hypot(p[0], p[2])
            fill(w, p, UP, X, (53, 6, 53), HIM if abs(max(abs(i), abs(j)) - 9) < 1 or (i % 6 == 0 and j % 6 == 0) else CARPET, "carpet", 520, 1160)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "eye", "brow", "nose", "mouth", "ear", "hair", "people", "limb", "chimney", "engine", "coach", "steam", "rail", "sleeper", "platform", "mountain", "settee", "carpet")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 0, -1165], [0, -30, 0], 114),
    "train": eye([-560, -330, -1010], [-760, -430, -300], 88),
    "station": eye([880, -260, -700], [420, -440, -560], 92),
    "over": eye([420, 760, -800], [-60, -160, 0], 104),
}
PARTS = {"nucleus": "Paintedwagon", "membrane": "Rails", "cytoplasm": ("Button", "even"), "sky": "Tallclocks"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.7},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Beetle", "Time", 3), ("Ant", "Mass", 3), ("Moth", "Space", 3))]
HIVES = []
