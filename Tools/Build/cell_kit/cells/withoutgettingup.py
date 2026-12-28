"""It is ten to seven, and something has started to bubble.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "withoutgettingup"
SEED = 2974
NAME = "It Makes the Tea While You Are Asleep"
DESCRIPTION = "It is a clock and it is a kettle and it is a lamp. You fill it up when you go to bed. And in the morning, before it wakes you up, it starts to boil, all by itself, in the dark. And there is a pipe, and when it is boiling the steam pushes all the water along the pipe and into the pot. So then the kettle is lighter, and it tips up, and that is what turns the lamp on, and that is what does the bell. So the tea has already happened. You do not even have to get your arm cold. The first ones did it with a match. There was a clock that struck a match next to your bed, while you were asleep, with nobody looking. My nan has got one, and she wakes up before it, so that she can listen to it."
SUBJECT = "The Teasmade: an automatic bedside tea maker, alarm clock, kettle that siphons boiling water into a teapot and tips a switch, 1892 clockmaker with a match, 1933 Goblin"
ORIGIN = {
    "maker": "a man who did not want to get his arm cold",
    "today": "it is ten to seven, and it has started without anybody",
    "needs": "you to fill it up when you go to bed",
}
QUILT, CHINA, WARM = W.TEAMS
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

TABLE = -500.0


def pot(w, c, sizes, step, dom, part, trim):
    for m, r in enumerate(sizes):
        n = max(7, round(math.tau * r / 44))
        for i in range(n):
            g = math.tau * (i + 0.5 * (m % 2)) / n
            o = np.array([math.cos(g), 0, math.sin(g)])
            fill(w, c + UP * step * (m + 0.5) + o * r, o, UP, (math.tau * r / n * 0.88, 17, step * 0.88), trim if m == len(sizes) - 2 else dom, part, 440, 1172)


def build(w):
    F = -Z
    for r, d, tall in ((468.0, CHINA, 46), (424.0, W.BLUE, 30)):             # its face
        n = round(math.tau * r / 46)
        for i in range(n):
            g = math.tau * (i + 0.5) / n
            o = X * math.cos(g) + UP * math.sin(g)
            for z in ((-120, -64, -8, 48) if r > 450 else (-150,)):
                fill(w, o * r + Z * z, o, Z, (math.tau * r / n * 0.88, 22, 50) if r > 450 else (math.tau * r / n * 0.88, 16, 30), d, "clock", 430, 1172)
    for h in range(12):                                                      # it has got all its numbers
        g = math.pi / 2 - math.tau * h / 12
        o = X * math.cos(g) + UP * math.sin(g)
        for k in range(3 if h % 3 == 0 else 2):
            fill(w, o * (385 - 42 * k) - Z * (285 + 40 * k), F, o, (30 if h % 3 == 0 else 17, 18, 39), WARM, "numbers", 430, 1172)
    for g, long, wide in ((math.pi / 2 - math.tau * (6 + 50 / 60) / 12, 5, 34), (math.pi / 2 - math.tau * 50 / 60, 8, 22)):
        o = X * math.cos(g) + UP * math.sin(g)                               # ten to seven
        for k in range(long):
            fill(w, o * (20 + 41.0 * k) - Z * (468 - 3 * k), F, o, (wide - 1.5 * k, 16, 38), QUILT, "hands", 430, 1172)
    c = np.array([-740.0, TABLE + 30, -60.0])                                # the kettle is on that side
    pot(w, c, (150, 176, 190, 192, 184, 166, 138), 44.0, WARM, "kettle", W.BLUE)
    for m in range(3):
        ring(w, c + UP * (318 + 24 * m), UP, 104 - 38 * m, max(5, 15 - 5 * m), (15, 38), WARM, "kettle", tilt=1.6)
    for i in range(24):                                                      # and it is boiling
        q = c + np.array([110 * math.cos(2.4 * i), 40 + 230 * ((i * 0.618) % 1), 110 * math.sin(2.4 * i)])
        fill(w, q, UP, X, (17, 17, 17), W.BLUE, "bubbles", 440, 1172)
    t = np.array([740.0, TABLE + 30, -60.0])                                 # and the pot is on this side
    pot(w, t, (126, 172, 196, 200, 186, 152, 112), 40.0, CHINA, "teapot", WARM)
    for m in range(3):
        ring(w, t + UP * (292 + 20 * m), UP, 84 - 34 * m, max(5, 13 - 4 * m), (14, 34), CHINA, "teapot", tilt=1.5)
    tube(w, [t + np.array(p, float) for p in ((-150, 90, -90), (-230, 140, -140), (-262, 250, -170))], (46, 34, 24), CHINA, "spout", 8, 32.0)
    tube(w, [t + np.array(p, float) for p in ((170, 220, 60), (290, 230, 70), (280, 90, 70), (178, 70, 60))], (22, 24, 24, 22), CHINA, "handle", 6, 32.0)
    tube(w, [c + UP * 330 + X * 20, c + UP * 520 + X * 40, (-420, 480, -40), (0, 610, -30), (420, 480, -40), t + UP * 500 - X * 30, t + UP * 345], (26, 28, 28, 28, 28, 28, 26), WARM, "pipe", 8, 40.0, lambda u, g: W.BLUE if int(u * 5) % 5 == 0 else WARM)
    for e in (-1, 1):                                                        # two little lamps
        l = np.array([330.0 * e, 640.0, 160.0])
        for m in range(6):
            ring(w, l + UP * 34.0 * m, UP, 152 - 15 * m, round((152 - 15 * m) / 7), (16, 34), QUILT if m % 5 else W.BLUE, "lamp", tilt=0.45)
        for q in W.fibonacci(16):
            fill(w, l - UP * 12 + q * 38, q, W.tangent_pair(q)[0], (24, 12, 24), WARM, "bulb", 440, 1172)
        for m in range(5):
            fill(w, l - UP * (62 + 36.0 * m) - X * e * 6 * m, X, UP, (24, 24, 33), CHINA, "lamp", 440, 1172)
    for i in range(-18, 19):                                                 # what it is all standing on
        for j in range(-4, 6):
            fill(w, np.array([57.0 * i, TABLE, 54.0 * j]), UP, X, (50, 11, 53), CHINA if j not in (-4, 5) else WARM, "table", 440, 1172)
    fx = lambda x, z: -690 + 105 * math.exp(-((x + 60) / 210) ** 2) * (1 if z < -330 else 0) + 14 * math.sin(x / 70 + z / 110)
    for i in range(-14, 15):                                                 # and that is my nan, under there. She is awake
        for j in range(-18, -8):
            x, z = 58.0 * i, 56.0 * j
            a = np.array([1.0, (fx(x + 5, z) - fx(x - 5, z)) / 10, 0])
            d = (QUILT, WARM, CHINA, QUILT)[(i // 3 + 2 * (j // 3)) % 4]
            fill(w, np.array([x, fx(x, z), z]), np.array([-a[1], 1.0, 0]), Z, (52, 15, 52), d if i % 3 and j % 3 else W.BLUE if (i + j) % 2 else d, "quilt", 455, 1165)
    h = np.array([-60.0, -565.0, -430.0])
    for i in range(-3, 4):
        for j in range(-2, 2):
            fill(w, h + np.array([48.0 * i, -46 + 0.0, 48.0 * j + 20]), UP, X, (45, 24, 45), W.BLUE, "pillow", 440, 1172)
    for q in W.fibonacci(46):
        fill(w, h + np.array([q[0] * 58, 26 + q[1] * 52, q[2] * 58]), q, W.tangent_pair(q)[0], (24, 13, 24), W.BLUE if q[2] < -0.1 and q[1] < 0.5 else QUILT, "nan", 440, 1172)
    for e in (-1, 1):
        fill(w, h + np.array([22.0 * e, 36, -60]), F, UP, (15, 14, 17), QUILT, "her eyes", 440, 1172)
        for k in range(2):
            fill(w, h + np.array([30.0 * e, 8, -58]) + np.array([12.0 * e * k, 7 * k, 0]), F, X, (8, 12, 14), WARM, "her eyes", 440, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "hands", "numbers", "her eyes", "nan", "pillow", "clock", "spout", "handle", "pipe", "bulb", "kettle", "teapot", "bubbles", "lamp", "table", "quilt")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 60, -1168], [0, -40, 0], 114),
    "nan": eye([240, -330, -1040], [-80, -560, -380], 84),
    "kettle": eye([-560, 260, -960], [-660, -160, 0], 92),
    "behind": eye([420, 330, 1050], [-40, 0, 0], 106),
}
PARTS = {"nucleus": "Itisanutroast", "membrane": "Steam", "cytoplasm": ("Teacup", "even"), "sky": "Geysers"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.7},
    {"species": "Lotus", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.55},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 4), ("Butterfly", "Time", 3), ("Beetle", "Time", 3))]
HIVES = []
