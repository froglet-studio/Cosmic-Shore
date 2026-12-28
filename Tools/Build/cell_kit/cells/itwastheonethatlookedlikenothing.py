"""There are three boxes and one of them has got her in it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itwastheonethatlookedlikenothing"
SEED = 3401
NAME = "She Was Not Allowed to Give Him a Clue"
DESCRIPTION = "Her dad had made it up before he died. There were three boxes and there was a picture of her in one, and whoever got the right one could marry her. And one was gold, and one was silver, and one was only lead. And if you got it wrong you had to go home straight away, and you could never ask anybody else, not ever. So there were not very many who stayed. And a prince came with a big sword, and he read what it said on them, and he thought about it out loud. And he said, they would not put her in a lead one, it would be rude. So he had the gold one, and it went click. And there was a skull in it. And there was a note in its eye. And it said, all that glisters. And she said, draw the curtains. And another one came, and he was even slower, and he said, I am not going to pick what everybody picks. So he had the silver one. And there was a picture in it, and it was of a man with a silly face on, winking. And he said, is that all I get. And then there was one that she liked. And she said, do not do it yet, stop for a month or two. And he said, I cannot, it is like being on the rack. And she had them play some music. And the words in the song all went with lead. And bread. And head. And she said that she had not noticed. And he put his hand on the plain one. And she looked at the floor. And the key was very small and he dropped it."
SUBJECT = "The three caskets of gold, silver and lead, The Merchant of Venice by Shakespeare: Portia's suitors, Morocco finds a death's head, Arragon a blinking idiot, Bassanio chooses lead."
ORIGIN = {
    "maker": "her dad, who had thought about it a lot",
    "today": "he has got the key in",
    "needs": "to be told that he is getting warm",
}
LEAD, GOLD, SILVER = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    def chest(c, H, dom, part, st, lid, trim, back=True):                      # there were three boxes
        nx, ny, nz = [max(1, round(2 * v / st)) for v in H]
        for x in range(nx):
            for y in range(ny):
                for g in ((-1, 1) if back else (1, )): p = c + P((x + 0.5) * 2 * H[0] / nx - H[0], (y + 0.5) * 2 * H[1] / ny - H[1], g * H[2]); fill(w, p, Z * g, UP, (2 * H[0] / nx * 0.95, 26, 2 * H[1] / ny * 0.95), W.BLUE if (x + y * 2) % 7 == 0 else trim if x in (0, nx - 1) or y in (0, ny - 1) else dom, part, 446, 1130) if np.linalg.norm(p) < 1100 else None
        for z in range(nz):
            for y in range(ny):
                for g in (-1, 1): p = c + P(g * H[0], (y + 0.5) * 2 * H[1] / ny - H[1], (z + 0.5) * 2 * H[2] / nz - H[2]); fill(w, p, X * g, UP, (2 * H[2] / nz * 0.95, 26, 2 * H[1] / ny * 0.95), W.BLUE if (z + y * 2) % 7 == 0 else trim if y in (0, ny - 1) else dom, part, 446, 1130) if np.linalg.norm(p) < 1100 else None
            for x in range(nx): p = c + P((x + 0.5) * 2 * H[0] / nx - H[0], -H[1], (z + 0.5) * 2 * H[2] / nz - H[2]); fill(w, p, -UP, X, (2 * H[2] / nz * 0.95, 24, 2 * H[0] / nx * 0.95), dom if (x + z) % 4 else W.BLUE, part, 446, 1130) if np.linalg.norm(p) < 1100 else None
        hg = c + P(0, H[1], H[2]); m = 9                                       # and a lid on it like a loaf
        for i in range(m):
            t = math.pi * (i + 0.5) / m; loc = P(0, math.sin(t) * H[1] * 0.42, -H[2] + math.cos(t) * H[2]); ca, sa = math.cos(lid), math.sin(lid); rt = lambda v: P(v[0], v[1] * ca - v[2] * sa, v[1] * sa + v[2] * ca)
            for x in range(nx): p = hg + rt(loc + P((x + 0.5) * 2 * H[0] / nx - H[0], 0, 0)); nrm = rt(P(0, math.sin(t) / 0.42 / H[1] * 300, math.cos(t) / H[2] * 300)); fill(w, p, W.unit(nrm), W.unit(np.cross(X, nrm)), (2 * H[0] / nx * 0.95, 24, math.pi * H[2] * 0.72 / m), W.BLUE if (x + i) % 6 == 0 else trim if x in (0, nx - 1) or x % 4 == 0 else dom, part, 446, 1130) if np.linalg.norm(p) < 1105 else None
    c = P(0, -20, 40)                                                         # the plain one
    for h in range(11):
        y = -500 + 88 * h
        if y > 420: break
        for g in (-1, 1): [fill(w, P(g * 600, y, -330 + 88 * z), X * g, UP, (84, 30, 84), W.BLUE if (z + h * 2) % 9 == 0 else LEAD, "it was only lead", 446, 1130) for z in range(9)]; [fill(w, P(g * (x * 88 + 484), y, -400), -Z, UP, (84, 30, 84), W.BLUE if h in (0, 10) else LEAD, "it was only lead", 446, 1130) for x in (0, 1)]
        [fill(w, P((x - 6) * 92, y, 410), Z, UP, (88, 28, 84), W.BLUE if (x + h * 2) % 9 == 0 else LEAD, "it was only lead", 446, 1130) for x in range(13)]
    [fill(w, P((x - 6) * 92, -520, -360 + 88 * z), -UP, X, (84, 28, 88), W.BLUE if (x + z) % 5 == 0 else LEAD, "it was only lead", 446, 1130) for x in range(13) for z in range(9)]; [fill(w, P((x - 6) * 92, -486 - 0, -404), -Z, X, (110, 40, 88), LEAD if x % 3 else W.BLUE, "it was only lead", 446, 1130) for x in range(13)]
    for i in range(10):                                                       # the lid is up
        t = math.pi * (i + 0.5) / 10; [fill(w, P((x - 6) * 92, 480 + 400 * (1 - math.cos(t)) * 0.62, 400 - 190 * math.sin(t) * -0.6), W.unit(P(0, -math.cos(t) * 0.4, 1)), UP, (88, 24, 82), W.BLUE if (x + i) % 5 == 0 else LEAD if x % 4 else SILVER, "whoever got the right one", 446, 1130) for x in range(13) if np.linalg.norm(P((x - 6) * 92, 480 + 400 * (1 - math.cos(t)) * 0.62, 400)) < 1090]
    for i in range(40): a = math.tau * i / 40; e = P(math.cos(a), math.sin(a), 0); fill(w, P(0, -20, -290) + e * P(462, 452, 0), -Z, e, (64, 24, 52), GOLD if i % 2 else W.BLUE, "there was a picture of her in one", 446, 1130)
    chest(P(-660, -600, -430), (200, 120, 140), GOLD, "all that glisters", 62, -1.5, GOLD); sk = P(-660, -400, -430); ball(sk, (96, 98, 92), W.BLUE, "there was a skull in it", 24, 14, lambda q: LEAD if q[2] < -0.40 and 0.14 < abs(q[0]) < 0.70 and -0.25 < q[1] < 0.42 else SILVER); [fill(w, sk + P((m - 2) * 24, -96, -56), -Z, UP, (20, 18, 32), SILVER if m % 2 else W.BLUE, "there was a skull in it", 446, 1130) for m in range(5)]
    chest(P(660, -600, -430), (200, 120, 140), SILVER, "he had the silver one", 62, -1.5, SILVER); pf = P(660, -390, -450); [fill(w, pf + P(x * 40, y * 40, 0), -Z, UP, (38, 18, 38), GOLD if max(abs(x), abs(y)) == 3 else LEAD if (y == 1 and x == -1) or (y == -1 and abs(x) < 2) or (y == 0 and abs(x) == 2 and 0) else W.BLUE if y == 1 and x == 1 else SILVER, "a man with a silly face on", 446, 1130) for x in range(-3, 4) for y in range(-3, 4)]
    k = P(-170, -930, -540); man(w, k, UP, W.unit(P(0.5, 0, 1)), GOLD, 1.35, ((1.2, 1.5), (0.4, 0.2)), 0.3, hat=LEAD, part="the key was very small and he dropped it"); ky = P(-60, -640, -560); [fill(w, ky + P(math.cos(a) * 34, math.sin(a) * 34, 0), P(math.cos(a), math.sin(a), 0), P(-math.sin(a), math.cos(a), 0), (18, 13, 24), W.BLUE, "the key was very small and he dropped it", 446, 1130) for a in [math.tau * z / 8 for z in range(8)]]; rod(ky + P(34, 0, 0), ky + P(150, 0, 0), 15, W.BLUE, "the key was very small and he dropped it", 30)
    ld = P(210, -930, -580); tube(w, [ld, ld + UP * 80, ld + UP * 180, ld + UP * 270], [118, 84, 46, 40], SILVER, "she looked at the floor", 14, 42, lambda t, k: W.BLUE if k in (0, 4) else SILVER); hd = ld + UP * 326; ball(hd, 52, GOLD, "she looked at the floor", 24, 13, lambda q: SILVER if q[2] > -0.1 else GOLD); [fill(w, hd + P(math.cos(a) * 44, 52, math.sin(a) * 44), P(math.cos(a), 0.4, math.sin(a)), UP, (24, 12, 30), W.BLUE, "she looked at the floor", 446, 1130) for a in [math.tau * z / 9 for z in range(9)]]
    for g in (-1, 1):                                                         # draw the curtains
        for m in range(6):
            for h in range(14):
                t = h / 13; x = g * (560 + 68 * m + 210 * math.sin(t * math.pi * 0.62) * (1 - m / 9)); p = P(x, 860 - 120 * h, 330 + 70 * math.sin(m * 1.9 + h * 0.3) + 20 * m); 
                if np.linalg.norm(p) < 1100 and p[1] > -900: fill(w, p, W.unit(P(0.6 * math.cos(m * 1.9 + h * 0.3), 0, -1)), P(g * 0.25 * math.cos(t * math.pi * 0.62), -1, 0), (64, 17, 114), W.BLUE if h == 8 else GOLD if m % 2 else SILVER, "she said draw the curtains", 446, 1130)
    for x in range(-12, 13): [fill(w, P(x * 82, -945, z * 82), UP, X, (78, 16, 78), W.BLUE if x % 4 == 0 and z % 4 == 0 else SILVER if (x + z) % 2 else GOLD, "stop for a month or two", 446, 1130) for z in range(-11, 12) if np.linalg.norm(P(x * 82, -945, z * 82)) < 1090]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "there was a skull in it", "a man with a silly face on", "the key was very small and he dropped it", "she looked at the floor", "all that glisters", "he had the silver one", "there was a picture of her in one", "it was only lead")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "boxes": eye([0, -340, -1700], [0, -560, 0], 66),
    "left": eye([-1060, 260, -1100], [0, -60, 0], 80),
    "above": eye([500, 900, -900], [0, -60, 0], 88),
}
PARTS = {"nucleus": "Hearts", "membrane": "Festmasks", "cytoplasm": ("Key", "streams"), "sky": "Domes"}
FLORA = [
    {"species": "CobraLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "Flytrap", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Rafflesia", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
    {"species": "BirdOfParadise", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Opisthocomus", "Charge", 4), ("Parasaurolophus", "Mass", 2), ("Toucan", "Space", 4), ("Cacatua", "Time", 4), ("Elephant", "Mass", 1))]
HIVES = []
