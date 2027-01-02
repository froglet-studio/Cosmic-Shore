"""He is in his chair and he is being ill.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hewasonlyseeingwhattheysaid"
SEED = 3398
NAME = "They Said That He Must Not Move Any of His Arms"
DESCRIPTION = "There was nothing the matter with him. He sat in his chair all day, and he had all of the pillows, and he added up the bills from the chemist. And last month he had had twelve medicines and this month he had only had eight, and he said, no wonder I do not feel well. And he had a bell, and nobody came. And he wanted his daughter to marry a doctor, so that there would be one in the house. And the doctor's son came and he was enormous, and he had learnt what to say by heart, and he said it to the wrong lady. And his brother said, you have got to be very strong, to have all that and not be dead. And the maid put a big hat on and a beard, and she came in, and she said, I am ninety, and I am a doctor. And he had a cough, and she said, it is your lungs. And he had a headache, and she said, lungs. And he said, sometimes I am sleepy after my dinner. And she said, lungs. And she said, that arm is taking all the food from the other one, you should have it off. And he said that he would think about it. And then she said, lie down and pretend that you are dead, and see what they say. So he did. And his wife came in. And she said, oh good. And she asked where the keys were. And he sat up. And then his daughter came in, and he did it again, and she cried and cried. So he said, you can marry who you like. And they said to him, why do you not just be a doctor yourself. You only have to have the hat."
SUBJECT = "The Imaginary Invalid, Le Malade imaginaire by Moliere: Argan the hypochondriac in his armchair, Toinette the maid disguised as a doctor, Diafoirus, feigned death, Beline and Angelique."
ORIGIN = {
    "maker": "nobody, there is nothing the matter with him",
    "today": "he is dead for a minute",
    "needs": "somebody to feel his forehead",
}
CHAIR, GOWN, BOTTLE = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    for h in range(17):                                                       # he sat in his chair all day
        y = -560 + 86 * h
        for i in range(25):
            t = i / 24 * 2 - 1; a = t * 1.9; wing = abs(t) > 0.62; R = 690 - 0.0002 * max(0, y - 300) ** 2; p = P(math.sin(a) * R, y, math.cos(a) * R * 0.74 + 60)
            if (wing and y > 640) or np.linalg.norm(p) > 1090 or (abs(t) > 0.9 and y > 520): continue
            fill(w, p, P(math.sin(a), 0, math.cos(a)), UP, (R * 3.8 / 24 * 0.92, 32, 83), W.BLUE if (i * 2 + h * 3) % 11 == 0 else GOWN if h in (0, 16) else CHAIR, "he sat in his chair all day", 446, 1130)
    for g in (-1, 1): tube(w, [P(g * 660, -170, 60), P(g * 680, -160, -230), P(g * 670, -170, -460), P(g * 660, -260, -540), P(g * 650, -380, -500)], [92, 92, 92, 80, 60], CHAIR, "he sat in his chair all day", 13, 52, lambda t, k: W.BLUE if k % 5 == 2 else CHAIR); [fill(w, P(g * 650, -330 - 78 * m, -500 + 130 * z), P(g, 0, 0), UP, (124, 30, 75), W.BLUE if (m + z) % 4 == 0 else CHAIR, "he sat in his chair all day", 446, 1130) for m in range(5) for z in range(5)]
    rows(P(0, -30, 0), (570, 520, 520), 76, 20, "he has got two dressing gowns on", lambda q, m, i: W.BLUE if m % 5 == 2 and i % 2 else BOTTLE if (i % 6 == 0) else GOWN, lambda q: not (q[2] < 0.05 and (q[0] / 0.80) ** 2 + (q[1] / 0.84) ** 2 < 1) and q[1] < 0.8 and q[2] < 0.75)
    for g in (-1, 1): [fill(w, P(g * (430 - 0.0011 * (y - 80) ** 2 * 0 + 24 * math.sin(m)), y, -330 - 40 * math.cos(y / 300)), P(g * 0.3, 0, -1), P(g * -0.1, 1, 0), (92, 38, 66), W.BLUE if m % 3 == 0 else CHAIR, "he has got two dressing gowns on", 446, 1130) for m, y in enumerate(range(-300, 420, 70)) if np.linalg.norm(P(g * 430, y, -350)) > 480]
    fc = P(0, 720, -170); rows(fc, (170, 190, 160), 46, 16, "there was nothing the matter with him", lambda q, m, i: W.BLUE if q[1] > 0.55 else BOTTLE)
    for g in (-1, 1): [fill(w, fc + P(g * (34 + 24 * m), 34 - 7 * abs(m - 1), -158 + 6 * m), -Z, X, (26, 18, 13), CHAIR, "there was nothing the matter with him", 446, 1130) for m in range(3)]; ball(fc + P(g * 176, -6, -10), (26, 46, 34), BOTTLE, "there was nothing the matter with him", 22, 12); [fill(w, fc + P(g * (20 + 28 * m), -72 - 10 * m, -160 + 9 * m), -Z, X, (28, 16, 18), GOWN, "there was nothing the matter with him", 446, 1130) for m in range(3)]
    ball(fc + P(0, -14, -178), (28, 38, 34), BOTTLE, "there was nothing the matter with him", 20, 12); fill(w, fc + P(0, -116, -146), -Z + UP * -0.3, X, (30, 16, 74), CHAIR, "there was nothing the matter with him", 446, 1130)
    tube(w, [fc + P(0, 110, 0), fc + P(20, 220, 0), fc + P(130, 280, -20), fc + P(250, 220, -50), fc + P(300, 110, -70)], [152, 104, 70, 46, 26], GOWN, "a nightcap", 15, 44, lambda t, k: W.BLUE if k % 3 == 0 else GOWN); ball(fc + P(306, 60, -76), 46, BOTTLE, "a nightcap", 24, 14)
    for g in (-1, 1):                                                         # he must not move any of his arms
        ar = [P(g * 480, 330, -160), P(g * 640, 90, -330), P(g * 640, -80, -480), P(g * (640 if g > 0 else 700), -110 if g > 0 else -360, -620 if g > 0 else -560)]; tube(w, ar, [112, 98, 86, 62], GOWN, "he must not move any of his arms", 14, 50, lambda t, k: W.BLUE if k == 4 else BOTTLE if t > 0.9 else CHAIR if t > 0.78 else GOWN); hh = ar[-1]; d = W.unit(ar[-1] - ar[-2]); [tube(w, [hh + X * (z - 1.5) * 26, hh + X * (z - 1.5) * 32 + d * 54, hh + X * (z - 1.5) * 36 + d * 100 - UP * 14], [15, 14, 10], BOTTLE, "he must not move any of his arms", 6, 30) for z in range(4)]
    for g in (-1, 1): c = P(g * 330, 560, 120); rows(c, (190, 150, 100), 54, 18, "he had all of the pillows", lambda q, m, i: W.BLUE if (m + i) % 4 == 0 else BOTTLE)
    for h in range(8): [fill(w, P((x + 0.5 * (h % 2)) * 82, -450 - 58 * h, -480 - 34 * math.sin(h * 0.45) - 0.0004 * (x * 82) ** 2 * -1), P(0, 0.3, -1), UP, (79, 20, 56), (GOWN, BOTTLE, CHAIR, W.BLUE)[(x // 2 + h // 2) % 4], "he had a blanket", 446, 1130) for x in range(-6, 7) if np.linalg.norm(P(x * 82, -450 - 58 * h, -480)) < 1100]
    for g in (-1, 1): ball(P(g * 130, -900, -610), (62, 40, 100), CHAIR, "he had a blanket", 30, 14, lambda q: W.BLUE if q[1] > 0.6 else CHAIR)
    for n in range(9):                                                        # last month he had had twelve medicines
        a = math.radians(196 + 22 * n) if n < 4 else math.radians(300 + 14 * (n - 4)); c = P(math.cos(a) * 880, -870 + 0 * n, math.sin(a) * 820 * 0.8 - 60); r = 50 + 12 * (n % 3); H = 2 + n % 3
        if np.linalg.norm(c) > 1080: c = c * 1075 / np.linalg.norm(c)
        [fill(w, c + P(math.cos(q) * r, 34 + 54 * h, math.sin(q) * r), P(math.cos(q), 0, math.sin(q)), UP, (math.tau * r / 9 * 0.94, 15, 52), W.BLUE if h == 1 and abs(q - 4.7) < 1.2 else BOTTLE, "he had had twelve medicines", 446, 1130) for h in range(H) for q in [math.tau * z / 9 for z in range(9)]]; [fill(w, c + P(math.cos(q) * r * 0.55, 54 * H + 26, math.sin(q) * r * 0.55), P(math.cos(q), 0.9, math.sin(q)), UP, (34, 13, 40), BOTTLE, "he had had twelve medicines", 446, 1130) for q in [math.tau * z / 6 for z in range(6)]]; rod(c + UP * (54 * H + 40), c + UP * (54 * H + 104), 28, CHAIR, "he had had twelve medicines", 30)
    dr = P(700, -640, -560); dr = P(560, -700, -640)                          # and she said lungs
    f = W.unit(P(-0.8, 0, -0.5)); s = np.cross(UP, f); tube(w, [dr - UP * 210, dr - UP * 60, dr + UP * 60, dr + UP * 130], [96, 74, 60, 40], CHAIR, "she said lungs", 12, 44, lambda t, k: W.BLUE if k == 0 else CHAIR); hh = dr + UP * 192; ball(hh, 52, BOTTLE, "she said lungs", 25, 13); [fill(w, hh + f * 52 + s * z * 22 - UP * (30 + 38 * m), f, UP, (22, 15, 38), GOWN, "she said lungs", 446, 1130) for z in (-1, 0, 1) for m in range(4 - abs(z))]; disc(hh + UP * 44, UP, 116, CHAIR, "she had a big hat on", 36, 13, lambda t: W.BLUE if t > 0.9 else CHAIR); tube(w, [hh + UP * 50, hh + UP * 130, hh + UP * 240], [60, 46, 12], CHAIR, "she had a big hat on", 9, 40, lambda t, k: BOTTLE if k == 0 else CHAIR); tube(w, [dr + UP * 100 + s * -60, dr + UP * 100 + f * 90 - s * 70, dr + UP * 160 + f * 180 - s * 50], [22, 18, 14], CHAIR, "she said lungs", 7, 34)
    bl = P(-560, -560, -700); [fill(w, bl + P(math.cos(a) * (84 - 14 * h), 34 * h, math.sin(a) * (84 - 14 * h)), P(math.cos(a), 0.4, math.sin(a)), UP, (math.tau * (84 - 14 * h) / 12 * 0.94, 14, 36), W.BLUE if h == 0 else BOTTLE, "he had a bell and nobody came", 446, 1130) for h in range(4) for a in [math.tau * z / 12 for z in range(12)]]; rod(bl + UP * 130, bl + UP * 220, 26, CHAIR, "he had a bell and nobody came", 34); ball(bl - UP * 20, 22, GOWN, "he had a bell and nobody came", 15, 11)
    disc(bl - UP * 60, UP, 150, CHAIR, "he had a bell and nobody came", 46, 16); rod(bl - UP * 80, bl - UP * 330, 34, CHAIR, "he had a bell and nobody came", 50)
    for x in range(-12, 13): [fill(w, P(x * 88, -945, z * 88), UP, X, (83, 14, 83), W.BLUE if (x + z * 2) % 5 == 0 else GOWN if (x + z) % 2 else CHAIR, "the bills from the chemist", 446, 1130) for z in range(-11, 12) if np.linalg.norm(P(x * 88, -945, z * 88)) < 1100]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "there was nothing the matter with him", "a nightcap", "she had a big hat on", "she said lungs", "he had a bell and nobody came", "he had had twelve medicines", "he must not move any of his arms", "he had all of the pillows", "he had a blanket")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "face": eye([-560, 700, -1360], [0, 340, 0], 74),
    "maid": eye([820, -520, -1480], [240, -560, 0], 60),
    "side": eye([-1180, 0, -760], [0, 0, 0], 90),
}
PARTS = {"nucleus": "Flasks", "membrane": "Bottles", "cytoplasm": ("Handbell", "streams"), "sky": "Bedroom"}
FLORA = [
    {"species": "AngelTrumpet", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
    {"species": "PaperLantern", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Pomegranate", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.58},
    {"species": "Moonwort", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Vipera", "Time", 4), ("Bathypterois", "Space", 4), ("Chauliodus", "Charge", 4), ("Wisp", "Mass", 4), ("VampireSquid", "Space", 4))]
HIVES = []
