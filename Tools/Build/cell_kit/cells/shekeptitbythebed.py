"""She glows in the dark and she thinks that it is pretty.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "shekeptitbythebed"
SEED = 3209
NAME = "It Was Such a Pretty Colour"
DESCRIPTION = "They had got a shed with a glass roof that let the rain in. And there were sacks and sacks of brown dirt, and it had got pine needles in it. And she boiled it in a big pot and she stirred it with a pole that was as tall as she was. And she did that for four years. And at the end of all of the sacks there was just a little bit, like a bit of salt. And they went back in the night, and he said, do not put the lamp on. And it was glowing. All the little dishes on the shelves were glowing blue, and they just stood there. And she kept some in her pocket, and she kept some next to her bed because it was nice to look at. And nobody knew. And her fingers got sore. And her notebooks are in a box that is made out of lead, and you have to wear a special suit to read them, and it is going to be like that for one thousand six hundred years. And one of them has got a recipe in it."
SUBJECT = "Marie Curie discovers radium in the shed, stirring pitchblende in a cauldron, glowing dishes at night, radioactive notebooks"
ORIGIN = {
    "maker": "four years of stirring",
    "today": "it is glowing and they have not put the lamp on",
    "needs": "to know what it does to your fingers",
}
SHED, HER, GLOW = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    hc = P(0, 660, 60)                                                       # she kept it because it was nice to look at
    ball(hc, (138, 158, 140), W.BLUE, "she thinks that it is pretty", 60, 15, lambda q: HER if q[1] > 0.5 or q[2] > 0.2 else W.BLUE)
    ball(hc + P(0, 170, 40), 74, HER, "she thinks that it is pretty", 28, 14)
    for e in (-1, 1):
        fill(w, hc + P(e * 52, 0, -140), -Z - UP * 0.5, X, (18, 24, 52), HER, "she thinks that it is pretty", 446, 1130)
        fill(w, hc + P(e * 52, 44, -136), -Z, X + UP * 0.2 * e, (14, 24, 58), HER, "she thinks that it is pretty", 446, 1130)
    fill(w, hc + P(0, -28, -150), -Z, UP, (24, 34, 62), W.BLUE, "she thinks that it is pretty", 446, 1130)
    fill(w, hc + P(0, -86, -130), -Z, X, (16, 24, 48), SHED, "she thinks that it is pretty", 446, 1130)
    for i in range(16):
        a = math.tau * i / 16; fill(w, P(math.cos(a) * 96, 486 + 10 * (i % 2), 60 + math.sin(a) * 90), P(math.cos(a), 0.3, math.sin(a)), UP, (36, 16, 62), W.BLUE, "she thinks that it is pretty", 446, 1130)
    for m in range(13):                                                      # in her big black dress
        t = m / 12; y = 430 - 70 * m * 1.35; r = 250 + 330 * t ** 0.7
        for i in range(30):
            a = math.pi * (-0.16 + 1.32 * i / 29); v = P(math.cos(a), 0, math.sin(a)); fold = 16 * math.sin(6 * a)
            p = P(v[0] * (r + 140 * math.exp(-((y - 330) / 160) ** 2) + fold), y, 90 + v[2] * (r * 0.95 + fold))
            if 480 < np.linalg.norm(p) < 1112: fill(w, p, v + UP * (0.8 if m < 2 else 0), UP, (1.32 * math.pi * r / 29, 16, 88), W.BLUE if (i % 10 == 4) else HER, "she boiled it in a big pot and she stirred it", 446, 1130)
    for e in (-1, 1):                                                        # and she held it in her hands
        pts = [P(e * 380, 330, 60), P(e * 610, 60, -60), P(e * 580, -260, -260), P(e * 370, -420, -390)]
        tube(w, pts, [120, 104, 84, 62], HER, "she held it in her hands", 12, 52, lambda t, g: W.BLUE if t > 2.75 or g % 6 == 0 else HER)
        T.limb(w, [P(e * 360, -430, -400), P(e * 250, -480, -400)], 58, W.BLUE, 40)
        for k in range(5):
            d = W.unit(P(-e * (0.75 - 0.05 * k), 0.10 * (k - 1.5), -0.35 + 0.14 * k))
            b = P(e * 230, -480 + 14 * (k - 2), -430 + 44 * (k - 1))
            tube(w, [b, b + d * 80, b + d * 150 + UP * 46], [24, 22, 18], W.BLUE, "her fingers got sore", 6, 34, lambda t, g: GLOW if t > 1.4 else W.BLUE)
    for m in range(4):                                                       # all the little dishes were glowing
        r = (170, 260, 340, 400)[m]
        for i in range(round(math.tau * r / 62)):
            a = math.tau * i / round(math.tau * r / 62); v = P(math.cos(a), 0, math.sin(a)); p = v * r + UP * (-470 + 28 * m * m * 0.7) + Z * -20
            if np.linalg.norm(p) > 455: fill(w, p, UP * (1 - 0.2 * m) - v * 0.35 * m, v, (58, 26, 84), W.BLUE if m == 3 or i % 6 == 0 else GLOW, "it was glowing", 446, 1130)
    for i in range(20):                                                      # it was such a pretty colour
        a = math.tau * i / 20 + 0.08; d = P(math.cos(a), math.sin(a), 0)
        if d[1] > 0.62 or d[1] < -0.72: continue
        for k in range(5 if i % 2 else 3):
            p = d * (478 + 64 * k) - Z * (170 + 20 * k)
            if np.linalg.norm(p) < 1112: fill(w, p, -Z, d, (32 - 2.5 * k, 32, 46), GLOW if k % 3 else W.BLUE, "it was such a pretty colour", 446, 1130)
    for e in (-1, 1):                                                        # all the little dishes on the shelves
        for m in range(4):
            y = 330 - 215 * m; a0 = 0.30 + 0.0 * m
            for i in range(6):
                a = -math.pi / 2 + e * (1.0 + 0.17 * i); v = P(math.cos(a), 0, math.sin(a)); R = min(930, math.sqrt(1070 ** 2 - y * y))
                p = v * R + UP * y
                fill(w, p, UP, v, (R * 0.17 * 0.95, 15, 110), W.BLUE if i in (0, 5) else SHED, "the dishes on the shelves", 446, 1130)
                if (i + m) % 2 == 0:
                    for g in range(8):
                        b = math.tau * g / 8; vv = P(math.cos(b), 0, math.sin(b))
                        fill(w, p + UP * 34 + vv * 32, vv - UP * 0.5, UP + vv * 0.5, (24, 13, 36), GLOW if g % 4 else W.BLUE, "the dishes on the shelves", 446, 1130)
                    ball(p + UP * 48, 17, GLOW, "the dishes on the shelves", 9, 13)
    for e in (-1, 1):                                                        # they had got a shed with a glass roof
        for i in range(9):
            for k in range(-4, 5):
                p = P(e * (60 + 88 * i), 1010 - 62 * i, 120 * k)
                if 560 < np.linalg.norm(p) < 1112 and (i % 2 == 0 or k % 2 == 0):
                    fill(w, p, UP + X * e * 0.7, X * e - UP * 0.7, (26 if k % 2 == 0 else 100, 24, 100 if k % 2 == 0 else 26), W.BLUE if (i * 3 + k) % 5 == 0 else SHED, "a shed with a glass roof that let the rain in", 446, 1130)
    for (x, z, k) in ((-640, -560, 1.0), (-470, -760, 0.8), (680, -500, 0.95), (-780, -330, 0.9)):          # sacks and sacks of brown dirt
        c = P(x, -790, z); c = c * min(1, 1010 / np.linalg.norm(c))
        ball(c, (112 * k, 128 * k, 96 * k), SHED, "sacks and sacks of brown dirt", 40, 15, lambda q: W.BLUE if abs(q[0]) < 0.12 else SHED)
        for i in range(8):
            a = math.tau * i / 8; fill(w, c + UP * 142 * k + P(math.cos(a), 0, math.sin(a)) * 36 * k, P(math.cos(a), -0.4, math.sin(a)), UP + P(math.cos(a), 0, math.sin(a)) * 0.6, (28 * k, 14, 50 * k), SHED, "sacks and sacks of brown dirt", 446, 1130)
    pt = P(250, -800, -640)                                                  # she stirred it with a pole
    for m in range(5):
        r = (70, 112, 126, 122, 112)[m]
        for i in range(14):
            a = math.tau * i / 14; v = P(math.cos(a), 0, math.sin(a)); p = pt + v * r + UP * (42 * m - 60)
            if np.linalg.norm(p) < 1112: fill(w, p, v, UP, (math.tau * r / 14 * 0.93, 16, 41), W.BLUE if m == 4 else SHED, "a pole that was as tall as she was", 446, 1130)
    rod(pt + UP * 60, pt + P(150, 420, 60), 26, W.BLUE, "a pole that was as tall as she was", 50)
    nb = P(-150, -830, -660)                                                 # her notebooks are in a box
    for i in range(-2, 3):
        for k in range(-1, 2):
            fill(w, nb + P(46 * i, 0, 56 * k), UP, Z, (44, 40, 54), SHED if (i + k) % 2 else W.BLUE, "one of them has got a recipe in it", 446, 1130)
    for i in range(3):
        for j in range(-1, 2): fill(w, nb + P(-40 + 40 * i, 42 + 26 * i, 8 * j) + X * 40 * j, UP, X, (92, 20, 39), GLOW if i != 1 else W.BLUE, "one of them has got a recipe in it", 446, 1130)
    for i in range(-14, 15):
        for k in range(-14, 15):
            p = P(64 * i, -900, 64 * k)
            if np.linalg.norm(p) < 1112 and (i + 3 * k) % 7: fill(w, p, UP, Z, (59, 10, 61), W.BLUE if (i * 2 + k) % 9 == 0 else SHED, "it had got pine needles in it", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "her fingers got sore", "she held it in her hands", "it was glowing", "she thinks that it is pretty", "one of them has got a recipe in it", "a pole that was as tall as she was", "the dishes on the shelves", "limb", "it was such a pretty colour", "sacks and sacks of brown dirt", "she boiled it in a big pot and she stirred it", "a shed with a glass roof that let the rain in", "it had got pine needles in it")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "hands": eye([240, -320, -1290], [0, -380, -300], 84),
    "pot": eye([920, -420, -840], [100, -520, -260], 90),
    "face": eye([-560, 760, -960], [0, 380, 0], 92),
}
PARTS = {"nucleus": "Atom", "membrane": "Lasttoleave", "cytoplasm": ("Spark", "even"), "sky": "Bringingalamp"}
FLORA = [
    {"species": "Earthstar", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.6},
    {"species": "PaperLantern", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Moonwort", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "MorningGlory", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.51},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Chauliodus", "Mass", 4), ("Zeus", "Space", 4), ("Comet", "Time", 4), ("Deinopis", "Charge", 4), ("MoonMoth", "Charge", 4))]
HIVES = []
