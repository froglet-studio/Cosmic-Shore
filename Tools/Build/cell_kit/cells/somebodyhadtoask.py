"""It is a bowl and he has brought it back.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "somebodyhadtoask"
SEED = 3151
NAME = "It Was Not Even Him Who Wanted It"
DESCRIPTION = "They only got soup. And it was not soup, it was water that had had some oats in it. They got it three times a day and an onion twice a week. And they never had to wash the bowls, because they had licked them. And they sat there and they sucked their fingers. And there was one big boy whose dad used to have a cafe, and he said that if he did not get some more then he was afraid that he might eat the boy in the next bed in the night. And he had got a hungry sort of eye. So they all believed him. And they had a meeting and they picked, and it was Oliver. So people think that he was greedy, and he was not, he was only polite. And the man was so surprised that he had to hold on to the copper. And he hit him with the spoon. And they put a sign up on the gate and it said, five pounds to anybody who wants him. And the one who wrote it knew what it was like. He was twelve, and his dad went to prison for owing people money, and he had to stick labels on pots all day in a place with rats. And there was a boy there who was nice to him. He showed him how to do the string. And he was called Bob Fagin. And then he put his name on the bad one! And he never said why. He never told anybody about any of it, not his wife, not his children. They found it out after. And I would have said. I would have said sorry to Bob."
SUBJECT = "Oliver Twist asking for more, workhouse gruel, copper, Dickens in the blacking factory, Bob Fagin"
ORIGIN = {
    "maker": "nine boys, who had picked",
    "today": "everybody has stopped",
    "needs": "some more, please",
}
COPPER, BOYS, MASTER = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    for m in range(9):                                                       # he had to hold on to the copper
        y = -520 + 62 * m
        r = 540 + (20 if m in (0, 8) else 0)
        n = 46
        for i in range(n):
            a = math.tau * i / n
            o = P(math.cos(a), 0, math.sin(a))
            fill(w, o * r + UP * y, o, UP, (math.tau * r / n * 0.93, 22 if m % 4 else 32, 57), W.BLUE if m in (0, 4, 8) and i % 2 else COPPER, "that is the copper", 446, 1130)
            if m in (0, 4, 8) and i % 2 == 0:
                fill(w, o * (r + 30) + UP * y, o, UP, (24, 20, 24), W.BLUE, "that is the copper", 446, 1130)
    for q in W.fibonacci(170):
        if q[1] < -0.45:
            fill(w, q * P(560, 560, 560) - UP * 0, q, X + Z * 0.2, (74, 20, 74), W.BLUE if q[1] < -0.95 else COPPER, "that is the copper", 446, 1130)
    for k in range(5):                                                       # it was water that had had some oats in it
        a0 = math.tau * k / 5
        for i in range(9):
            a = a0 + 0.24 * i
            q = P(math.cos(a) * (400 - 20 * i), 230 + 62 * i, math.sin(a) * (400 - 20 * i))
            if np.linalg.norm(q) > 455 and np.linalg.norm(q) < 900:
                fill(w, q, P(math.cos(a), 0, math.sin(a)), P(-math.sin(a), 0.7, math.cos(a)), (64 - 5 * i, 14, 70), W.BLUE if i % 2 else BOYS, "it was steam mostly", 446, 1130)
    for k in range(22):                                                      # and a fire under it
        a = math.tau * k / 22
        for i in range(4 + k % 2):
            q = P(math.cos(a) * (430 - 22 * i), -820 + 48 * i, math.sin(a) * (430 - 22 * i))
            fill(w, q, P(math.cos(a), 0, math.sin(a)), UP + P(-math.sin(a), 0, math.cos(a)) * 0.4 * math.sin(i + k), (50 - 8 * i, 18, 46), W.BLUE if i == 4 else MASTER, "a fire", 446, 1130)
    c = P(640, -800, -400)                                                   # he hit him with the spoon
    f = W.unit(P(-0.80, 0, -0.55)); s = np.cross(UP, f)
    man(w, c, UP, f, MASTER, 3.2, ((0.6, 1.55), (0.7, 0.6)), 0.25, part="the man was so surprised")
    for q in W.fibonacci(150):
        fill(w, c + UP * 330 + f * 30 + (f * (q @ f) * 160 + s * (q @ s) * 168 + UP * q[1] * 170), q, UP - q * q[1] + s * 0.01, (48, 15, 48), W.BLUE if q @ f > 0.45 and abs(q @ s) < 0.45 else MASTER, "the man was so surprised", 446, 1130)
    hd = c + UP * 3.2 * 184
    for i in range(12):
        g = math.tau * i / 12
        v = f * math.cos(g) + s * math.sin(g)
        for m in range(2):
            fill(w, hd + v * (92 - 8 * m) + UP * (56 + 42 * m), v, UP, (44, 14, 42), W.BLUE if m == 0 else MASTER, "the man was so surprised", 446, 1130)
    for e in (-1, 1):
        ball(hd + f * 92 + s * e * 34 + UP * 14, 19, BOYS, "the man was so surprised", 17, 12)
    fill(w, hd + f * 98 - UP * 40, f, UP, (34, 14, 44), BOYS, "the man was so surprised", 446, 1130)
    l0 = c + UP * 620 + f * 210 - s * 130
    ld = W.unit(P(-0.75, 0.55, -0.1))
    rod(l0 - ld * 60, l0 + ld * 260, 22, W.BLUE, "the spoon", 42)
    ball(l0 + ld * 330, (84, 60, 84), COPPER, "the spoon", 32, 14, None, lambda q: q[1] < 0.35)
    c = P(110, -795, -740)                                                   # and it was Oliver
    f = W.unit(P(0.70, 0, 0.42)); s = np.cross(UP, f)
    man(w, c, UP, f, BOYS, 1.85, ((0.95, 1.0), (0.95, 1.0)), 0.1, part="he was only polite")
    bw = c + (f * 118 + UP * 185) * 1.85
    for m in range(4):
        r = 30 + 20 * m
        for i in range(10):
            g = math.tau * i / 10
            v = P(math.cos(g), 0, math.sin(g))
            fill(w, bw + v * r + UP * (4 * m * m), UP * -1 + v * 0.4 * m, v, (math.tau * r / 10 * 0.92, 13, 26), W.BLUE if m == 3 else COPPER, "they had licked them", 446, 1130)
    for i in range(12):
        g = math.tau * i / 12
        v = P(math.cos(g), 0, math.sin(g))
        fill(w, c + UP * (1.85 * 184 + 30) + v * 50, UP + v, v, (28, 13, 40), W.BLUE if i % 4 == 0 else BOYS, "he was only polite", 446, 1130)
    for j, (z, x0) in enumerate(((-560, -300), (-330, -520), (-60, -620), (230, -640))):      # and they sucked their fingers
        c = P(x0 - 60, -800, z)
        d = P(0.94, 0, -0.34) if j < 1 else P(0.35, 0, -0.94)
        d = W.unit(d); f = W.unit(P(0.75, 0, -0.50)); 
        for k in range(2):
            q = c + (P(-1, 0, 0.25) * 190 * k)
            if np.linalg.norm(q + UP * 100) > 1010:
                continue
            sit(w, q + UP * 40, f, BOYS, 1.55, ((0.5, 1.25), (0.8, 0.1)), part="they sucked their fingers")
            for i in range(-1, 2):
                fill(w, q + UP * 10 + np.cross(UP, f) * 58 * i, UP, np.cross(UP, f), (92, 46, 54), W.BLUE if i else COPPER, "a bench", 446, 1130)
            tb = q + f * 175 + UP * 130
            for i in range(-1, 2):
                fill(w, tb + np.cross(UP, f) * 58 * i, UP, np.cross(UP, f), (88, 18, 54), COPPER, "a bench", 446, 1130)
            for m in range(2):
                for i in range(8):
                    g = math.tau * i / 8
                    v = P(math.cos(g), 0, math.sin(g))
                    fill(w, tb + UP * (24 + 22 * m) + v * (22 + 13 * m), v, UP, (22, 12, 22), W.BLUE, "they had licked them", 446, 1130)
    for i in range(-15, 16):                                                 # five pounds to anybody who wants him
        for j in range(5):
            q = P(66 * i, 330 + 62 * j, 640 - 0.0004 * (66 * i) ** 2)
            if np.linalg.norm(q) < 1085 and abs(i) < 8:
                edge = j in (0, 4) or abs(i) == 7
                fill(w, q, -Z, UP, (62, 22, 58), W.BLUE if edge else MASTER, "they put a sign up", 446, 1130)
    for (x, y, dx, dy) in ((-250, 500, 0, 1), (-250, 500, 1, 0), (-250, 440, 1, 0), (-190, 400, 0, -1), (-250, 360, 1, 0)):
        for t in range(2):
            fill(w, P(x + dx * 46 * t, y + dy * 24 * t, 590), -Z, P(dx, dy, 0), (22, 20, 44), COPPER, "they put a sign up", 446, 1130)
    for i in range(-15, 16):
        for k in range(-14, 14):
            q = P(64 * i, -846, 64 * k)
            if np.linalg.norm(q) < 1105 and (i + 2 * k) % 4:
                fill(w, q, UP, X, (60, 12, 60), W.BLUE if (i * 3 + k) % 5 == 0 else BOYS, "the floor", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he was only polite", "they had licked them", "the spoon", "the man was so surprised", "they sucked their fingers", "limb", "a bench", "that is the copper", "a fire", "it was steam mostly", "they put a sign up", "the floor")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "him": eye([-60, -320, -1220], [200, -480, -560], 90),
    "boys": eye([-240, -360, -1160], [-480, -640, -300], 92),
    "above": eye([420, 980, -480], [0, 0, 0], 104),
}
PARTS = {"nucleus": "Potterswheel", "membrane": "Rungs", "cytoplasm": ("Spoon", "even"), "sky": "Undercroft"}
FLORA = [
    {"species": "Cabbage", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
    {"species": "Carrot", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Fritillary", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Strawberry", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Koala", "Space", 2), ("Helix", "Mass", 4), ("Colinus", "Time", 4), ("Micromys", "Charge", 4), ("Panda", "Charge", 2))]
HIVES = []
