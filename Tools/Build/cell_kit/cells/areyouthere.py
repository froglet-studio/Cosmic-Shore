"""It is a stair and he must not turn round.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "areyouthere"
SEED = 3103
NAME = "He Could Not Hear Her Feet"
DESCRIPTION = "She trod on a snake, on the day that they got married. And he went down there to get her. Nobody goes down there. And there is a dog on the door with three heads, and he played it a song and it lay down. And he played one for the king, and the man with the stone sat down on his stone to listen. And even the king cried, and it was iron. And he said that she can go. She will be behind you. And you do not look round, not until you are both out in the sun. And so he went up. And it is a long way, and it is dark, and he cannot hear her. Because she has not got any feet yet, she is only a shade. And he says, are you there? And nobody says anything, and that is not allowed either. And he got to the top. And he was out! And he was so happy that he turned round. And she was still in the doorway. There was one more step. And my mum says that everybody who hears it says why did you look. And everybody would. She says it is like when you are carrying something in your head, a dream, and you go to have a proper look at it. And there is a bit of the song that he did after, and the trees came to hear it. They pulled their roots up and they walked."
SUBJECT = "Orpheus and Eurydice, climbing out of the underworld, looking back, Cerberus, lyre"
ORIGIN = {
    "maker": "a snake, on the day that they got married",
    "today": "he is out, and she has got one more step",
    "needs": "somebody to not look",
}
ROCK, HIM, DOG = W.TEAMS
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
    r2 = np.random.default_rng(21)
    for m in range(9):                                                       # nobody goes down there
        z = -330 + 92 * m
        rx, ry = 560 + 30 * math.sin(m * 1.7), 590 + 34 * math.sin(m * 2.3 + 1)
        n = 46
        for i in range(n):
            a = -0.30 * math.pi + 1.60 * math.pi * (i + 0.5 * (m % 2)) / n
            j = 1 + 0.07 * math.sin(3 * a + m) + 0.05 * math.sin(7 * a + 2 * m)
            o = P(math.cos(a), math.sin(a), 0)
            q = P(rx * j * o[0], ry * j * o[1], z)
            if np.linalg.norm(q) < 470:
                q = q * 470 / np.linalg.norm(q)
            fill(w, q, o + 0.25 * r2.normal(size=3), Z, (77, 7, 88), W.BLUE if (i * 3 + m * 5) % 3 == 0 else ROCK, "the way out", 446, 1130)
            if m == 0 and i % 2 == 0:
                for h in range(1 + (i % 3)):
                    fill(w, q + o * (52 + 50 * h) + Z * (-14 + 20 * h), Z + o * 0.4, o, (74 - 12 * h, 22, 54), W.BLUE if h != 1 else ROCK, "the way out", 446, 1130)
    for m in range(16):                                                      # and it is a long way, and it is dark
        y, z = -560 - 21 * m, -330 + 62 * m
        if m == 0:
            pass
        for i in range(-4, 5):
            fill(w, P(60 * i, y, z), UP, X, (56, 16, 58), ROCK if abs(i) == 4 else W.BLUE, "the stairs", 446, 1130)
    for i in range(-15, 16):                                                 # and he was out
        for j in range(12):
            x, z = 56 * i, -400 - 56 * j
            q = P(x, -575 - 6 * j + 10 * math.sin(i + j), z)
            if np.linalg.norm(q) > 1095:
                continue
            fill(w, q, UP, X, (53, 10, 53), W.BLUE, "the grass", 446, 1130)
            if (i * 5 + j * 3) % 7 == 0:
                for e in (-1, 0, 1):
                    fill(w, q + UP * 24 + X * 11 * e, Z, UP + X * 0.4 * e, (9, 9, 34), DOG, "the grass", 446, 1130)
    c = P(-250, -560, -690)                                                  # and he was so happy that he turned round
    f = W.unit(P(0.62, 0, 0.78))
    man(w, c, UP, f, HIM, 2.35, ((1.15, 0.55), (0.5, 0.15)), 0.5, part="him")
    s = np.cross(UP, f)
    hd = c + UP * 2.35 * 184
    for i in range(14):
        g = math.tau * i / 14
        v = f * math.cos(g) + s * math.sin(g)
        fill(w, hd + UP * 34 + v * 74, v + UP * 0.4, np.cross(UP, v) + UP * 0.6, (18, 11, 42), DOG, "him", 446, 1130)
    for m in range(6):
        for i in range(-2, 3):
            fill(w, c - f * (76 + 10 * m) + s * 34 * i + UP * (330 - 44 * m), f, UP + f * 0.2, (32, 11, 42), W.BLUE if m == 5 else HIM, "him", 446, 1130)
    ly = c + s * 168 + UP * 190 + f * 40                                     # and he played it a song
    for e in (-1, 1):
        for i in range(9):
            a = -0.5 + 0.28 * i
            fill(w, ly + s * e * (24 + 62 * math.sin(max(0, a) * 1.1 + 0.3)) + UP * (-40 + 27 * i), f, UP + s * e * 0.7 * math.cos(a * 1.4), (22, 20, 32), DOG if i % 3 else W.BLUE, "a lyre", 446, 1130)
    for i in range(-2, 3):
        fill(w, ly + UP * 150 + s * 30 * i, f, s, (17, 17, 28), DOG, "a lyre", 446, 1130)
        for h in range(4):
            fill(w, ly + UP * (-18 + 42 * h) + s * 13 * i, f, UP, (5, 6, 39), W.BLUE, "a lyre", 446, 1130)
        for h in range(2):
            fill(w, ly - UP * (54 + 24 * h) + s * 24 * i, f, s, (22, 26 - 8 * h, 22), DOG, "a lyre", 446, 1130)
    c2 = P(230, -575, -365)                                                  # because she has not got any feet yet
    f2 = W.unit(P(-0.72, 0, -0.69))
    s2 = np.cross(UP, f2)
    hh = c2 + UP * 420
    for q in W.fibonacci(40):
        fill(w, hh + q * 58, q, W.tangent_pair(q)[0], (30, 9, 30), W.BLUE if q @ f2 > 0.1 else HIM, "she is only a shade", 446, 1130)
    for m in range(9):
        r = 44 + 11 * m
        n = 11 + m
        for i in range(n):
            if (i * 5 + m * 3) % (13 - m) == 0 or (m > 5 and (i + m) % 2):
                continue
            g = math.tau * i / n
            v = f2 * math.cos(g) + s2 * math.sin(g)
            fill(w, c2 + UP * (346 - 38 * m) + v * r, v + UP * 0.2, UP, (math.tau * r / n * 0.72, 8, 33), W.BLUE if m % 3 else HIM, "she is only a shade", 446, 1130)
    for i in range(7):
        fill(w, c2 + UP * (320 + 9 * i) + f2 * (58 + 26 * i) - s2 * 24, UP, f2, (19 - 1.5 * i, 11, 21), W.BLUE, "she is only a shade", 446, 1130)
    for i in range(8):
        fill(w, hh - f2 * (56 + 26 * i) + UP * (16 - 12 * i + 9 * math.sin(i * 1.3)), UP, f2, (52 - 4 * i, 8, 24), HIM if i % 2 else W.BLUE, "she is only a shade", 446, 1130)
    b = P(520, -545, -640)                                                   # and there is a dog on the door
    for q in W.fibonacci(130):
        fill(w, b + q * P(190, 88, 118) + UP * 50, q / P(190, 88, 118), X + UP * 0.01, (37, 14, 37), HIM, "a dog", 446, 1130)
    for k, (dx, dy, yaw) in enumerate(((-270, 10, -0.6), (-85, 120, 0.0), (110, 10, 0.5))):      # with three heads, and it lay down
        g = W.unit(P(-0.25 + 0.6 * math.sin(yaw), -0.10, -1.0))
        t = W.unit(np.cross(UP, g))
        hp = b + P(dx, dy + 40, -150)
        tube(w, [b + P(dx * 0.4, 70, -40), (b + P(dx * 0.4, 70, -40) + hp) / 2 + UP * 30, hp], [54, 50, 46], DOG, "a dog", 8, 34, None)
        for e in (-1, 1):
            for m in range(2):
                fill(w, hp + t * e * (52 + 12 * m) + UP * (92 + 42 * m), g, UP + t * e * 0.35, (46 - 20 * m, 16, 41), HIM, "a dog", 446, 1130)
            fill(w, hp + g * 74 + t * 30 * e + UP * 30, g, t, (10, 12, 34), HIM, "a dog", 446, 1130)
        for q in W.fibonacci(38):
            fill(w, hp + q * 72, q, W.tangent_pair(q)[0], (36, 12, 36), DOG, "a dog", 446, 1130)
        for i in range(4):
            fill(w, hp + g * (74 + 24 * i) - UP * 16, UP, g, (62 - 7 * i, 46 - 6 * i, 23), W.BLUE if i == 3 else DOG, "a dog", 446, 1130)
    for i in range(7):
        a = 0.45 * i
        fill(w, b + P(190 + 74 * math.sin(a), 20 + 34 * a * 0.4, 84 * math.cos(a)), UP, P(math.cos(a), 0, -math.sin(a)), (24 - 2 * i, 24 - 2 * i, 34), DOG, "a dog", 446, 1130)
    for k, (x, z, H, ln) in enumerate(((-700, -330, 9, 0.35), (-820, 60, 10, 0.25), (780, -230, 9, -0.3), (760, 220, 10, -0.2))):      # and the trees came to hear it
        q0 = P(x, -560, z)
        for e in range(6):
            g = math.tau * e / 6 + k
            v = P(math.cos(g), 0, math.sin(g))
            for i in range(3):
                fill(w, q0 + v * (34 + 44 * i) + UP * (44 - 6 * i - 12 * i * i), UP + v * 0.4, v - UP * 0.4 * i, (26 - 6 * i, 22 - 5 * i, 42), W.BLUE if i == 2 else ROCK, "some trees", 446, 1130)
        for i in range(H):
            t = q0 + UP * (70 + 46 * i) + X * ln * 4 * i * i
            fill(w, t, Z, UP + X * ln * 0.2 * i, (46 - 3 * i, 46 - 3 * i, 43), W.BLUE if i % 2 == 0 else ROCK, "some trees", 446, 1130)
        t = q0 + UP * (90 + 46 * H) + X * ln * 4 * H * H
        t = t * min(1, 960 / np.linalg.norm(t))
        for q in W.fibonacci(74):
            fill(w, t + q * P(150, 110, 150), q / P(150, 110, 150), W.tangent_pair(q)[0], (44, 12, 44), DOG if q[1] > -0.3 else W.BLUE, "some trees", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "a lyre", "him", "she is only a shade", "a dog", "limb", "some trees", "the stairs", "the grass", "the way out")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "them": eye([-60, -120, -1160], [0, -340, -500], 92),
    "dog": eye([640, -260, -1040], [480, -470, -620], 84),
    "out": eye([260, 60, 1000], [0, -100, 0], 104),
}
PARTS = {"nucleus": "Gramophones", "membrane": "Skulls", "cytoplasm": ("Note", "even"), "sky": "Cavemouth"}
FLORA = [
    {"species": "PassionFlower", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "WindPine", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "Cypress", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.45},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Vulture", "Time", 2), ("Tyrannosaurus", "Space", 2), ("Toucan", "Charge", 4), ("Lion", "Mass", 2), ("Velociraptor", "Charge", 2))]
HIVES = []
