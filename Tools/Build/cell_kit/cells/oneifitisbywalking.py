"""It is two of them and that means it is by boat.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "oneifitisbywalking"
SEED = 3252
NAME = "One if They Were Walking and Two if It Was Boats"
DESCRIPTION = "There were soldiers in the town, and they were going to go and get all of the gunpowder in the middle of the night, and nobody knew which way. They could walk round, or they could go over the water. So he said to the man who does the church, you go up the tower, and when you know, you put a lantern in the window. Put one if they are walking and put two if it is boats. And he went and he stood on the other side. And somebody had rowed him right past a big ship with guns on, and they had wrapped a petticoat round the oars so that they did not squeak. And he waited. And there was one. And then there was another one. So he got on a horse, and it was not even his horse, and he went and banged on everybody's door. And there was another man who did it as well, and he got further, and nobody knows his name because it does not go with anything. And they pinched the horse."
SUBJECT = "Paul Revere's midnight ride, 18 April 1775: two lanterns hung in the steeple of the Old North Church in Boston, one if by land and two if by sea, the rowing boat with muffled oars passing the warship Somerset and the galloping horse"
ORIGIN = {
    "maker": "a man who does the church, up a hundred and fifty stairs",
    "today": "the second one has just been lit",
    "needs": "his horse back",
}
LAMP, CHURCH, NIGHT = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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


def beast(w, c, u, f, dom, k=1.0, legs=84, neck=(62, 74), ears=34, nose=40, tail=((-20, -10), (-26, -58)), horns=None, trim=None, part="beast", head_turn=0.0):
    """Something on four legs. c is the ground under its middle; neck is how far on and how far up its head is from its shoulders."""
    u = W.unit(u)
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    h = lambda x, y, z=0.0: c + (f * x + u * y + s * z) * k
    trim = W.BLUE if trim is None else trim
    top = legs + 34
    w.part = part
    T.limb(w, [h(-84, top), h(-30, top - 6), h(26, top - 4), h(72, top + 6)], 36 * k, dom, 23 * k)
    a = (72 + neck[0], top + neck[1])
    T.limb(w, [h(76, top + 14), h((76 + a[0]) / 2 + 4, (top + a[1]) / 2 + 6), h(a[0] - 8, a[1] - 14)], 23 * k, dom, 20 * k)
    g = W.unit(f * math.cos(head_turn) + s * math.sin(head_turn))
    t = np.cross(u, g)
    o = h(*a)
    for q in W.fibonacci(30):
        w.plate(o + (g * (q @ X) * 38 + u * (q @ UP) * 31 + t * (q @ Z) * 28) * k, g * (q @ X) + u * (q @ UP) + t * (q @ Z), W.tangent_pair(g * (q @ X) + u * (q @ UP) + t * (q @ Z))[0], (18 * k, 10 * k, 18 * k), dom)
    T.limb(w, [o + (g * 30 - u * 7) * k, o + (g * (30 + nose * 0.6) - u * 15) * k, o + (g * (30 + nose) - u * 20) * k], 17 * k, trim, 17 * k)
    for e in (-1, 1):
        w.plate(o + (g * 26 + t * 25 * e + u * 10) * k, g * 0.5 + t * e, u, (11 * k, 11 * k, 11 * k), trim)
        m = max(1, round(ears / 22))
        for i in range(m):
            w.plate(o + (-g * 10 + t * (17 + 5 * i) * e + u * (34 + 22 * i)) * k, g, u + 0.25 * t * e, ((19 - 6 * i / m) * k, 10 * k, 21 * k), dom if i < m - 1 or m == 1 else trim)
        if horns is not None:
            for i in range(5):
                b = 0.45 * i
                w.plate(o + (-g * (6 + 44 * math.sin(b)) + t * 12 * e + u * (34 + 40 * (1 - math.cos(b)) + 22 * math.sin(b))) * k, t, u * math.cos(b) - g * math.sin(b), ((14 - 2 * i) * k, 12 * k, 19 * k), horns)
        for x, bend in ((-74, -13), (62, 5)):
            T.limb(w, [h(x, legs + 14, 21 * e), h(x + bend, legs * 0.5, 23 * e), h(x, 5, 23 * e)], 11 * k, dom, 18 * k)
            w.plate(h(x + 4, 1, 23 * e), u, f, (17 * k, 10 * k, 24 * k), trim)
    b = (-96, top + 6)
    p = [h(*b)] + [h(b[0] + x, b[1] + y) for x, y in tail]
    T.limb(w, p, 9 * k, dom, 17 * k)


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
    """A thick thing with a bend in it. bands says what colour it is, by how far along and which plate round."""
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
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, 16, L[-1] / m * 0.88), dom if bands is None else bands(u, e), part, 448.0, 1150.0)


def sit(w, c, f, dom, k, arms, part, face=True):
    """Somebody sitting down, legs over the edge. c is the seat."""
    f = W.unit(np.array(f, float))
    s = np.cross(UP, f)
    w.part = part
    T.limb(w, [c + UP * 12 * k, c + UP * 46 * k, c + UP * 84 * k], 27 * k, dom, 20 * k)
    for j, e in enumerate((-1, 1)):
        T.limb(w, [c + s * 15 * k * e + UP * 12 * k, c + (s * 17 * e + f * 58) * k + UP * 12 * k, c + (s * 18 * e + f * 66) * k - UP * 52 * k], 13 * k, dom, 19 * k)
        x, y = arms[j]
        T.limb(w, [c + (s * 30 * e + UP * 78) * k, c + (s * 44 * e + f * 26 * x + UP * (62 + 34 * y)) * k, c + (s * 44 * e + f * 66 * x + UP * (76 + 66 * y)) * k], 10 * k, dom, 18 * k)
    hd = c + UP * 124 * k + f * 3 * k
    for q in W.fibonacci(34):
        w.plate(hd + q * 29 * k, q, W.tangent_pair(q)[0], (17 * k, 11, 17 * k), W.BLUE if q @ f > 0.2 else dom)
    for e in (-1, 1):
        w.plate(hd + (f * 31 + s * 11 * e + UP * 5) * k + f * 6, f, s, (9 * k, 11, 9 * k), dom)
    return hd


def build(w):
    P = lambda a, b, c: np.array([a, b, c], float)

    def ball(c, R, dom, part, s=42, th=13, col=None, keep=None):
        R = np.array(R if hasattr(R, "__len__") else (R, R, R), float)
        for q in W.fibonacci(max(8, int(12.6 * (R.mean() / s) ** 2))):
            if keep is None or keep(q):
                fill(w, c + q * R, q / R, W.tangent_pair(W.unit(q / R))[0], (s * 0.94, th, s * 0.94), col(q) if col else dom, part, 446, 1130)

    def rod(a, b, size, dom, part, step=44, band=0):
        a, b = np.array(a, float), np.array(b, float)
        L = np.linalg.norm(b - a)
        d = (b - a) / L
        k = max(1, round(L / step))
        n = Z if abs(d[2]) < 0.8 else UP
        for i in range(k):
            fill(w, a + d * L * (i + 0.5) / k, n, d, (size, size, L / k * 0.92), W.BLUE if band and i % band == band - 1 else dom, part, 446, 1130)

    def disc(c, n, R, dom, part, s=46, th=11, col=None):
        n = W.unit(np.array(n, float))
        a, b = W.tangent_pair(n)
        m = max(1, round(R / s))
        for h in range(m + 1):
            rr = R * h / m
            k = max(1, round(math.tau * rr / s))
            for i in range(k):
                v = a * math.cos(math.tau * i / k) + b * math.sin(math.tau * i / k)
                fill(w, c + v * rr, n, np.cross(n, v) if h else a, (s * 0.92, th, math.tau * rr / k * 0.92 if h else s), col(h / m) if col else dom, part, 446, 1130)
    for i in range(8):                                                       # you put a lantern in the window
        a = math.tau * (i + 0.5) / 8; v = P(math.cos(a), 0, math.sin(a)); t0 = P(-v[2], 0, v[0])
        for m in range(15):
            y = -430 + 62 * m
            if v[2] < -0.8 and abs(y) < 0: continue
            fill(w, v * 545 + UP * y, v, UP, (46, 46, 59), W.BLUE if m % 5 == 2 else LAMP, "you put a lantern in the window", 446, 1130)
        for k in range(-3, 4):                                               # the top and bottom of it
            b = a + math.pi / 8 * 1.0; u = P(math.cos(b), 0, math.sin(b)); q = P(-u[2], 0, u[0])
            for y in (-455, 455):
                for g in (0, 1): fill(w, u * (505 + 46 * g) + q * 58 * k + UP * (y + 26 * g * (1 if y > 0 else -1)), UP, q, (50, 34, 55), W.BLUE if (k + i) % 4 == 0 else LAMP, "you put a lantern in the window", 446, 1130)
    for m in range(8):
        r = 500 * (1 - m / 8.6) ** 0.8; n = max(8, round(math.tau * r / 66))
        for i in range(n): a = math.tau * (i + 0.5 * (m % 2)) / n; v = P(math.cos(a), 0, math.sin(a)); fill(w, v * r + UP * (520 + 44 * m), v * 0.8 + UP, UP - v * 1.2, (math.tau * r / n * 0.94, 18, 72), W.BLUE if i % 5 == 0 else NIGHT if m in (2, 5) else LAMP, "you put a lantern in the window", 446, 1130)
    for i in range(17): a = math.tau * i / 17; fill(w, P(math.cos(a) * 92, 950 + math.sin(a) * 92, 0), P(math.cos(a), math.sin(a), 0), P(-math.sin(a), math.cos(a), 0), (30, 26, 32), LAMP if i % 3 else W.BLUE, "you put a lantern in the window", 446, 1130)
    for e in (-1, 1):                                                        # the church
        for m in range(22):
            y = -900 + 74 * m; p0 = P(e * 790, y, 120)
            if np.linalg.norm(p0) > 1040: continue
            for k in range(-2, 3):
                for s in (-1, 1): fill(w, p0 + P(s * 92, 0, 74 * k * 0.6), X * s, UP, (42, 22, 71), W.BLUE if (m * 2 + k) % 6 == 0 else CHURCH, "he went up the tower of the church", 446, 1130) if np.linalg.norm(p0 + P(s * 100, 0, 44 * k)) < 1112 else None
                fill(w, p0 + P(36 * k, 0, -104), -Z, UP, (34, 20, 71), W.BLUE if (m + k) % 5 == 0 else CHURCH if m % 4 else NIGHT, "he went up the tower of the church", 446, 1130) if np.linalg.norm(p0 + P(36 * k, 0, -104)) < 1112 else None
    for i in range(27):                                                      # with an arch over the window
        a = math.pi * (i + 0.5) / 27; p = P(math.cos(a) * 790, 330 + math.sin(a) * 640, 120)
        for g in range(2): fill(w, p + P(math.cos(a), math.sin(a), 0) * (46 * g - 30), P(math.cos(a), math.sin(a), 0), P(-math.sin(a), math.cos(a), 0), (120, 40, 82), W.BLUE if i % 4 == 0 and g else CHURCH, "he went up the tower of the church", 446, 1130) if np.linalg.norm(p + P(math.cos(a), math.sin(a), 0) * (46 * g - 30)) < 1090 else None
    l2 = P(690, 330, -330)                                                   # and then there was another one
    for i in range(8):
        a = math.tau * (i + 0.5) / 8; v = P(math.cos(a), 0, math.sin(a))
        for m in range(4): fill(w, l2 + v * 92 + UP * (52 * m - 80), v, UP, (16, 16, 50), W.BLUE if m == 3 else LAMP, "and then there was another one", 446, 1130)
        for y in (-120, 120): fill(w, l2 + v * 84 + UP * y, UP, v, (66, 24, 60), LAMP if i % 2 else W.BLUE, "and then there was another one", 446, 1130)
        for m in range(3): fill(w, l2 + v * (70 - 24 * m) + UP * (146 + 28 * m), v + UP, UP - v, (50 - 13 * m, 14, 36), LAMP, "and then there was another one", 446, 1130)
    ball(l2, (46, 66, 46), W.BLUE, "and then there was another one", 24, 13)
    sx = P(230, -600, -690); man(w, sx, UP, W.unit(P(0.5, 0, -0.6)), CHURCH, 1.2, ((0.6, 1.5), (0.4, 0.4)), 0.1, hat=W.BLUE, part="the man who does the church")
    for i in range(-2, 3):
        for k in range(2): fill(w, sx + P(56 * i, -20, 56 * k - 30), UP, X, (53, 26, 53), CHURCH if (i + k) % 3 else W.BLUE, "the man who does the church", 446, 1130)
    hs = P(-520, -640, -520); f = W.unit(P(-0.75, 0.05, -0.4)); beast(w, hs, UP, f, NIGHT, 1.7, legs=66, neck=(56, 56), ears=14, nose=38, tail=((-40, 6), (-90, -10)), horns=None, trim=W.BLUE, part="he got on a horse and it was not even his horse", head_turn=0.0)      # so he got on a horse
    man(w, hs + UP * 74 - f * 14, UP, f, LAMP, 1.15, ((0.9, 0.9), (0.6, 1.3)), 0.3, hat=NIGHT, part="he got on a horse and it was not even his horse")
    for m in range(5): fill(w, hs + UP * (190 - 10 * m) - f * (70 + 44 * m) + np.cross(UP, f) * 10 * math.sin(m), UP + np.cross(UP, f) * 0.6, f - UP * 0.2 * math.cos(m), (92 - 5 * m, 13, 42), W.BLUE if m == 4 else LAMP, "he got on a horse and it was not even his horse", 446, 1130)
    for i in range(-15, 16):                                                 # or they could go over the water
        for k in range(-15, 16):
            x, z = 66 * i, 66 * k; p = P(x, -850 + 18 * math.sin(0.02 * x + 0.01 * z), z)
            if np.linalg.norm(p) < 1112: wt = x > -150 + 120 * math.sin(0.006 * z); fill(w, p, UP - X * (0.36 * math.cos(0.02 * x + 0.01 * z) if wt else 0), X, (62, 18, 62), W.BLUE if (i * 2 + k) % 7 == 0 else NIGHT if wt else CHURCH, "they could walk round or they could go over the water", 446, 1130)
    sh = P(620, -700, -330); f = W.unit(P(-0.6, 0, -0.7)); s = np.cross(UP, f)      # right past a big ship with guns on
    for i in range(-5, 6):
        for m in range(4):
            for g in (-1, 1): fill(w, sh + f * 38 * i + UP * (1.4 * i * i + 34 * m) + s * g * (62 - 1.7 * i * i + 5 * m), s * g, f, (31, 16, 36), W.BLUE if m == 3 else NIGHT if m == 1 and i % 2 == 0 else CHURCH, "somebody had rowed him right past a big ship with guns on", 446, 1130)
    for (j, hh) in ((-3, 3), (0, 4), (3, 3)):
        b = sh + f * 38 * j + UP * 130; rod(b, b + UP * 72 * hh, 16, CHURCH, "somebody had rowed him right past a big ship with guns on", 46)
        for m in range(hh): fill(w, b + UP * (40 + 70 * m), f, s, (17, 17, 150 - 26 * m), W.BLUE, "somebody had rowed him right past a big ship with guns on", 446, 1130)
    rb = P(30, -800, -770)                                                   # they had wrapped a petticoat round the oars
    for i in range(-3, 4):
        for g in (-1, 1): fill(w, rb + X * 40 * i + UP * 2.4 * i * i + Z * g * (40 - 3 * i * i), Z * g - UP * 0.4, X, (40, 14, 38), W.BLUE if i % 3 == 0 else LAMP, "they had wrapped a petticoat round the oars", 446, 1130)
    for j in (-1, 1): sit(w, rb + P(56 * j, 14, 0), X, NIGHT if j < 0 else CHURCH, 0.8, ((0.8, 0.7), (0.8, 0.7)), "they had wrapped a petticoat round the oars"); [(rod(rb + P(40 * j, 50, 30 * g), rb + P(40 * j - 50, -10, 170 * g), 13, W.BLUE, "they had wrapped a petticoat round the oars", 44)) for g in (-1, 1)]
    for n in range(9):                                                       # he went and banged on everybody's door
        a = 0.25 + (math.pi - 0.5) * n / 8; c = P(math.cos(a) * 800, -800, 160 + math.sin(a) * 600); c = c * min(1, 990 / np.linalg.norm(c)); o = W.unit(P(c[0], 0, c[2])); t0 = np.cross(UP, o)
        for m in range(3):
            for k in (-1, 0, 1): fill(w, c + t0 * 58 * k + UP * 58 * m, -o, UP, (55, 60, 55), LAMP if m == 1 and k and n % 2 else W.BLUE if m == 0 and k == 0 else CHURCH, "he went and banged on everybody's door", 446, 1130)
        for g in (-1, 1): fill(w, c + UP * 196 + t0 * g * 46, UP + t0 * g, t0 * g - UP, (84, 20, 122), W.BLUE if n % 3 == 0 else NIGHT, "he went and banged on everybody's door", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "the man who does the church", "he got on a horse and it was not even his horse", "and then there was another one", "they had wrapped a petticoat round the oars", "somebody had rowed him right past a big ship with guns on", "limb", "he went and banged on everybody's door", "you put a lantern in the window", "he went up the tower of the church", "they could walk round or they could go over the water")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "horse": eye([-860, -400, -1040], [-240, -400, -200], 84),
    "boat": eye([360, -560, -1250], [140, -620, -300], 82),
    "above": eye([660, 760, -780], [100, 100, 0], 94),
}
PARTS = {"nucleus": "Rodeo", "membrane": "Gaslights", "cytoplasm": ("Firefly", "even"), "sky": "Tenpaces"}
FLORA = [
    {"species": "MushroomCoral", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "MermaidCup", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "TableCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1},
    {"species": "GiantPad", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Eel", "Charge", 2), ("Gull", "Space", 5), ("Angelfish", "Time", 5), ("Heron", "Mass", 4), ("Turtle", "Time", 2))]
HIVES = []
