"""It is a house and it is going round and she is asleep in it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "thecatwasunderthebed"
SEED = 3143
NAME = "She Fell Asleep Because It Went on So Long"
DESCRIPTION = "It was all grey. The grass was grey and the house was grey, and her aunt had gone grey, and she never laughed. And there was a trapdoor in the floor for when it came. And her aunt got in, and the dog went under the bed, and so she had to go and get him. And the house went round two or three times and then it went up. It went up like a balloon. And it was in the very middle, where there is no wind. And it went for miles. And the dog fell down the hole, and she saw his ear sticking up! It was holding him up, the air was. And she pulled him in by the ear and she shut the lid. And she thought that they were going to be all smashed up. But hours and hours went past, and it did not happen. And you can only be frightened for so long. So she got into bed and the dog got in as well, and she went to sleep. And I like that bit best. And after that it was all colours. And they are not red shoes, they are silver. They were only red for the film, because it was new to have colours and red looked better. And a real one did do it to somebody. He was called Matt and he was nineteen and he was in a caravan. And it threw him further than anybody has ever gone, it was nearly a quarter of a mile, and he landed in a field, and he only had a cut on his head. And it was from the lamp."
SUBJECT = "The Wonderful Wizard of Oz by L Frank Baum, Dorothy's house carried up by the cyclone, Toto, silver shoes, tornado"
ORIGIN = {
    "maker": "some wind from the north and some wind from the south",
    "today": "it is right in the middle, where it is quiet",
    "needs": "to go on for so long that you stop minding",
}
WIND, HOUSE, LAND = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    def rad(y):                                                              # and it went round and round
        t = (y + 860) / 1700
        return max(130 + 420 * t + 330 * t ** 3, math.sqrt(max(0, 505 ** 2 - y * y)))
    for k in range(8):
        N = 120
        for i in range(N):
            t = i / N
            y = -840 + 1420 * t
            a = math.tau * k / 8 + 7.4 * t ** 0.8
            r = rad(y)
            q = P(math.cos(a) * r + 60 * math.sin(3 * t), y, math.sin(a) * r)
            if np.linalg.norm(q) < 472 or np.linalg.norm(q) > 1085:
                continue
            L = max(40, r * 7.4 / N * 1.05)
            o = P(math.cos(a), -0.35, math.sin(a))
            for h in range(3):
                fill(w, q + UP * (34 * (h - 1)) + o * (12 * h), o, P(-math.sin(a), 0.42, math.cos(a)), (31, 12, L * 0.93), W.BLUE if h == 2 and i % 3 == 0 else (WIND if k % 4 != 3 or h else LAND), "it went round", 446, 1130)
    hc = P(-40, 640, -60)                                                    # it went up like a balloon
    u = W.unit(P(0.26, 0.93, -0.20)); f = W.unit(P(0.25, 0.14, -1) - u * (P(0.25, 0.14, -1) @ u)); s = np.cross(u, f); s = s if s[0] > 0 else -s
    for i in range(-3, 4):
        for j in range(5):
            for e in (-1, 1):
                door = e > 0 and i in (0,) and j < 3
                win = e > 0 and abs(i) == 2 and j in (2, 3)
                fill(w, hc + s * 58 * i + f * 175 * e + u * (52 * j - 110), f * e, u, (54, 16, 49), W.BLUE if win else (LAND if door else HOUSE), "it is a house", 446, 1130)
        for m in range(5):
            for e in (-1, 1):
                fill(w, hc + s * 62 * i + f * e * (205 - 48 * m) + u * (166 + 40 * m), f * e * 0.65 + u, s, (62, 16, 58), W.BLUE if m == 4 or i == 3 else LAND, "it is a house", 446, 1130)
    for i in range(-2, 3):
        for j in range(8):
            for e in (-1, 1):
                if j > 4 and abs(i) * 55 > (8 - j) * 44:
                    continue
                fill(w, hc + f * 62 * i + s * 208 * e + u * (52 * j - 110), s * e, u, (58, 16, 49), W.BLUE if i == 0 and j in (2, 3) else HOUSE, "it is a house", 446, 1130)
    for i in range(-3, 4):
        for k in range(-2, 3):
            if i == 2 and k in (0, 1):
                continue                                                     # there was a trapdoor
            fill(w, hc + s * 58 * i + f * 66 * k - u * 146, u, s, (62, 16, 54), W.BLUE if (i + k) % 3 == 0 else HOUSE, "it is a house", 446, 1130)
    fill(w, hc + s * 116 + f * 40 - u * 210, s, u, (110, 14, 100), LAND, "the lid", 446, 1130)
    for j in range(4):
        fill(w, hc - s * 120 - f * 60 + u * (330 + 42 * j), f, u, (56, 56, 39), W.BLUE if j == 3 else HOUSE, "it is a house", 446, 1130)
    tg = hc + s * 470 - u * 160 + f * 210                                     # it was holding him up, the air was
    beast(w, tg - UP * 40, UP, W.unit(P(0.7, 0.4, -0.6)), W.BLUE, 1.25, legs=52, neck=(34, 34), ears=40, nose=30, tail=((-26, 26), (-34, 52)), horns=None, trim=LAND, part="he was holding on to nothing", head_turn=0.0)
    bd = P(330, -560, -640)                                                  # so she got into bed
    a = W.unit(P(0.86, 0.16, 0.42)); b = W.unit(np.cross(UP, a)); n = np.cross(a, b); n = n if n[1] > 0 else -n
    for i in range(-4, 5):
        for k in range(-2, 3):
            fill(w, bd + a * 52 * i + b * 52 * k, n, a, (48, 44, 48), W.BLUE if i > 2 else ((HOUSE if (i + k) % 2 else LAND)), "she got into bed", 446, 1130)
        if i < 2:
            for k in range(-1, 2):
                fill(w, bd + a * 52 * i + b * 44 * k + n * (52 - 12 * abs(k) + (0 if i > -4 else -14)), n + b * 0.5 * k, a, (43, 20, 49), LAND if (i + k) % 2 else HOUSE, "she got into bed", 446, 1130)
    ball(bd + a * 142 + n * 62, 50, W.BLUE, "she got into bed", 28, 14, lambda q: HOUSE if q @ a > 0.2 or abs(q @ b) > 0.8 else W.BLUE)
    for e in (-1, 1):
        for i in range(4):
            fill(w, bd + a * (130 - 40 * i) + b * e * 66 + n * 48, n, a, (22, 15, 37), HOUSE if i < 3 else W.BLUE, "she got into bed", 446, 1130)
        for z in (-4.4, 4.6):
            for j in range(4 if z > 0 else 3):
                fill(w, bd + a * 52 * z + b * e * 118 + n * (46 * j - 66), a, n, (22, 22, 43), W.BLUE if j == 3 else HOUSE, "she got into bed", 446, 1130)
    for j in range(4):
        for k in range(-2, 3):
            if j == 3 and abs(k) == 2:
                continue
            fill(w, bd + a * 246 + b * 50 * k + n * (40 + 44 * j), a, n, (40, 14, 41), W.BLUE if k % 2 else HOUSE, "she got into bed", 446, 1130)
    cow = P(-640, -80, -470)                                                 # there was all sorts going round in it
    beast(w, cow, W.unit(P(0.35, 0.9, 0.1)), W.unit(P(0.85, -0.3, -0.4)), HOUSE, 2.0, legs=66, neck=(44, 20), ears=22, nose=40, tail=((-40, -10), (-52, -50)), horns=None, trim=W.BLUE, part="a cow", head_turn=0.0)
    for (x, y, z, r) in ((620, 130, -420, 0.5), (-470, 360, -620, -0.6), (560, 520, -330, 1.2), (-820, 330, 60, 0.2)):
        d = W.unit(P(math.cos(r), math.sin(r), 0.2)); e2 = W.unit(np.cross(d, Z))
        for i in range(-2, 3):
            fill(w, P(x, y, z) + d * 48 * i, Z, e2, (28, 14, 150), W.BLUE if i == 0 else LAND, "a bit of fence", 446, 1130)
        for h in (-1, 1):
            fill(w, P(x, y, z) + e2 * 42 * h - Z * 22, Z, d, (22, 14, 240), LAND, "a bit of fence", 446, 1130)
    w0 = P(-560, -845, -480)                                                 # and he only had a cut on his head
    for i in range(6):
        for n2, a2 in ((Z, X), (-Z, X)):
            for j in range(3):
                fill(w, w0 + X * (44 * i - 110) + n2 * 66 + UP * (40 + 44 * j), n2, UP, (41, 14, 41), W.BLUE if j == 1 and i % 2 else LAND, "a caravan", 446, 1130)
        fill(w, w0 + X * (44 * i - 110) + UP * 166, UP, X, (132, 16, 41), HOUSE if i % 2 else W.BLUE, "a caravan", 446, 1130)
    man(w, P(-330, -560, -700), W.unit(P(0.6, 0.6, -0.2)), W.unit(P(0.6, -0.6, 0)), LAND, 1.7, ((0.9, 1.5), (0.9, 1.2)), 0.7, part="further than anybody has ever gone")
    for i in range(-16, 17):                                                 # it was all grey
        for k in range(-16, 16):
            x, z = 64 * i, 64 * k
            r = math.hypot(x, z)
            q = P(x, -884 + 10 * math.sin(x / 70), z)
            if np.linalg.norm(q) < 1105 and r > 170 and (k % 3 or (i % 5 == 0)):
                fill(w, q, UP, X, (60, 14, 60), W.BLUE if (i + 5 * k) % 9 == 0 else LAND, "it was all grey", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he was holding on to nothing", "she got into bed", "further than anybody has ever gone", "limb", "it is a house", "the lid", "a cow", "beast", "a bit of fence", "a caravan", "it went round", "it was all grey")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "bed": eye([240, -300, -1190], [260, -520, -600], 88),
    "house": eye([-420, 460, -1080], [0, 520, -60], 92),
    "above": eye([620, 940, -360], [0, 60, 0], 104),
}
PARTS = {"nucleus": "Allthebettertohear", "membrane": "Itwaslikethat", "cytoplasm": ("Bedtime", "even"), "sky": "Thunderhead"}
FLORA = [
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
    {"species": "PaperLantern", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.35},
    {"species": "Sunflower", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Pollen", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("VampireSquid", "Charge", 4), ("Acherontia", "Time", 4), ("Lacewing", "Space", 3), ("Bathypterois", "Mass", 4), ("Whale", "Space", 2))]
HIVES = []
