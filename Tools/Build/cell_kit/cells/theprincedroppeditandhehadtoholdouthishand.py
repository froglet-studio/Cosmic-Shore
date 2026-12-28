"""It was him. It was not me. I am only the one who gets it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theprincedroppeditandhehadtoholdouthishand"
SEED = 3990
NAME = "The Prince Was Naughty and So the Other Boy Got It"
DESCRIPTION = "It is a schoolroom and there are two boys and one of them is a prince. And he had not done his Latin. And you were not allowed to smack a prince, because he had come from God, they said. And so they had another boy, and he sat next to him, and he had the same lessons and the same dinner. And when the prince was naughty they smacked him. And the prince had to watch. And the idea was that he would be sorry, because he was his friend, he was the only one he had. And one of them was called Will, and he did not get cross, not once. And when the prince was the king he made him an earl, and he gave him a very big house. And people say that it never happened. But there is the house."
SUBJECT = "Whipping boy, William Murray first Earl of Dysart, Charles I as a prince, royal schoolroom, Ham House"
ORIGIN = {
    "maker": "a boy with his hand out, his eyes are shut",
    "today": "who has not done his Latin, no, do not tell me",
    "needs": "a new book, and a bit of cake for the other one",
}
ROOM, PRINCE, GLOBE = W.TEAMS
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
    def hd(c, R, f, skin, hair, part, long=0.0):
        c = np.array(c, float); f = W.unit(np.array(f, float)); s_ = W.unit(np.cross(UP, f)); u_ = np.cross(f, s_)
        ball(c, R, skin, part, max(26, R * 0.36), 12, lambda q: hair if q @ u_ > 0.45 or q @ f < -0.05 else skin)
        [ball(c + f * R * 0.95 + s_ * R * 0.36 * e + u_ * R * 0.14, R * 0.15, W.BLUE, part, 14, 11) for e in (-1, 1)]
        [fill(w, c + f * R * (1.04 - 0.06 * abs(e)) + s_ * R * 0.17 * e - u_ * R * (0.4 - 0.07 * abs(e)), f, s_, (R * 0.12, 12, R * 0.17), W.BLUE, part, 446, 1130) for e in (-1, 0, 1)]
        if long: [tube(w, [c + s_ * e * R * 0.95 + u_ * R * 0.3, c + s_ * e * R * 1.15 - u_ * R * long * 0.5, c + s_ * e * R * (1.0 + 0.3 * long) - u_ * R * long], [R * 0.24, R * 0.28, R * 0.1], hair, part, 7, 40) for e in (-1, 1)]
    # the core is the globe, he is supposed to be doing his geography, and that is all the places
    PG = "it was a globe and he had to learn where everything was"; FY = -790; ax = W.unit(P(0.4, 1, 0)); au, av = W.tangent_pair(ax)
    for r in range(13):
        ph = math.radians(-72 + 12 * r); k = max(6, round(math.tau * 500 * math.cos(ph) / 72))
        for n in range(k):
            a = math.tau * n / k; d = W.unit(ax * math.sin(ph) + (au * math.cos(a) + av * math.sin(a)) * math.cos(ph)); s_ = math.sin(d[0] * 4.2 + 1.3) + math.sin(d[1] * 5.1 + d[0] * 2.4) + math.sin(d[2] * 4.4 - d[1] * 2)
            if s_ > 0.95: fill(w, d * 502, d, W.unit(np.cross(ax, d)), (72, 12, 100 * 0.68), W.BLUE if s_ < 1.1 else GLOBE, PG, 446, 1130)
    PA = "and that is the stand and he had scratched his name on it"
    for n in range(42): b = math.tau * n / 42; d = ax * math.cos(b) + W.unit(np.cross(ax, Z)) * math.sin(b); q = d * 590; fill(w, q, d, W.unit(np.cross(Z, d)), (66, 26, math.tau * 590 / 42 * 0.9), W.BLUE if n % 3 == 0 else PRINCE, PA, 446, 1130)
    for n in range(48): b = math.tau * n / 48; q = P(math.cos(b) * 690, -70, math.sin(b) * 690); fill(w, q, UP, P(-math.sin(b), 0, math.cos(b)), (118, 22, math.tau * 690 / 48 * 0.9), W.BLUE if n % 4 == 0 else ROOM, PA, 446, 1130)
    for i in range(6):
        b = math.radians(60 * i); d = P(math.cos(b), 0, math.sin(b)); tube(w, [d * 690 + UP * -100, d * 720 + UP * -260, d * 640 + UP * -470, d * 680 + UP * (FY + 40)], [40, 66, 34, 58], ROOM, PA, 8, 62, lambda t, k: W.BLUE if k % 4 == 0 else ROOM, th=13)
    [fill(w, ax * e * (640 + 40 * g), ax, au, (72 - 26 * g, 36, 72 - 26 * g), PRINCE, PA, 446, 1130) for e in (-1, 1) for g in range(2)]
    # there is the prince, he has got a little crown on, and it was him, and he is looking
    PP = "that is the prince and it was him"; c = P(-560, FY + 14, -590); f = W.unit(P(0.8, 0, -0.5)); man(w, c, UP, f, PRINCE, 1.75, ((0.4, 0.2), (0.5, 0.3)), 0.1, part=PP); hd(c + UP * 343, 50, f, W.BLUE, GLOBE, PP, True); [fill(w, c + UP * (410 + 6 * (n % 2)) + P(math.cos(b) * 44, 0, math.sin(b) * 44), P(math.cos(b), 0, math.sin(b)), UP, (30, 14, 62 if n % 2 else 40), GLOBE, PP, 446, 1130) for n in range(8) for b in [math.tau * n / 8]]
    # and that is the other boy, he has got his hand out, and he never did anything
    PW = "and that is the other boy and he has got his hand out"; c = P(110, FY + 14, -800); f = W.unit(P(0.95, 0, -0.3)); man(w, c, UP, f, GLOBE, 1.7, ((1.0, 0.5), (0.1, -0.4)), 0.1, part=PW); hd(c + UP * 333, 50, f, W.BLUE, ROOM, PW, False); h_ = c + f * 158 + UP * 236; fill(w, h_, UP, f, (52, 22, 62), W.BLUE, PW, 446, 1130); [fill(w, h_ + f * 54 + np.cross(UP, f) * (g - 1.5) * 16, UP, f, (13, 16, 42), W.BLUE, PW, 446, 1130) for g in range(4)]
    # and that is the teacher, he has got a gown on and a stick
    PT2 = "that is the teacher and he did not want to do it either"; c = P(500, FY + 14, -640); f = W.unit(P(-0.9, 0, -0.35)); man(w, c, UP, f, ROOM, 2.0, ((0.7, 2.1), (0.4, 0.2)), 0.1, part=PT2); hd(c + UP * 392, 56, f, W.BLUE, PRINCE, PT2, False); [fill(w, c + UP * (60 + 74 * m) + P(math.cos(b), 0, math.sin(b)) * (124 - 16 * m), W.unit(P(math.cos(b), 0.2, math.sin(b))), UP, (74 - 8 * m, 13, 70), W.BLUE if (n + m) % 6 == 0 else ROOM, PT2, 446, 1130) for m in range(4) for n in range(9) for b in [math.tau * n / 9] if P(math.cos(b), 0, math.sin(b)) @ f < 0.6]; fill(w, c + UP * 460, UP, X, (128, 16, 128), PRINCE, PT2, 446, 1130); s0 = c + f * 110 + UP * 330; [fill(w, s0 + W.unit(f * 0.75 + UP * 0.5) * (40 + 52 * m), W.unit(UP - f), W.unit(f * 0.75 + UP * 0.5), (16, 15, 48), GLOBE, PT2, 446, 1130) for m in range(5)]
    # that is the desk, there is ink on it, and there are all the books, and he has not opened them
    o = P(-250, FY + 170, -720); PD = "he had not done it, he had drawn a horse"; [fill(w, o + P((g - 1) * 84, 0, (j_ - 0.5) * 84), W.unit(P(0, 1, -0.3)), X, (80, 16, 80), W.BLUE if g == 1 else ROOM, PD, 446, 1130) for g in range(3) for j_ in range(2)]; [fill(w, o + P(sx * 104, -90 - 40 * m, sz * 60), X * sx, UP, (26, 26, 38), ROOM, PD, 446, 1130) for sx in (-1, 1) for sz in (-1, 1) for m in range(2)]
    for i in range(15):
        a = math.radians(-20 + 15.6 * i); d = P(math.cos(a), 0, math.sin(a)); T = P(-math.sin(a), 0, math.cos(a)); PK = "and there were all the books and they were all Latin"
        for m in range(11):
            y = FY + 60 + 124 * m; q = d * 930 + UP * y
            if np.linalg.norm(q) > 1085: continue
            fill(w, q - UP * 58 - d * 24, UP, T, (110, 13, 236), W.BLUE if i % 5 == 0 else ROOM, PK, 446, 1130); [fill(w, q + T * (g - 2) * 45 + UP * (4 * ((g + i) % 3) - 6), -d, UP, (38, 17, 84 + 8 * ((g * i + m) % 3)), W.BLUE if (g + 2 * m + i) % 7 == 0 else (PRINCE, GLOBE, PRINCE, ROOM)[(g * 3 + m + i) % 4], PK, 446, 1130) for g in range(5)]
    for i in range(25):
        for j_ in range(25):
            q = P((i - 12) * 86, FY - 8, (j_ - 12) * 86)
            if np.linalg.norm(q) < 1105: fill(w, q, UP, Z, (80, 12, 80), W.BLUE if (i + 2 * j_) % 11 == 0 else PRINCE if (i // 2 + j_ // 2) % 2 else GLOBE, "it was a palace and it was freezing", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and that is the other boy and he has got his hand out", "that is the teacher and he did not want to do it either", "that is the prince and it was him", "he had not done it, he had drawn a horse")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "globe": eye([0, 100, -1950], [0, 20, 0], 80),
    "boys": eye([150, -300, -1850], [20, -570, -680], 50),
    "prince": eye([-900, 0, -1700], [-440, -500, -500], 44),
}
PARTS = {"nucleus": "Meander", "membrane": "Tracery", "cytoplasm": ("Ash", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "SpiderPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cyclamen", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.35},
    {"species": "Hydrangea", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Ginkgo", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Mouse", "Time", 3), ("Dryocopus", "Charge", 4), ("Cockroach", "Time", 4), ("Dachshund", "Space", 4), ("Musca", "Mass", 4))]
HIVES = []
