"""It is a bird and he has sat down on somebody's head.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadleftthedooropentoseewhoitwas"
SEED = 3400
NAME = "He Asked It What Its Name Was and That Was a Mistake"
DESCRIPTION = "It was very late and it was December and he was not really reading. And he was nearly asleep, and there was a tap. And he thought, it is somebody at the door. And he said, I am so sorry, I was having a nap. And he opened it, and there was only the dark. And he looked at it for a long time. And he said her name, quite quietly. And it said it back. And he went in and he sat down, and there was the tap again, and it was louder. And he said, it will be the shutter. And he pushed it open, and a raven walked in. It did not say good evening. It just went past him like a lord. And there was a white lady over the door, only her head and her shoulders, and she was made of stone, and it got up and it sat on her hat. And he laughed. He had not laughed since the autumn. And he said, you are very grand, what do they call you. And it told him. It only knew the one word. And he thought that was very funny, for a bit. And he pulled his chair round, the purple one, and he had a look at it. And he said, you will be gone in the morning. And it said the word. And then he asked it something else, and he knew what it was going to say, and he asked it anyway. And he asked it if he would ever see her. And he should not have done that. And it is still up there. And the lamp is behind it, and there is a big shadow on the floor, and he is sitting in it. And nobody has shut the window."
SUBJECT = "The Raven by Edgar Allan Poe: the raven perched on a pallid bust of Pallas above the chamber door, Nevermore, lost Lenore, midnight dreary, velvet chair, shadow on the floor."
ORIGIN = {
    "maker": "nobody knows, it walked in",
    "today": "it has just said it again",
    "needs": "somebody to shut the window",
}
STONE, RAVEN, LAMP = W.TEAMS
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
    rows(P(0, -40, 40), (550, 560, 550), 76, 20, "she was made of stone", lambda q, m, i: RAVEN if q[2] < 0 and abs(math.hypot(q[0] / 0.78, (q[1] + 0.06) / 0.74) - 1.06) < 0.07 else W.BLUE if (i * 3 + m) % 10 == 0 else STONE, lambda q: not (q[2] < 0 and math.hypot(q[0] / 0.78, (q[1] + 0.06) / 0.74) < 1) and q[1] > -0.90)
    for i in range(30): a = math.radians(-24 + 228 * i / 29); e = P(math.cos(a), math.sin(a), 0); fill(w, P(0, 0, -390) + e * P(480, 486, 0), W.unit(-Z + e * 0.5), e, (92, 40, 76), W.BLUE if i % 5 == 0 else STONE, "she was made of stone", 446, 1130)
    for z in range(11): a = math.pi * z / 10; [fill(w, P(math.cos(a) * (508 - 34 * q), 150 + math.sin(a) * (330 - 10 * q) , -250 - 40 * q), P(0, 0.5, -1), P(-math.sin(a), math.cos(a), 0), (60, 40, 120), W.BLUE if (z + q) % 4 == 0 else STONE if z % 2 else LAMP, "she had got her hair done", 446, 1130) for q in (0, 1)]
    for g in (-1, 1): [fill(w, P(g * (500 + 26 * math.sin(m)), -120 - 74 * m, -200 + 14 * m), P(g, 0, -0.7), P(0.2 * math.sin(m * 1.4), -1, 0), (100 - 3 * m, 32, 70), W.BLUE if m % 3 == 2 else STONE, "a white lady over the door", 446, 1130) for m in range(6)]
    for h in range(6): R = 330 + 78 * h * (1 + 0.06 * h); y = -500 - 62 * h; k = round(math.tau * R / 84); [fill(w, P(math.cos(a) * R, y, math.sin(a) * R * 0.62), P(math.cos(a), 0.9, math.sin(a)), W.unit(P(math.cos(a), -0.9, math.sin(a))), (math.tau * R / k * 0.86, 24, 84), W.BLUE if (i + h * 2) % 7 == 0 else STONE if h < 5 else LAMP, "only her head and her shoulders", 446, 1130) for i, a in enumerate([math.tau * (z + 0.5 * (h % 2)) / k for z in range(k)]) if np.linalg.norm(P(math.cos(a) * R, y, math.sin(a) * R * 0.62)) < 1090]
    rc = P(0, 690, -60); f = W.unit(P(-0.75, 0, -0.66)); s = W.unit(np.cross(UP, f))             # it only knew the one word
    ball(rc, (180, 142, 154), RAVEN, "it only knew the one word", 42, 15); hd = rc + f * 176 + UP * 122; ball(hd, (108, 96, 104), RAVEN, "it only knew the one word", 33, 14)
    for g in (-1, 1): fill(w, hd + f * 142 + UP * (15 * g - 6), UP * g, f, (58, 24, 108), LAMP, "it only knew the one word", 446, 1130); fill(w, hd + f * 236 + UP * (5 * g - 14), UP * g, f - UP * 0.3, (32, 16, 74), LAMP, "it only knew the one word", 446, 1130); ball(hd + f * 62 + s * g * 84 + UP * 22, 21, LAMP, "it only knew the one word", 13, 11)
    for g in (-1, 1):
        for m in range(10):                                                   # like a lord
            u = m / 9; rt = rc + s * g * (110 + 230 * u) + UP * (80 - 60 * u) - f * 10; d = W.unit(s * g * (0.8 - 0.5 * u) + UP * (0.62 - 1.45 * u) - f * 0.25); [fill(w, rt + d * (40 + 58 * q), W.unit(np.cross(d, f) * g + f * 0.3), d, (60 - 3 * q, 16, 56), W.BLUE if q == 6 or (q + m) % 6 == 0 else RAVEN, "like a lord", 446, 1130) for q in range(7) if np.linalg.norm(rt + d * (40 + 58 * q)) < 1100]
    for m in range(5): d = W.unit(-f - UP * 0.35 + s * (m - 2) * 0.2); [fill(w, rc - f * 120 + d * (40 + 52 * q), UP, d, (42, 14, 50), W.BLUE if q == 4 else RAVEN, "it only knew the one word", 446, 1130) for q in range(5) if np.linalg.norm(rc - f * 120 + d * (40 + 52 * q)) < 1100]
    ch = P(560, -800, -420); f2 = W.unit(P(-1, 0, 0.1))                       # he pulled his chair round, the purple one
    for h in range(6): [fill(w, ch - f2 * 110 + UP * (20 + 58 * h) + np.cross(UP, f2) * (q * 58), f2, UP, (55, 24, 55), W.BLUE if (h + q) % 3 == 0 else RAVEN, "he pulled his chair round", 446, 1130) for q in (-1, 0, 1)]
    [fill(w, ch + UP * 10 + f2 * (x * 58) + np.cross(UP, f2) * (q * 58), UP, f2, (55, 34, 55), W.BLUE if x == 1 else RAVEN, "he pulled his chair round", 446, 1130) for x in (-1, 0, 1) for q in (-1, 0, 1)]; sit(w, ch + UP * 34, f2, LAMP, 1.3, ((0.9, 0.5), (0.4, 1.2)), "he was sitting in it")
    lp = P(-620, -640, -430); [rod(lp - UP * 280, lp, 24, LAMP, "the lamp is behind it", 46, 3)]; [fill(w, lp + P(math.cos(a) * (130 - 24 * h), 30 + 56 * h, math.sin(a) * (130 - 24 * h)), P(math.cos(a), 0.45, math.sin(a)), UP - P(math.cos(a), 0, math.sin(a)) * 0.45, (math.tau * (130 - 24 * h) / 12 * 0.93, 13, 58), W.BLUE if h == 0 else LAMP, "the lamp is behind it", 446, 1130) for h in range(3) for a in [math.tau * z / 12 for z in range(12)]]; disc(lp - UP * 290, UP, 100, LAMP, "the lamp is behind it", 40, 14)
    for g in (-1, 1):                                                         # over the door
        [fill(w, P(g * 800, -760 + 118 * h, 260), -Z, UP, (120, 70, 113), W.BLUE if h % 4 == 1 else LAMP, "and there was only the dark", 446, 1130) for h in range(11) if np.linalg.norm(P(g * 800, -760 + 118 * h, 260)) < 1085]; [fill(w, P(g * (690 - 96 * m), -760 + 118 * h, 290 + 60 * m), P(g * 0.5, 0, -1), UP, (92, 24, 112), W.BLUE if (h + m) % 5 == 0 else RAVEN, "and there was only the dark", 446, 1130) for h in range(10) for m in range(2) if np.linalg.norm(P(g * 690, -760 + 118 * h, 290)) < 1060]
    def sh(x, z): u, v = (x + 90) / 1.0, (z + 60) / 1.0; return (u / 210) ** 2 + ((v + 60) / 260) ** 2 < 1 or (abs(v) < 240 - 0.42 * abs(u) and abs(u) < 560 and v > -160 + 0.1 * abs(u)) or (abs(u + 120) < 90 and -420 < v < -100)
    for x in range(-13, 14): [fill(w, P(x * 76, -930, z * 76), UP, X, (72, 16, 72), RAVEN if sh(x * 76, z * 76) else W.BLUE if (x + z) % 4 == 0 else STONE if x % 2 else LAMP, "there is a big shadow on the floor", 446, 1130) for z in range(-12, 13) if np.linalg.norm(P(x * 76, -930, z * 76)) < 1085]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it only knew the one word", "like a lord", "he was sitting in it", "he pulled his chair round", "the lamp is behind it", "she was made of stone", "only her head and her shoulders")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "bird": eye([-820, 760, -1240], [0, 440, 0], 72),
    "chair": eye([240, -560, -1640], [120, -640, 0], 62),
    "above": eye([700, 860, -900], [0, -60, 0], 88),
}
PARTS = {"nucleus": "Candles", "membrane": "Casements", "cytoplasm": ("Quill", "streams"), "sky": "Library"}
FLORA = [
    {"species": "SolomonsSeal", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Maidenhair", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "PassionFlower", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Hydrangea", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Fox", "Time", 2), ("Tapirus", "Space", 2), ("Lemur", "Mass", 3), ("Echidna", "Mass", 3), ("Phyllosoma", "Charge", 4))]
HIVES = []
