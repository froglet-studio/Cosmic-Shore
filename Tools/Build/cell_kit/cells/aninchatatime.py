"""It is as heavy as a cow, and she is only one inch of it at a time.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "aninchatatime"
SEED = 3017
NAME = "It Will Not Go Anywhere if You Are Cross"
DESCRIPTION = "It is a piano, and it is on the wrong side of the road, and there are four men. They have got a strap and a little board with wheels on. And there are stairs. And nobody is lifting it, that is what I noticed. They only lean. One of them does all of the talking and he does not touch it. He says to me. To you. To me. To you. And it goes round the corner on one toe. And every time they go down a step it does a chord, all by itself, all of the notes that it has got. It is never a nice one. And they stop on the landing and they have to have a cup of tea, and it sits there with a blanket on, taking up all of the stairs, and nobody can go to the toilet. And there was one time when they had to take a window out and bring it in on a crane. And it went past upstairs, turning round, in the sky, with a man sitting on the lid. He was playing it. And then when it is in, they push it against the wall, and it is never, never going to move again, and my mum says, can we try it over there."
SUBJECT = "piano movers getting a piano down the stairs with a strap and dolly, hoisted by crane through a window"
ORIGIN = {
    "maker": "four men, and one of them does not touch it",
    "today": "to me. To you. To me",
    "needs": "a cup of tea on the landing",
}
PIANO, MEN, STAIRS = W.TEAMS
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
    A = -0.33                                                                # it goes down on one toe
    ex, ey, ez = P(math.cos(A), math.sin(A), 0), P(-math.sin(A), math.cos(A), 0), P(0, 0, 1)
    L = lambda x, y, z: ex * x + ey * y + ez * z
    H, B, D = 480, 560, 425
    def sheet(o, a, b, na, nb, half_a, half_b, dom, part, thick=12, skip=None):
        for i in range(na):
            for j in range(nb):
                x, y = (2 * (i + 0.5) / na - 1) * half_a, (2 * (j + 0.5) / nb - 1) * half_b
                if skip and skip(x, y):
                    continue
                rim = i in (0, na - 1) or j in (0, nb - 1)
                fill(w, o + a * x + b * y, np.cross(a, b), a, (2 * half_b / nb * 0.94, thick, 2 * half_a / na * 0.94), W.BLUE if rim else dom, part, 424, 1172)
    for e in (-1, 1):                                                        # its two ends
        sheet(ex * B * e, ey, ez, 20, 17, H, D, PIANO, "piano")
    sheet(ey * H, ex, ez, 25, 17, B, D, PIANO, "piano")
    sheet(-ey * H, ex, ez, 25, 17, B, D, PIANO, "piano")
    sheet(-ez * D - ey * 380, ex, ey, 23, 4, B, 96, PIANO, "piano")        # and they have taken the front off, to make it lighter
    for i in range(23):                                                      # it does a chord, all by itself
        x = -500 + 45.4 * i
        for j in range(19):
            y = -300 + 40 * j
            fill(w, L(x + 0.10 * y, y, D + 0), Z, ey, (12, 10, 37), W.BLUE if i % 4 else STAIRS, "strings", 424, 1172)
    for i in range(22):                                                      # all of the notes that it has got
        x = -525 + 50 * i
        down = (i * 5) % 7 < 2
        for j in range(4):
            fill(w, L(x, -238 - (22 if down else 0), -D - 30 - 48 * j), ey, ez, (45, 22, 46), W.BLUE, "keys", 424, 1172)
        if i % 7 not in (2, 6):
            for j in range(3):
                fill(w, L(x + 25, -206, -D - 26 - 44 * j), ey, ez, (26, 26, 42), PIANO, "black ones", 424, 1172)
        for j in range(5):
            fill(w, L(x, -282, -D - 20 - 46 * j), ey, ez, (47, 17, 43), PIANO, "piano", 424, 1172)
    for e in (-1, 1):
        for i in range(6):
            fill(w, L(530 * e, -320 - 38 * i, -D - 190 + 18 * i), ez, ey, (52, 44, 36), PIANO, "piano", 424, 1172)
        fill(w, L(120 * e - 60, -450, -D - 60), ey, ez, (44, 14, 96), STAIRS, "pedals", 424, 1172)
    for i in range(-5, 6):                                                   # a little board with wheels on
        for j in range(-2, 3):
            fill(w, L(58 * i, -H - 34, 74 * j), ey, ex, (70, 24, 54), STAIRS, "board", 424, 1172)
    for e in (-1, 1):
        for z in (-150, 150):
            for r in (18, 40):
                for i in range(8):
                    g = math.tau * i / 8
                    fill(w, L(230 * e + r * math.cos(g), -H - 88 + r * math.sin(g), z), Z, ex * math.cos(g) + ey * math.sin(g), (r * 0.7, 30, 20), W.BLUE, "wheels", 424, 1172)
    slope = math.tan(A)
    for k in range(-9, 10):                                                  # and there are stairs
        x = 118.0 * k
        y = -700 + slope * 1.0 * x
        for z in range(-7, 8):
            q = P(x, y, 62 * z)
            for m in (-1, 1):
                fill(w, q + X * 29 * m, UP, Z, (55, 17, 58), STAIRS, "stairs", 424, 1172)
            fill(w, q + X * 59 * 1 - UP * 22, X, UP, (58, 14, 38), W.BLUE if z in (-7, 7) else STAIRS, "stairs", 424, 1172)
        for m in range(6):
            fill(w, P(x, y + 20 + 46 * m, 480), Z, UP, (18, 18, 42), W.BLUE, "banister", 424, 1172)
        for m in range(3):
            fill(w, P(x + 39 * (m - 1), y + 300 + slope * 39 * (m - 1), 480), Z, P(1, slope, 0), (34, 34, 38), STAIRS, "banister", 424, 1172)
    def mover(c, f, k, arms, stride, part, lean):
        up = W.unit(UP + f * lean)
        man(w, c, up, f, MEN, k, arms, stride, hat=STAIRS, part=part)
    mover(P(610, -700 + slope * 610 + 16, -250), W.unit(P(-1, 0, 0.3)), 2.2, ((0.75, 0.3), (0.75, 0.4)), 0.7, "him below", 0.30)   # nobody is lifting it. They only lean
    mover(P(330, -700 + slope * 330 + 16, -640), W.unit(P(-0.6, 0, 1)), 1.8, ((0.7, 0.6), (0.6, 0.2)), 0.7, "him as well", 0.30)
    mover(P(-800, -700 - slope * 800 + 16, -60), X, 2.4, ((0.8, 0.1), (0.8, 0.0)), 0.6, "him above", -0.35)
    mover(P(-640, -700 - slope * 640 + 16, -560), W.unit(P(0.5, 0, -1)), 2.0, ((0.2, 1.0), (0.5, 0.2)), 0.0, "him who talks", 0.0)
    for k in range(3):                                                       # they have got a strap
        for i in range(44):
            t = math.tau * i / 44
            x, y = (B + 34) * math.cos(t), (H + 34) * math.sin(t)
            sc = 1 / max(abs(math.cos(t)), abs(math.sin(t)))
            q = L(min(B + 26, abs(x) * sc) * np.sign(x), min(H + 26, abs(y) * sc) * np.sign(y), -240 + 240 * k)
            side = abs(x) * sc / (B + 34) > abs(y) * sc / (H + 34)
            fill(w, q, ex if side else ey, ey if side else ex, (40, 13, 74), MEN, "strap", 424, 1172)
    for k in range(4):                                                       # and a blanket on it
        for i in range(-8, 9):
            fill(w, L(60 * i, H + 32 + 7 * math.sin(i + k), -330 + 60 * k), ey, ex, (57, 13, 56), MEN if (i + k) % 2 else W.BLUE, "blanket", 424, 1172)
    NOTE = ("...##", "...##", "...#.", "...#.", ".###.", "####.", ".##..")
    for k in range(6):                                                       # it is never a nice one
        c = P(-330 + 130 * k, 700 + 60 * (k % 2) - 40 * abs(k - 2), -330 - 40 * k)
        for a, row in enumerate(NOTE):
            for b, ch in enumerate(row):
                if ch == "#":
                    fill(w, c + X * 20 * (b - 2) + UP * 20 * (3 - a), Z, UP, (18.5, 18, 18.5), STAIRS if k % 2 else MEN, "a chord", 424, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "black ones", "keys", "pedals", "strings", "him below", "him as well", "him above", "him who talks", "piano", "strap", "blanket", "a chord", "wheels", "board", "limb", "banister", "stairs")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-60, 160, -1150], [0, 0, 0], 116),
    "keys": eye([-360, 260, -1050], [0, -160, -200], 98),
    "below": eye([1060, -260, -330], [0, -60, 0], 108),
    "above": eye([-760, 780, -460], [0, -60, 0], 108),
}
PARTS = {"nucleus": "MusicBox", "membrane": "Hehasnotsaid", "cytoplasm": ("Milking", "even"), "sky": "Edge"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 4), ("Kitten", "Mass", 2), ("Beetle", "Time", 3))]
HIVES = []
