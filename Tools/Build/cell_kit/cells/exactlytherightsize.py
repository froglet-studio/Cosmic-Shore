"""It is a bed and nobody has ever fitted it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "exactlytherightsize"
SEED = 3156
NAME = "It Was Never the Bed That Was Wrong"
DESCRIPTION = "There was a man who had a house on the road and he was ever so friendly. He said, come in, you look tired, I have got a bed and it is a magic one. It is the right size for everybody. And they were so pleased. And then they got in. And if you were too short then he got a hammer out and he made you longer, and if you were too long then he got the saw. So it was true! It was the right size for everybody afterwards. And nobody ever told, because nobody ever came back down the road. And he had really got two beds, and he had a look at you coming up the hill, and he picked the wrong one. So you could not even win if you were the right size. And then one came who had been doing all of the robbers one at a time, he was working his way along. And he said, that is clever, how does it work, show me. And he did show him. And I had a coat for school that was for a boy who was nine, and I was six, and my nan said that I would grow into it. And there is a girl in our class who has to sit on her hands because she writes with the wrong one. And I told my teacher about the bed. And she went a bit quiet. And then she said, you can get up now if you want to, Rosie, and use whichever one you like."
SUBJECT = "Procrustes and his bed, Theseus, stretching on the rack, one size fits all, hammer and saw"
ORIGIN = {
    "maker": "a man with a house by the road, and he was so friendly",
    "today": "this one is too long for it",
    "needs": "anybody at all who fits",
}
BED, LONG, SAW = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    for i in range(-11, 12):                                                 # it is the right size for everybody
        for k in range(-5, 6):
            fill(w, P(64 * i, -500, 62 * k), UP, X, (58, 17, 59), W.BLUE if (i + k) % 5 == 0 else BED, "it is a bed", 446, 1130)
    for i in range(-11, 12):
        for e in (-1, 1):
            for j in range(2):
                fill(w, P(64 * i, -556 - 52 * j, 345 * e), Z * e, X, (47, 15, 59), W.BLUE if j and i % 2 else BED, "it is a bed", 446, 1130)
    for (x, top) in ((-770, 330), (740, -330)):
        for e in (-1, 1):
            rod(P(x, -880, 330 * e), P(x, top + 60, 330 * e), 58, BED, "it is a bed", 56, 5)
            ball(P(x, top + 110, 330 * e), 50, W.BLUE, "it is a bed", 32, 14)
        for j in range(round((top + 520) / 62)):
            for k in range(-4, 5):
                arch = top + 90 * math.cos(k * 0.36) - 60
                y = -490 + 62 * j
                if y < arch and not (x < 0 and abs(k) < 2 and 5 < j < 9):
                    fill(w, P(x, y, 62 * k), X, UP, (57, 12, 57), W.BLUE if j % 4 == 3 else BED, "it is a bed", 446, 1130)
    for m in range(-5, 6):                                                   # and they had a blanket on
        for i in range(15):
            a = -0.35 + (math.pi + 0.15) * i / 14
            v = P(0, math.sin(a), math.cos(a))
            fill(w, P(66 * m, 0, 0) + v * 486, v, X, (90, 13, 60), (LONG, W.BLUE, SAW)[(m // 2 + i // 2) % 3] if (m + i) % 5 else W.BLUE, "a blanket", 446, 1130)
    hd = P(-600, -270, -120)                                                 # he was too long
    for i in range(-2, 3):
        for k in range(-3, 4):
            fill(w, P(-610 + 60 * i, -420 + 14 * abs(i), -40 + 60 * k), UP + X * 0.2 * i, X, (56, 40, 56), W.BLUE, "a pillow", 446, 1130)
    ball(hd, 128, LONG, "he was so tired", 40, 15)
    f = W.unit(P(0.35, 0.45, -0.85)); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    for e in (-1, 1):
        ball(hd + f * 124 + s * e * 48 + u * 26, 26, W.BLUE, "he was so tired", 20, 12)
        fill(w, hd + f * 152 + s * e * 48 + u * 26, f, u, (15, 12, 15), SAW, "he was so tired", 446, 1130)
    for i in range(8):
        g = math.tau * i / 8
        fill(w, hd + f * 132 - u * 46 + (s * math.cos(g) * 30 + u * math.sin(g) * 24), f, s * math.sin(g) - u * math.cos(g), (13, 13, 20), SAW, "he was so tired", 446, 1130)
    for i in range(26):
        a = i * W.GOLDEN
        fill(w, hd - X * 60 + P(-60, 70 * math.sin(a), 70 * math.cos(a)) * 1.2 + UP * 40, P(-0.6, math.sin(a), math.cos(a)), P(-1, 0.6 * math.sin(a), 0), (24, 14, 70), W.BLUE if i % 4 == 0 else LONG, "he was so tired", 446, 1130)
    for e in (-1, 1):
        z = -60 + 125 * e
        tube(w, [P(395, -330, z), P(600, -300, z), P(800, -290, z), P(935, -300, z)], [86, 76, 64, 56], LONG, "he was too long", 11, 48, lambda t, g: W.BLUE if 1.9 < t < 2.15 else LONG)
        for m in range(4):
            for i in range(-1, 2):
                fill(w, P(975, -290 + 46 * m, z + 38 * i * (1 - 0.08 * m)), X, UP, (35, 34, 43), W.BLUE if m == 3 else LONG, "he was too long", 446, 1130)
        tube(w, [P(-430, -250, z * 2.2), P(-250, -330, z * 2.4 - 160 * (e < 0)), P(-60, -300, -470 if e < 0 else 440)], [50, 42, 32], LONG, "he was too long", 8, 44, lambda t, g: W.BLUE if t > 1.6 else LONG)
    c = P(480, -885, -600)                                                   # he was ever so friendly
    f = W.unit(P(0.55, 0, 0.45)); s = np.cross(UP, f)
    man(w, c, UP, f, SAW, 2.35, ((0.95, 0.9), (0.9, 1.1)), 0.35, hat=BED, part="he was ever so friendly")
    a0 = P(560, -300, -440); d = W.unit(P(0.42, 0.10, 0.90)); up = W.unit(UP - d * d[1])                  # and then he got the saw
    for i in range(13):
        h = 150 - 6 * i
        for j in range(3):
            q = a0 + d * (52 * i) + up * (150 + h * (j - 1) * 0.32)
            fill(w, q, np.cross(d, up), d, (h * 0.31, 13, 48), W.BLUE if j == 2 else SAW, "he got the saw", 446, 1130)
        for t in range(2):
            fill(w, a0 + d * (52 * i + 26 * t - 12) + up * (150 - h * 0.52 - 16), np.cross(d, up), up, (15, 12, 30), W.BLUE, "he got the saw", 446, 1130)
    for i in range(10):
        g = math.tau * i / 10
        fill(w, a0 - d * 78 + up * 150 + (d * math.cos(g) + up * math.sin(g)) * 62, np.cross(d, up), -d * math.sin(g) + up * math.cos(g), (28, 26, 36), BED, "he got the saw", 446, 1130)
    b = P(-440, -720, -640)                                                  # he had really got two
    for i in range(-3, 4):
        for k in range(-2, 3):
            fill(w, b + P(46 * i, 0, 44 * k), UP, X, (41, 26, 42), W.BLUE if k == 0 else BED, "he had got two", 446, 1130)
    for e in (-1, 1):
        for k in range(-2, 3):
            for j in range(4 if e < 0 else 2):
                fill(w, b + P(166 * e, -20 + 42 * j, 44 * k), X, UP, (40, 22, 39), W.BLUE if j == 3 else BED, "he had got two", 446, 1130)
        for k in (-1, 1):
            rod(b + P(150 * e, -150, 84 * k), b + P(150 * e, -20, 84 * k), 26, BED, "he had got two", 42)
    beast(w, b + UP * 26, UP, W.unit(P(-0.9, 0, -0.4)), SAW, 0.85, legs=40, neck=(30, 34), ears=30, nose=20, tail=((-20, 24), (-10, 60)), horns=None, trim=W.BLUE, part="only the cat fits", head_turn=0.0)
    h0 = P(-60, -800, -690)                                                  # and a hammer for the short ones
    rod(h0 - X * 210, h0 + X * 60, 34, BED, "a hammer", 45, 3)
    for i in range(12):
        g = math.tau * i / 12
        v = X * math.cos(g) + UP * math.sin(g)
        for m in range(-2, 3):
            fill(w, h0 + X * 110 + Z * 46 * m + v * 66, v, Z, (33, 15, 43), W.BLUE if abs(m) == 2 else SAW, "a hammer", 446, 1130)
    for i in range(-15, 16):
        for k in range(-14, 14):
            q = P(64 * i, -900, 64 * k)
            if np.linalg.norm(q) < 1105 and k % 5:
                fill(w, q, UP, X, (59, 16, 59), W.BLUE if (i + 2 * (k // 5)) % 6 == 0 else (LONG if (i + k // 5) % 2 else SAW), "the floor", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he got the saw", "he was so tired", "he was ever so friendly", "limb", "he was too long", "only the cat fits", "he had got two", "a hammer", "a pillow", "a blanket", "it is a bed", "the floor")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "face": eye([-420, 240, -1130], [-500, -220, -120], 86),
    "feet": eye([900, 60, -960], [620, -300, -160], 90),
    "above": eye([80, 1010, -560], [0, -160, 0], 104),
}
PARTS = {"nucleus": "Toolbox", "membrane": "Grandhotel", "cytoplasm": ("Peg", "even"), "sky": "Lanternroom"}
FLORA = [
    {"species": "Hollyhock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Aurora", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.2},
    {"species": "Hydrangea", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Ginkgo", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Chlamydoselachus", "Time", 4), ("Fox", "Time", 2), ("Manis", "Charge", 4), ("Ailurus", "Mass", 4), ("Wisp", "Space", 4))]
HIVES = []
