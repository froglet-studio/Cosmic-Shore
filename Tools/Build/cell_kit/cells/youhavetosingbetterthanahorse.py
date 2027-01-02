"""It is a horse and it is only its head and it wants to come in.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "youhavetosingbetterthanahorse"
SEED = 3267
NAME = "You Have to Think of Another Verse"
DESCRIPTION = "Somebody is knocking, and it is dark, and you open the door, and it is a horse. It is only the skull of a horse. And it is on a pole and it has got a white sheet on, with a man in it, and it has got green glass for eyes and ribbons all down its back and bells, and somebody pulls a string and it goes snap. And there are some men with it, and one of them has got a fiddle, and there is a Punch and there is a Judy with a broom. And they sing at you. And they say, we want to come in. And you are not allowed to just shut the door. You have to sing back, and it has to rhyme, and you have to say why they cannot. And then they sing another one, and that is about how badly you sing. And then you have to do another one. And it goes on like that, and it is freezing, until somebody cannot think of anything. And it is always you. So in it comes. And it runs round the kitchen, snapping, and it chases everybody, and it neighs. And then it has some cake and some beer. And that is good luck, that is, for the entire year."
SUBJECT = "The Mari Lwyd, the grey mare of Wales: a horse's skull on a pole with a white sheet, ribbons, bottle-glass eyes and snapping jaw, going from door to door at New Year with Punch and Judy and a fiddler, the pwnco rhyming contest at the door"
ORIGIN = {
    "maker": "a real horse, to start with",
    "today": "it is somebody else's go to think of one",
    "needs": "something to rhyme with horse",
}
RIBBON, BONE, SHEET = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    for q in W.fibonacci(420):                                               # it is only the skull of a horse
        if q[2] < -0.45 and math.hypot(q[0], q[1]) < 0.86: continue
        if q[0] < -0.80: continue
        fill(w, q * P(500, 500, 470), q, UP - q * q[1], (68, 17, 68), W.BLUE if (abs(q[1] - 0.2) < 0.04 and q[2] < 0.3) else BONE, "it is only the skull of a horse", 446, 1130)
    for i in range(38):                                                      # it has got green glass for eyes
        a = math.tau * i / 38; v = P(math.cos(a), math.sin(a), 0); [fill(w, v * (440 + 54 * g) - Z * (330 - 56 * g), -Z + v * (0.3 + 0.5 * g), P(-v[1], v[0], 0), (58, 44, 72), W.BLUE if (i + g) % 5 == 0 else RIBBON if g == 0 else BONE, "it has got green glass for eyes", 446, 1130) for g in (0, 1)]
    tube(w, [P(-440, 70, -40), P(-640, -60, -70), P(-840, -200, -100), P(-960, -300, -110)], [300, 226, 160, 124], BONE, "it is only the skull of a horse", 21, 62, lambda t, g: W.BLUE if g % 7 == 0 else BONE)
    for m in range(6): [fill(w, P(-985 + 13 * m, -300 + 20 * m - 60, -110 + 118 * e - 13 * m * e), Z * e - X * 0.6, X + UP * 0.6, (34, 24, 44), SHEET, "it is only the skull of a horse", 446, 1130) for e in (-1, 1)]
    jw = [P(-60, -560, -30), P(-330, -640, -60), P(-600, -700, -80), P(-800, -690, -90)]      # and somebody pulls a string and it goes snap
    tube(w, [P(260, -430, -20), *jw], [120, 150, 110, 84, 66], BONE, "somebody pulls a string and it goes snap", 14, 54, lambda t, g: W.BLUE if g % 6 == 0 else BONE)
    for i in range(11):
        t = i / 10
        for e in (-1, 1): p = P(-420 - 470 * t, -250 - 150 * t, -90 + e * (120 - 60 * t)); fill(w, p - UP * 40, Z * e, UP, (38, 30, 62), W.BLUE, "somebody pulls a string and it goes snap", 446, 1130); q = P(-330 - 440 * t, -520 - 70 * t + 30 * t, -80 + e * (90 - 40 * t)); fill(w, q, Z * e, UP, (38, 30, 52), W.BLUE, "somebody pulls a string and it goes snap", 446, 1130)
    for e in (-1, 1):                                                        # ears, made out of cloth
        b = P(150, 500, 170 * e - 40)
        for m in range(6): [fill(w, b + UP * 48 * m + X * (40 * k * (1 - abs(m - 1.5) / 5) + 20 * m), -Z + X * 0.2 * k, UP + X * 0.4, (40 * (1 - abs(m - 1.5) / 5.5), 20, 47), RIBBON if k == 0 and m < 4 else SHEET, "ribbons all down its back", 446, 1130) for k in (-1, 0, 1)]
    for m in range(15):                                                      # and it has got a white sheet on with a man in it
        t = m / 14; y = 420 - 1240 * t; R = 520 + 330 * t ** 1.3; n = round(math.tau * 0.56 * R / 72)
        for i in range(n):
            a = -0.62 + math.tau * 0.56 * (i + 0.5) / n - 0.30 * (1 - t); fold = 26 * math.sin(9 * a) * t; v = P(math.cos(a), 0, math.sin(a)); p = v * (R + fold) + UP * y; fill(w, p, v + UP * 0.12 - P(-v[2], 0, v[0]) * 0.4 * math.cos(9 * a) * t, UP, (math.tau * 0.56 * R / n * 0.95, 14, 84), W.BLUE if m == 14 or (i % 5 == 0 and m % 2) else SHEET, "it has got a white sheet on with a man in it", 446, 1130) if np.linalg.norm(p) < 1104 else None
    for j in range(13):                                                      # ribbons all down its back, and bells
        a = -0.75 + 0.235 * j; v = P(math.cos(a), 0, math.sin(a)); dm = (RIBBON, BONE)[j % 2]
        for m in range(8 + j % 3): t = m / 14; R = 575 + 330 * t ** 1.3; y = 430 - 88 * m; p = v * R + UP * y + P(-v[2], 0, v[0]) * 24 * math.sin(m * 1.1 + j); fill(w, p, v, UP + P(-v[2], 0, v[0]) * 0.35 * math.cos(m * 1.1 + j), (44, 28, 82), W.BLUE if m % 4 == 3 else dm, "ribbons all down its back", 446, 1130) if np.linalg.norm(p) < 1104 else None
        ball(v * 600 + UP * 500, 28, RIBBON if j % 2 else W.BLUE, "ribbons all down its back", 16, 13)
    for i in range(24): a = math.pi * (0.05 + 0.9 * i / 23); p = P(math.cos(a) * 560 - 40, math.sin(a) * 560, -60 - 200 * math.sin(a)); [fill(w, p + P(math.cos(a), math.sin(a), 0) * 40 * k, P(math.cos(a), math.sin(a), -0.6), P(-math.sin(a), math.cos(a), 0), (34, 22, 50), RIBBON if (i + k) % 2 else W.BLUE, "ribbons all down its back", 446, 1130) for k in (0, 1)]
    dr = P(-700, -800, -330)                                                 # and you open the door
    for (n, x, z, dm, ht) in ((0, 130, -700, RIBBON, SHEET), (1, 330, -640, SHEET, RIBBON), (2, -90, -700, BONE, W.BLUE), (3, 540, -540, RIBBON, W.BLUE), (4, -330, -640, SHEET, BONE)):      # there are some men with it
        c = P(x, -830, z); f = W.unit(P(-0.7, 0, -0.6)); man(w, c, UP, f, dm, 1.35, ((1.0, 1.1), (0.8, 1.3)) if n % 2 else ((0.9, 1.4), (0.6, 0.5)), 0.12, hat=ht, part="there are some men with it")
        if n == 0: q = c + UP * 230 + f * 70; ball(q, (60, 26, 30), RIBBON, "one of them has got a fiddle", 22, 13); rod(q + X * 60, q + P(170, 40, 0), 14, W.BLUE, "one of them has got a fiddle", 38); rod(q + P(-90, 90, -50), q + P(90, -50, -50), 13, BONE, "one of them has got a fiddle", 42)
        if n == 1: rod(c + UP * 20 + f * 110, c + UP * 330 + f * 80, 15, RIBBON, "there is a Punch and there is a Judy with a broom", 44); [fill(w, c + UP * (0 - 30 * m) + f * (112 + 6 * m), f, UP, (60 + 20 * m, 28, 30), W.BLUE, "there is a Punch and there is a Judy with a broom", 446, 1130) for m in range(1)]
        if n == 3: ln = c + UP * 250 + f * 130; [fill(w, ln + P(math.cos(b), 0, math.sin(b)) * 34 + UP * 40 * m, P(math.cos(b), 0, math.sin(b)), UP, (28, 14, 37), W.BLUE if m == 1 else RIBBON, "it is dark and you open the door", 446, 1130) for b in [math.tau * j / 6 for j in range(6)] for m in range(3)]
    for i in range(-14, 15):
        for k in range(-14, 15):
            p = P(68 * i, -880, 68 * k)
            if np.linalg.norm(p) < 1112: fill(w, p, UP, X, (64, 14, 64), W.BLUE if (i + k * 2) % 6 == 0 else BONE if (i // 2 + k // 2) % 2 else SHEET, "it is freezing", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it has got green glass for eyes", "one of them has got a fiddle", "there is a Punch and there is a Judy with a broom", "it is dark and you open the door", "somebody pulls a string and it goes snap", "there are some men with it", "limb", "it is only the skull of a horse", "ribbons all down its back", "it has got a white sheet on with a man in it", "it is freezing")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "jaw": eye([-900, -340, -1000], [-420, -240, 0], 84),
    "men": eye([360, -500, -1270], [120, -520, -200], 82),
    "back": eye([760, 420, 940], [0, 0, 0], 94),
}
PARTS = {"nucleus": "Agate", "membrane": "Casements", "cytoplasm": ("Onceuponatime", "even"), "sky": "Merrygorounds"}
FLORA = [
    {"species": "JugVine", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
    {"species": "Rafflesia", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
    {"species": "DevilsFingers", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.1},
    {"species": "BirdOfParadise", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Agapornis", "Charge", 4), ("Lyrebird", "Mass", 4), ("Parasaurolophus", "Space", 2), ("Opisthocomus", "Time", 4), ("Centrocercus", "Space", 4))]
HIVES = []
