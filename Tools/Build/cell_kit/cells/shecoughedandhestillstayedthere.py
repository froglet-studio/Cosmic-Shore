"""It is a table and her husband is under it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "shecoughedandhestillstayedthere"
SEED = 3426
NAME = "She Had Said That She Would Cough"
DESCRIPTION = "He had met a man in church, and the man was so good that he used to give half of his money back. So he had him to live in his house. And the man ate two whole birds and half a leg of lamb. And he said that it was a pity about everybody else. And everybody told him, that man is not what he says he is, and he did not have it. And he gave him the house. And he was going to give him his daughter. So his wife said, will you do one thing for me. Get under the table. And there was a cloth on it and it came down to the floor. And she said, I will cough, and you come out. And the good man came in. And he shut the door and he looked in the cupboard. And he said some things. And they were not church things. And she coughed. And nothing came out. And she said, I have got a cough. And he said, have a sweet. And she coughed again, and she banged on the top. And he said, do not worry about your husband, you could lead that one about by the nose. And the cloth went up."
SUBJECT = "Tartuffe by Moliere, act four: Orgon hides under the table with a long cloth while Elmire coughs, the hypocrite Tartuffe, liquorice, the casket of papers, Dorine the maid."
ORIGIN = {
    "maker": "her, and she had to think of it quickly",
    "today": "she has coughed four times",
    "needs": "a sweet",
}
CLOTH, SUPPER, ROOM = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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


def tube(w, pts, radii, dom, part, n=12, step=46.0, bands=None, th=16):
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
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, th, L[-1] / m * 0.88), dom if bands is None else bands(u / (len(P) - 1), e), part, 448.0, 1150.0)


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
    def rows(c, R, s, th, part, col, keep=lambda q: True, ax=UP, sx=X):         # a ball or an egg, laid in rows like bricks
        R = np.array(R, float); sz = np.cross(sx, ax); n = max(4, round(math.pi * R.mean() / s))
        for m in range(n):
            ph = math.pi * (m + 0.5) / n; k = max(4, round(math.tau * R.mean() * math.sin(ph) / s))
            for i in range(k):
                a = math.tau * (i + 0.5 * (m % 2)) / k; l = np.array([math.sin(ph) * math.sin(a), math.cos(ph), -math.sin(ph) * math.cos(a)])
                if not keep(l): continue
                g = lambda v: sx * v[0] + ax * v[1] + sz * v[2]
                e = np.array([math.cos(ph) * math.sin(a), -math.sin(ph), -math.cos(ph) * math.cos(a)]) * R; fill(w, c + g(l * R), W.unit(g(l / R)), W.unit(g(e)), (math.tau * R.mean() * math.sin(ph) / k * 0.95, th, math.pi * np.linalg.norm(e) / n * 0.96), col(l, m, i), part, 446, 1130)
    k = 64
    for h in range(14):                                                       # there was a cloth on it and it came down to the floor
        y = 440 - 80 * h
        for i in range(k):
            a = math.tau * i / k; fold = 34 * math.sin(i * math.tau / 8) * (0.3 + 0.7 * h / 13); R = 560 + fold + 10 * h; p = P(math.sin(a) * R, y, -math.cos(a) * R * 0.92); d_ = abs((a + math.pi) % math.tau - math.pi)
            if d_ < 0.86 * (max(0.0, 1 - ((y + 40) / 470) ** 2) ** 0.5 if y > -40 else 1.0 - 0.0 * h): continue
            fill(w, p, P(math.sin(a) + 0.5 * math.cos(i * math.tau / 8) * math.cos(a), 0, -math.cos(a) + 0.5 * math.cos(i * math.tau / 8) * math.sin(a)), UP, (math.tau * R / k * 1.02, 15, 77), W.BLUE if h == 12 else SUPPER if h == 11 and i % 2 else CLOTH, "it came down to the floor", 446, 1130)
    for i in range(30): a = math.radians(-6 + 192 * i / 29); e = P(math.cos(a) * 452, -20 + math.sin(a) * 440, 0); fill(w, e - Z * (450 - 0.00055 * e[0] ** 2), P(math.cos(a) * 0.5, math.sin(a) * 0.5, -1), P(-math.sin(a), math.cos(a), 0), (74, 30, 50), W.BLUE if i % 2 else SUPPER, "and the cloth went up", 446, 1130)
    for r in range(8): R = 40 + 78 * r; q_ = max(4, round(math.tau * R / 80)); [fill(w, P(math.cos(a) * R, 488, math.sin(a) * R * 0.92), UP, P(math.cos(a), 0, math.sin(a)), (math.tau * R / q_ * 0.95, 26, 74), W.BLUE if r == 6 or (r + i) % 9 == 0 else CLOTH, "it is a table", 446, 1130) for i, a in enumerate([math.tau * z / q_ for z in range(q_)])]
    for n, x in enumerate((-330, 330)):                                       # two whole birds and half a leg of lamb
        c = P(x, 520, -230); disc(c, UP, 150, W.BLUE, "two whole birds", 48, 14, lambda t: ROOM if t > 0.8 else W.BLUE); ball(c + UP * 76, (112, 70, 82), SUPPER, "two whole birds", 32, 14); [tube(w, [c + P(60, 90, g * 50), c + P(130, 130, g * 60), c + P(180, 160, g * 60)], [36, 22, 15], SUPPER, "two whole birds", 7, 32, lambda t, k: W.BLUE if t > 0.75 else SUPPER) for g in (-1, 1)]
    cd = P(0, 520, 40); rod(cd, cd + UP * 330, 32, ROOM, "it is a table", 46, 4); [[tube(w, [cd + UP * 200, cd + P(g * 110, 200, 0), cd + P(g * 160, 280, 0)], [15, 15, 18], ROOM, "it is a table", 6, 32), rod(cd + P(g * 160, 290, 0), cd + P(g * 160, 380, 0), 24, W.BLUE, "it is a table", 34), fill(w, cd + P(g * 160, 412, 0), Z, UP, (18, 16, 40), SUPPER, "it is a table", 446, 1130)] for g in (-1, 1)]; fill(w, cd + UP * 370, Z, UP, (20, 18, 56), SUPPER, "it is a table", 446, 1130)
    bt = P(-60, 520, -350); tube(w, [bt, bt + UP * 90, bt + UP * 140, bt + UP * 210], [46, 46, 22, 18], ROOM, "it is a table", 9, 36, lambda t, k: W.BLUE if k == 1 else ROOM)
    og = P(0, -900, -480); man(w, og, UP, -Z, SUPPER, 1.9, ((1.4, 2.0), (1.4, 2.0)), 0.0, hat=ROOM, part="nothing came out"); [fill(w, og + UP * 300 + P(math.cos(a) * 82, -40 * abs(math.sin(a)), math.sin(a) * 60 + 20), P(math.cos(a), 0, math.sin(a)), UP, (30, 12, 60), W.BLUE, "nothing came out", 446, 1130) for a in [math.tau * z / 12 for z in range(12)]]
    el = P(-560, -790, -480); tube(w, [el, el + UP * 160, el + UP * 330, el + UP * 470], [230, 170, 92, 84], ROOM, "she coughed", 20, 52, lambda t, k: W.BLUE if k in (0, 5) else SUPPER if k == 3 else ROOM, 17); eh = el + UP * 590; ball(eh, 92, SUPPER, "she coughed", 32, 14, lambda q: ROOM if q[1] > 0.5 or q[2] > 0.4 else SUPPER); ball(eh + P(0, 110, 30), 62, ROOM, "she coughed", 28, 13, lambda q: W.BLUE if q[1] > 0.6 else ROOM); [ball(eh + P(g * 32 + 14, 14, -84), 14, W.BLUE, "she coughed", 10, 10) for g in (-1, 1)]; tube(w, [el + P(60, 440, -20), el + P(130, 430, -90), el + P(70, 540, -120)], [38, 32, 26], ROOM, "I have got a cough", 8, 36, lambda t, k: W.BLUE if t > 0.8 else ROOM); tube(w, [el + P(-70, 440, 20), el + P(-110, 620, 60), el + P(-40, 800, 100), el + P(50, 900, 90)], [38, 32, 28, 26], ROOM, "she banged on the top", 8, 38, lambda t, k: W.BLUE if t > 0.85 else ROOM)
    [ball(eh + P(60 + 34 * m, -40 - 10 * m, -110 - 16 * m), 12 + 5 * m, W.BLUE, "I have got a cough", 11, 9) for m in range(3)]
    tf = P(570, -790, -480); tube(w, [tf, tf + UP * 160, tf + UP * 340, tf + UP * 480], [180, 168, 158, 100], CLOTH, "the good man came in", 18, 52, lambda t, k: W.BLUE if k == 7 else CLOTH, 17); th = tf + UP * 590; ball(th, 96, SUPPER, "the good man came in", 32, 14, lambda q: CLOTH if q[2] > 0.3 else SUPPER); disc(th + UP * 72, UP, 170, CLOTH, "the good man came in", 44, 16); [ball(th + UP * 112, (96, 60, 96), CLOTH, "the good man came in", 34, 13, lambda q: W.BLUE if abs(q[1]) < 0.16 else CLOTH)]; [ball(th + P(g * 34 - 16, 16, -88), 14, W.BLUE, "the good man came in", 10, 10) for g in (-1, 1)]; ball(th + P(-18, -14, -106), (18, 18, 26), SUPPER, "lead that one about by the nose", 12, 10)
    tube(w, [tf + P(-90, 420, -30), tf + P(-190, 330, -100), tf + P(-60, 330, -170)], [46, 40, 28], CLOTH, "do not worry about your husband", 9, 38, lambda t, k: SUPPER if t > 0.82 else CLOTH); tube(w, [tf + P(90, 420, -20), tf + P(170, 300, -60), tf + P(150, 200, -140)], [46, 38, 26], CLOTH, "have a sweet", 9, 38, lambda t, k: SUPPER if t > 0.82 else CLOTH); bx = tf + P(140, 170, -190); [fill(w, bx + v * 30, v, UP if abs(v[1]) < 0.5 else X, (56, 13, 56), W.BLUE if v[1] > 0 else ROOM, "have a sweet", 446, 1130) for v in (X, -X, Z, -Z, -UP)]; [ball(bx + P(18 * z, 40, 10 * z), 14, SUPPER, "have a sweet", 11, 10) for z in (-1, 0, 1)]
    for x in range(-6, 7): [fill(w, P(x * 82, -430 + 86 * y, 800 - 0.0 * x), -Z, UP, (79, 20, 83), W.BLUE if abs(x) == 2 and y < 7 or (y == 7 and abs(x) < 3) else SUPPER if abs(x) < 2 and y < 7 and (x + y) % 2 else ROOM, "he looked in the cupboard", 446, 1130) for y in range(11) if np.linalg.norm(P(x * 82, -430 + 86 * y, 800)) < 1080]
    for x in range(-12, 13): [fill(w, P(x * 88, -945, z * 88), UP, X, (83, 14, 83), W.BLUE if (x + z * 2) % 5 == 0 else ROOM if (x + z) % 2 else SUPPER, "he had him to live in his house", 446, 1130) for z in range(-11, 12) if np.linalg.norm(P(x * 88, -945, z * 88)) < 1100]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "nothing came out", "she coughed", "I have got a cough", "she banged on the top", "lead that one about by the nose", "the good man came in", "have a sweet", "do not worry about your husband", "two whole birds")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "under": eye([60, -420, -1620], [0, -420, 0], 66),
    "supper": eye([-420, 1000, -1100], [0, 220, 0], 78),
    "side": eye([1180, 60, -760], [0, -80, 0], 90),
}
PARTS = {"nucleus": "Candles", "membrane": "Casements", "cytoplasm": ("Teacup", "even"), "sky": "Chapel"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Beetle", "Mass", 3), ("Bee", "Mass", 3))]
HIVES = []
