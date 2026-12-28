"""It is a sea and it is under the ground.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "mushroomsasbigastrees"
SEED = 3153
NAME = "They Went In at One and Came Out of Another"
DESCRIPTION = "There was an old bit of paper, and it was in code, and it was the wrong way round. And it said go down this volcano. And you had to go on the right day, because a shadow points at the hole. And his uncle was a professor, and he was always cross, and he pulled his plants to make them grow faster. So they went. And they ran out of water, and he got lost in the dark, and he could hear them, but it was only the wall, they were miles away. And then it got light. And it was a sea! It was all the way down there and it had got a beach and clouds, and there was a wood, and it was mushrooms and they were as big as trees. And they made a raft and they saw two monsters having a fight. And then they blew up some rock to get past, and it all went wrong, and they went up. They went up on some hot lava, on the raft, faster and faster, and they came out of the top and they were in Italy. And it is not like that. It is not hollow, they can tell, because when there is an earthquake it rings. But they did dig a hole to see. It was in Russia and it took twenty years. And it is the deepest one in the world and it is only as wide as a plate. And it got too hot and the rock went like toffee. And they had only got a bit of the way. If it was an apple they would not even be through the skin. And they put a lid on it and it has got rust on."
SUBJECT = "Journey to the Centre of the Earth, Jules Verne, underground sea, giant mushrooms, Snaefell, Stromboli, Kola superdeep borehole"
ORIGIN = {
    "maker": "a very hot middle, and a crack to get in by",
    "today": "there are two of them having a fight",
    "needs": "a raft, and somebody to be cross with",
}
ROCK, CAP, SEA = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    def shroom(c, H, R, k, lean=0.0):                                        # it was mushrooms and they were as big as trees
        n = max(3, round(H / 56))
        for j in range(n):
            t = j / n
            r = R * (0.24 - 0.09 * math.sin(math.pi * t))
            q = c + UP * (H * (j + 0.5) / n) + X * lean * t * t * 100
            for i in range(7):
                g = math.tau * i / 7
                v = P(math.cos(g), 0, math.sin(g))
                if np.linalg.norm(q + v * r) < 1085:
                    fill(w, q + v * r, v, UP, (math.tau * r / 7 * 0.92, 14, H / n * 0.94), W.BLUE if (i + j) % 5 == 0 else (SEA if k % 3 == 2 else ROCK), "as big as trees", 446, 1130)
        tp = c + UP * H + X * lean * 100
        for m in range(7):
            g0 = math.pi * 0.5 * (m + 0.35) / 6.8
            r = R * math.sin(g0); y = 0.62 * R * math.cos(g0)
            nn = max(5, round(math.tau * r / 58))
            for i in range(nn):
                g = math.tau * (i + 0.5 * (m % 2)) / nn
                v = P(math.cos(g), 0, math.sin(g))
                q = tp + v * r + UP * y
                if np.linalg.norm(q) < 1085:
                    fill(w, q, v * math.sin(g0) + UP * math.cos(g0) * 1.4, v * math.cos(g0) - UP * math.sin(g0), (math.tau * r / nn * 0.92, 15, R * 0.24), W.BLUE if (i * 3 + m * 5) % 9 == 0 else CAP, "it was a mushroom wood", 446, 1130)
        for i in range(14):
            g = math.tau * i / 14
            v = P(math.cos(g), 0, math.sin(g))
            q = tp + v * R * 0.60 - UP * 4
            if np.linalg.norm(q) < 1085:
                fill(w, q, P(-v[2], 0, v[0]), v, (26, 11, R * 0.62), W.BLUE if i % 2 else CAP, "it was a mushroom wood", 446, 1130)
    for k, (x, z, H, R, le) in enumerate(((-800, -120, 700, 250, -0.2), (800, 60, 860, 260, 0.1), (-560, 520, 960, 270, 0.0), (480, 610, 800, 230, 0.2), (-640, -520, 360, 170, -0.1), (760, -430, 430, 180, 0.2), (0, 800, 700, 220, 0))):
        shroom(P(x, -820, z), H, R, k, le)
    for i, q in enumerate(W.fibonacci(800)):                                 # it had got a roof and clouds
        if q[1] < 0.60:
            continue
        r = 985 + 70 * math.sin(7 * q[0]) * math.cos(6 * q[2])
        if math.hypot(q[0] - 0.30, q[2] - 0.12) < 0.17:
            continue
        fill(w, q * r, q, W.tangent_pair(q)[0], (104, 34, 104), W.BLUE if i % 9 == 0 else ROCK, "the roof", 446, 1130)
        if i % 5 == 0:
            for m in range(2 + i % 3):
                fill(w, q * r - UP * (52 + 52 * m), Z, UP, (46 - 12 * m, 46 - 12 * m, 50), W.BLUE if m == 2 else ROCK, "the roof", 446, 1130)
    for i in range(48):                                                      # and it got light
        a = math.tau * i / 48
        o = P(math.cos(a), 0, math.sin(a))
        for h in range(2):
            fill(w, o * (520 + 70 * h) - UP * (60 - 30 * h) + UP * 26 * math.sin(4 * a + h), UP, P(-o[2], 0, o[0]), (60, 22, 62), W.BLUE if (i + h) % 3 else CAP, "it got light", 446, 1130)
    r0 = P(-40, -770, -640)                                                  # and they made a raft
    a1 = W.unit(P(0.92, 0, -0.38)); b1 = np.cross(UP, a1)
    for k in range(-3, 4):
        for i in range(-3, 4):
            fill(w, r0 + b1 * 48 * k + a1 * 56 * i, UP, a1, (43, 34, 53), W.BLUE if abs(i) == 2 else ROCK, "they made a raft", 446, 1130)
    for j in range(8):
        fill(w, r0 + UP * (40 + 48 * j), Z, UP, (24, 24, 45), ROCK if j % 3 else W.BLUE, "they made a raft", 446, 1130)
    for i in range(-3, 4):
        for j in range(5):
            wd = 1 - 0.09 * j
            fill(w, r0 + b1 * 0 + a1 * (30 + 40 * math.cos(i * 0.4)) + b1 * 46 * i * wd + UP * (130 + 48 * j), a1 + b1 * 0.2 * i, UP, (43 * wd, 12, 45), W.BLUE if (i + j) % 4 == 0 else CAP, "they made a raft", 446, 1130)
    for (x, k, up, dm) in ((-120, 1.25, 1.5, CAP), (120, 1.15, 0.2, W.BLUE), (-60, 1.35, 0.8, ROCK)):
        man(w, r0 + a1 * x - b1 * (60 if dm is not ROCK else -80) + UP * 20, UP, W.unit(P(0.4, 0, -0.9)), dm, k, ((0.7, up), (0.4, 0.3)), 0.2, part="his uncle was always cross")
    def neck(pts, rad, part, dm):
        tube(w, pts, rad, dm, part, 10, 46, lambda t, g: W.BLUE if int(t * 6) % 5 == 3 else dm)
    neck([P(300, -860, -470), P(420, -640, -560), P(560, -430, -560), P(480, -300, -640)], [104, 72, 52, 44], "two monsters having a fight", SEA)       # one had got a very long neck
    ph = P(420, -280, -680); f = W.unit(P(-0.85, -0.25, -0.35)); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    ball(ph, (64, 54, 64), SEA, "two monsters having a fight", 30, 13)
    for e in (-1, 1):
        for m in range(4):
            fill(w, ph + W.unit(f + u * 0.22 * e) * (70 + 30 * m) + u * 8 * e, u * e, f, (56 - 8 * m, 15, 29), W.BLUE if m == 3 else SEA, "two monsters having a fight", 446, 1130)
        ball(ph + s * e * 46 + u * 34, 15, CAP, "two monsters having a fight", 14, 11)
    ic = P(330, -640, -800)                                                  # and the other was all teeth
    f = W.unit(P(-0.75, 0.55, 0.15)); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    ball(ic, (96, 88, 88), SEA, "two monsters having a fight", 36, 14)
    for e in (-1, 1):
        for m in range(6):
            d = W.unit(f + u * 0.26 * e)
            fill(w, ic + d * (92 + 34 * m) + u * 6 * e, u * e, d, (72 - 9 * m, 17, 32), W.BLUE if m == 5 else SEA, "two monsters having a fight", 446, 1130)
            fill(w, ic + d * (92 + 34 * m) - u * 16 * e + s * (24 - 3 * m), s, u, (12, 12, 22), W.BLUE, "two monsters having a fight", 446, 1130)
    ball(ic + s * 80 + u * 34, 26, CAP, "two monsters having a fight", 18, 12)
    ball(ic - s * 80 + u * 34, 26, CAP, "two monsters having a fight", 18, 12)
    for j in range(17):                                                      # they went up on some hot lava
        y = 420 + 44 * j
        q0 = P(300, y, 120)
        for i in range(9):
            g = math.tau * i / 9 + 0.3 * j
            v = P(math.cos(g), 0, math.sin(g))
            q = q0 + v * 96
            if 480 < np.linalg.norm(q) < 1090:
                fill(w, q, v, UP + P(-v[2], 0, v[0]) * 0.5, (52, 15, 46), CAP if (i + j) % 3 else W.BLUE, "they went up", 446, 1130)
    for i in range(-16, 17):                                                 # and it was a sea
        for k in range(-16, 16):
            x, z = 64 * i, 64 * k
            y = -850 + 30 * math.sin(x / 100 + 0.8 * math.sin(z / 170)) * math.cos(z / 210)
            q = P(x, y, z)
            if np.linalg.norm(q) < 1105 and (i + 2 * k) % 6:
                fill(w, q, UP - X * 0.3 * math.cos(x / 100 + 0.8 * math.sin(z / 170)), Z, (60, 14, 60), W.BLUE if y > -834 else SEA, "it was a sea", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "two monsters having a fight", "his uncle was always cross", "limb", "they made a raft", "it got light", "it was a mushroom wood", "as big as trees", "they went up", "the roof", "it was a sea")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "raft": eye([-420, -420, -1130], [0, -600, -600], 90),
    "fight": eye([120, -260, -1230], [360, -480, -640], 88),
    "above": eye([-560, 520, -760], [60, 0, 0], 104),
}
PARTS = {"nucleus": "Toadstool", "membrane": "Holdthereins", "cytoplasm": ("Spore", "even"), "sky": "Threehumps"}
FLORA = [
    {"species": "Clubmoss", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.43},
    {"species": "Cooksonia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.48},
    {"species": "Cypress", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.45},
    {"species": "DevilsClaw", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Pterosaur", "Space", 2), ("Kentrosaurus", "Charge", 2), ("Pachycephalosaurus", "Time", 2), ("Kestrel", "Charge", 2), ("Flounder", "Mass", 4))]
HIVES = []
