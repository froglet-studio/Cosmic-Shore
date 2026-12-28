"""The water is going uphill, and nobody is carrying it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "upthescrew"
SEED = 2956
NAME = "You Only Have to Keep Turning"
DESCRIPTION = "Water will not go up. You can ask it. But if you have got a screw, a very big one, inside a pipe, and you put the bottom in the river and lean it over, then the water gets in the first bit and it thinks that it is going down. It is always going down. It runs down to the bottom of its bit, and all the time the bit is going up. So it goes down all the way to the top. A king had a boat that was so big that it leaked, and somebody had to sort that out, and he was having a bath at the time, I think. They still have them. There is one at the sewage works, and there is one that goes the other way round and does the lights, and fish can go down it. They come out a bit surprised."
SUBJECT = "The Archimedes screw: a helical screw in an inclined cylinder raising water in pockets, irrigation, bilge pump for the ship Syracusia, screw turbines that fish pass through"
ORIGIN = {
    "maker": "somebody who was having a bath, for a king whose boat leaked",
    "today": "there are five lots of water on their way up, and two fish on their way down",
    "needs": "you to keep turning, that is all",
}
WATER, PIPE, SCREW = W.TEAMS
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

AX = W.unit(np.array([0.80, 0.60, 0.0]))                                     # which way it leans
SIDE = Z
OVER = np.cross(SIDE, AX) * (1 if np.cross(SIDE, AX)[1] > 0 else -1)
TURNS, LONG = 4.6, 1560.0


def on(s, g, r):
    """s is how far up it, g is how far round, from nought at the bottom."""
    return AX * s + (-OVER * math.cos(g) + SIDE * math.sin(g)) * r


def build(w):
    n = 200
    for i in range(n):                                                       # the screw. It is all one piece
        t = (i + 0.5) / n
        s = -LONG / 2 + LONG * t
        g = math.tau * TURNS * t
        o = on(0, g, 1.0)
        along = on(0, g + math.pi / 2, 1.0) * math.tau * TURNS / LONG
        for m in range(5):
            r = 472.0 + 58 * m
            if r * r + s * s > 1150 ** 2:
                continue
            d = W.unit(along * r + AX)
            fill(w, AX * s + o * r, np.cross(d, o), o, (math.tau * TURNS * r / n * 1.02, 15, 52), SCREW if m < 4 or i % 5 else W.BLUE, "screw", 440)
    for k in range(5):                                                       # every bit of water is sitting in the lowest place it can find
        for i in range(-7, 8):
            for j in range(-6, 7):
                g = j * 0.155
                s = -LONG / 2 + LONG * ((k + 0.42) / TURNS) + LONG / TURNS * (g / math.tau)
                q = AX * s - OVER * 566 + SIDE * 78.0 * j * 0.8 + X * 34.0 * i
                q = np.array([q[0], q[1] + 10 * math.sin(i + j), q[2]])
                u = q @ AX
                r = np.linalg.norm(q - AX * u)
                half = LONG / TURNS * 0.36
                if 470 < r < 726 and abs(u - s) < half:
                    fill(w, q, UP + 0.15 * X * math.cos(i + j), Z, (30, 15, 57), WATER if (i + j) % 7 else W.BLUE, "water")
    for i in range(27):                                                      # the pipe, and we have taken the front off
        s = -LONG / 2 + 58.0 * i + 24
        rr = 762.0
        if rr * rr + s * s > 1145 ** 2:
            continue
        hoop = i % 6 == 2
        for j in range(40):
            g = -0.55 + 3.75 * j / 39 - 0.35
            if not hoop and (j % 3 == 2 or g > 2.0):
                continue
            o = on(0, g, 1.0)
            fill(w, AX * s + o * (rr + (22 if hoop else 0)), o, AX, (3.75 * rr / 40 * 0.86, 17, 53), PIPE if not hoop else W.BLUE if j % 4 == 0 else PIPE, "pipe")
    for i in range(-16, 17):                                                 # the river
        for j in range(-15, 16):
            x, z = 60.0 * i, 60.0 * j
            if x > 330 + 60 * math.sin(j * 0.6):
                continue
            y = -800 + 24 * math.sin(x / 120 + z / 210)
            fill(w, np.array([x, y, z]), UP - X * 0.2 * math.cos(x / 120 + z / 210), Z, (55, 14, 55), WATER if (i * 2 + j) % 9 else W.BLUE, "river", 480, 1140)
    for i in range(12):                                                      # and the field that wants it. It goes along the top
        for j in range(-4, 5):
            p = np.array([440.0 + 58 * i, 560 - 14.0 * i, 58.0 * j])
            fill(w, p - UP * (0 if abs(j) < 4 else -30), UP, X, (55, 15, 55), WATER if abs(j) < 3 else SCREW if (i + j) % 2 else PIPE, "ditch", 480, 1150)
    c = AX * 800                                                              # somebody has to do it
    for m in range(6):
        fill(w, AX * (700.0 + 42 * m), OVER, AX, (46, 46, 38), PIPE if m % 2 else SCREW, "axle", 455, 1160)
    T.limb(w, [AX * 910, AX * 910 - SIDE * 130, AX * 990 - SIDE * 130 + UP * 14], 17, SCREW, 40)
    man(w, np.array([800.0, 455, -300.0]), UP, np.array([-0.2, 0, 0.9]), PIPE, 1.15, ((0.9, 0.7), (0.9, 0.9)), stride=0.3, part="man")
    for i in range(-1, 2):
        for j in range(-1, 2):
            fill(w, np.array([800.0 + 48 * i, 436, -300 + 48.0 * j]), UP, X, (45, 16, 45), SCREW, "step", 455, 1160)
    for k, (s, g, up) in enumerate(((-430.0, 1.2, 1), (60.0, -1.05, 1), (430.0, 0.95, 1), (-700.0, -0.6, 1))):    # fish. They look a bit surprised
        c = on(s, g, 640.0)
        d = W.unit(-AX + 0.25 * SIDE * (-1) ** k)
        u = W.unit(OVER - d * (OVER @ d))
        v = np.cross(d, u)
        for q in W.fibonacci(56):
            fill(w, c + d * q[0] * 88 + u * q[1] * 47 + v * q[2] * 32, d * q[0] / 88 + u * q[1] / 47 + v * q[2] / 32, d + 0.1 * u, (25, 12, 23), PIPE if q[1] > -0.35 else W.BLUE, "fish")
        for m in range(3):
            for e in (-1, 1):
                fill(w, c - d * (100 + 24 * m) + u * e * (9 + 17 * m), v, -d + u * e * 0.7, (22, 11, 30), PIPE, "fish")
        for e in (-1, 1):
            for i in range(5):
                a = math.tau * i / 5
                fill(w, c + d * (56 + 13 * math.cos(a)) + u * (14 + 13 * math.sin(a)) + v * e * 30, v * e, d * math.cos(a) + u * math.sin(a), (14, 11, 14), W.BLUE, "fish eye")
    for k in range(16):                                                      # reeds
        g = 2.3 + 0.115 * k
        c = np.array([930 * math.cos(g) * 0.9, -770.0, -780 * math.sin(g) * 0.9 + 30 * math.sin(5 * k)])
        T.limb(w, [c, c + UP * 90 + X * 8, c + UP * (170 + 40 * (k % 3)) + X * 26 * math.sin(k)], 8, SCREW, 44)
        fill(w, c + UP * (212 + 40 * (k % 3)) + X * 30 * math.sin(k), X, UP, (26, 26, 62), PIPE, "reed", 480, 1150)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "fish eye", "fish", "man", "step", "limb", "reed", "screw", "axle", "water", "pipe", "ditch", "river")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 40, -1172], [0, 0, 0], 114),
    "up it": eye([-900, -560, -420], [500, 330, 0], 104),
    "man": eye([500, 640, -980], [800, 470, -200], 84),
    "behind": eye([300, -380, 1060], [-60, 0, 0], 106),
}
PARTS = {"nucleus": "Bearfishing", "membrane": "Bulrushes", "cytoplasm": ("Minnow", "streams"), "sky": "Heardaboutyou"}
FLORA = [
    {"species": "WaterHyacinth", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.6},
    {"species": "Horsetail", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Crane", "Space", 3), ("Swallow", "Time", 3), ("Beetle", "Time", 3), ("Glasscud", "Time", 3))]
HIVES = []
