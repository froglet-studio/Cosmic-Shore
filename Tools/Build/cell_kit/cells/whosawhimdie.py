"""It is a cockerel and he is dead and there is somebody to do every job.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "whosawhimdie"
SEED = 3070
NAME = "I, Said the Fly"
DESCRIPTION = "There is a robin, and he is lying down, and there is an arrow in him. And everybody has come. And they are all asking who did it. And the sparrow says, I did. He says it straight away! With my bow and arrow. And nobody does anything to him. They just go on to the next one. Who saw him die? And the fly did, with his little eye. And who caught his blood, and that was the fish, she had a little dish. And who will make the shroud, and it is the beetle, he has got a thread and a needle. And the owl has got a spade. And the rook has got a book. And there is a kite to carry him, and there is a wren, and she holds the cloth up. And the bull is pulling the bell. He is a real bull, some people say that he is a bullfinch, but he is in the picture and he has got horns. So nobody has to do all of it. I think that is what it is for. If something happens that is as bad as that, there is a job, and you say, I will. And it rhymes with what you are. And all of the birds of the air fell a sighing and a sobbing. And there is a window with him in it, and it is five hundred years old, with an arrow. And next year there is a robin. He is on the spade."
SUBJECT = "Who Killed Cock Robin, sparrow with bow and arrow, fly, fish, beetle, owl, rook, bull pulling the bell"
ORIGIN = {
    "maker": "a sparrow, and he said so straight away",
    "today": "all the birds of the air have come",
    "needs": "somebody to say I will",
}
BIRDS, WOOD, ROBIN = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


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
    R = P(650, 420, 440)                                                     # there is a robin, and he is lying down
    for k, q in enumerate(W.fibonacci(440)):
        o = q * R
        if q[2] < -0.1 and np.hypot(o[0], o[1]) < 330:
            continue
        nn = W.unit(q / R)
        breast = q[1] > 0.02 and q[0] < 0.62
        fill(w, o, nn, X - nn * nn[0], (54, 14, 66), ROBIN if breast else (W.BLUE if k % 7 == 0 else BIRDS), "a robin", 424, 1172)
    h = P(-740, 150, -40)
    for k, q in enumerate(W.fibonacci(130)):
        fill(w, h + q * P(190, 185, 185), q, W.tangent_pair(q)[0], (46, 14, 46), ROBIN if q[1] > -0.1 and q[2] < 0.75 else BIRDS, "his face", 424, 1172)
    for i in range(5):
        for e in (-1, 1):
            fill(w, h + P(-185 - 30 * i, 74 + 12 * i + e * (17 - 3 * i), -30), UP * e + X * -0.2, X - UP * 0.4, (62 - 11 * i, 14, 29), WOOD, "his face", 424, 1172)
    for i in range(6):                                                       # with his eye shut
        g = math.pi * (0.1 + 0.8 * i / 5)
        fill(w, h + P(-70 + 44 * math.cos(g), 66 - 34 * math.sin(g), -186), Z, P(-math.sin(g), -math.cos(g), 0), (14, 22, 24), W.BLUE, "his face", 424, 1172)
    for e in (-1, 1):
        for r in range(3):
            for i in range(8):
                u = i / 7
                q = P(-280 + 640 * u, -70 - 160 * u * 0.6 - 44 * r, e * (450 + 24 * r + 40 * math.sin(math.pi * u)))
                fill(w, q, Z * e + UP * 0.2, X - UP * 0.35, (50, 13, 88), W.BLUE if r == 2 else BIRDS, "his wing", 424, 1172)
        for i in range(6):                                                   # and his feet are up
            fill(w, P(330 + 12 * i, 400 + 34 * i, 90 * e), Z, UP + X * 0.3, (15, 15, 32), WOOD, "his feet", 424, 1172)
        for j in range(4):
            for i in range(3):
                d = W.unit(P(-0.9 if j else 0.8, 0.45, (j - 2) * 0.55 if j else 0))
                fill(w, P(402, 606, 90 * e) + d * (16 + 24 * i), W.tangent_pair(d)[0], d, (11, 11, 22), WOOD, "his feet", 424, 1172)
    for j in range(5):
        for i in range(6):
            q = P(690 + 56 * i, -40 - 12 * i, (j - 2) * (44 + 8 * i))
            fill(w, q, UP + X * 0.2, X, (44 + 6 * i, 13, 53), W.BLUE if i == 5 else BIRDS, "his tail", 424, 1172)
    a0, ad = P(-250, 400, -190), W.unit(P(0.42, 0.88, -0.30))                # and there is an arrow in him
    for i in range(15):
        fill(w, a0 + ad * 38 * i, W.tangent_pair(ad)[0], ad, (22, 22, 35), W.BLUE, "an arrow", 424, 1172)
    for m in range(3):
        g = math.tau * m / 3
        x, y = W.tangent_pair(ad)
        v = x * math.cos(g) + y * math.sin(g)
        for i in range(5):
            fill(w, a0 + ad * (400 + 34 * i) + v * 40, np.cross(ad, v), ad + v * 0.5, (60, 9, 30), WOOD, "an arrow", 424, 1172)
    def bird(c, f, s2, dom, bill=1.0, up=UP):
        f = W.unit(f)
        s = np.cross(up, f)
        for k, q in enumerate(W.fibonacci(40)):
            v = s * q[0] * 62 + up * q[1] * 88 + f * q[2] * 66
            fill(w, c + (up * 100 + v) * s2, s * q[0] / 62 + up * q[1] / 88 + f * q[2] / 66, up, (36 * s2, 12, 40 * s2), W.BLUE if q[2] > 0.5 and q[1] < 0.3 else dom, "all the birds of the air", 424, 1172)
        hd = c + (up * 214 + f * 18) * s2
        for q in W.fibonacci(18):
            fill(w, hd + q * 46 * s2, q, W.tangent_pair(q)[0], (34 * s2, 12, 34 * s2), dom, "all the birds of the air", 424, 1172)
        for i in range(3):
            fill(w, hd + f * (52 + 19 * i * bill) * s2, up, f, ((24 - 7 * i) * s2, (18 - 5 * i) * s2, 19 * bill * s2), ROBIN if dom != ROBIN else WOOD, "all the birds of the air", 424, 1172)
        for e in (-1, 1):
            fill(w, hd + (f * 34 + s * 27 * e + up * 12) * s2, f + s * 0.5 * e, up, (13 * s2, 14, 14 * s2), W.BLUE, "all the birds of the air", 424, 1172)
            for i in range(4):
                fill(w, c + (up * (130 - 26 * i) + s * e * (66 - 2 * i) - f * (8 + 15 * i)) * s2, s * e, up + f * 0.4, (50 * s2, 11, 34 * s2), dom, "all the birds of the air", 424, 1172)
            fill(w, c + (up * 8 + s * 22 * e) * s2, f, up, (8, 8, 24 * s2), WOOD, "all the birds of the air", 424, 1172)
        for i in range(3):
            fill(w, c + (up * (30 - 14 * i) - f * (72 + 28 * i)) * s2, up, f + up * 0.4, (44 * s2, 11, 30 * s2), dom, "all the birds of the air", 424, 1172)
        return s, hd
    n = 17                                                                   # and everybody has come
    for k in range(n):
        g = math.tau * k / n + 0.2
        rr = 900 - 60 * (k % 2)
        c = P(rr * math.cos(g), -640 + 40 * (k % 2), rr * math.sin(g) * 0.92)
        dom = (BIRDS, WOOD, BIRDS)[k % 3]
        s2 = 0.95 + 0.35 * ((k * 0.618) % 1)
        f = P(-c[0], 0, -c[2])
        if c[2] < -300 and abs(c[0]) < 420:
            s2 *= 0.85
        s, hd = bird(c, f, s2, dom, 1.0 + (k % 4 == 1))
        f = W.unit(f)
        t = k % 6
        if t == 0:                                                           # and the owl has got a spade
            for i in range(9):
                fill(w, c + s * 96 + UP * (10 + 28 * i), f, UP, (13 if i > 1 else 56, 13, 27), ROBIN if i < 2 else W.BLUE, "a job", 424, 1172)
        elif t == 1:                                                         # and the rook has got a book
            for e in (-1, 1):
                for i in range(2):
                    for j in range(3):
                        fill(w, c + f * 100 + UP * (92 + 27 * j) + s * e * (18 + 30 * i), f * -1 + s * 0.4 * e + UP * 0.3, UP, (28, 9, 25), W.BLUE if j % 2 else ROBIN, "a job", 424, 1172)
        elif t == 2:                                                         # with my bow and arrow
            for i in range(11):
                a = math.pi * (i / 10 - 0.5)
                fill(w, c + s * (84 + 60 * math.cos(a)) + UP * (120 + 105 * math.sin(a)), f, s * -math.sin(a) * 60 + UP * math.cos(a) * 105, (13, 13, 30), ROBIN, "a job", 424, 1172)
            for i in range(7):
                fill(w, c + s * 84 + UP * (30 + 30 * i), f, UP, (6, 6, 28), W.BLUE, "a job", 424, 1172)
        elif t == 3:                                                         # she had a little dish
            for i in range(10):
                a = math.tau * i / 10
                fill(w, c + f * 118 + UP * 60 + (s * math.cos(a) + f * math.sin(a)) * 34, UP + (s * math.cos(a) + f * math.sin(a)) * -0.5, s * math.cos(a) + f * math.sin(a), (19, 9, 30), W.BLUE if i % 2 else ROBIN, "a job", 424, 1172)
        elif t == 4:                                                         # and somebody is pulling the bell
            for m in range(4):
                for i in range(9):
                    a = math.tau * i / 9
                    v = s * math.cos(a) + f * math.sin(a)
                    r = (18, 30, 36, 50)[m]
                    fill(w, hd + UP * (200 - 26 * m) + v * r, v, UP, (math.tau * r / 9 * 0.92, 9, 25), W.BLUE if m == 3 else ROBIN, "a job", 424, 1172)
            for i in range(3):
                fill(w, hd + UP * (66 + 22 * i) + f * 40, f, UP, (7, 7, 21), W.BLUE, "a job", 424, 1172)
    for m in range(13):                                                      # and he is on the leaves
        rr = 330 + 48 * m
        cnt = round(math.tau * rr / 62)
        for i in range(cnt):
            g = math.tau * (i + 0.5 * (m % 2)) / cnt
            q = P(rr * math.cos(g), -675 + 10 * math.sin(3 * g + m), rr * math.sin(g) * 0.95)
            fill(w, q, UP + P(math.sin(7 * g), 0, math.cos(5 * g)) * 0.25, P(math.cos(g + 0.6), 0, math.sin(g + 0.6)), (44, 10, 56), W.BLUE if (i + m) % 3 == 0 else WOOD, "the leaves", 424, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "an arrow", "his face", "his feet", "a job", "all the birds of the air", "his wing", "his tail", "a robin", "the leaves")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 160, -1160], [0, -40, 0], 124),
    "him": eye([-860, 420, -780], [-420, 160, -100], 92),
    "jobs": eye([200, -360, -1130], [260, -560, -600], 100),
    "above": eye([200, 1080, -330], [0, -160, 0], 106),
}
PARTS = {"nucleus": "Nest", "membrane": "Ivy", "cytoplasm": ("Arrow", "even"), "sky": "Nave"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swift", "Space", 4), ("Beetle", "Time", 3), ("Ladybird", "Mass", 3))]
HIVES = []
