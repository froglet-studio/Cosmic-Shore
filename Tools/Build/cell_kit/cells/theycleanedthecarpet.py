"""It is a ghost and he has got a cold.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theycleanedthecarpet"
SEED = 3198
NAME = "He Had Been Doing It for Three Hundred Years"
DESCRIPTION = "He was very good at it. He had made a lot of people faint. And then a family came and they bought the house, and they said, does the ghost come with it. And he came down in the night with his chains on, and he had got red eyes, and the man came out in his slippers, and he said, I really must ask you to oil those. And he gave him a little bottle. And there was a stain on the floor, by the fire, and it had been there since fifteen seventy five, and the boy got a stick of something and he rubbed it, and it was gone. So he had to do it again every night. And he ran out of red. And he took the girl's paints. So it was orange, and then it was purple, and one time it was green. And the twins had got pea shooters, and they put a bucket on the door. And they made a ghost of their own out of a sheet and a broom and a turnip, and he had never seen one before. And he was so frightened. And he went to bed and he did not come down. And the girl found him by himself, and he said, I have not slept for three hundred years. And I leave my door open a bit in case. But it is not for me."
SUBJECT = "The Canterville Ghost, Oscar Wilde, rusty chains, Rising Sun Lubricator, bloodstain renewed in green paint, twins with peashooters"
ORIGIN = {
    "maker": "three hundred years of practice",
    "today": "he has gone green",
    "needs": "one good night's sleep",
}
GHOST, STAIN, TWINS = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, 16, L[-1] / m * 0.88), dom if bands is None else bands(u, e), part, 448.0, 1150.0)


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
    def rad(t):                                                              # he was very good at it
        return 500 * math.sin(math.pi * 0.5 * min(1, t / 0.34)) ** 0.75 + 230 * max(0, t - 0.34) ** 1.2
    for m in range(25):
        t = (m + 0.4) / 25
        y = 830 - 1500 * t
        r = rad(t)
        n = max(8, round(math.tau * r / 84))
        for i in range(n):
            a = math.tau * (i + 0.5 * (m % 2)) / n
            v = P(math.cos(a), 0, math.sin(a))
            fold = 34 * max(0, t - 0.3) * 1.6 * math.sin(9 * a + 1.5)
            q = v * (r + fold) + UP * y
            x = q[0]
            if q[2] < 0:
                if math.hypot(x / 400, (y + 10) / 430) < 1: continue         # and he went whooo
                if min(math.hypot((x - 215) / 105, (y - 590) / 118), math.hypot((x + 215) / 105, (y - 590) / 118)) < 1: continue
            if m > 21 and math.sin(9 * a + 1.5) < -0.2 - 0.3 * (m - 22): continue
            if 470 < np.linalg.norm(q) < 1112:
                fill(w, q, v + UP * (0.9 * (0.34 - t) / 0.34 if t < 0.34 else 0.1), UP - v * (0.9 * (0.34 - t) if t < 0.34 else -0.2), (math.tau * r / n * 0.94, 10, 58), W.BLUE if fold > 14 or (i * 3 + m * 5) % 19 == 0 else GHOST, "he had been doing it for three hundred years", 446, 1130)
    for i in range(38):
        a = math.tau * i / 38
        q = P(math.cos(a) * 418, -10 + math.sin(a) * 448, -400 + 30 * abs(math.sin(a)))
        fill(w, q, P(math.cos(a), math.sin(a), -0.8), P(-math.sin(a), math.cos(a), 0), (44, 36, 68), W.BLUE if i % 4 == 0 else STAIN, "he went whooo", 446, 1130)
    for e in (-1, 1):                                                        # he had got red eyes
        c = P(215 * e, 590, -330)
        for i in range(16):
            a = math.tau * i / 16
            fill(w, c + P(math.cos(a) * 104, math.sin(a) * 118, -20), -Z, P(-math.sin(a), math.cos(a), 0), (30, 34, 42), W.BLUE, "he had got red eyes", 446, 1130)
        ball(c + P(10, -20, 30), 52, STAIN, "he had got red eyes", 26, 13)
        tube(w, [P(e * 520, 180, -60), P(e * 760, 330, -260), P(e * 830, 560, -330)], [140, 116, 92], GHOST, "he had been doing it for three hundred years", 12, 54, lambda t, g: W.BLUE if t > 1.75 or g % 6 == 0 else GHOST)
        for k in range(-1, 2):
            for i in range(3):
                q = P(e * 830, 630, -350) + P(46 * k * (1 + 0.3 * i), 34 + 44 * i, -10)
                if np.linalg.norm(q) < 1112:
                    fill(w, q, -Z, UP + X * 0.35 * k, (34, 28, 41), GHOST if i < 2 else W.BLUE, "he had been doing it for three hundred years", 446, 1130)
    def chain(pts, k):                                                       # I really must ask you to oil those
        ps = [np.array(p, float) for p in pts]
        L = [np.linalg.norm(b - a) for a, b in zip(ps, ps[1:])]; T0 = sum(L); n = round(T0 / (84 * k))
        for j in range(n):
            d0 = T0 * (j + 0.5) / n; i = 0
            while d0 > L[i]: d0 -= L[i]; i += 1
            c = ps[i] + (ps[i + 1] - ps[i]) * d0 / L[i]; d = W.unit(ps[i + 1] - ps[i]); x, y = W.tangent_pair(d)
            o = x if j % 2 else y
            for g in range(8):
                a = math.tau * g / 8
                q = c + d * math.cos(a) * 56 * k + o * math.sin(a) * 34 * k
                if 470 < np.linalg.norm(q) < 1112:
                    fill(w, q, d * math.cos(a) + o * math.sin(a), np.cross(d, o), (30 * k, 20, 22 * k), W.BLUE if g % 4 == 0 else TWINS, "I really must ask you to oil those", 446, 1130)
    chain([P(-830, 480, -430), P(-700, 60, -560), P(-420, -420, -640), P(0, -560, -660), P(430, -420, -640), P(700, 60, -560), P(830, 480, -430)], 1.05)
    chain([P(-560, -330, -560), P(-690, -640, -480), P(-600, -800, -330)], 0.9)
    ball(P(-560, -830, -230), 104, TWINS, "I really must ask you to oil those", 38, 15, lambda q: W.BLUE if abs(q[1]) < 0.16 else TWINS)
    bt = P(-330, -800, -600)                                                 # he gave him a little bottle
    for m in range(6):
        r = (44, 46, 46, 40, 20, 24)[m]
        for i in range(8):
            a = math.tau * i / 8
            fill(w, bt + P(math.cos(a) * r, 32 * m, math.sin(a) * r), P(math.cos(a), 0, math.sin(a)), UP, (math.tau * r / 8 * 0.9, 14, 29), W.BLUE if m in (2, 5) else TWINS, "he gave him a little bottle", 446, 1130)
    for i in range(80):                                                      # so it was orange, and then it was purple, and one time it was green
        g = i * W.GOLDEN; r = 30 * math.sqrt(i + 0.5) * (1 + 0.16 * math.sin(5 * g))
        q = P(200 + r * math.cos(g), -858, -590 + 0.72 * r * math.sin(g))
        if np.linalg.norm(q) < 1112:
            fill(w, q, UP, P(math.cos(g), 0, math.sin(g)), (48, 22, 48), (STAIN, TWINS, GHOST, W.BLUE)[(i // 9) % 4] if i > 26 else STAIN, "they cleaned the carpet every morning", 446, 1130)
    for (x, z, k, ff, dm) in ((660, -330, 1.5, P(-0.6, 0.0, 0.5), TWINS), (560, -540, 1.4, P(-0.5, 0, 0.6), TWINS)):    # the twins had got pea shooters
        c = P(x, -850, z); f = W.unit(ff)
        man(w, c, UP, f, dm, k, ((0.6, 1.0), (0.7, 0.9)), 0.2, hat=STAIN, part="the twins had got pea shooters")
        h = c + UP * k * 178 + f * k * 34; d = W.unit(f + UP * 0.75)
        for i in range(4):
            fill(w, h + d * (24 + 38 * i), UP, d, (17, 17, 35), W.BLUE, "the twins had got pea shooters", 446, 1130)
        for i in range(5):
            q = h + d * (210 + 54 * i) - UP * 5 * i * i
            if np.linalg.norm(q) > 480:
                fill(w, q, d, UP, (18, 18, 18), STAIN, "the twins had got pea shooters", 446, 1130)
    tg = P(-720, -840, 90)                                                   # they made one of their own
    rod(tg, tg + UP * 430, 24, W.BLUE, "they made one of their own out of a turnip", 46)
    ball(tg + UP * 480, (92, 82, 88), STAIN, "they made one of their own out of a turnip", 32, 14, lambda q: W.BLUE if q[2] < -0.55 and abs(q[1]) < 0.3 else STAIN)
    for i in range(3):
        fill(w, tg + UP * (580 + 28 * i) + X * 20 * (i - 1), Z, UP + X * 0.4 * (i - 1), (20, 13, 56), GHOST, "they made one of their own out of a turnip", 446, 1130)
    for m in range(6):
        r = 60 + 22 * m
        for i in range(12):
            a = math.tau * (i + 0.5 * (m % 2)) / 12; v = P(math.cos(a), 0, math.sin(a))
            q = tg + UP * (380 - 58 * m) + v * r
            if np.linalg.norm(q) < 1112:
                fill(w, q, v, UP, (math.tau * r / 12 * 0.92, 14, 54), W.BLUE if (i + m) % 3 == 0 else TWINS, "they made one of their own out of a turnip", 446, 1130)
    for i in range(-12, 13):                                                 # there was a stain by the fire
        for k in range(-11, 9):
            q = P(72 * i, -905, 66 * k)
            if np.linalg.norm(q) < 1112 and (i + 2 * k) % 9:
                fill(w, q, UP, X, (62, 16, 67), W.BLUE if (i + k) % 2 else STAIN if (i // 2 + k // 2) % 2 else TWINS, "it had been there since fifteen seventy five", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "the twins had got pea shooters", "he gave him a little bottle", "limb", "he had got red eyes", "they cleaned the carpet every morning", "I really must ask you to oil those", "he went whooo", "they made one of their own out of a turnip", "he had been doing it for three hundred years", "it had been there since fifteen seventy five")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "stain": eye([300, -440, -1300], [220, -760, -500], 84),
    "twins": eye([880, -300, -1050], [420, -500, -200], 90),
    "turnip": eye([-980, -200, -760], [-420, -340, 0], 92),
}
PARTS = {"nucleus": "Linked", "membrane": "Watchers", "cytoplasm": ("Ghost", "even"), "sky": "Timeofitslife"}
FLORA = [
    {"species": "InkCap", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Muguet", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "BleedingHeart", "element": "Time", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Earthstar", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Opabinia", "Mass", 4), ("Tomopteris", "Space", 4), ("Comet", "Time", 4), ("Orthocone", "Charge", 4), ("Owl", "Space", 2))]
HIVES = []
