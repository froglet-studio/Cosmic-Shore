"""It is soup and it is in the wrong thing.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehaslickedtheoutsideofit"
SEED = 3407
NAME = "He Said That He Was Sorry She Was Not Hungry"
DESCRIPTION = "The fox asked the stork round for her dinner. And she had her good feathers on. And he brought it in, and it was soup, and it was in a big flat dish. And he went slop, slop, slop, and it was gone. And she had got the end of her beak wet. And he said, do you not like it. And he knew perfectly well. He had been laughing about it since the morning. And she said, it was lovely, thank you, you must come to me. So he went. He had not had any lunch, so that there would be room. And you could smell it from the road, it was meat, and it was cut up small. And he sat down and he put his napkin on. And she brought it in. And it was in a jar. And the jar was as tall as he was, and it had a neck on it like a drainpipe. And she put her beak down it, all the way, and she had a bit, and she said, mm. And he walked round it. And he put his nose in the top, and it went in as far as the wet part. And he put his tongue down and it did not reach. And he put his paw on the side and it was warm. And he could hear it in there. And she said, is there something the matter with it. And there was one drop, and it had run down the outside. So he had that. And he went home with his tail between his legs, past everybody, and it was only seven o'clock. And she shut the door. And she said to her husband, he has gone all round it. I will not have to wash it."
SUBJECT = "The Fox and the Stork, Aesop's fable: soup in a shallow dish, then dinner in a tall narrow necked jar the fox cannot reach into, tit for tat."
ORIGIN = {
    "maker": "a stork, and she had it made specially",
    "today": "it has gone all round the outside",
    "needs": "a straw",
}
FOX, JAR, STORK = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    def rad(y): return 560 - 0.0009 * (y + 140) ** 2 if y < 330 else 330 - 0.55 * (y - 330) if y < 640 else 160 + 0.9 * (y - 640)            # as tall as he was, and it had a neck on it like a drainpipe
    for h in range(20):
        y = -640 + 78 * h; R = rad(y); R = max(R, 505) if abs(y) < 330 else R; k = max(9, round(math.tau * R / 82))
        for i in range(k):
            a = math.tau * (i + 0.5 * (h % 2)) / k; e = P(math.sin(a), 0, -math.cos(a)); da = abs((a + math.pi) % math.tau - math.pi)
            if abs(y + 40) < 420 and da < 0.92 * math.sqrt(max(0, 1 - ((y + 40) / 440) ** 2)): continue
            p = e * R + UP * y
            if np.linalg.norm(p) > 1090 or np.linalg.norm(p) < 436: continue
            zig = (i + (h % 2)) % 2; fill(w, p, e, UP, (math.tau * R / k * 0.95, 21, 75), W.BLUE if h in (2, 13) else STORK if h in (3, 12, 19) and zig else FOX if h in (7, 8) and i % 4 == h % 4 else JAR, "as tall as he was, with a neck on it", 446, 1130)
    for i in range(30): t = math.tau * i / 30; sx = 0.92 * math.cos(t); y = -40 + 430 * math.sin(t); R = max(rad(y), 505) + 8; p = P(math.sin(sx) * R, y, -math.cos(sx) * R); fill(w, p, W.unit(P(p[0], 0, p[2])), W.unit(P(-math.sin(t) * 480, 430 * math.cos(t), 0)), (36, 34, 94), W.BLUE if i % 3 == 0 else JAR, "he could hear it in there", 446, 1130)
    for i in range(44): a = i * W.GOLDEN; r = 300 * math.sqrt((i + 0.5) / 44); p = P(math.cos(a) * r, -470 - 40 * math.sin(i), math.sin(a) * r); ball(p, 46, FOX if i % 3 else W.BLUE, "it was cut up small", 34, 14) if i % 2 == 0 and np.linalg.norm(p) > 480 else None
    f = W.unit(P(0.85, 0.30, -0.10)); c = P(-700, -330, -330); s_ = W.unit(np.cross(UP, f)); up = np.cross(f, s_)               # he put his nose in the top
    tube(w, [P(-760, -760, -260), P(-770, -560, -290), P(-720, -340, -330), P(-640, -120, -350)], [150, 146, 122, 92], FOX, "and he walked round it", 15, 48, lambda t, k: W.BLUE if k % 5 == 4 else FOX, 17); hd = P(-600, 50, -370); ball(hd, (122, 106, 116), FOX, "he could smell it from the road", 38, 15, lambda q: W.BLUE if q @ f > 0.2 and q[1] < -0.1 else FOX)
    tube(w, [hd + f * 70, hd + f * 150 + UP * 16, hd + f * 230 + UP * 34], [66, 46, 26], FOX, "he could smell it from the road", 10, 38, lambda t, k: W.BLUE if t > 0.6 else FOX); ball(hd + f * 252 + UP * 44, 28, JAR, "he could smell it from the road", 18, 13); [fill(w, hd + f * (250 + 26 * m) - UP * (20 + 12 * m), UP, f, (30, 11, 30), STORK, "and he put his tongue down", 446, 1130) for m in range(3)]
    for g in (-1, 1): [fill(w, hd - f * 20 + s_ * g * 74 + UP * (114 + 54 * m), f + s_ * g * 0.4, UP, (96 - 34 * m, 20, 56), JAR if m == 2 else FOX, "he could smell it from the road", 446, 1130) for m in range(3)]; ball(hd + f * 92 + s_ * g * 58 + UP * 40, 18, W.BLUE, "he could smell it from the road", 13, 11); tube(w, [P(-700, -330, -330) + s_ * g * 100, P(-610, -330, -420) + s_ * g * 70, P(-560, -230 + 60 * g, -430) + s_ * g * 40], [40, 32, 28], FOX, "and it was warm", 8, 38, lambda t, k: JAR if t > 0.75 else FOX)
    tube(w, [P(-840, -780, -160), P(-900, -720, 60), P(-860, -560, 200), P(-880, -380, 190), P(-930, -260, 120)], [44, 84, 104, 82, 30], FOX, "his tail between his legs", 12, 46, lambda t, k: W.BLUE if t > 0.78 else FOX)
    sc = P(660, -260, -260); g2 = W.unit(P(-1, 0, -0.12)); s2 = np.cross(UP, g2)              # she had her good feathers on
    ball(sc, (170, 132, 118), STORK, "she had her good feathers on", 42, 16, lambda q: W.BLUE if q[0] < -0.6 else STORK); [[fill(w, sc + s2 * z * 112 + X * (-60 + 52 * q) + UP * (40 - 34 * m - 14 * q), s2 * z + UP * 0.2, X - UP * 0.3, (38, 14, 58), JAR if q > 3 else W.BLUE if m == 0 else STORK, "she had her good feathers on", 446, 1130) for q in range(6) for m in range(4)] for z in (-1, 1)]
    nk = [sc + P(-130, 60, 0), sc + P(-230, 210, 0), sc + P(-190, 390, 0), sc + P(-210, 560, 10), sc + P(-300, 660, 20)]; tube(w, nk, [58, 42, 36, 38, 44], STORK, "she had her good feathers on", 10, 42, lambda t, k: W.BLUE if k == 0 else STORK); hh = nk[-1] + P(-30, 10, 10); ball(hh, 64, STORK, "she had her good feathers on", 28, 13)
    for g in (-1, 1): [fill(w, hh + W.unit(P(-0.85, -0.50, 0.1)) * (70 + 54 * m) + UP * 9 * g, UP * g + X * -0.4 * g, W.unit(P(-0.85, -0.50, 0.1)), (32 - 3 * m, 14, 52), FOX, "she put her beak down it", 446, 1130) for m in range(6)]; ball(hh + P(-22, 14, 54 * g), 14, JAR, "she had her good feathers on", 11, 10)
    for g in (-1, 1): rod(sc + P(10, -120, 46 * g), sc + P(20, -330, 46 * g), 24, FOX, "she had her good feathers on", 46, 3); rod(sc + P(20, -330, 46 * g), sc + P(-4, -590, 46 * g), 21, FOX, "she had her good feathers on", 46, 3); [rod(sc + P(-4, -596, 46 * g), sc + P(-4, -600, 46 * g) + W.unit(P(-1, 0, z * 0.6)) * 90, 15, FOX, "she had her good feathers on", 40) for z in (-1, 0, 1)]
    ds = P(-90, -905, -560); disc(ds, UP, 200, STORK, "it was in a big flat dish", 48, 15, lambda t: W.BLUE if 0.3 < t < 0.6 else STORK); [fill(w, ds + P(math.cos(a) * 218, 24, math.sin(a) * 218), P(math.cos(a), -0.9, math.sin(a)), P(-math.sin(a), 0, math.cos(a)), (44, 16, 60), W.BLUE if z % 4 == 0 else STORK, "it was in a big flat dish", 446, 1130) for z, a in enumerate([math.tau * v / 22 for v in range(22)])]
    for m in range(9): fill(w, P(130 + 10 * math.sin(m), -60 - 0 * m, -520) * 0 + P(250 + 8 * math.sin(m * 1.2), -470 - 40 * m, -480 + 6 * m), P(0.3, 0.1, -1), UP, (24 if m < 8 else 46, 14, 36), W.BLUE if m % 3 == 2 else FOX, "there was one drop and it had run down the outside", 446, 1130)
    for x in range(-12, 13): [fill(w, P(x * 80, -945, z * 80), UP, X, (76, 16, 76), W.BLUE if (x % 4 == 0) != (z % 4 == 0) else JAR if (x // 4 + z // 4) % 2 else STORK, "you must come to me", 446, 1130) for z in range(-11, 12) if np.linalg.norm(P(x * 80, -945, z * 80)) < 1085]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he could smell it from the road", "she put her beak down it", "and he put his tongue down", "there was one drop and it had run down the outside", "she had her good feathers on", "it was in a big flat dish", "and he walked round it", "it was cut up small")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "fox": eye([-560, 60, -1560], [-420, -100, 0], 66),
    "stork": eye([700, 200, -1500], [300, 0, 0], 74),
    "above": eye([200, 1000, -900], [0, 0, 0], 86),
}
PARTS = {"nucleus": "Crockery", "membrane": "Bulrushes", "cytoplasm": ("Spoon", "streams"), "sky": "Savanna"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swift", "Space", 4), ("Hare", "Time", 3))]
HIVES = []
