"""It is a mirror and it has cracked.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "notallowedtolook"
SEED = 3145
NAME = "She Was Only Allowed to See It Backwards"
DESCRIPTION = "She lived in a tower on an island, and she was not allowed to look out of the window. And nobody had told her what would happen. She just knew that something would. So she had a mirror, and she looked at everything in that, the people going to market and the boats and somebody's funeral. And she sewed it. She sewed it all day long and all of it was the wrong way round. And she did not mind very much. And then there were two people who had just got married, and she said that she was a bit sick of shadows. And then a man came past on a horse and he was very shiny, and he was singing tirra lirra. And she got up. It only took three steps. And she looked, and she saw the lilies and she saw his hat. And the whole thing flew out of the window and the mirror cracked right across. And she went down and she got in a boat and she wrote her name on it. And she sang until she could not. And he saw her, and he said that she had a nice face. He did not even know that it was him! And I did not like it, and I said to my teacher, it is not fair, she only looked. And she said, that is what it is about. And she said that she had been in for two years once when she was my age, with her chest, and she had a mirror on her bed so that she could see the road. And she said that she would have looked as well."
SUBJECT = "The Lady of Shalott by Tennyson, mirror cracked from side to side, weaving, boat, Lancelot, Camelot"
ORIGIN = {
    "maker": "somebody who never said why",
    "today": "it has cracked right across and she has got as far as the window",
    "needs": "to be allowed to look out of it",
}
FRAME, CLOTH, RIVER = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    for h in range(4):                                                       # it is a mirror
        R = 480 + 52 * h
        n = round(math.tau * R / 60)
        for i in range(n):
            a = math.tau * i / n
            o = P(math.cos(a), math.sin(a), 0)
            fill(w, o * R - Z * (70 - 24 * abs(h - 1.5)), -Z + o * (h - 1.5) * 0.45, P(-o[1], o[0], 0), (48, 20, math.tau * R / n * 0.93), W.BLUE if (h == 0 and i % 2) or (h == 2 and i % 5 == 0) else FRAME, "it is a mirror", 446, 1130)
    for k in range(12):
        a = math.tau * (k + 0.5) / 12
        o = P(math.cos(a), math.sin(a), 0); t = P(-o[1], o[0], 0)
        for i in range(6):
            g = math.tau * i / 6
            fill(w, o * 716 - Z * 40 + (o * math.cos(g) + t * math.sin(g)) * 34, -Z, o * math.cos(g) + t * math.sin(g), (32, 16, 40), W.BLUE if k % 2 else FRAME, "it is a mirror", 446, 1130)
    q = P(-420, 330, -560)                                                   # and it cracked right across
    for i in range(15):
        d = P(58, (-74 if i % 2 else 14) - 10, 0)
        fill(w, q + d / 2, -Z, d, (24, 20, np.linalg.norm(d) * 1.02), CLOTH, "it cracked", 446, 1130)
        if i % 3 == 1:
            for e in (1, 2, 3):
                v = P(0.5 if i % 2 else -0.4, 1 if i % 6 == 1 else -1, 0)
                fill(w, q + d + W.unit(v) * 46 * e + X * 14 * math.sin(3 * e), -Z, v, (17 - 2 * e, 15, 44), CLOTH, "it cracked", 446, 1130)
        q = q + d
    c = P(-660, -770, -430)                                                  # and she got up
    f = W.unit(P(0.82, 0, -0.42)); s = np.cross(UP, f)
    man(w, c, UP, f, CLOTH, 3.2, ((0.6, 1.3), (0.7, 0.6)), 0.4, part="she got up")
    for m in range(12):
        r = 72 + 13 * m
        for i in range(14):
            g = math.tau * i / 14
            v = f * math.cos(g) + s * math.sin(g)
            fill(w, c + UP * (430 - 38 * m) + v * r - f * 5 * m, v, UP, (math.tau * r / 14 * 0.92, 13, 36), W.BLUE if m in (4, 11) else CLOTH, "she got up", 446, 1130)
    hd = c + UP * 3.2 * 184
    for i in range(9):
        for k in range(-2, 3):
            fill(w, hd - f * (78 + 5 * i) + s * 34 * k + UP * (60 - 44 * i) , -f + s * 0.3 * k, UP, (31, 14, 42), W.BLUE if (i + k) % 5 == 0 else FRAME, "she got up", 446, 1130)
    N = 150                                                                  # the whole thing flew out of the window
    for i in range(N):
        t = i / N
        a = 2.4 - 9.0 * t
        r = 850 - 60 * t + 40 * math.sin(9 * t)
        y = -500 + 1150 * t
        r = min(r, math.sqrt(max(0, 1040 ** 2 - y * y)))
        q = P(r * math.cos(a), y + 34 * math.sin(14 * t), r * 0.92 * math.sin(a))
        if q[2] < -430 and abs(q[0]) < 480 and abs(q[1]) < 480:
            continue
        L = r * 9.0 / N
        for h in range(-2, 3):
            pic = (i // 4 + h) % 4
            fill(w, q + UP * 44 * h, P(math.cos(a), 0.25 * math.sin(14 * t), math.sin(a)), P(math.sin(a), 0.12, -math.cos(a)), (41, 12, L * 0.93), W.BLUE if abs(h) == 2 else ((CLOTH, RIVER, FRAME, CLOTH)[pic]), "she sewed it", 446, 1130)
    k0 = P(560, -470, -600)                                                  # he was very shiny
    d = W.unit(P(-0.94, 0, -0.18))
    beast(w, k0 - UP * 250, UP, d, FRAME, 1.75, legs=86, neck=(56, 72), ears=20, nose=44, tail=((-34, 0), (-62, -34)), horns=None, trim=W.BLUE, part="he was singing", head_turn=0.0)
    p = k0 + UP * 56 - d * 30
    for i in range(4):
        fill(w, p + UP * (20 + 42 * i), d, UP, (88 - 4 * i, 62, 39), RIVER if i % 2 else W.BLUE, "he was singing", 446, 1130)
    ball(p + UP * 220, 44, W.BLUE, "he was singing", 26, 13)
    for i in range(6):
        fill(w, p + UP * (262 + 12 * i - 3 * i * i) - d * 26 * i, np.cross(UP, d), UP * 0.4 - d, (30, 26, 34), CLOTH, "he was singing", 446, 1130)
    rod(p + UP * 90 + d * 200, p + UP * 330 - d * 90, 15, CLOTH, "he was singing", 40)
    bt = P(-60, -800, -640)                                                  # and she wrote her name on it
    a = W.unit(P(0.95, 0, -0.30)); b = np.cross(UP, a)
    for i in range(-6, 7):
        hw = 88 * (1 - (abs(i) / 6.6) ** 2.4)
        for j in range(3):
            for e in (-1, 1):
                fill(w, bt + a * 50 * i + b * e * hw * (0.6 + 0.2 * j) + UP * (36 * j + 0.9 * i * i), b * e + UP * -0.3, a, (34, 14, 47), W.BLUE if j == 2 else CLOTH if (i + 12) % 3 == 0 and j == 1 else FRAME, "she got in a boat", 446, 1130)
        fill(w, bt + a * 50 * i + UP * (0.9 * i * i - 8), UP, a, (max(16, hw * 1.1), 13, 47), FRAME, "she got in a boat", 446, 1130)
    for i in range(-16, 17):                                                 # and she saw the lilies
        for k in range(-16, 16):
            x, z = 62 * i, 62 * k
            y = -850 + 18 * math.sin(z / 70 + 0.7 * math.sin(x / 180))
            q = P(x, y, z)
            if np.linalg.norm(q) < 1105 and (i + 3 * k) % 7:
                fill(w, q, UP - Z * 0.25 * math.cos(z / 70 + 0.7 * math.sin(x / 180)), X, (58, 12, 58), W.BLUE if y > -838 else RIVER, "the river", 446, 1130)
    for (x, z) in ((260, -760), (420, -820), (-330, -820), (700, -560), (180, -560)):
        c = P(x, -808, z)
        for m in range(2):
            for i in range(7):
                g = math.tau * i / 7 + 0.4 * m
                v = P(math.cos(g), 0, math.sin(g))
                fill(w, c + v * (52 - 22 * m) + UP * 26 * m, UP - v * (0.6 + 0.7 * m), v, (32, 12, 50), W.BLUE if m else RIVER, "the lilies", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it cracked", "she got up", "limb", "he was singing", "beast", "she got in a boat", "the lilies", "it is a mirror", "she sewed it", "the river")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "lady": eye([-240, 40, -1200], [-560, -160, -300], 88),
    "him": eye([300, -180, -1220], [460, -460, -500], 88),
    "above": eye([460, 960, -480], [0, 0, 0], 104),
}
PARTS = {"nucleus": "Fortuneteller", "membrane": "Lilypads", "cytoplasm": ("Splinter", "even"), "sky": "Stillwater"}
FLORA = [
    {"species": "Calla", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Cotton", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
    {"species": "Fuchsia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tursiops", "Time", 2), ("Tridacna", "Mass", 4), ("Megaptera", "Charge", 2), ("Zalophus", "Space", 2), ("CoconutCrab", "Mass", 4))]
HIVES = []
