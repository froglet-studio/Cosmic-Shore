"""It is a spider's web and there is a fly, and she has been asked very nicely.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "comeintomyparlour"
SEED = 3078
NAME = "The Prettiest Little One That Ever You Did See"
DESCRIPTION = "It is a parlour, and it is up a winding stair, and it is all made of string. And there is a spider, and he has got a waistcoat on. And he has got a little table. And he says, will you come in? And there is a fly, and she is on the doorstep, and she says no thank you. She says, I have heard who goes up your stairs. And they do not come down. And he says that you must be tired. No. And he says there is a nice bed with sheets. No thank you. And he says I have got some cheese. And she is not silly! She said no to all of it. And so he went back in, and he said in a loud voice, what pretty wings. What lovely eyes, they are like diamonds. And she came back. She only wanted to hear a bit more. And a real one does do that! There is a kind that waves its arms about like the one that the fly wants to marry. And there is one that smells like it. And some have got a big white zigzag on the web that looks like a flower if you are a fly. So it never does pull them. It finds out what you came for, and it puts that in the middle. And he had already set the table for two. That is what I do not like. He knew."
SUBJECT = "The Spider and the Fly by Mary Howitt, will you walk into my parlour, flattery, web decorations stabilimentum"
ORIGIN = {
    "maker": "somebody who found out what she came for",
    "today": "it is laid for two",
    "needs": "one more compliment",
}
PARLOUR, SPIDER, FLY = W.TEAMS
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
    ax = W.unit(P(0.16, 0.22, -0.96))                                        # it is all made of string
    a = W.unit(X - ax * (X @ ax))
    b = np.cross(ax, a)
    if b[1] < 0:
        b = -b
    deep = lambda r: -70 - 0.00042 * (r - 430) ** 2
    M = 22
    spoke = lambda k: a * math.cos(math.tau * k / M) + b * math.sin(math.tau * k / M)
    for k in range(M):
        v = spoke(k)
        for i in range(15):
            r = 440 + 48 * i
            fill(w, v * r - ax * deep(r), ax, v, (15, 15, 45), W.BLUE, "string", 446, 1105)
    for t in range(15):
        for k in range(M):
            r = 446 + 45 * t + 45 * k / M
            v0, v1 = spoke(k), spoke(k + 1)
            q0, q1 = v0 * r - ax * deep(r), v1 * (r + 2) - ax * deep(r)
            for h in range(2):
                u = (h + 0.5) / 2
                q = (q0 + (q1 - q0) * u) - W.unit(v0 + v1) * 0.055 * r * 4 * u * (1 - u)
                d = q1 - q0
                fill(w, q, ax, d, (12 if t % 3 else 26, 12, np.linalg.norm(d) / 2 * 0.9), W.BLUE if t % 3 == 1 else PARLOUR, "string", 446, 1105)
    for i in range(16):                                                      # and some have got a big white zigzag
        for e in (-1, 1):
            r = 460 + 36 * i
            q = b * e * r + a * (34 if i % 2 else -34) - ax * (deep(r) - 34)
            fill(w, q, ax, b * e + a * (1.7 if i % 2 == 0 else -1.7), (30, 14, 76), SPIDER, "a zigzag", 446, 1105)
    c = P(-430, 150, -650)                                                   # there is a spider
    f = W.unit(P(0.86, -0.18, -0.36))
    s = np.cross(UP, f)
    s /= np.linalg.norm(s)
    u = np.cross(f, s)
    for q in W.fibonacci(230):
        v = f * q[0] * 180 + u * q[1] * 148 + s * q[2] * 150
        stripe = int((q[0] + 1) * 5) % 2 == 0 and q[1] > 0.1
        fill(w, c - f * 150 + v, f * q[0] / 180 + u * q[1] / 148 + s * q[2] / 150, f, (40, 15, 40), W.BLUE if stripe else SPIDER, "a spider", 446, 1105)
    h = c + f * 110
    for q in W.fibonacci(110):
        v = f * q[0] * 104 + u * q[1] * 84 + s * q[2] * 92
        waist = q[1] < 0.15 and q[0] > -0.5
        btn = waist and abs(q[2]) < 0.16
        fill(w, h + v, f * q[0] / 104 + u * q[1] / 84 + s * q[2] / 92, f, (32, 14, 32), FLY if btn else (PARLOUR if waist else SPIDER), "a waistcoat", 446, 1105)
    for (x, y, r) in ((-24, 26, 22), (24, 26, 22), (-60, 34, 15), (60, 34, 15)):
        nn = W.unit(f + s * x / 110 + u * y / 130)
        fill(w, h + nn * 112 + s * x * 0.4 + u * y * 0.3, nn, u, (r * 1.7, 16, r * 1.7), FLY, "a spider", 446, 1105)
    for i in range(5):
        fill(w, h + u * (96 + 24 * i), f, u, ((150, 80, 78, 76, 74)[i], (110, 74, 72, 70, 68)[i], 22), PARLOUR if i != 1 else FLY, "a waistcoat", 446, 1105)
    for e in (-1, 1):
        for k in range(4):
            y0 = h - f * (6 + 30 * k) + s * e * 80
            sp = (1.1, 0.45, -0.25, -0.95)[k]
            kn = y0 + s * e * (150 + 14 * k) + f * 170 * sp + u * (150 - 12 * k)
            ft = y0 + s * e * (270 + 20 * k) + f * 330 * sp - u * 150
            if k == 0:                                                       # there is a kind that waves its arms about
                ft = y0 + s * e * 130 + f * 330 + u * 270
            tube(w, [y0, kn, ft], [22, 19, 11], SPIDER, "its legs", 6, 34, lambda t, g: W.BLUE if 0.86 < t < 1.12 or t > 1.8 else SPIDER)
    fc = P(500, 20, -760)                                                    # and there is a fly, and she is on the doorstep
    ff = W.unit(P(-0.88, 0.16, -0.42))
    fs = W.unit(np.cross(UP, ff))
    fu = np.cross(ff, fs)
    for (o, r, n) in ((-150, (122, 76, 80), 110), (0, (80, 78, 82), 80), (104, (50, 58, 72), 50)):
        for q in W.fibonacci(n):
            v = ff * q[0] * r[0] + fu * q[1] * r[1] + fs * q[2] * r[2]
            fill(w, fc + ff * o + v, ff * q[0] / r[0] + fu * q[1] / r[1] + fs * q[2] / r[2], ff, (30, 13, 30), W.BLUE if o < -100 and int((q[0] + 1) * 5) % 2 else FLY, "a fly", 446, 1105)
    for e in (-1, 1):
        ec = fc + ff * 122 + fs * e * 58 + fu * 16                           # what lovely eyes, they are like diamonds
        for q in W.fibonacci(40):
            if q @ (fs * e + ff * 0.5) > -0.3:
                fill(w, ec + q * 48, q, W.tangent_pair(q)[0], (20, 14, 20), SPIDER, "lovely eyes", 446, 1105)
        wd = W.unit(-ff * 0.62 + fs * e * 0.62 + fu * 0.60)                  # what pretty wings
        wn = W.unit(np.cross(wd, W.unit(-ff * 0.5 + fs * e * 0.2 - fu * 0.8)))
        wa = np.cross(wn, wd)
        for i in range(9):
            t = i / 8
            half = 118 * math.sin(math.pi * (0.10 + 0.86 * t) ** 0.8) + 8
            n = max(1, round(half * 2 / 38))
            for j in range(n):
                q = fc + fu * 60 + fs * e * 40 + wd * (40 + 40 * i) + wa * (half * (2 * (j + 0.5) / n - 1))
                fill(w, q, wn, wd, (half * 2 / n * 0.88, 11, 36), FLY if j in (0, n - 1) or i == 8 else (W.BLUE if (i + j) % 3 else PARLOUR), "pretty wings", 446, 1105)
        for k in range(3):
            y0 = fc + ff * (50 - 48 * k) + fs * e * 60 - fu * 40
            tube(w, [y0, y0 + fs * e * 60 + fu * 10 + ff * 24 * (1 - k), y0 + fs * e * 92 - fu * 120 + ff * 40 * (1 - k)], [11, 10, 8], FLY, "a fly", 5, 26, None)
    for i in range(7):                                                       # and she is holding a little fan
        g = -0.9 + 0.3 * i
        v = W.unit(ff * math.cos(g) + fu * math.sin(g))
        fill(w, fc + ff * 176 - fu * 50 + v * 54, fs, v, (22, 10, 66), PARLOUR if i % 2 else SPIDER, "a fly", 446, 1105)
    for i in range(-4, 5):                                                   # the doorstep
        for j in range(-2, 3):
            fill(w, fc - fu * 176 + ff * 52 * i + fs * 48 * j, fu, ff, (45, 26, 49), PARLOUR if abs(i) == 4 or abs(j) == 2 else W.BLUE, "the doorstep", 446, 1105)
    for i in range(26):                                                      # and it is up a winding stair
        g = -0.95 - 0.23 * i
        y = -190 - 23 * i
        r = 660 + 7 * i
        o = P(math.cos(g), 0, math.sin(g))
        t = P(-o[2], 0, o[0])
        for m in range(4):
            fill(w, o * (r - 78 + 52 * m) + UP * y, UP, t, (49, 15, 116), W.BLUE if m in (1, 2) else PARLOUR, "a winding stair", 446, 1105)
        fill(w, o * r + UP * (y - 14) + t * 62, t, o, (18, 12, 200), PARLOUR, "a winding stair", 446, 1105)
        for m in range(3):
            fill(w, o * (r + 100) + UP * (y + 28 + 34 * m), o, UP, (12, 12, 31), PARLOUR, "a winding stair", 446, 1105)
    tc = P(-20, -500, -700)                                                  # and he had already set the table for two
    for m in range(4):
        r = 30 + 46 * m
        n = max(5, round(math.tau * r / 46))
        for i in range(n):
            g = math.tau * i / n
            o = P(math.cos(g), 0, math.sin(g))
            fill(w, tc + o * r, UP, o, (math.tau * r / n * 0.92, 14, 43), W.BLUE if m % 2 else FLY, "the table", 446, 1105)
    for i in range(26):
        g = math.tau * i / 26
        o = P(math.cos(g), 0, math.sin(g))
        fill(w, tc + o * 200 - UP * (44 + 10 * (i % 2)), o, UP, (44, 11, 80 + 18 * (i % 2)), FLY if i % 2 else W.BLUE, "the table", 446, 1105)
    for i in range(6):
        fill(w, tc - UP * (40 + 40 * i), Z, UP, (40, 40, 37), FLY, "the table", 446, 1105)
    for e in (-1, 1):
        p = tc + X * 104 * e + UP * 22
        for i in range(10):
            g = math.tau * i / 10
            o = P(math.cos(g), 0, math.sin(g))
            fill(w, p + o * 40, UP - o * 0.4, o, (23, 9, 24), SPIDER, "the table", 446, 1105)
        for d in (-1, 1):
            fill(w, p + Z * 64 * d, UP, X, (8, 9, 74), SPIDER, "the table", 446, 1105)
        for m in range(5):
            r = (24, 8, 8, 22, 28)[m]
            for i in range(6):
                g = math.tau * i / 6
                o = P(math.cos(g), 0, math.sin(g))
                fill(w, tc + X * 44 * e + Z * 90 + UP * (16 + 22 * m) + o * r, o, UP, (math.tau * r / 6 * 0.9, 7, 20), W.BLUE if m < 3 else SPIDER, "the table", 446, 1105)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "lovely eyes", "a waistcoat", "a fly", "a spider", "pretty wings", "its legs", "the table", "a zigzag", "the doorstep", "a winding stair", "string")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "spider": eye([-120, 160, -1150], [-360, 130, -640], 92),
    "fly": eye([240, 60, -1150], [480, 10, -760], 92),
    "side": eye([1100, 200, 60], [0, -60, -200], 106),
}
PARTS = {"nucleus": "Whichofus", "membrane": "Ithasbeenfed", "cytoplasm": ("Fly", "even"), "sky": "Verypatient"}
FLORA = [
    {"species": "Pollen", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cotton", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
    {"species": "QuakingGrass", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Milkweed", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.44},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Fregata", "Mass", 4), ("Archaeopteryx", "Charge", 4), ("Flyingfish", "Charge", 5), ("Owlfly", "Time", 4), ("SugarGlider", "Space", 3))]
HIVES = []
