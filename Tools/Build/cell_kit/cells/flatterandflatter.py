"""It has got a handle and it goes round and it is mostly flour.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "flatterandflatter"
SEED = 3032
NAME = "It Only Goes One Way at a Time"
DESCRIPTION = "It is a big fat stick and it has got two little handles, and they do not go round and it does. And there is a lump of dough, and it is as round as my fist. And she puts some flour on the table, like snow, and some on the top, and she goes over it. And it gets long. It does not get big, it only gets long, like a tongue. So she turns it a quarter, and she goes over it again, and now it is fat. And she turns it. And she says that it wants to come back! And it does. You push it out and it creeps back in again when it thinks that you are not looking. It has got elastic in it, that is what you did when you squashed it all about. So you have to put it in the fridge, and leave it, and it forgets. Everybody needs that, she says. And it gets bigger, and it is thin, and you can see the pattern of the table through it. And then it is so big that you can not pick it up. So what does she do? She rolls it up on the stick! Like a carpet. And she carries it over, and she unrolls it on top of the apples. It hangs over the edge all round like a skirt. And I get the edges."
SUBJECT = "a rolling pin flattening pastry dough, gluten resting, flour, pastry rolled round the pin and laid over an apple pie"
ORIGIN = {
    "maker": "my nan, and some flour like snow",
    "today": "it is rolled up on the stick like a carpet",
    "needs": "to get it over there without a hole in it",
}
PIN, DOUGH, APPLES = W.TEAMS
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
    A = W.unit(P(1, 0.10, 0.0))                                              # it is a big fat stick
    B = P(-A[1], A[0], 0)
    R = 486.0
    for i in range(20):
        s = -655 + 69 * i
        for k in range(52):
            g = math.tau * k / 52
            o = B * math.sin(g) + Z * -math.cos(g)
            if abs(s) < 330 and math.cos(g) > 0.30:                          # you can see right in
                continue
            fill(w, A * s + o * R, o, A, (math.tau * R / 52 * 0.93, 16, 65), W.BLUE if k % 13 == 6 or i in (0, 19) else PIN, "pin", 424, 1172)
    for e in (-1, 1):                                                        # and it has got two little handles
        for m in range(7):
            r = 30 + 66 * m
            c = max(4, round(math.tau * r / 62))
            for i in range(c):
                g = math.tau * i / c
                o = B * math.sin(g) + Z * math.cos(g)
                fill(w, A * e * (706 - 9 * m), A, o, (math.tau * r / c * 0.9, 18, 62), W.BLUE, "ends", 424, 1172) if False else fill(w, A * e * (706 - 5 * m) + o * r, A, o, (math.tau * r / c * 0.9, 18, 62), PIN if m % 3 else W.BLUE, "ends", 424, 1172)
        for m in range(8):
            r = (58, 74, 88, 94, 94, 88, 78, 52)[m]
            ring(w, A * e * (750 + 45 * m), A, r, 11, (18, 42), PIN if m % 7 else W.BLUE, "handles", 0.0)
        c = A * e * 905                                                      # and she has got hold of them
        for k in range(4):
            tube(w, [c + A * (44 * k - 66) + P(0, 40, 118), c + A * (44 * k - 66) + P(0, 128, 0), c + A * (44 * k - 66) + P(0, 60, -122), c + A * (44 * k - 66) + P(0, -70, -112)], [25, 25, 24, 20], APPLES, "hands", 7, 32, lambda u, g: W.BLUE if u > 2.6 else APPLES)
        tube(w, [c + P(0, 40, 130), c + P(20 * e, 40, 300), c + P(-90 * e, 160, 640)], [92, 76, 112], APPLES, "arms", 13, 46, lambda u, g: W.BLUE if 0.9 < u < 1.1 else APPLES)
    T = 38                                                                   # like a carpet. And she unrolls it on top of the apples
    path = [(R + 40, g) for g in np.linspace(-0.55, math.pi * 0.98, 40)]
    pts = [P(0, (R + 40) * math.sin(g), -(R + 40) * math.cos(g)) for _, g in path]
    pts = [q for q in pts]
    tail = pts[-1]
    down = [P(0, tail[1] - 60 * k, tail[2] + 12 * math.sin(k)) for k in range(1, 10)]
    for a, b in zip(pts + down, (pts + down)[1:]):
        m, t = (a + b) / 2, b - a
        o = W.unit(np.cross(t, X))
        for i in range(22):
            s = -598 + 57 * i
            front = m[2] < 0 and abs(s) < 330 and m[1] < 330
            wav = 22 * math.sin(i * 0.9)
            if front:
                continue
            fill(w, m + A * s + B * 0 + o * 0 + P(0, 0, wav if m[1] < 0 else 0), o, X, (np.linalg.norm(t) * 0.93, 13, 53), W.BLUE if (i * 3 + int(abs(m[1]) / 40)) % 11 == 0 or i in (0, 21) else DOUGH, "dough", 424, 1172)
    for e in (-1, 1):                                                        # it hangs over in front like a curtain, and you look between
        for i in range(5):
            for j in range(17):
                y = 190 - 46 * j
                s = e * (365 + 56 * i)
                q = A * s + P(0, y, -(R + 44 + 20 * math.sin(i * 1.4 + j * 0.2)))
                fill(w, q, Z, UP, (52, 13, 43), DOUGH if j < 15 else W.BLUE, "dough", 424, 1172)
    c = P(0, -760, 0)                                                        # there are the apples
    for k in range(3):
        r = (640, 716, 780)[k]
        for i in range(70):
            g = math.tau * i / 70
            o = P(math.cos(g), 0, math.sin(g))
            fill(w, c + o * r + UP * (-60 + 58 * k), o + UP * (-0.4), UP + o * 0.4, (math.tau * r / 70 * 0.9, 18, 62), PIN if k < 2 else W.BLUE, "pie dish", 424, 1172)
    for k in range(74):
        g = math.tau * ((k * 0.618) % 1)
        r = 600 * math.sqrt((k + 0.5) / 74)
        q = c + P(r * math.cos(g), 30 + 60 * (1 - r / 600) + 14 * (k % 3), r * math.sin(g))
        a0 = k * 2.4
        f = P(math.cos(a0), 0, math.sin(a0))
        for i in range(5):
            h = math.pi * (0.12 + 0.76 * i / 4)
            v = f * math.cos(h) + W.unit(UP + np.cross(f, UP) * 0.5) * math.sin(h)
            fill(w, q + v * 54, v, np.cross(v, np.cross(f, UP)), (34, 26, 31), W.BLUE if i in (0, 4) and k % 2 else APPLES, "apples", 424, 1172)
    for k in range(80):                                                      # some flour, like snow
        q = W.fibonacci(80)[k] * (740 + 340 * ((k * 0.7549) % 1))
        if q[1] < -420 or q[2] < -700:
            continue
        fill(w, q, W.unit(P(math.sin(k), 1, math.cos(k))), P(math.cos(k), 0, -math.sin(k)), (26, 10, 26), W.BLUE if k % 2 else DOUGH, "flour", 424, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "hands", "handles", "ends", "dough", "pin", "arms", "apples", "pie dish", "flour")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-60, 100, -1165], [0, -40, 0], 118),
    "pie": eye([420, -340, -1010], [0, -520, 0], 96),
    "end": eye([-1080, 340, -300], [0, 0, 0], 104),
    "behind": eye([260, 620, 900], [0, -40, 0], 108),
}
PARTS = {"nucleus": "Bakes", "membrane": "Cutlery", "cytoplasm": ("Snowflake", "even"), "sky": "Bounceandagain"}
FLORA = [
    {"species": "Holly", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Poinsettia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "WindPine", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "GlacierMouse", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Narwhal", "Charge", 2), ("Saiga", "Mass", 4), ("Moose", "Mass", 2), ("Seal", "Mass", 2), ("Megaloceros", "Space", 2))]
HIVES = []
