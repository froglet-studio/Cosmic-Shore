"""She has got her hair on and that is all.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "everybodypleaseshutyourcurtains"
SEED = 3294
NAME = "There Was Only One Who Looked"
DESCRIPTION = "He was her husband and he was in charge of the whole town, and he put the tax up, and then he put it up again. And they could not pay it. And she asked him, and she asked him, and she did not stop. And in the end he said, I will stop it when you ride a horse through the market with nothing on. Because he thought that would be the end of that. And she said, have I got your permission. And he said, yes. So she sent somebody round to every house, and they said, on Thursday, please can everybody go indoors, and shut the shutters, and do not look until you hear the bell. And everybody did. And she let her hair down. She had ever such a lot of hair. It went right down to the horse's knees and there was only her feet and her face. And she went all the way along the high street, and it was dead quiet, and there was just the horse. And there was one man, he was a tailor, and he had made a little hole. And that is the only one that anybody remembers. And the tax was gone by teatime. There was only the one on horses left."
SUBJECT = "Lady Godiva of Coventry: riding through the market covered only by her long hair to free the townspeople from Earl Leofric's tax, every shutter closed, Peeping Tom at his hole"
ORIGIN = {
    "maker": "her own idea",
    "today": "she is outside the baker",
    "needs": "everybody to look the other way",
}
HAIR, HORSE, TOWN = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, 16, L[-1] / m * 0.88), dom if bands is None else bands(u / (len(P) - 1), e), part, 448.0, 1150.0)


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
    hd = P(0, 760, -60)                                                       # she let her hair down
    for i in range(46):
        a = math.tau * (i + 0.5) / 46; fr = -math.pi / 2; dl = abs((a - fr + math.pi) % math.tau - math.pi)
        if dl < 0.46: continue
        for m in range(23):
            t = m / 22; r = 90 + 420 * math.sin(min(1, t * 1.7) * math.pi / 2) + 60 * t * math.sin(a * 5 + t * 5); y = 770 - 1290 * t ** 1.05; p = P(math.cos(a) * r, y, math.sin(a) * r - 60 * (1 - t))
            if np.linalg.norm(p) < 452: p = p * 452 / np.linalg.norm(p)
            v = W.unit(P(math.cos(a), 0.4 * (1 - t), math.sin(a))); fill(w, p, v, W.unit(UP * -1 + P(math.cos(a), 0, math.sin(a)) * (0.9 * max(0, 1 - t * 2))), (max(20, r * 0.120), 20, 60), W.BLUE if (i * 5 + m) % 13 == 0 else HAIR if i % 4 else (HORSE if i % 8 == 0 else HAIR), "she let her hair down", 446, 1130)
    for g in (-1, 1):
        for j in range(3):                                                    # it went right down to the horse's knees
            for m in range(18): t = m / 17; p = P(g * (250 + 62 * j + 90 * t + 24 * math.sin(t * 9 + j)), 560 - 1080 * t, -330 - 150 * math.sin(math.pi * t) - 20 * j); fill(w, p, -Z + X * g * 0.4, W.unit(P(g * 0.1 + 0.2 * math.cos(t * 9 + j), -1, 0)), (40, 24, 60), W.BLUE if m % 6 == 5 else HAIR, "it went right down to the horse's knees", 446, 1130) if np.linalg.norm(p) > 452 else None
    ball(hd, (104, 122, 104), W.BLUE, "there was only her feet and her face", 34, 15, lambda q: HAIR if q[1] > 0.45 or q[2] > -0.2 else W.BLUE)
    for g in (-1, 1): fill(w, hd + P(38 * g, 6, -104), -Z, X + UP * g * -0.2, (12, 13, 32), HORSE, "there was only her feet and her face", 446, 1130); fill(w, hd + P(40 * g, 34, -100), -Z, X, (9, 12, 34), HAIR, "there was only her feet and her face", 446, 1130); fill(w, hd + P(12 * g, -52, -100), -Z, X + UP * 0.2 * g, (14, 14, 22), TOWN, "there was only her feet and her face", 446, 1130)
    for i in range(17): a = math.pi * i / 16; fill(w, hd + P(math.cos(a) * 112, 60 + math.sin(a) * 76, -40), P(math.cos(a), math.sin(a), -0.4), P(-math.sin(a), math.cos(a), 0), (26, 24, 24), TOWN if i % 2 else W.BLUE, "she had ever such a lot of hair", 446, 1130)
    bd = [P(-640, -470, 120), P(-330, -520, 40), P(0, -545, 0), P(330, -520, 20), P(560, -440, 0)]                     # and there was just the horse
    tube(w, bd, [150, 176, 170, 178, 140], HORSE, "and there was just the horse", 17, 58, lambda t, k: W.BLUE if k % 13 == 0 else TOWN if 0.42 < t < 0.58 and k % 2 else HORSE)
    nk = [P(600, -400, -10), P(760, -170, -90), P(800, 40, -170)]; tube(w, nk, [130, 100, 82], HORSE, "and there was just the horse", 12, 50); hh = P(830, 60, -230); tube(w, [hh + P(0, 40, 20), hh + P(40, -40, -110), hh + P(60, -120, -210)], [84, 66, 50], HORSE, "and there was just the horse", 10, 40, lambda t, k: W.BLUE if t > 0.85 else HORSE)
    for g in (-1, 1): [fill(w, hh + P(46 * g, 100 + 34 * m, 20), -Z, UP, (34 - 10 * m, 22, 34), HORSE, "and there was just the horse", 446, 1130) for m in range(3)]; ball(hh + P(70 * g + 14, -4, -40), 17, TOWN, "and there was just the horse", 12, 12)
    for i in range(14): t = i / 13; b = P(560 + 200 * t, -250 + 330 * t, -20 - 90 * t); [fill(w, b + P(-30 - 34 * m, 40 - 30 * m, -10 * m), -Z, P(-0.7, -0.6, 0), (24, 16, 40), HAIR if m % 2 else W.BLUE, "and there was just the horse", 446, 1130) for m in range(4)]
    for x, z, k in ((-520, -110, 0), (-560, 210, 1), (450, -120, 1), (480, 150, 0)): kn = P(x + (90 if k else 0), -720, z - 60 * k); ft = P(x + (40 if k else -30), -880 + 60 * k, z); tube(w, [P(x, -560, z), kn, ft], [82, 50, 38], HORSE, "it was dead quiet", 9, 44); fill(w, ft - UP * 40, UP, X, (94, 44, 94), W.BLUE, "it was dead quiet", 446, 1130)
    for i in range(9): [fill(w, P(-740 - 26 * m, -400 - 60 * m, 120 + 14 * (i - 4)) + P(10 * math.sin(m + i), 0, 0), -Z, P(-0.3, -1, 0), (20, 16, 60), HAIR if i % 3 else W.BLUE, "and there was just the horse", 446, 1130) for m in range(6)]
    for i in range(-8, 9):                                                    # she went all the way along the high street
        for k in range(-7, 8): p = P(i * 118 + 59 * (k % 2), -905, k * 104); fill(w, p, UP, X, (98, 24, 111), W.BLUE if (i * 3 + k) % 7 == 0 else TOWN, "she went all the way along the high street", 446, 1130) if np.linalg.norm(p) < 1100 else None
    for n in range(13):                                                       # please can everybody go indoors and shut the shutters
        a = math.radians(-24 + 17.4 * n); o = P(math.cos(a) * 860, -870, math.sin(a) * 800); f = W.unit(P(-math.cos(a), 0, -math.sin(a))); s = np.cross(UP, f); H = 8 + (n * 5) % 4
        for r in range(H):
            for q in (-1, 0, 1):
                p = o + UP * (30 + 60 * r) + s * 66 * q; wn = q == 0 and r % 3 == 1; peep = n == 6 and r == 7
                if np.linalg.norm(p) < 1090: fill(w, p, f, UP, (61, 26, 55), W.BLUE if wn else TOWN if (n + r // 3) % 2 else HORSE, "please can everybody go indoors and shut the shutters", 446, 1130); [fill(w, p + f * 26 + s * 17 * e, f, UP, (28, 14, 50), HAIR if n % 2 else HORSE, "please can everybody go indoors and shut the shutters", 446, 1130) for e in (-1, 1)] if wn else None
        [fill(w, o + UP * (30 + 60 * H + 42 * m) + s * g * (96 - 40 * m), UP + s * g, UP - s * g, (100, 18, 54), W.BLUE if m == 2 else HORSE if (n + 1) % 2 else TOWN, "please can everybody go indoors and shut the shutters", 446, 1130) for m in range(3) for g in (-1, 1) if np.linalg.norm(o + UP * (30 + 60 * H + 42 * m)) < 1080]
    t = P(-700, -110, -420)                                                   # and there was one man, and he had made a little hole
    for i in range(24): a = math.tau * i / 24; [fill(w, t + P(math.cos(a) * r, math.sin(a) * r, 0), P(0.4, 0, -1), P(-math.sin(a), math.cos(a), 0), (44, 24, r * 0.25), TOWN if r > 120 else W.BLUE, "he had made a little hole", 446, 1130) for r in (84, 134, 184)]
    ball(t + P(20, 0, 40), (62, 74, 60), HAIR, "there was only one who looked", 28, 13); ball(t + P(0, 10, -40), 26, W.BLUE, "there was only one who looked", 14, 12)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "there was only one who looked", "he had made a little hole", "there was only her feet and her face", "she had ever such a lot of hair", "it went right down to the horse's knees", "and there was just the horse", "it was dead quiet")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "her": eye([340, 760, -1080], [0, 520, 0], 84),
    "tom": eye([-1040, 20, -560], [-300, -120, 0], 84),
    "horse": eye([900, -260, -860], [320, -260, 0], 88),
}
PARTS = {"nucleus": "Bells", "membrane": "Casements", "cytoplasm": ("Heart", "even"), "sky": "Hamlet"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Kitten", "Mass", 4), ("Hare", "Time", 4), ("Swift", "Space", 4))]
HIVES = []
