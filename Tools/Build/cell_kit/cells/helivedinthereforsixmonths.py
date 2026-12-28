"""It is a mouth and there is a man in it growing cabbages.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "helivedinthereforsixmonths"
SEED = 3444
NAME = "He Asked Him Where He Had Been and He Said in Your Mouth"
DESCRIPTION = "It was raining, and everybody had got wet, and the giant said, get under here. And he put his tongue out. And it was only about half of it, and the whole army got under. And there was one of them who could not get in, so he climbed up on top. And he had a walk along it, and it was about six miles, and he went in. And there were some big rocks, and those were the teeth. And there were fields. And there was a man, and he was putting cabbages in. And he said, what are you doing. And the man said, I am putting cabbages in. And he said, is this a new world, then. And the man said, no, there is supposed to be a new one, outside, they have got a sun and everything, but this one is older. And there were pigeons coming in, and the man had a net. And there were two towns, and you had to go past the back teeth, and there were robbers there. And he stopped in there for six months, and they paid him to go to sleep, and he got more if he snored. And then he came out by the beard. And the giant said, where have you been. And he said, in your mouth. And he said, what did you have to eat."
SUBJECT = "Pantagruel by Francois Rabelais, 1532, chapter 32: the narrator Alcofribas climbs the giant's tongue that shelters an army from the rain, and finds a country inside his mouth, a man planting cabbages, the towns of Laryngues and Pharyngues."
ORIGIN = {
    "maker": "a giant, and he has only got his tongue out to be polite",
    "today": "it is raining, and there is half an army under it",
    "needs": "cabbages, they do very well in there",
}
LIP, MOUTH, BEARD = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    def lp(a): return P(math.cos(a) * (790 + 40 * math.cos(2 * a)), 30 + math.sin(a) * (640 if math.sin(a) > 0 else 560) - (70 * math.exp(-(math.cos(a) / 0.2) ** 2) if math.sin(a) > 0 else 0), -330 + 0.00016 * (math.cos(a) * 800) ** 2 * 2)      # it was a mouth
    for i in range(76):
        a = math.tau * i / 76; c = lp(a); tg = W.unit(lp(a + 0.02) - lp(a - 0.02)); e = W.unit(P(math.cos(a), math.sin(a), 0)); [fill(w, c + (e * math.cos(q) - Z * math.sin(q)) * (108 + 18 * abs(math.sin(a))), e * math.cos(q) - Z * math.sin(q), tg, (62, 22, 62), W.BLUE if v == 3 and i % 3 else LIP, "in your mouth", 446, 1130) for v, q in enumerate([math.radians(-60 + 44 * z) for z in range(7)]) if np.linalg.norm(c + (e * math.cos(q) - Z * math.sin(q)) * 108) < 1090]
    for g, k in ((1, 11), (-1, 11)):                                          # there were some big rocks, and those were the teeth
        for n in range(k):
            a = math.radians(26 + 128 * n / (k - 1)) * g; c = P(math.cos(a) * 690, 30 + math.sin(a) * (520 if g > 0 else 470), -270 + 0.0003 * (math.cos(a) * 690) ** 2); hh = 3 if g > 0 else 2; [fill(w, c - UP * g * (66 * h) + P(0, 0, 30 * z), P(0, 0, -1) if z < 0 else Z, UP, (104 - 8 * h, 44, 64), W.BLUE if (n * 3 + h) % 7 else MOUTH, "those were the teeth", 446, 1130) for h in range(hh) for z in (-1, 1) if np.linalg.norm(c - UP * g * 66 * h) > 470]
    for m in range(9):                                                        # and it went back a long way
        t = m / 8; k = 40
        for i in range(k):
            a = math.tau * (i + 0.5 * (m % 2)) / k; Rx, Ry = 770 - 190 * t ** 2, 600 - 130 * t ** 2; z = -200 + 960 * t; p = P(math.cos(a) * Rx, 20 + math.sin(a) * Ry * (1 if math.sin(a) > 0 else 0.86), z)
            if math.sin(a) < -0.55 and t < 0.5 or not 452 < np.linalg.norm(p) < 1090: continue
            fill(w, p, P(-math.cos(a), -math.sin(a), 0.2 * t), Z, (math.tau * (Rx + Ry) / 2 / k * 0.92, 18, 116), W.BLUE if m % 3 == 2 and i % 3 == 0 else MOUTH if (m + i) % 5 else LIP, "you had to go past the back teeth", 446, 1130)
    def ty(z): return -470 - (90 * ((-z - 330) / 330) ** 1.5 if z < -330 else 0)
    for x in range(-5, 6):                                                    # and he put his tongue out
        for z in range(-12, 6):
            Z0 = z * 82 + 41 * (x % 2); wd = 400 * (1 if Z0 > -560 else math.sqrt(max(0, 1 - ((-Z0 - 560) / 400) ** 2))); xx = x * 80
            if abs(xx) > wd: continue
            y = ty(Z0) - 0.00022 * xx * xx * (1.4 if Z0 < -300 else 0.6) - (26 if x == 0 else 0); p = P(xx, y, Z0)
            if 452 < np.linalg.norm(p) < 1100: fill(w, p, UP + P(0.0006 * xx, 0, -0.3 if Z0 < -400 else 0), Z, (76, 34, 79), W.BLUE if x == 0 and z % 2 else MOUTH, "he put his tongue out", 446, 1130)
    for n in range(4):                                                        # he was putting cabbages in
        for x in (-3, -2, -1, 1, 2, 3): c = P(x * 100, ty(-520 - 104 * n) - 0.0003 * (x * 100) ** 2 + 56, -520 - 104 * n + 30 * (x % 2)); (ball(c, 28, W.BLUE, "I am putting cabbages in", 18, 12), [fill(w, c + P(math.cos(q), -0.2, math.sin(q)) * 44, P(-math.cos(q), 1, -math.sin(q)), P(math.cos(q), 0.7, math.sin(q)), (40, 10, 46), BEARD, "I am putting cabbages in", 446, 1130) for q in [math.tau * v / 6 for v in range(6)]]) if np.linalg.norm(c) < 1040 and abs(x * 100) < 400 * math.sqrt(max(0, 1 - (max(0, 520 + 104 * n - 560) / 400) ** 2)) - 40 and not (x == 1 and n == 1) else None
    mm = P(90, -470, -640); man(w, mm, UP, W.unit(P(-0.8, 0, -0.4)), LIP, 1.7, ((1.2, 1.0), (1.3, 1.2)), 0.4, hat=W.BLUE, part="there was a man, and he was putting cabbages in"); rod(mm + P(-70, 0, -40), mm + P(-90, 250, -30), 13, BEARD, "there was a man, and he was putting cabbages in", 42)
    for n in range(17): x = -330 + 82 * (n % 9) ; z = -600 - 110 * (n // 9); p = P(x, -930, z); man(w, p, UP, W.unit(P(0.2, 0, -1)), (LIP, BEARD, MOUTH)[n % 3], 1.0, ((0.7, 0.4), (0.8, 1.9 if n % 4 == 0 else 0.4)), 0.1, hat=(W.BLUE if n % 2 else None), part="the whole army got under") if np.linalg.norm(p) < 1085 and n < 9 else None
    for m in range(25):                                                       # he came out by the beard
        a = math.radians(196 + 148 * m / 24); b = P(math.cos(a) * 900, 30 + math.sin(a) * 690, -190)
        if abs(math.cos(a)) < 0.42: continue
        tube(w, [q * min(1, 1075 / np.linalg.norm(q)) for q in (b, b + P(70 * math.cos(a), -110, -20 + 30 * math.sin(m)), b + P(60 * math.cos(a) + 40 * math.sin(m * 2), -260, -10), b + P(30 * math.sin(m * 2), -400, 40))], [46, 48, 38, 12], BEARD, "he came out by the beard", 7, 52, lambda t, k, m=m: W.BLUE if (k + m) % 6 == 0 else BEARD)
    for m in range(19): a = math.radians(24 + 132 * m / 18); b = P(math.cos(a) * 830, 90 + math.sin(a) * 760, -250); [tube(w, [q * min(1, 1080 / np.linalg.norm(q)) for q in (b, b + P(130 * math.cos(a), 30, -40), b + P(230 * math.cos(a), -60 * abs(math.cos(a)), -20))], [44, 40, 14], BEARD, "he came out by the beard", 7, 48, lambda t, k, m=m: W.BLUE if (k + m) % 5 == 0 else BEARD)] if abs(math.cos(a)) > 0.1 else None
    for g in (-1, 1):                                                         # there were two towns
        for n in range(7): c = P(g * (520 + 60 * (n % 2)), -330 + 0 * n, 60 + 78 * n); hh = 2 + (n * 3) % 4; [fill(w, c + UP * 66 * h, P(-g, 0, -0.3), UP, (70, 60, 62), W.BLUE if h == 1 and n % 2 else BEARD if (n + h) % 2 else LIP, "there were two towns", 446, 1130) for h in range(hh)]; [fill(w, c + UP * (66 * hh - 4) + P(0, 0, 22 * v), P(0, 0.7, v), P(1, 0, 0), (50, 13, 72), LIP, "there were two towns", 446, 1130) for v in (-1, 1)]
    for n in range(9): a = n * 2.4; p = P(math.cos(a) * 330, 330 + 60 * math.sin(a * 2), -480 + 40 * math.sin(a)); (ball(p, (30, 19, 19), BEARD, "there were pigeons coming in", 14, 10), [fill(w, p + P(0, 24, 26 * g), P(0, 1, -g), P(0.2, 0.5, g), (30, 8, 52), W.BLUE, "there were pigeons coming in", 446, 1130) for g in (-1, 1)]) if np.linalg.norm(p) > 500 else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "there was a man, and he was putting cabbages in", "I am putting cabbages in", "the whole army got under", "there were pigeons coming in", "he put his tongue out", "those were the teeth", "there were two towns", "in your mouth")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "cabbages": eye([240, -120, -1560], [40, -360, 0], 64),
    "army": eye([-60, -740, -1640], [0, -620, 0], 62),
    "side": eye([-1080, 260, -960], [0, -20, 0], 86),
}
PARTS = {"nucleus": "Allotment", "membrane": "Rooftops", "cytoplasm": ("Feather", "even"), "sky": "Gullet"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swift", "Space", 3), ("Hare", "Time", 2))]
HIVES = []
