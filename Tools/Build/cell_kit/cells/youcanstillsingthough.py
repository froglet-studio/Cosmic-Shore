"""There are four of them and she has got the little ones under her wings.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "youcanstillsingthough"
SEED = 3279
NAME = "It Was Only Meant to Be a Swim"
DESCRIPTION = "Their mum had died, and their dad had got married again, and she was all right at first. And he used to have them all sleeping in his room, in case. And she did not like that. So she took them out in a chariot, and she said, look, a lake, who wants a swim. And there was a girl and there were three boys, and two of them were twins. And when they were all in she got her stick out, and she did it, one two three four. And they were swans. And the big one said, how long for. And she said, nine hundred years. Three hundred on this lake and three hundred on the freezing one and three hundred on the far one. And then she felt a bit bad. So she said, you can keep your voices. And they sang. And people came from everywhere to hear it and they put up tents. And on the freezing one there was ice on the rocks and their feet stuck to it. And the big one put one under this wing and one under that wing and the last one on her chest, and she did that for three hundred years. And then they heard a little bell. And they had never heard a bell before."
SUBJECT = "The Children of Lir, Irish legend: Fionnuala and her three brothers turned into four white swans by their stepmother Aoife for nine hundred years, on Lough Derravaragh and the Sea of Moyle, singing, until a bell rings"
ORIGIN = {
    "maker": "a stepmother, with a stick",
    "today": "they are on the freezing one now",
    "needs": "a little bell",
}
BELL, SWAN, LAKE = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    ell = lambda v: P(v[0] * 560, v[1] * 520 - 30, v[2] * 560)                # and the big one put one under this wing and one under that wing
    for g in (-1, 1):
        for h in range(9):                                                    # each wing is rows of feathers, shut round the middle
            for i in range(13):
                t = i / 12; az = -math.pi / 2 + g * (0.62 + 0.30 * h * (0.55 + 0.45 * t)); el = 0.62 - 1.50 * t; v = P(math.cos(az) * math.cos(el), math.sin(el), math.sin(az) * math.cos(el)); R = 470 + 34 * (8 - h) * 0.35 + 90 * t + 16 * (h % 2)
                dn = W.unit(P(-math.cos(az) * math.sin(el) * -1, math.cos(el), -math.sin(az) * math.sin(el) * -1) * -1); p = v * R + UP * -20
                fill(w, p, v, dn, (100 if h < 8 else 80, 20, 84), W.BLUE if i == 12 or h == 0 and i % 2 else SWAN, "one under this wing and one under that wing", 446, 1130)
        for i in range(7):                                                    # and the tips of them cross at the bottom
            [fill(w, P(g * (400 - 74 * m + 20 * i), -560 - 34 * i - 14 * m, -430 + 40 * i + 14 * g), -Z - UP * 0.4, P(-g, -0.25, 0), (30, 16, 70), W.BLUE if m == 6 else SWAN if i % 2 else BELL, "she did that for three hundred years", 446, 1130) for m in range(7)]
    nk = [P(150, 420, 260), P(230, 590, 170), P(170, 780, 20), P(-20, 880, -120), P(-190, 800, -240), P(-230, 650, -330)]    # she sang
    tube(w, nk, [118, 92, 76, 70, 66, 62], SWAN, "and they sang", 12, 44, lambda t, k: W.BLUE if k % 7 == 6 else SWAN)
    h = P(-250, 610, -370); ball(h, (92, 84, 112), SWAN, "and they sang", 36, 15); [fill(w, h + P(-14 - 22 * m, -34 - 24 * m, -96 - 34 * m), P(0, 0.8, -0.5), P(-0.4, -0.4, -1), (70 - 14 * m, 26, 40), BELL, "you can keep your voices", 446, 1130) for m in range(4)]; [fill(w, h + P(-14 - 22 * m, -84 - 26 * m, -84 - 22 * m), P(0, 0.8, -0.5), P(-0.4, -0.7, -0.7), (52 - 10 * m, 18, 36), BELL, "you can keep your voices", 446, 1130) for m in range(3)]; [ball(h + P(66 * g, 26, -74), 19, LAKE, "you can keep your voices", 12, 11) for g in (-1, 1)]
    for j, (x, y, z, s) in enumerate(((-560, -190, -420, 1), (560, -170, -420, -1), (40, -540, -640, 1))):      # and the last one on her chest
        c = P(x, y, z); ball(c, (120, 96, 120), LAKE, "there were three boys", 40, 16, lambda q: W.BLUE if q[1] > 0.7 else LAKE)
        a = [c + P(0, 60, -70), c + P(0, 170, -130), c + P(50 * s, 250, -140), c + P(100 * s, 230, -170)]; tube(w, a, [44, 34, 30, 34], LAKE, "there were three boys", 8, 32, lambda t, k: W.BLUE if k % 5 == 4 else LAKE); [fill(w, a[3] + P(s * (44 + 26 * m), -10 - 14 * m, -14), -Z, P(s, -0.4, 0), (30 - 8 * m, 22, 30), BELL, "there were three boys", 446, 1130) for m in range(3)]; fill(w, a[3] + P(10 * s, 16, -36), -Z, UP, (13, 14, 13), BELL, "there were three boys", 446, 1130)
    for i in range(110):                                                      # there was ice on the rocks and their feet stuck to it
        a = i * W.GOLDEN; r = 1000 * math.sqrt((i + 0.5) / 110); y = -760 - 26 * math.sin(i * 1.3) * (r > 300); p = P(math.cos(a) * r, y, math.sin(a) * r)
        if np.linalg.norm(p) < 1090: fill(w, p, UP + P(math.sin(i), 0, math.cos(i * 2)) * 0.12, P(math.cos(i), 0, math.sin(i)), (96, 34, 88), W.BLUE if i % 6 == 0 else LAKE if i % 3 else BELL, "there was ice on the rocks", 446, 1130)
    for i in range(26): a = math.tau * i / 26; r = 700 + 90 * (i % 3); c = P(math.cos(a) * r, -745, math.sin(a) * r); [fill(w, c + UP * 50 * m, P(math.cos(a), 0, math.sin(a)), UP + P(math.cos(a), 0, math.sin(a)) * 0.3, (58 - 15 * m, 40 - 9 * m, 54), W.BLUE if m == 2 else BELL if i % 2 else LAKE, "three hundred on the freezing one", 446, 1130) for m in range(1 + (i * 5) % 4) if np.linalg.norm(c) < 1090]
    b = P(640, 560, 200)                                                      # and then they heard a little bell
    for m in range(6): r = (34, 62, 78, 90, 104, 130)[m]; [fill(w, b + P(math.cos(q) * r, 150 - 52 * m, math.sin(q) * r), P(math.cos(q), 0.2, math.sin(q)), UP, (r * 0.58, 18, 48), W.BLUE if m == 4 else BELL, "and then they heard a little bell", 446, 1130) for q in [math.tau * k / 10 for k in range(10)]]
    [fill(w, b + P(0, -140 - 34 * m, 0), -Z, UP, (30 + 14 * (m == 1), 30, 32), LAKE, "and then they heard a little bell", 446, 1130) for m in range(2)]; [fill(w, b + P(g * 190, 40 - 60 * m, 0), -Z, UP, (44, 44, 56), SWAN if m % 3 else W.BLUE, "they had never heard a bell before", 446, 1130) for g in (-1, 1) for m in range(-3, 9)]; [fill(w, b + P(-190 + 38 * m, 240 + 90 * (1 - abs(m - 5) / 5), 0), P(0, 1, -0.3), X, (40, 60, 38), BELL if m % 2 else W.BLUE, "they had never heard a bell before", 446, 1130) for m in range(11)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and they sang", "you can keep your voices", "there were three boys", "she did that for three hundred years", "one under this wing and one under that wing", "and then they heard a little bell", "limb")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "head": eye([-640, 700, -960], [-60, 480, 0], 84),
    "brothers": eye([560, -460, -1000], [100, -240, 0], 84),
    "bell": eye([900, 660, -640], [420, 420, 100], 80),
}
PARTS = {"nucleus": "Harpist", "membrane": "Lasttoleave", "cytoplasm": ("Snowflake", "even"), "sky": "Reedtip"}
FLORA = [
    {"species": "WindPine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Holly", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "MossCampion", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 1.6},
    {"species": "QuakingGrass", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Bison", "Space", 2), ("Penguin", "Time", 5), ("Skua", "Time", 4), ("Megaloceros", "Mass", 2), ("Mammuthus", "Charge", 2))]
HIVES = []
