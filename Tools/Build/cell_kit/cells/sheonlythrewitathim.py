"""She has thrown a flower at him and it has hit him in the face.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "sheonlythrewitathim"
SEED = 3270
NAME = "He Has Still Got the Flower"
DESCRIPTION = "She works in a cigar factory, and when the bell goes they all come out, and all of the soldiers stand there and look. And there was one who was not looking. He was mending a bit of chain. So she took the flower out of her dress and she threw it at him, and it got him right between the eyes. And that was that. And then there was a fight in the factory and somebody got a face with a cross on it, and he was supposed to take her to prison. And she sang him a song about it, and he let her go, and he went to prison. And when he came out he had still got the flower. It was all flat. It still smelled. And she danced for him and she did the clicking with some bits of a plate. And then there was a bull fighter. And he had a song as well, and everybody knows it. And she had some cards, and they told her what was coming, and she turned them over again, and they still said it. And on the last day you can hear them all cheering in the bull ring, and she is outside, and so is he."
SUBJECT = "Carmen, the opera by Bizet: the Romani cigarette girl of Seville with a fan, a mantilla and castanets, the red flower thrown at the corporal Don Jose, the toreador Escamillo with his cape and the bull, the fortune-telling cards and the bullring"
ORIGIN = {
    "maker": "somebody who does not care if you like it",
    "today": "it is the last day and you can hear them cheering",
    "needs": "one of the other cards",
}
RING, FAN, ROSE = W.TEAMS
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
    for i in range(23):                                                      # she danced for him, and she has got a fan
        a = math.radians(-8 + 196 * i / 22); v = P(math.cos(a), math.sin(a), 0); t0 = P(-v[1], v[0], 0); z = 60 + 34 * (-1) ** i
        for m in range(10):
            R = 520 + 58 * m; wd = math.radians(196) * R / 22 * 0.96
            for g in (-1, 1): fill(w, v * R + t0 * g * wd * 0.25 + Z * (z + 0 * g), -Z + t0 * g * 0.45 * (-1) ** i, v, (wd * 0.52, 16, 55), W.BLUE if m == 9 or (m == 3 and i % 2) else ROSE if m in (6, 7) and (i + m) % 3 == 0 else FAN, "she has got a fan", 446, 1130) if m > 1 else None
        for m in range(6): fill(w, v * (485 + 62 * m) - Z * 0, -Z, v, (26, 24, 59), W.BLUE if m % 3 == 2 else RING, "she has got a fan", 446, 1130)
    for r in range(4):                                                       # she took the flower out of her dress and she threw it at him
        n = 9 + 2 * r
        for i in range(n):
            a = math.tau * (i + 0.5 * (r % 2)) / n; el = (-0.2, 0.18, 0.55, 0.95)[r]; v = P(math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), -math.sin(el) * 0.0) ; o = P(math.cos(a), math.sin(a), 0); t0 = P(-o[1], o[0], 0); R0 = 452 + 24 * r
            for k in range(-2, 3): [fill(w, o * (R0 + 40 * m - 9 * k * k) + t0 * 46 * k * (1 - 0.1 * r) + Z * (-300 + 90 * r - 34 * m), o * 0.9 - Z * (0.5 + 0.2 * m), t0, (44, 17, 44), W.BLUE if m == 2 and k == 0 else ROSE, "she took the flower out of her dress and she threw it at him", 446, 1130) for m in range(3 if abs(k) < 2 else 2)] if r < 3 else None
    for m in range(8): fill(w, P(-60 - 34 * m, -520 - 40 * m, -330 + 13 * m), P(0.6, -0.5, -0.6), P(-0.65, -0.76, 0.1), (24, 24, 50), RING, "she took the flower out of her dress and she threw it at him", 446, 1130)
    for (m, g) in ((2, 1), (5, -1)): [fill(w, P(-60 - 34 * m, -520 - 40 * m, -330 + 13 * m) + P(0.75 * g, -0.6 * g, 0) * (34 + 36 * j), -Z, P(0.75, -0.6, 0), (44 - 13 * j, 14, 35), W.BLUE if j == 1 else RING, "she took the flower out of her dress and she threw it at him", 446, 1130) for j in range(3)]
    cm = P(330, -760, -470); f = W.unit(P(-0.5, 0, -0.8)); s = np.cross(UP, f)      # she works in a cigar factory
    for m in range(8):
        r = 58 + 23 * m; n = round(math.tau * r / 50)
        for i in range(n): a = math.tau * (i + 0.5 * (m % 2)) / n; v = P(math.cos(a), 0, math.sin(a)); fill(w, cm + v * (r + 13 * math.sin(5 * a) * (m > 3)) + UP * (300 - 42 * m), v + UP * 0.5, UP - v * 0.5, (math.tau * r / n * 0.97, 17, 47), W.BLUE if m in (3, 7) else ROSE if m % 2 else RING, "she danced for him", 446, 1130)
    ball(cm + UP * 362, (62, 60, 50), RING, "she danced for him", 32, 14); ball(cm + UP * 458, (46, 54, 46), W.BLUE, "she danced for him", 24, 14, lambda q: FAN if q @ f < -0.1 else W.BLUE); ball(cm + UP * 516 - f * 26, 30, FAN, "she danced for him", 17, 13); fill(w, cm + UP * 500 + s * 42 + f * 24, f, UP, (32, 24, 32), ROSE, "she danced for him", 446, 1130)
    for g, up in ((-1, 640), (1, 330)): T.limb(w, [cm + UP * 390 + s * 58 * g, cm + UP * (0.5 * up + 220) + s * 150 * g, cm + UP * up + s * 96 * g], 24, W.BLUE, 40); [fill(w, cm + UP * (up + 26) + s * (96 * g + 20 * j), s, UP, (26, 14, 30), ROSE, "she did the clicking with some bits of a plate", 446, 1130) for j in (-1, 1)]
    bl = P(-560, -640, -390); beast(w, bl, UP, W.unit(P(0.85, 0, -0.4)), FAN, 2.0, legs=40, neck=(56, 6), ears=14, nose=30, tail=((-30, 20), (-66, -30)), horns=W.BLUE, trim=W.BLUE, part="and then there was a bull fighter", head_turn=0.0)
    bf = P(-170, -780, -640); man(w, bf, UP, W.unit(P(-0.9, 0, 0.1)), RING, 1.4, ((1.0, 1.0), (1.0, 0.8)), 0.1, hat=FAN, part="and then there was a bull fighter")
    for i in range(6):
        for m in range(5): fill(w, bf + P(-70 - 36 * i, 270 - 46 * m - 5 * i, -60 + 24 * math.sin(1.4 * i)), -Z + X * 0.6 * math.cos(1.4 * i), UP, (37, 14, 45), W.BLUE if m == 0 else ROSE, "and then there was a bull fighter", 446, 1130)
    for i in range(5):                                                       # and she had some cards and they told her what was coming
        a = math.pi * (0.60 + 0.085 * i); c = P(620 + 34 * i, -330 + 90 * i, -430 + 40 * i); n = W.unit(P(-0.35, 0, -1)); t0 = W.unit(P(math.sin(0.25 * (i - 2)), math.cos(0.25 * (i - 2)), 0)); [fill(w, c + t0 * 44 * j + np.cross(n, t0) * 40 * k, n, t0, (38, 13, 42), (ROSE if i % 2 else FAN) if (j, k) == (0, 0) else W.BLUE, "they told her what was coming", 446, 1130) for j in (-1, 0, 1) for k in (-1, 0, 1)] if i < 4 else None
    for r in range(5):                                                       # they are all cheering in the bull ring
        R = 640 + 66 * r; n = round(math.tau * R / 84)
        for i in range(n):
            a = math.tau * i / n; v = P(math.cos(a), 0, math.sin(a))
            if v[2] < -0.25: continue
            p = v * R + UP * (-820 + 70 * r); fill(w, p, UP, v, (78, 24, 62), W.BLUE if (i + r) % 6 == 0 else RING, "they are all cheering in the bull ring", 446, 1130); fill(w, p - v * 34 - UP * 36, v, UP, (78, 20, 48), RING if i % 2 else FAN, "they are all cheering in the bull ring", 446, 1130)
            if i % 2 == r % 2: ball(p + UP * 40, 19, (ROSE, W.BLUE, FAN)[i % 3], "they are all cheering in the bull ring", 15, 13)
    for i in range(-14, 15):
        for k in range(-14, 6):
            p = P(66 * i, -860, 66 * k)
            if np.linalg.norm(p) < 1112 and math.hypot(p[0], p[2]) < 700: fill(w, p, UP, X, (62, 18, 62), W.BLUE if abs(math.hypot(i, k) - 7) < 0.5 else RING if (i + k) % 2 else ROSE, "they are all cheering in the bull ring", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "she did the clicking with some bits of a plate", "she danced for him", "and then there was a bull fighter", "they told her what was coming", "limb", "she took the flower out of her dress and she threw it at him", "she has got a fan", "they are all cheering in the bull ring")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "dance": eye([460, -440, -1270], [180, -460, -300], 78),
    "bull": eye([-820, -420, -1040], [-300, -520, -200], 82),
    "back": eye([-420, 520, 1080], [0, 0, 0], 96),
}
PARTS = {"nucleus": "Notanotherstep", "membrane": "Lace", "cytoplasm": ("Personalbest", "streams"), "sky": "Settled"}
FLORA = [
    {"species": "Carrot", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Nigella", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Pumpkin", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hops", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Butterfly", "Space", 3), ("Dynastes", "Mass", 4), ("StagBeetle", "Charge", 4), ("Weevil", "Time", 4), ("Toucan", "Mass", 4))]
HIVES = []
