"""It is a boy and he has tied somebody up.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theyhadtopayhisdadinstead"
SEED = 3394
NAME = "They Asked for Two Thousand and Then for Fifteen Hundred"
DESCRIPTION = "There were two men and they needed some money. So they pinched a boy, and his dad was rich. And they took him up to a cave, and there were blankets, and there were sausages, and they thought, he will want his mum. And he had the best time of his life. He had got two buzzard feathers in his hair and he said that he was an Indian chief. And he said, you are my prisoner, and I am going to scalp you when it gets light. And he talked all through dinner. He said, have trees moving made the wind. And have oxen got feet. And why are oranges round. And they said, go to sleep. And he did not. And the one called Bill woke up, and he was screaming, because the boy was sitting on his chest, and he had got the bacon knife. And the next day he put a hot potato down Bill's neck. And he got Bill with a stone, just behind the ear, and Bill fell in the washing up. And then Bill had to be the horse, and it was ninety miles to the fort, and he had sand for his oats. And he had to go on his hands and knees. So they wrote to the boy's dad, and they said, we will give him back for fifteen hundred. And he wrote back. And he said, I think that is a bit high. You bring him home, and you give me two hundred and fifty, and I will take him off your hands. And you had better come at night, because of the neighbours. And they had a look at each other. And they paid it. And his dad said, I can hold him for ten minutes."
SUBJECT = "The Ransom of Red Chief by O. Henry: two kidnappers Bill and Sam, a red haired boy in a cave playing Indian scout, Bill ridden as a horse, the father's counter offer of 250 dollars."
ORIGIN = {
    "maker": "two men, and it was a bad idea",
    "today": "he is on about oranges",
    "needs": "a horse that goes a bit faster",
}
HAIR, CAVE, FACE = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    HR = P(0, 70, 60)                                                         # and he had the best time of his life
    def fc(q, m, i):
        x, y, z = q
        if z < 0 and abs(math.hypot(x / 0.92, (y + 0.14) / 0.88) - 0.80) < 0.09: return CAVE
        if z < 0 and 0.30 < abs(x) < 0.62 and -0.02 < y < 0.20: return W.BLUE if (m + i) % 2 else FACE
        return FACE if z < 0.25 and y < 0.62 else HAIR
    rows(HR, (640, 660, 600), 78, 20, "he talked all through dinner", fc, lambda q: not (q[2] < 0 and math.hypot(q[0] / 0.92, (q[1] + 0.14) / 0.88) < 0.70))
    for i in range(34): a = math.tau * i / 34; e = P(math.cos(a), math.sin(a), 0); fill(w, P(0, -20, -400) + e * P(478, 470, 0), W.unit(-Z + e * 0.4), e, (86, 46, 74), W.BLUE if i % 5 == 0 else CAVE, "he talked all through dinner", 446, 1130)
    for m in range(9): [fill(w, P(-300 + 75 * m, 60 * 0 + (392 - 26 * abs(m - 4) * abs(m - 4) * 0.35), -452), -Z, UP, (66, 34, 70), W.BLUE, "he talked all through dinner", 446, 1130) for q in (0, ) if m != 5]
    for g in (-1, 1):
        e = P(g * 270, 510, -430); rows(e, (112, 118, 70), 34, 14, "he said that he was an Indian chief", lambda q, m, i: CAVE if q[2] < -0.90 else W.BLUE if q[2] < -0.72 else FACE, lambda q: q[2] < 0.3); [fill(w, e + P(g * (-110 + 44 * m), 142 + 12 * m, -30), P(0, 0.2, -1), P(g, 0.35, 0), (36, 30, 46), HAIR, "he said that he was an Indian chief", 446, 1130) for m in range(6)]
        er = P(g * 680, 60, 40); rows(er, (54, 120, 100), 40, 15, "he talked all through dinner", lambda q, m, i: HAIR if abs(q[1]) < 0.3 and abs(q[2]) < 0.4 else FACE)
    for i in range(110):                                                      # red hair
        q = W.fibonacci(230)[i] if 0 else W.unit(P(math.sin(i * 2.399) * math.sqrt(1 - (1 - i / 130.0) ** 2), 1 - i / 130.0, math.cos(i * 2.399) * math.sqrt(1 - (1 - i / 130.0) ** 2)))
        if q[1] < 0.55 and q[2] < 0.1: continue
        b = HR + q * P(660, 680, 620); d = W.unit(q + P(0.5 * math.sin(i * 1.7), 0.35, 0.4 * math.cos(i * 2.9))); [fill(w, b + d * (24 + 48 * m), W.unit(np.cross(d, P(0.3, 0.1, 1))), d, (46 - 13 * m, 20, 47), W.BLUE if m == 2 and i % 3 == 0 else HAIR, "red hair", 446, 1130) for m in range(3) if np.linalg.norm(b + d * (24 + 48 * m)) < 1105]
    for g, t in ((-1, 0.42), (1, 0.12)):                                      # two buzzard feathers in his hair
        b = P(330 + 80 * (g + 1), 640, -160); d = W.unit(P(0.55 + t * g * 0.7, 1, 0.1)); s = W.unit(np.cross(d, Z)); [fill(w, b + d * (30 + 44 * m) + s * z * (26 + 3 * (m % 3)), P(0, 0.1, -1), W.unit(d + s * z * 0.5), (46 - 2 * abs(m - 4), 14, 42), W.BLUE if m in (2, 5, 6) else CAVE, "two buzzard feathers", 446, 1130) for m in range(9) for z in (-1, 1) if np.linalg.norm(b + d * (30 + 44 * m)) < 1090]; rod(b, b + d * 380, 13, HAIR, "two buzzard feathers", 40)
    bl = P(-280, -770, -560); f = W.unit(P(-1, 0, -0.25)); s = W.unit(np.cross(UP, f)); k = 1.5; tube(w, [bl - f * 130, bl - f * 20 + UP * 14, bl + f * 120], [62, 66, 60], CAVE, "Bill had to be the horse", 11, 38, lambda t, q: W.BLUE if q % 3 == 0 else CAVE); h = bl + f * 190 + UP * 44; ball(h, 56, FACE, "Bill had to be the horse", 26, 13, lambda q: W.BLUE if q[1] < -0.3 and q @ f > 0.3 else CAVE if q[1] > 0.6 else FACE)
    [tube(w, [bl + f * x + s * g * 44, bl + f * (x + 14) + s * g * 52 - UP * 80, bl + f * (x + 34 - 60 * (x < 0)) + s * g * 52 - UP * 140], [28, 22, 18], CAVE, "Bill had to be the horse", 8, 34, lambda t, q: FACE if t > 0.85 else CAVE) for x in (-110, 100) for g in (-1, 1)]
    sit(w, bl + UP * 66 - f * 10, f, HAIR, 1.25, ((1.1, 0.9), (0.4, 1.5)), "it was ninety miles to the fort"); [fill(w, bl + UP * (330) - f * (20 + 0 * m) + s * (m - 0.5) * 34, f, UP + s * (m - 0.5), (20, 12, 74), W.BLUE, "it was ninety miles to the fort", 446, 1130) for m in (0, 1)]
    sm = P(420, -850, -560); man(w, sm, UP, W.unit(P(-1, 0, -0.5)), FACE, 1.3, ((1.2, 1.0), (0.9, 0.2)), 0.0, hat=CAVE, part="they wrote to the boy's dad"); fill(w, sm + P(-110, 230, -60), P(-0.4, 0.3, -1), UP, (90, 10, 116), W.BLUE, "they wrote to the boy's dad", 446, 1130)
    for i in range(12): a = math.radians(200 + 140 * i / 11); c = P(math.cos(a) * 700, -880, math.sin(a) * 700 * 0.4 - 640); 
    fr = P(150, -880, -640); [fill(w, fr + P(math.cos(q) * 78, 0, math.sin(q) * 78), P(math.cos(q), 0.5, math.sin(q)), P(-math.sin(q), 0, math.cos(q)), (44, 34, 44), CAVE if z % 2 else W.BLUE, "there were sausages", 446, 1130) for z, q in enumerate([math.tau * v / 10 for v in range(10)])]; [fill(w, fr + P(math.cos(q) * 34, 40 + 30 * m, math.sin(q) * 34) * 1.0, P(math.cos(q), 0.2, math.sin(q)), P(-math.cos(q) * 0.4, 1, -math.sin(q) * 0.4), (32 - 7 * m, 13, 52), W.BLUE if m == 2 else HAIR, "there were sausages", 446, 1130) for m in range(3) for q in [math.tau * v / 6 + m for v in range(6)]]; tube(w, [fr + P(-120 + 40 * v, 170 + 14 * math.cos(v * math.pi), 0) for v in range(7)], [17] * 7, FACE, "there were sausages", 6, 34, lambda t, q: W.BLUE if q % 2 else FACE)
    for n in range(17):                                                       # they took him up to a cave
        a = math.radians(180 + 360 * n / 17); 
        for m in range(9):
            y = -840 + 96 * m; rr = 960 - 14 * m - 0.0 * n + 30 * math.sin(n * 2.1 + m); p = P(math.cos(a) * rr, y, math.sin(a) * rr); 
            if p[2] < 330 or np.linalg.norm(p) > 1095: 
                p = p * (1085 / np.linalg.norm(p)) if p[2] >= 330 else p
                if p[2] < 330: continue
            fill(w, p, W.unit(P(-math.cos(a), 0.3 * math.sin(n + m), -math.sin(a))), UP, (250, 24, 90), W.BLUE if (n + m) % 5 == 0 else CAVE, "they took him up to a cave", 446, 1130)
    for i in range(170): a = i * W.GOLDEN; r = 860 * math.sqrt((i + 0.5) / 170); p = P(math.cos(a) * r, -935 + 16 * math.sin(i * 1.3), math.sin(a) * r); fill(w, p, UP + P(0.2 * math.sin(i * 2), 0, 0.2 * math.cos(i * 3)), X, (88, 24, 84), W.BLUE if i % 5 == 0 else FACE if i % 7 == 0 else CAVE, "it was ninety miles to the fort again", 446, 1130) if np.linalg.norm(p) < 1105 else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he said that he was an Indian chief", "two buzzard feathers", "it was ninety miles to the fort", "Bill had to be the horse", "they wrote to the boy's dad", "there were sausages", "limb", "he talked all through dinner")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "bill": eye([-420, -640, -1560], [-60, -780, 0], 60),
    "face": eye([640, 420, -1300], [0, 60, 0], 88),
    "back": eye([1160, 500, 500], [0, 0, 0], 90),
}
PARTS = {"nucleus": "Campfires", "membrane": "Cactusrow", "cytoplasm": ("Arrow", "streams"), "sky": "Tipis"}
FLORA = [
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "MonkeyPuzzle", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "DevilsClaw", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Houseleek", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Vulture", "Time", 2), ("Rootvole", "Time", 3), ("Triceratops", "Mass", 2), ("Kentrosaurus", "Space", 2), ("Kudu", "Charge", 2))]
HIVES = []
