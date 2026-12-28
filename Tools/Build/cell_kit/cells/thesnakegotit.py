"""It is a plant at the bottom of the sea and it is prickly.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "thesnakegotit"
SEED = 3157
NAME = "He Put It Down Just for a Minute"
DESCRIPTION = "It is the oldest story that there is, and it is on some bricks. And he was a king and he was too much. He would not let anybody have a rest. So they made somebody to be his friend, out of clay, and he was all hairy and he ate grass with the deer. And they had a fight and nobody won. And then they were best friends straight away. And they did everything, they did a giant in a wood and they did a bull. And then his friend got poorly, and it was not in a fight, it was only in bed. And he would not let them take him. He sat there for seven days. And then he put on a lion and he went off to find out how you stop it. And he went through where the sun goes at night, and he ran. And he found an old man who had been in the flood, and he said, there is a plant. It is under the sea. So he tied stones on his feet and he went down. And it pricked him and he got it. And he did not eat it! He said that he would take it home and try it on an old person first. And he was hot, and there was a pool, and he put it down just for a minute. And a snake came up and had it. And the snake took its skin off and it was new. And he sat down and he cried. And then he went home and he showed the man the walls. He said, look how good the bricks are. I like that he did that."
SUBJECT = "Epic of Gilgamesh, Enkidu, plant of youth stolen by a snake, walls of Uruk, clay tablets, Utnapishtim"
ORIGIN = {
    "maker": "the sea, and it only made one",
    "today": "it is new and he is sitting down",
    "needs": "somebody to tell it to who can write",
}
SNAKE, WALL, KING = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    N = 9                                                                    # and the snake had it
    pts = []
    for i in range(23):
        t = i / 22
        a = -2.3 + 4.9 * math.pi * t
        y = -430 + 860 * t
        r = 600 + 40 * math.sin(3 * t)
        pts.append(P(math.cos(a) * r, y + 40 * math.sin(a), math.sin(a) * r))
    pts = [P(-760, -520, 330), P(-820, -480, -20)] + pts[1:]
    rad = [14, 34] + [64 + 22 * math.sin(math.pi * i / 22) for i in range(1, 23)]
    tube(w, pts, rad, SNAKE, "it is a snake", 10, 50, lambda t, g: W.BLUE if (int(t * 3) + abs((g * 10 / math.tau) % 10 - 5)) % 5 < 2 else SNAKE)
    e0 = pts[-1]; d0 = W.unit(pts[-1] - pts[-2])
    hd = e0 + d0 * 70 + UP * 30; f = W.unit(P(-0.55, -0.12, -0.83)); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    hd = P(150, 470, -540); tube(w, [e0, (e0 + hd) / 2 * 1.12, hd - f * 60], [66, 60, 58], SNAKE, "it is a snake", 10, 46, lambda t, g: SNAKE)
    ball(hd, (104, 70, 104), SNAKE, "it is a snake", 36, 14)
    for e in (-1, 1):
        ball(hd + s * e * 76 + u * 36 + f * 26, 27, KING, "it is a snake", 20, 13)
        for i in range(4):
            fill(w, hd + f * (104 + 38 * i) + u * 26 * e * (1 - 0.0 * i) + u * 6 * i * e, u * e, f, (92 - 16 * i, 15, 36), W.BLUE if i == 3 else SNAKE, "it is a snake", 446, 1130)
    pl = hd + f * 190                                                        # there is a plant and it is prickly
    rod(pl - s * 250, pl + s * 210, 26, WALL, "it was prickly", 42)
    for i in range(18):
        g = i * W.GOLDEN
        q = pl - s * (230 - 25 * i)
        v = u * math.cos(g) + f * math.sin(g)
        fill(w, q + v * 48, s, v, (13, 13, 60), W.BLUE if i % 2 else WALL, "it was prickly", 446, 1130)
    for i in range(12):
        g = math.tau * i / 12
        v = u * math.cos(g) + f * math.sin(g)
        for m in range(2):
            fill(w, pl - s * (262 + 34 * m) + v * (38 + 34 * m), -s + v * 0.5, v, (28 + 8 * m, 14, 44), W.BLUE if m and i % 2 else KING, "it was prickly", 446, 1130)
    for i in range(30):                                                      # and it took its skin off
        t = i / 29
        q = P(120 + 760 * t, -740 + 60 * math.sin(7 * t), -560 + 420 * t + 70 * math.cos(7 * t))
        for k in range(5):
            a = math.pi * (k + 0.5) / 5
            v = UP * math.sin(a) + W.unit(P(0.5, 0, 0.9)) * math.cos(a)
            if (i + 2 * k) % 7:
                fill(w, q + v * (52 * math.sin(math.pi * (0.1 + 0.8 * t)) + 8), v, P(0.86, 0, 0.5), (24, 11, 27), W.BLUE, "it took its skin off", 446, 1130)
    for k, (R, y0, n) in enumerate(((850, -850, 3), (930, -640, 0))):        # look how good the bricks are
        if n == 0:
            continue
        for j in range(8):
            for i in range(46):
                a = 0.10 * math.pi + (i + 0.5 * (j % 2)) / 46 * 0.80 * math.pi
                o = P(math.cos(a), 0, math.sin(a))
                tower = i % 9 < 3
                rr = R - (50 if tower else 0)
                if j > (7 if tower else 4 + (i % 2)):
                    continue
                q = o * rr + UP * (-800 + 56 * j)
                gate = 21 <= i <= 23 and j < 4
                if not gate and np.linalg.norm(q) < 1100:
                    fill(w, q, o, UP, (math.tau * R * 0.40 / 46 * 0.94, 30, 51), W.BLUE if (i + 2 * j) % 11 == 0 else WALL, "look how good the bricks are", 446, 1130)
    c = P(-390, -640, -600)                                                  # and he sat down and he cried
    h1 = sit(w, c, P(0.55, 0, -0.8), KING, 2.2, ((0.55, 0.55), (0.55, 0.55)), "he put it down just for a minute")
    for i in range(-2, 3):
        for k in range(-2, 3):
            for j in range(3):
                if abs(i) == 2 or abs(k) == 2 or j == 2:
                    fill(w, c + P(52 * i, -40 - 52 * (2 - j), 52 * k), UP if j == 2 else P(i, 0, k), X if j == 2 else UP, (47, 30, 47), WALL if (i + k) % 2 else W.BLUE, "he put it down just for a minute", 446, 1130)
    f = W.unit(P(0.55, 0, -0.8)); s = np.cross(UP, f)
    for m in range(5):                                                       # he had got a beard and a lion on
        for i in range(-2, 3):
            fill(w, h1 + f * (66 - 4 * abs(i) * 3) + s * 24 * i - UP * (44 + 27 * m), f + s * 0.25 * i, UP, (21, 14, 24), W.BLUE if m % 2 else KING, "he had got a lion on", 446, 1130)
    for i in range(20):
        g = math.tau * i / 20
        v = s * math.cos(g) + UP * math.sin(g)
        fill(w, h1 - f * 24 + v * 94, v - f * 0.2, v, (24, 16, 46), KING if i % 2 else W.BLUE, "he had got a lion on", 446, 1130)
    for i in range(30):                                                      # he was hot and there was a pool
        g = i * W.GOLDEN; r = 245 * math.sqrt((i + 0.5) / 30)
        fill(w, P(-20 + r * math.cos(g), -838, -640 + 0.72 * r * math.sin(g)), UP, X, (62, 40, 62), KING if i % 3 else W.BLUE, "there was a pool", 446, 1130)
    for e in (-1, 1):                                                        # and he tied stones on his feet
        ball(P(-700 + 95 * e, -720, -470 + 40 * e), 60, W.BLUE, "two stones", 34, 15)
        rod(P(-700 + 95 * e, -660, -470 + 40 * e), P(-640, -560, -520), 14, WALL, "two stones", 34)
    for k in range(5):                                                       # it is on some bricks
        b = P(560 + 74 * (k % 3) - 40 * (k // 3), -690 + 150 * (k // 3) - 10 * k, -470 + 30 * k)
        n = W.unit(P(-0.25, 0.25, -1)); al = W.unit(np.cross(n, UP))
        for i in range(-1, 2):
            for j in range(-1, 2):
                fill(w, b + al * 0 + UP * 44 * j + al * 22 * i, n, UP, (21, 40, 41), KING, "it is on some bricks", 446, 1130)
    for i in range(-15, 16):
        for k in range(-14, 14):
            q = P(64 * i, -872, 64 * k)
            if np.linalg.norm(q) < 1105 and (i * i + k) % 4:
                fill(w, q, UP, X, (59, 24, 59), W.BLUE if (i * 2 + k) % 9 == 0 else (KING if (i // 3 + k // 3) % 3 else WALL), "the floor", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it was prickly", "he had got a lion on", "he put it down just for a minute", "limb", "two stones", "it is on some bricks", "it took its skin off", "there was a pool", "it is a snake", "look how good the bricks are", "the floor")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "head": eye([-240, 640, -1180], [100, 430, -480], 84),
    "him": eye([-120, -330, -1240], [-360, -540, -540], 88),
    "walls": eye([240, 420, 1040], [0, -260, 200], 100),
}
PARTS = {"nucleus": "Brassdiver", "membrane": "Hundredstrokes", "cytoplasm": ("Bubbles", "even"), "sky": "Threehumps"}
FLORA = [
    {"species": "Nigella", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Stapelia", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Baobab", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.65},
    {"species": "Saguaro", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Chlamyphorus", "Charge", 4), ("Monitor", "Space", 4), ("Solifuge", "Mass", 4), ("Lycosa", "Time", 4), ("Cobra", "Charge", 2))]
HIVES = []
