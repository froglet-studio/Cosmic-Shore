"""It is a field and there is a boy, and he is shouting.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "therereallyis"
SEED = 3102
NAME = "They Did Not Even Look Up"
DESCRIPTION = "He is up there with the sheep, and it is every day, and nothing happens. And there is not anybody to talk to. And so he shouted wolf! And they all came. They ran up the hill, with forks and with spades and one of them had still got his dinner. And there was not one. And he laughed, and I think that it was just nice to see everybody. And he did it again and they came again. And then there was one. And he shouted, and he shouted, and they said there he goes. And it did not even have to hurry. And you know what they say, do not tell fibs. But my auntie is a nurse and she says that it is not about the boy. There is a machine, and it goes beep if you are poorly, and it goes beep if you scratch your nose. And it does it hundreds of times every day. And after a bit you cannot hear it. You really cannot, your ears take it out. And one of them was a real one. So they do not tell off the machine. They had to work out how to make it only shout when it means it. And birds do it on purpose! There is one that does the hawk noise, and everybody drops their worm, and he has it. And he knows how many times. He does a different bird's shout, when they stop believing his."
SUBJECT = "The Boy Who Cried Wolf, shepherd boy, alarm fatigue in hospitals, drongo false alarm calls"
ORIGIN = {
    "maker": "nothing happening, every day",
    "today": "there really is",
    "needs": "one person to look up",
}
WOLF, FIELD, BOY = W.TEAMS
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
    grd = lambda x, z: -650 + 40 * math.sin(x / 240 + 1) + 34 * math.cos(z / 210)
    sp = [P(-700, 330, 210), P(-440, 520, 150), P(-120, 610, 60), P(220, 600, -40), P(500, 600, -170), P(640, 610, -330)]        # and then there was one
    tube(w, sp, [120, 172, 186, 190, 168, 118], WOLF, "a wolf", 20, 52, lambda t, g: W.BLUE if int(t * 4) % 3 else WOLF)
    for i in range(30):                                                      # with its hair up
        t = i / 29 * 4.9
        k = min(4, int(t))
        q = sp[k] + (sp[k + 1] - sp[k]) * (t - k)
        d = W.unit(sp[k + 1] - sp[k])
        r = [120, 172, 186, 190, 168, 118][k]
        n = W.unit(UP - d * d[1])
        for h in (-1, 1):
            fill(w, q + n * (r + 34) + np.cross(n, d) * 24 * h, np.cross(n, d), n - d * 0.7, (30, 12, 78), WOLF if i % 3 else W.BLUE, "a wolf", 446, 1130)
    for (x, y, z, x2, bend, hind) in ((-640, 300, 330, -760, 70, True), (-560, 330, 60, -660, 80, True), (480, 440, -60, 560, -30, False), (560, 420, -330, 640, -36, False)):
        g0 = grd(x2, z)
        tube(w, [P(x, y, z), P((x + x2) / 2 - bend, y - 330, z), P(x2 + bend, y - 620, z), P(x2, g0 + 34, z)], [100 if hind else 78, 72 if hind else 58, 44, 46], WOLF, "its legs", 10, 46, lambda t, g: W.BLUE if t > 2.2 or t < 0.45 else WOLF)
        for i in range(-1, 2):
            fill(w, P(x2 + 34, g0 + 26, z + 34 * i), UP + X * 0.3, X, (30, 36, 76), W.BLUE, "its legs", 446, 1130)
    h = P(560, 270, -650)                                                    # and it did not even have to hurry
    f = W.unit(P(-0.95, -0.12, -0.22))
    s = W.unit(np.cross(UP, f))
    u = np.cross(f, s)
    tube(w, [sp[-1], P(680, 470, -500), h - f * 20], [120, 116, 120], WOLF, "a wolf", 14, 48, lambda t, g: W.BLUE)
    for q in W.fibonacci(130):
        fill(w, h + f * q[0] * 140 + u * q[1] * 112 + s * q[2] * 124, f * q[0] / 140 + u * q[1] / 112 + s * q[2] / 124, f + u * 0.01, (39, 14, 39), WOLF, "its face", 446, 1130)
    for e, tl in ((1, 0.10), (-1, -0.42)):
        d = W.unit(f + u * tl)
        for m in range(8):
            wd = 78 - 6 * m
            for i in (-1, 0, 1):
                fill(w, h + d * (120 + 34 * m) + u * 18 * e + s * i * wd * 0.64, u * e + s * 0.6 * i, d, (wd * 0.63, 20, 32), WOLF if e > 0 else W.BLUE, "its face", 446, 1130)
            if m > 1:
                for i in (-1, 1):
                    fill(w, h + d * (120 + 34 * m) + s * i * wd * 0.66 - u * 12 * e, s, u, (13, 14, 34), BOY, "its teeth", 446, 1130)
        if e > 0:
            for q in W.fibonacci(12):
                fill(w, h + d * 396 + u * 26 + q * 26, q, W.tangent_pair(q)[0], (22, 11, 22), FIELD, "its face", 446, 1130)
    for e in (-1, 1):
        n = W.unit(f * 0.62 + s * e * 0.60 + u * 0.50)
        for m in range(2):
            fill(w, h + n * (142 + 12 * m), n, f + u * 0.3, ((30, 15)[m], 11, (56, 16)[m]), (BOY, W.BLUE)[m], "its face", 446, 1130)
        for m in range(5):
            fill(w, h - f * (40 + 6 * m) + s * e * (72 + 6 * m) + u * (116 + 38 * m), f, u, (100 - 18 * m, 26, 40), WOLF, "its face", 446, 1130)
    tl = [sp[0], P(-860, 220, 230), P(-930, 10, 240), P(-920, -190, 230)]
    tube(w, tl, [70, 84, 80, 30], WOLF, "its tail", 11, 48, lambda t, g: W.BLUE if t > 2.4 else WOLF)
    for i in range(-20, 21):                                                 # it is a field
        for j in range(-20, 21):
            x, z = 53 * i + (26 if j % 2 else 0), 54 * j
            q = P(x, grd(x, z), z)
            r = np.linalg.norm(q)
            if r > 1100:
                continue
            fill(w, q, UP, X, (50, 9, 51), W.BLUE if (i + 2 * j) % 3 == 0 else FIELD, "a field", 446, 1130)
    rk = P(-330, grd(-330, -640) + 40, -640)                                 # and he shouted
    for m in range(3):
        for i in range(9 - 2 * m):
            g = math.tau * i / (9 - 2 * m)
            fill(w, rk + P(math.cos(g) * (86 - 22 * m), 36 * m, math.sin(g) * (76 - 20 * m)), UP * 0.5 + P(math.cos(g), 0, math.sin(g)), UP, (60, 34, 40), W.BLUE, "a rock", 446, 1130)
    c = rk + UP * 100
    f = W.unit(P(-0.72, 0, -0.69))
    man(w, c, UP, f, BOY, 2.0, ((0.25, 1.35), (0.55, 0.85)), 0.5, hat=None, part="a boy")
    s = np.cross(UP, f)
    hd = c + UP * 2.0 * 184
    for q in W.fibonacci(26):
        if q[1] > 0.1 or q @ f < -0.4:
            fill(w, hd + q * 64, q, W.tangent_pair(q)[0], (34, 11, 34), BOY, "a boy", 446, 1130)
    for m in range(5):                                                       # wolf
        r = 24 + 17 * m
        ctr = hd + f * (92 + 42 * m) + UP * 6 * m
        n = round(math.tau * r / 34)
        for i in range(n):
            g = math.tau * i / n
            v = s * math.cos(g) + UP * math.sin(g)
            if (i + m) % 4 == 3:
                continue
            fill(w, ctr + v * r, v - f * 0.5, np.cross(f, v), (18, 11, math.tau * r / n * 0.85), BOY if m % 2 else W.BLUE, "wolf", 446, 1130)
    for i in range(8):                                                       # and his stick
        fill(w, c - s * 96 + f * 40 + UP * (20 + 40 * i), f, UP, (15, 15, 37), W.BLUE, "a boy", 446, 1130)
    for k in range(11):                                                      # they are all right in the middle of it
        g = 0.5 + 0.57 * k
        r = 590 + 70 * (k % 3)
        x, z = r * math.cos(g) * 0.72, r * math.sin(g)
        if k > 7:
            x, z = 40 + 170 * (k - 8), -720 + 60 * (k % 2)
        f2 = W.unit(P(math.sin(k * 2.0), 0, math.cos(k * 3.1)))
        s2 = np.cross(UP, f2)
        c2 = P(x, grd(x, z) + 104, z)
        for q in W.fibonacci(60):
            fill(w, c2 + f2 * q[0] * 88 + UP * q[1] * 62 + s2 * q[2] * 62, f2 * q[0] / 88 + UP * q[1] / 62 + s2 * q[2] / 62, UP + f2 * 0.2, (30, 16, 30), W.BLUE if q[1] > -0.35 else BOY, "some sheep", 446, 1130)
        for q in W.fibonacci(18):
            fill(w, c2 + f2 * (102 + q[0] * 36) + UP * (20 + q[1] * 30) + s2 * q[2] * 27, f2 * q[0] + UP * q[1] + s2 * q[2], f2, (21, 10, 21), BOY, "some sheep", 446, 1130)
        for e in (-1, 1):
            for dd in (-1, 1):
                fill(w, c2 + f2 * 46 * dd + s2 * 30 * e - UP * 74, f2, UP, (15, 15, 34), BOY, "some sheep", 446, 1130)
    vx, vz = -760, -330                                                      # and they said, there he goes
    for k in range(3):
        q = P(-800 + 100 * k, 0, -330 + 150 * k)
        b = P(q[0], grd(q[0], q[2]) + 10, q[2])
        man(w, b, UP + X * 0.05, W.unit(P(-0.8, 0, 0.5)), (FIELD, BOY, FIELD)[k], 1.1, ((0.9, 0.0), (0.9, 0.1)), 0.3, hat=BOY if k == 0 else None, part="they did not even look up")
        for i in range(5):
            fill(w, b + P(-70, 20 + 40 * i, 40), Z, UP, (12, 12, 37), W.BLUE, "they did not even look up", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "a boy", "wolf", "limb", "its teeth", "its face", "a rock", "some sheep", "they did not even look up", "its legs", "a wolf", "its tail", "a field")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "boy": eye([-420, -200, -1130], [-340, -380, -640], 88),
    "face": eye([160, 260, -1140], [560, 200, -560], 92),
    "side": eye([1080, -60, 260], [0, 60, 0], 108),
}
PARTS = {"nucleus": "Storybook", "membrane": "Notscared", "cytoplasm": ("Clover", "even"), "sky": "Edge"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Hare", "Time", 3), ("Swift", "Space", 4), ("Ladybird", "Mass", 3))]
HIVES = []
